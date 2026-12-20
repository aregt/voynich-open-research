"""V11.0 / Exp12 tests: H11.0 protocol lock, HoldoutGuard & full-ZL3b Hold-out
poisoning immunity, Stage-1 Validation poisoning immunity, non-overlapping
stem-suffix & statistical invariants, Development-only freeze invariance,
published outputs integrity, and cross-PYTHONHASHSEED byte-identical determinism.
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

from experiments.exp12_v11_0_register_shift import run as exp12
from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.morphology.register_shift import (
    FROZEN_STEMS,
    FROZEN_SUFFIXES,
    GREEN_LANGUAGES,
    N_PERM,
    SEED,
    bh_fdr_adjust,
    extract_currier_b_pages,
    jsd_bits,
    l1_distance,
    load_split_metadata,
    match_nonoverlapping_stem_suffix,
    match_stem,
    match_suffix_11,
)
from voynich.transcription import ivtff


class TestV110RegisterSuffixShift(unittest.TestCase):
    def test_protocol_and_seed(self):
        data = exp12.H11.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(data).hexdigest(), exp12.PROTOCOL)
        self.assertEqual(SEED, 20261222)
        self.assertEqual(N_PERM, 1000)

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
        dev_prose = {lang: corpora[lang][:4000] for lang in GREEN_LANGUAGES}

        stage1_clean = exp12.fit_and_freeze_development(raw_clean, HoldoutGuard(), dev_prose)
        guard_p = HoldoutGuard()
        stage1_poisoned = exp12.fit_and_freeze_development(raw_poisoned, guard_p, dev_prose)
        self.assertEqual(stage1_clean["frozen_tables_sha256"], stage1_poisoned["frozen_tables_sha256"])

        split_meta, _ = load_split_metadata()
        val_clean, counts_clean, _ = extract_currier_b_pages(
            raw_clean, HoldoutGuard(), split_meta, allowed_splits=("Validation",)
        )
        val_poisoned, counts_poisoned, _ = extract_currier_b_pages(
            raw_poisoned, guard_p, split_meta, allowed_splits=("Validation",)
        )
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
        dev_prose = {lang: corpora[lang][:4000] for lang in GREEN_LANGUAGES}

        stage1_clean = exp12.fit_and_freeze_development(raw_clean, HoldoutGuard(), dev_prose)
        stage1_poisoned = exp12.fit_and_freeze_development(raw_poisoned, HoldoutGuard(), dev_prose)

        self.assertEqual(stage1_clean["frozen_tables_sha256"], stage1_poisoned["frozen_tables_sha256"])
        self.assertEqual(stage1_clean["frozen_bundle"], stage1_poisoned["frozen_bundle"])
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["deferred_loci"], 926)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        split_meta, _ = load_split_metadata()
        with self.assertRaises(UnicodeDecodeError):
            extract_currier_b_pages(
                raw_poisoned, HoldoutGuard(), split_meta, allowed_splits=("Validation",)
            )

    def test_nonoverlapping_stem_suffix_and_metric_invariants(self):
        # Non-overlapping valid pairs.
        self.assertEqual(match_nonoverlapping_stem_suffix("qokedy"), ("qok", "edy"))
        self.assertEqual(match_nonoverlapping_stem_suffix("qokeey"), ("qok", "eey"))
        self.assertEqual(match_nonoverlapping_stem_suffix("okeey"), ("ok", "eey"))
        self.assertEqual(match_nonoverlapping_stem_suffix("lkeey"), ("lk", "eey"))
        self.assertEqual(match_nonoverlapping_stem_suffix("oteey"), ("ot", "eey"))
        self.assertEqual(match_nonoverlapping_stem_suffix("chdy"), ("ch", "dy"))
        self.assertEqual(match_nonoverlapping_stem_suffix("cheky"), ("ch", "ky"))

        # Overlapping stem + suffix cases must be rejected.
        for ov in ("qol", "qoky", "oky", "lky", "qor", "edy", "qok"):
            self.assertEqual(match_nonoverlapping_stem_suffix(ov), (None, None), ov)

        self.assertEqual(match_stem("qo"), None)
        self.assertEqual(match_stem("qok"), "qo")
        self.assertEqual(match_suffix_11("dy"), "OTHER")
        self.assertEqual(match_suffix_11("eey"), "OTHER")
        self.assertEqual(match_suffix_11("edy"), "dy")
        self.assertEqual(len(FROZEN_STEMS), 8)
        self.assertEqual(len(FROZEN_SUFFIXES), 10)

        # BH-FDR & Bonferroni invariants.
        q_bh, p_bonf = bh_fdr_adjust({"s1": 0.001, "s2": 0.02, "s3": 0.025, "s4": 0.40})
        self.assertLessEqual(q_bh["s1"], q_bh["s2"])
        self.assertLessEqual(q_bh["s2"], q_bh["s3"])
        self.assertLessEqual(q_bh["s3"], q_bh["s4"])
        self.assertAlmostEqual(p_bonf["s1"], 0.004)
        self.assertEqual(p_bonf["s4"], 1.0)

        # JSD (bits) and L1 bounds & symmetry.
        c1 = {"a": 10, "b": 0}
        c2 = {"a": 0, "b": 10}
        self.assertAlmostEqual(jsd_bits(c1, c1, ("a", "b")), 0.0)
        self.assertAlmostEqual(jsd_bits(c1, c2, ("a", "b")), 1.0)
        self.assertAlmostEqual(l1_distance(c1, c2, ("a", "b")), 2.0)
        c3 = {"a": 7, "b": 3}
        self.assertAlmostEqual(jsd_bits(c1, c3, ("a", "b")), jsd_bits(c3, c1, ("a", "b")))

    def test_dev_only_freeze_invariance(self):
        val_override = {
            lang: ["zzzzz" if i % 2 == 0 else "qqqqq" for i in range(1000)]
            for lang in GREEN_LANGUAGES
        }
        with TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "a"
            out_b = Path(tmp) / "b"
            sa = exp12.run_experiment(out_a)
            sb = exp12.run_experiment(out_b, val_words_override=val_override)
            self.assertEqual(sa["frozen_tables_sha256"], sb["frozen_tables_sha256"])
            self.assertEqual(sa["frozen_tables"], sb["frozen_tables"])
            self.assertEqual(sa["frozen_inventories"], sb["frozen_inventories"])

    def test_published_outputs_integrity(self):
        out = exp12.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        self.assertTrue(summary_path.is_file())
        self.assertTrue(csv_path.is_file())
        summary = json.loads(summary_path.read_text("utf8"))
        self.assertEqual(summary["protocol_sha256"], exp12.PROTOCOL)
        self.assertEqual(summary["seed"], 20261222)
        self.assertEqual(summary["n_permutations"], 1000)
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["stage1_deferred_loci"], 926)
        self.assertEqual(summary["stage2_deferred_loci"], 3332)
        self.assertIn(
            summary["verdict"],
            (
                "H11_CONFIRMED_PURE_REGISTER_SHIFT",
                "H11_PARTIAL_SECTION_GENERALIZES_HAND_CONFOUNDED",
                "ABSTAIN_INSUFFICIENT_VAL_SECTIONS",
                "H0_RETAINED",
            ),
        )
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )
        with csv_path.open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        self.assertGreater(len(rows), 40)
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
                    [sys.executable, "-B", "experiments/exp12_v11_0_register_shift/run.py", "--out", str(dest)],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp12 complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp12.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh rerun")


if __name__ == "__main__":
    unittest.main()
