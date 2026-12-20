"""V11.1 / Exp13 tests: H11.1 protocol lock, HoldoutGuard & full-ZL3b Hold-out
poisoning immunity, Stage-1 Validation poisoning immunity, single-pass (1x)
non-repeating invariants, D01/D02/D03 mechanism invariants, Development-only
freeze invariance, published outputs & clean CSV p_adjusted integrity, and
cross-PYTHONHASHSEED byte-identical determinism.
"""
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp13_v11_1_dr005 import run as exp13
from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.encodings.compound import wrap_to_template
from voynich.encodings.dr005_mechanisms import (
    bh_fdr,
    compute_edge_mi,
    encode_d01,
    encode_d02_words,
    fit_d01_tables,
    fit_d02_tables,
)
from voynich.evaluation.boundary_battery import extract_zl3b_lines
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.transcription import ivtff


class TestV111Dr005VcAndTachygraphy(unittest.TestCase):
    def test_protocol_and_seed(self):
        data = exp13.H111.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(data).hexdigest(), exp13.PROTOCOL)
        self.assertEqual(exp13.SEED, 20261223)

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

        corpora = green_corpora.load()
        dev_prose = {lang: corpora[lang][:4000] for lang in exp13.LANGUAGES}

        stage1_clean = exp13.fit_and_freeze_development(raw_clean, HoldoutGuard(), dev_prose)
        guard_p = HoldoutGuard()
        stage1_poisoned = exp13.fit_and_freeze_development(raw_poisoned, guard_p, dev_prose)
        self.assertEqual(stage1_clean["frozen_tables_sha256"], stage1_poisoned["frozen_tables_sha256"])

        val_clean, counts_clean = extract_zl3b_lines(raw_clean, HoldoutGuard(), allowed_splits=("Validation",))
        val_poisoned, counts_poisoned = extract_zl3b_lines(raw_poisoned, guard_p, allowed_splits=("Validation",))
        self.assertEqual(len(val_clean), len(val_poisoned))
        self.assertEqual(counts_clean, counts_poisoned)
        self.assertEqual(counts_poisoned["closed_loci"], 1126)
        self.assertEqual(counts_poisoned["outside_loci"], 1)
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

        corpora = green_corpora.load()
        dev_prose = {lang: corpora[lang][:4000] for lang in exp13.LANGUAGES}

        stage1_clean = exp13.fit_and_freeze_development(raw_clean, HoldoutGuard(), dev_prose)
        stage1_poisoned = exp13.fit_and_freeze_development(raw_poisoned, HoldoutGuard(), dev_prose)
        self.assertEqual(stage1_clean["frozen_tables_sha256"], stage1_poisoned["frozen_tables_sha256"])
        self.assertEqual(stage1_clean["frozen_bundle"], stage1_poisoned["frozen_bundle"])
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["deferred_loci"], 926)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        with self.assertRaises(UnicodeDecodeError):
            extract_zl3b_lines(raw_poisoned, HoldoutGuard(), allowed_splits=("Validation",))

    def test_single_pass_no_repetition_and_mechanism_invariants(self):
        words = [f"w{i}ab" for i in range(7)]
        templates = [
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": False, "n_words": 2},
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": False, "n_words": 4},
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": True, "n_words": 3},
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": False, "n_words": 3},
        ]
        wrapped = wrap_to_template(words, templates)
        emitted = [w for ln in wrapped for w in ln["words"]]
        self.assertEqual(emitted, words)
        self.assertEqual(len(emitted), len(set(emitted)))
        self.assertEqual([len(ln["words"]) for ln in wrapped], [2, 4, 1])

        # D01 invariants: nomenclator single sign + VC bigram compression.
        dev_sample = {"la": ["domino", "domino", "abacus", "invenit", "advenit", "et", "in"]}
        f_d01 = fit_d01_tables(dev_sample, top_nomenclator=1, top_vc=4)
        self.assertIn("domino", f_d01["tables"]["la"]["nomenclator"])
        self.assertIn("in", f_d01["tables"]["la"]["vc_table"])
        enc1 = encode_d01("la", ["domino", "invenit"], f_d01)
        self.assertEqual(len(enc1[0]), 1)
        self.assertEqual(ord(enc1[0]), 0xE800)
        self.assertLess(len(enc1[1]), len("invenit"))

        # D02 invariants: function word, prefix, suffix, and medial vowel contraction.
        f_d02 = fit_d02_tables(
            {"la": ["et", "et", "periculum", "periculum", "domino", "dominum", "praesens"]},
            top_func=1,
            top_prefix=1,
            top_suffix=1,
        )
        enc2 = encode_d02_words("la", ["et", "periculum", "praesens"], f_d02)
        self.assertEqual(ord(enc2[0]), 0xE920)
        self.assertLess(len(enc2[1]), len("periculum"))
        self.assertEqual(enc2[2], "prsns")

        # I_edge invariant: strongly alternating coupled edges yield Delta_I_edge > 0 and p <= 0.05.
        coupled_lines = [
            {"words": ["aa", "ab", "ba", "ab", "ba", "ab", "ba", "ab"]}
            for _ in range(25)
        ]
        edge_res = compute_edge_mi(coupled_lines, "unit_coupled", seed=20261223, draws=199)
        self.assertGreater(edge_res["Delta_I_edge_bits"], 0.1)
        self.assertLessEqual(edge_res["perm_p"], 0.05)

        # BH-FDR monotonicity invariant.
        qs = bh_fdr([0.005, 0.02, 0.5, 0.01])
        self.assertAlmostEqual(qs[0], 0.02, places=12)
        self.assertAlmostEqual(qs[3], 0.02, places=12)
        self.assertAlmostEqual(qs[1], 0.026666666667, places=12)
        self.assertAlmostEqual(qs[2], 0.5, places=12)

    def test_dev_only_freeze_invariance(self):
        val_b = {lang: ["zzzzz" if i % 2 == 0 else "qqqqq" for i in range(1000)] for lang in exp13.LANGUAGES}
        with TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "a"
            out_b = Path(tmp) / "b"
            sa = exp13.run_experiment(out_a)
            sb = exp13.run_experiment(out_b, val_words_override=val_b)
            self.assertEqual(sa["frozen_tables_sha256"], sb["frozen_tables_sha256"])
            self.assertEqual(sa["frozen_tables"], sb["frozen_tables"])

    def test_published_outputs_integrity_and_clean_csv(self):
        out = exp13.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        self.assertTrue(summary_path.is_file())
        self.assertTrue(csv_path.is_file())
        summary = json.loads(summary_path.read_text("utf8"))
        self.assertEqual(summary["protocol_sha256"], exp13.PROTOCOL)
        self.assertEqual(summary["seed"], 20261223)
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["stage1_deferred_loci"], 926)
        self.assertEqual(summary["stage2_deferred_loci"], 3332)
        self.assertEqual(summary["dev_groups"], 31)
        self.assertEqual(summary["val_groups"], 10)
        self.assertEqual(summary["val_currier_b_lines"], 207)
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )

        with csv_path.open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        # 2 Real + (4 D01 + 4 D02 + 1 G02 + 1 S03)*2 + 4 D03a = 26 rows.
        self.assertEqual(len(rows), 26)
        for r in rows:
            if r["family"] == "Real":
                self.assertEqual(r["p_adjusted"], "", "Unadjusted Real ZL3b row must leave p_adjusted empty")
            else:
                q = float(r["p_adjusted"])
                self.assertGreaterEqual(q, 0.0)
                self.assertLessEqual(q, 1.0)
                self.assertGreaterEqual(q + 1e-12, float(r["p_value"]))
            if r["model"] in ("D01", "D02"):
                toks = int(r["tokens"])
                if r["split"] == "Development":
                    self.assertLessEqual(toks, 4000)
                else:
                    self.assertLessEqual(toks, 1000)

        self.assertFalse(list(out.rglob("*.jsonl")))
        for p in out.rglob("*"):
            if p.is_file():
                self.assertLess(p.stat().st_size, 5 * 1024 ** 2)

    def test_cross_hashseed_byte_identical_reproduction(self):
        with TemporaryDirectory() as tmp:
            out1 = Path(tmp) / "run1"
            out2 = Path(tmp) / "run2"
            for seed_val, dest in (("11", out1), ("99", out2)):
                env = dict(os.environ)
                env["PYTHONHASHSEED"] = seed_val
                proc = subprocess.run(
                    [sys.executable, "-B", "experiments/exp13_v11_1_dr005/run.py", "--out", str(dest)],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp13 complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp13.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh rerun")


if __name__ == "__main__":
    unittest.main()
