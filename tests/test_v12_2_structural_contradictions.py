"""V12.2 / Exp16 tests: H12.2 protocol lock & immutability, Prospective Hold-out
& f116v poisoning immunity, Stage-1 Validation poisoning immunity, structural
algorithm invariants (BPE-14, JSD, matched-K partition, adjacent repetition),
canonical LF & published output integrity, hygiene (0 drive paths, 0 keys,
0 .jsonl, 0 private terms), and cross-PYTHONHASHSEED byte-identical reproduction.
"""
import csv
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp16_v12_2_structural_contradictions import run as exp16
from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation import structural_contradictions as sc
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.transcription import ivtff


class TestV122StructuralContradictions(unittest.TestCase):
    def test_protocol_and_seed(self):
        raw = exp16.H12_2.read_bytes()
        self.assertNotIn(b"\r\n", raw, "H12.2 must use canonical LF")
        self.assertNotIn(b"\r", raw, "H12.2 must contain zero CR bytes")
        self.assertEqual(sha256(raw).hexdigest(), exp16.PROTOCOL)
        self.assertEqual(exp16.SEED, 20261226)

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

        s1_clean = exp16.fit_and_freeze_development(raw_clean, HoldoutGuard())
        guard_p = HoldoutGuard()
        s1_poisoned = exp16.fit_and_freeze_development(raw_poisoned, guard_p)
        self.assertEqual(s1_clean["freeze_sha256"], s1_poisoned["freeze_sha256"])
        self.assertEqual(s1_clean["frozen_bpe14"]["sha256"], s1_poisoned["frozen_bpe14"]["sha256"])
        self.assertEqual(s1_clean["frozen_r1_rules"]["sha256"], s1_poisoned["frozen_r1_rules"]["sha256"])

        val_clean, c_clean, g_clean = exp16.extract_zl3b_p_lines(
            raw_clean, HoldoutGuard(), allowed_splits=("Validation",)
        )
        val_pois, c_pois, g_pois = exp16.extract_zl3b_p_lines(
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

        s1_clean = exp16.fit_and_freeze_development(raw_clean, HoldoutGuard())
        s1_poisoned = exp16.fit_and_freeze_development(raw_poisoned, HoldoutGuard())
        self.assertEqual(s1_clean["freeze_sha256"], s1_poisoned["freeze_sha256"])
        self.assertEqual(s1_clean["frozen_bpe14"]["sha256"], s1_poisoned["frozen_bpe14"]["sha256"])
        self.assertEqual(s1_poisoned["dev_tx_counts"]["deferred_loci"], 926)
        self.assertEqual(s1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(s1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        with self.assertRaises(UnicodeDecodeError):
            exp16.extract_zl3b_p_lines(raw_poisoned, HoldoutGuard(), allowed_splits=("Validation",))

    def test_structural_algorithm_invariants(self):
        # BPE deterministic lexicographic tie-breaking: ('a','b') and ('c','d') both occur twice.
        bpe = sc.fit_bpe_merges(["ab", "ab", "cd", "cd"], k=2)
        self.assertEqual(
            [(m["left"], m["right"]) for m in bpe["merges"]],
            [("a", "b"), ("c", "d")],
        )
        applied = sc.apply_bpe_merges(["abcd", "aba"], bpe)
        self.assertEqual(applied, [["ab", "cd"], ["ab", "a"]])

        # Batched JSD matches exact scalar base-2 JSD and is symmetric.
        a = np.array([[3.0, 1.0, 0.0]], dtype=np.float64)
        b = np.array([[1.0, 3.0, 4.0]], dtype=np.float64)
        val_ab = float(sc._jsd_batch(a, b)[0])
        val_ba = float(sc._jsd_batch(b, a)[0])
        self.assertAlmostEqual(val_ab, val_ba, places=14)
        # Scalar check: p=(3/4, 1/4, 0), q=(1/8, 3/8, 4/8), m=(7/16, 5/16, 4/16)
        p = [0.75, 0.25, 0.0]
        q = [0.125, 0.375, 0.5]
        expected = 0.5 * sum(
            (pi * math.log2(pi / (0.5 * (pi + qi))) if pi > 0 else 0.0)
            + (qi * math.log2(qi / (0.5 * (pi + qi))) if qi > 0 else 0.0)
            for pi, qi in zip(p, q)
        )
        self.assertAlmostEqual(val_ab, expected, places=14)

        # Adjacent repetition exact count check.
        rep = sc.adjacent_repetition_stats([["x", "x", "y", "z"], ["a", "b", "b"]], "unit_test", draws=19)
        self.assertEqual(rep["n_pairs"], 5)
        self.assertEqual(rep["obs_hits"], 2)
        self.assertAlmostEqual(rep["rep_obs"], 0.4, places=12)

        # Template partitioning preserves total token count.
        words = [f"w{i}" for i in range(25)]
        blocks = sc.partition_by_length_template(words, [4, 6])
        self.assertEqual([len(b) for b in blocks], [4, 6, 4, 6, 4, 1])
        self.assertEqual(sum(len(b) for b in blocks), 25)

    def test_published_outputs_schema_lf_and_hygiene(self):
        out = exp16.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        for p in (summary_path, csv_path):
            self.assertTrue(p.is_file(), f"Missing required artifact: {p.name}")
            raw = p.read_bytes()
            self.assertNotIn(b"\r\n", raw, f"{p.name} must use canonical LF")
            self.assertNotIn(b"\r", raw, f"{p.name} must have zero CR bytes")

        summary = json.loads(summary_path.read_text("utf-8"))
        self.assertEqual(summary["experiment"], "exp16_v12_2_structural_contradictions")
        self.assertEqual(summary["protocol_sha256"], exp16.PROTOCOL)
        self.assertEqual(summary["seed"], 20261226)
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["stage1_deferred_loci"], 926)
        self.assertEqual(summary["stage2_deferred_loci"], 3332)
        self.assertEqual(summary["dev_groups"], 31)
        self.assertEqual(summary["val_groups"], 10)
        self.assertEqual(summary["dev_p_lines"], 2646)
        self.assertEqual(summary["val_p_lines"], 622)
        self.assertEqual(len(summary["frozen_bpe14"]["merges"]), 14)
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )

        # H12.2-b exact stratum sizes & reachability metadata.
        p_b = summary["h12_2b"]["primary_dev_hand2"]
        s_b = summary["h12_2b"]["secondary_val_currier_b"]
        self.assertEqual((p_b["n_pages_a"], p_b["n_pages_b"], p_b["n_perms"]), (15, 12, 999))
        self.assertEqual((s_b["n_pages_a"], s_b["n_pages_b"], s_b["n_perms"]), (4, 4, 70))
        self.assertTrue(s_b["hand_confounded"])

        # CSV row count and strictly empty p_adjusted on unadjusted rows.
        with csv_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 40)
        for r in rows:
            self.assertEqual(r["p_adjusted"], "", "Unadjusted rows must leave p_adjusted empty")

        # Zero .jsonl files and zero files >= 5 MB inside results dir.
        self.assertFalse(list(out.rglob("*.jsonl")))
        for p in out.rglob("*"):
            if p.is_file():
                self.assertLess(p.stat().st_size, 5 * 1024 ** 2)

        # Hygiene scan: 0 local drive paths, 0 API keys, 0 private terms.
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
            exp16.H12_2,
            ROOT / "src/voynich/evaluation/structural_contradictions.py",
            ROOT / "experiments/exp16_v12_2_structural_contradictions/run.py",
            summary_path,
            csv_path,
            ROOT / "docs/en/v12-2-structural-contradictions.md",
            ROOT / "docs/tr/v12-2-structural-contradictions.md",
            ROOT / "CHANGELOG.md",
        ]
        for fp in check_files:
            self.assertTrue(fp.is_file(), f"Missing expected V12.2 file: {fp}")
            txt = fp.read_text("utf-8")
            self.assertIsNone(drive_pat.search(txt), f"Local drive path found in {fp.name}")
            self.assertIsNone(key_pat.search(txt), f"Potential secret/key found in {fp.name}")
            low = txt.lower()
            for term in private_terms:
                self.assertNotIn(term.lower(), low, f"Private term found in {fp.name}")

    def test_cross_hashseed_byte_identical_reproduction(self):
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
                        "experiments/exp16_v12_2_structural_contradictions/run.py",
                        "--out",
                        str(dest),
                    ],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp16 complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp16.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh rerun")


if __name__ == "__main__":
    unittest.main()
