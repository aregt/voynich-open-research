"""V12.1 / Exp15 tests: H12.1 protocol lock, Prospective Hold-out & f116v
poisoning immunity, Stage-1 Validation poisoning immunity, feature/arbiter
invariants, canonical LF & published output integrity (offline + live BECDA),
hygiene (0 drive paths, 0 keys, 0 .jsonl, 0 private terms), and
cross-PYTHONHASHSEED byte-identical offline reproduction.
"""
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp15_v12_1_becda_boundary import run as exp15
from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation import boundary_arbiter as ba
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.transcription import ivtff


class TestV121BecdaBoundaryArbiter(unittest.TestCase):
    def test_protocol_and_seed(self):
        raw = exp15.H12_1.read_bytes()
        self.assertNotIn(b"\r\n", raw, "H12.1 must use canonical LF")
        self.assertEqual(sha256(raw).hexdigest(), exp15.PROTOCOL)
        self.assertEqual(exp15.SEED, 20261225)

    def test_holdout_poisoning_immunity_and_f116v(self):
        raw_clean = green_tx.checked(green_tx.FILE.read_bytes())
        guard_ref = HoldoutGuard()
        poisoned_lines = []
        poisoned_holdout = 0
        poisoned_f116v = 0
        for line in raw_clean.splitlines(keepends=True):
            if line.startswith(b"#"):
                poisoned_lines.append(line)
                continue
            m = ivtff.HEADER.match(line)
            if not m:
                poisoned_lines.append(line)
                continue
            name = m[1].decode("ascii")
            page = ivtff.ALIASES.get(name, name)
            if guard_ref.status.get(page) == HOLDOUT and m[2] is not None:
                poisoned_lines.append(m[0] + b"\xff\xfe\x80\n")
                poisoned_holdout += 1
            elif m[0] == b"<f116v.1,@Lx>":
                poisoned_lines.append(m[0] + b"\xff\xfe\x81\n")
                poisoned_f116v += 1
            else:
                poisoned_lines.append(line)

        self.assertEqual(poisoned_holdout, 1126)
        self.assertEqual(poisoned_f116v, 1)
        raw_poisoned = b"".join(poisoned_lines)

        s1_clean = exp15.fit_and_freeze_development(raw_clean, HoldoutGuard())
        guard_p = HoldoutGuard()
        s1_poisoned = exp15.fit_and_freeze_development(raw_poisoned, guard_p)
        self.assertEqual(s1_clean["freeze_sha256"], s1_poisoned["freeze_sha256"])
        self.assertEqual(s1_clean["t1_train_sha256"], s1_poisoned["t1_train_sha256"])
        self.assertEqual(s1_clean["t2_train_sha256"], s1_poisoned["t2_train_sha256"])
        self.assertEqual(s1_clean["open_t1_model_sha256"], s1_poisoned["open_t1_model_sha256"])
        self.assertEqual(s1_clean["open_t2_model_sha256"], s1_poisoned["open_t2_model_sha256"])

        val_clean, c_clean, g_clean = exp15.extract_zl3b_p_lines(
            raw_clean, HoldoutGuard(), allowed_splits=("Validation",)
        )
        val_pois, c_pois, g_pois = exp15.extract_zl3b_p_lines(
            raw_poisoned, guard_p, allowed_splits=("Validation",)
        )
        self.assertEqual(len(val_clean), 622)
        self.assertEqual(len(val_clean), len(val_pois))
        self.assertEqual(c_clean, c_pois)
        self.assertEqual(g_clean, g_pois)
        self.assertEqual(c_pois["closed_loci"], 1126)
        self.assertEqual(c_pois["outside_loci"], 1)
        self.assertFalse(guard_p.log)

        bad_raw = b"<f999z>\n<f999z.1,+P0>daiin\n"
        with self.assertRaises(HoldoutAccessError):
            ivtff.parse(bad_raw, HoldoutGuard())

    def test_validation_poisoning_immunity_stage1(self):
        raw_clean = green_tx.checked(green_tx.FILE.read_bytes())
        guard = HoldoutGuard()
        poisoned_lines = []
        poisoned_count = 0
        for line in raw_clean.splitlines(keepends=True):
            if line.startswith(b"#"):
                poisoned_lines.append(line)
                continue
            m = ivtff.HEADER.match(line)
            if not m:
                poisoned_lines.append(line)
                continue
            name = m[1].decode("ascii")
            page = ivtff.ALIASES.get(name, name)
            if guard.status.get(page) == "Validation" and m[2] is not None:
                poisoned_lines.append(m[0] + b"\xff\xfe\x80\n")
                poisoned_count += 1
            else:
                poisoned_lines.append(line)
        self.assertEqual(poisoned_count, 926)
        raw_poisoned = b"".join(poisoned_lines)

        s1_clean = exp15.fit_and_freeze_development(raw_clean, HoldoutGuard())
        s1_poisoned = exp15.fit_and_freeze_development(raw_poisoned, HoldoutGuard())
        self.assertEqual(s1_clean["freeze_sha256"], s1_poisoned["freeze_sha256"])
        self.assertEqual(s1_poisoned["dev_tx_counts"]["deferred_loci"], 926)
        self.assertEqual(s1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(s1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        with self.assertRaises(UnicodeDecodeError):
            exp15.extract_zl3b_p_lines(raw_poisoned, HoldoutGuard(), allowed_splits=("Validation",))

    def test_feature_schema_and_arbiter_invariants(self):
        feats = ba.pair_features("qokeedy", "daiin", "2", "B")
        self.assertEqual(tuple(feats.keys()), ba.FEATURE_KEYS)
        self.assertNotIn("mseen", feats)
        self.assertEqual(feats["l1"], "y")
        self.assertEqual(feats["l2"], "dy")
        self.assertEqual(feats["r1"], "d")
        self.assertEqual(feats["r2"], "da")
        self.assertEqual(feats["e1"], "y|d")
        self.assertEqual(feats["e2"], "dy|da")
        self.assertEqual(feats["lp"], "qo")
        self.assertEqual(feats["rp"], "in")
        self.assertEqual(feats["lb"], "7p")
        self.assertEqual(feats["rb"], "5_6")

        # Single-pass max 1 merge per pair (no triple chaining).
        lines = [{"words": ["a", "b", "c", "d"]}]
        merged, n_app, per_line = ba.apply_arbiter_merges(lines, {0: {0, 1}})
        self.assertEqual(n_app, 1)
        self.assertEqual(per_line, [1])
        self.assertEqual(merged[0]["words"], ["ab", "c", "d"])

        # Ledger directory safety guard rejects any path inside repo root.
        with self.assertRaises(ValueError):
            exp15._assert_outside_repo(ROOT / "results" / "v12_1_becda_boundary")

    def test_published_outputs_schema_lf_and_hygiene(self):
        out = exp15.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        live_path = out / "live_becda_summary.json"
        for p in (summary_path, csv_path, live_path):
            self.assertTrue(p.is_file(), f"Missing required artifact: {p.name}")
            raw = p.read_bytes()
            self.assertNotIn(b"\r\n", raw, f"{p.name} must use canonical LF")
            self.assertNotIn(b"\r", raw, f"{p.name} must have zero CR bytes")

        summary = json.loads(summary_path.read_text("utf-8"))
        self.assertEqual(summary["mode"], "offline")
        self.assertEqual(summary["protocol_sha256"], exp15.PROTOCOL)
        self.assertEqual(summary["seed"], 20261225)
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["stage1_deferred_loci"], 926)
        self.assertEqual(summary["stage2_deferred_loci"], 3332)
        self.assertEqual(summary["dev_groups"], 31)
        self.assertEqual(summary["val_groups"], 10)
        self.assertEqual(summary["dev_p_lines"], 2646)
        self.assertEqual(summary["val_p_lines"], 622)
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )

        # CSV structure and empty p_adjusted on unadjusted rows.
        with csv_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        # 2 baselines (R0_raw, R1_pmi17) + 2 tasks * 3 gates = 8 rows.
        self.assertEqual(len(rows), 8)
        for r in rows:
            self.assertEqual(r["p_adjusted"], "", "Unadjusted rows must leave p_adjusted empty")

        # Live BECDA summary schema and Record-Replay verification invariants.
        live = json.loads(live_path.read_text("utf-8"))
        self.assertEqual(live["mode"], "live-becda")
        self.assertEqual(live["protocol_sha256"], exp15.PROTOCOL)
        self.assertEqual(live["freeze_sha256"], summary["freeze_sha256"])
        self.assertEqual(live["holdout_access"], [])
        self.assertEqual(live["dev_p_lines"], 2646)
        self.assertEqual(live["val_p_lines"], 622)
        self.assertFalse(live["semantic_mode"]["allow_semantic"])
        self.assertTrue(live["semantic_mode"]["semantic_env_checked"])
        self.assertEqual(live["semantic_mode"]["semantic_expected"], "0")

        t1_tid = live["ledgers"]["T1_internal_split"]["tenant"]
        t2_tid = live["ledgers"]["T2_contextual_bond"]["tenant"]
        self.assertNotEqual(t1_tid, t2_tid)
        for task_name in ("T1_internal_split", "T2_contextual_bond"):
            lrec = live["ledgers"][task_name]
            self.assertTrue(lrec["replay_verified"])
            self.assertEqual(lrec["status_before"]["observations"], 0)
            self.assertEqual(lrec["learn_summary"]["errors"], 0)
            self.assertEqual(lrec["ledger_tenant_metrics"]["errors"], 0)
            self.assertFalse(lrec["engine_manifest"]["neural_allowed"])
            self.assertTrue(lrec["engine_manifest"]["semantic_flag_checked"])
            self.assertEqual(len(lrec["ledger_sha256"]), 64)
            self.assertEqual(len(lrec["manifest_sha256"]), 64)
            self.assertEqual(lrec["ledger_protocol_sha256"], exp15.PROTOCOL)
            self.assertNotIn("\\", lrec["ledger_filename"])
            self.assertNotIn("/", lrec["ledger_filename"])

        # Zero .jsonl files and zero files >= 5 MB inside results dir.
        self.assertFalse(list(out.rglob("*.jsonl")))
        for p in out.rglob("*"):
            if p.is_file():
                self.assertLess(p.stat().st_size, 5 * 1024 ** 2)

        # Hygiene scan: 0 local drive paths, 0 API keys / bearer tokens, 0 private terms.
        drive_pat = re.compile(r"[A-Za-z]:\\")
        key_pat = re.compile(r"(?i)(bearer\s+[A-Za-z0-9_\-\.]{16,}|becda_live_[A-Za-z0-9_\-]+|sk-[A-Za-z0-9]{16,})")
        private_terms = []
        pt_env = os.environ.get("VOYNICH_PRIVATE_TERMS")
        if pt_env and Path(pt_env).is_file():
            private_terms = [
                ln.strip()
                for ln in Path(pt_env).read_text("utf-8").splitlines()
                if ln.strip() and not ln.strip().startswith("#")
            ]
        check_files = [
            exp15.H12_1,
            ROOT / "src/voynich/evaluation/boundary_arbiter.py",
            ROOT / "experiments/exp15_v12_1_becda_boundary/run.py",
            summary_path,
            csv_path,
            live_path,
            ROOT / "docs/en/v12-1-becda-boundary-arbiter.md",
            ROOT / "docs/tr/v12-1-becda-boundary-arbiter.md",
        ]
        for fp in check_files:
            if not fp.is_file():
                continue
            txt = fp.read_text("utf-8")
            self.assertIsNone(drive_pat.search(txt), f"Local drive path found in {fp.name}")
            self.assertIsNone(key_pat.search(txt), f"Potential secret/key found in {fp.name}")
            low = txt.lower()
            for term in private_terms:
                self.assertNotIn(term.lower(), low, f"Private term found in {fp.name}")

    def test_cross_hashseed_byte_identical_offline_reproduction(self):
        with TemporaryDirectory() as tmp:
            out1 = Path(tmp) / "run1"
            out2 = Path(tmp) / "run2"
            for seed_val, dest in (("11", out1), ("99", out2)):
                env = dict(os.environ)
                env["PYTHONHASHSEED"] = seed_val
                proc = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "experiments/exp15_v12_1_becda_boundary/run.py",
                        "--mode",
                        "offline",
                        "--out",
                        str(dest),
                    ],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp15 offline complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp15.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh offline rerun")


if __name__ == "__main__":
    unittest.main()
