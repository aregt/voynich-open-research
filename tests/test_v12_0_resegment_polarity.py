"""V12.0 / Exp14 tests: H12.0 protocol lock, Prospective Hold-out & f116v
poisoning immunity, Stage-1 Validation poisoning immunity, resegmentation &
V/C polarity invariants, canonical LF & published output integrity, hygiene,
and cross-PYTHONHASHSEED byte-identical reproduction.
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

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp08_v8_1_mapping.run import models
from experiments.exp14_v12_0_resegment_polarity import run as exp14
from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.mapping import optimizer as opt
from voynich.mapping import polarity_optimizer as popt
from voynich.transcription import ivtff


class TestV120ResegmentPolarity(unittest.TestCase):
    def test_protocol_and_seed(self):
        raw = exp14.H12.read_bytes()
        self.assertNotIn(b"\r\n", raw, "H12.0 must use canonical LF")
        self.assertEqual(sha256(raw).hexdigest(), exp14.PROTOCOL)
        self.assertEqual(exp14.SEED, 20261224)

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

        alphabet, specs = models()
        tiny_specs = {("prose", "tur"): specs[("prose", "tur")]}

        s1_clean = exp14.fit_and_freeze_development(
            raw_clean, HoldoutGuard(), alphabet, tiny_specs,
            n_null=1, restarts=1, steps=4, workers=1,
        )
        guard_p = HoldoutGuard()
        s1_poisoned = exp14.fit_and_freeze_development(
            raw_poisoned, guard_p, alphabet, tiny_specs,
            n_null=1, restarts=1, steps=4, workers=1,
        )
        self.assertEqual(s1_clean["freeze_sha256"], s1_poisoned["freeze_sha256"])
        self.assertEqual(s1_clean["frozen_rules"]["sha256"], s1_poisoned["frozen_rules"]["sha256"])

        val_clean, c_clean, g_clean = exp14.extract_zl3b_p_lines(
            raw_clean, HoldoutGuard(), allowed_splits=("Validation",)
        )
        val_pois, c_pois, g_pois = exp14.extract_zl3b_p_lines(
            raw_poisoned, guard_p, allowed_splits=("Validation",)
        )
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

        alphabet, specs = models()
        tiny_specs = {("prose", "tur"): specs[("prose", "tur")]}

        s1_clean = exp14.fit_and_freeze_development(
            raw_clean, HoldoutGuard(), alphabet, tiny_specs,
            n_null=1, restarts=1, steps=4, workers=1,
        )
        s1_poisoned = exp14.fit_and_freeze_development(
            raw_poisoned, HoldoutGuard(), alphabet, tiny_specs,
            n_null=1, restarts=1, steps=4, workers=1,
        )
        self.assertEqual(s1_clean["freeze_sha256"], s1_poisoned["freeze_sha256"])
        self.assertEqual(s1_poisoned["dev_tx_counts"]["deferred_loci"], 926)
        self.assertEqual(s1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(s1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        with self.assertRaises(UnicodeDecodeError):
            exp14.extract_zl3b_p_lines(raw_poisoned, HoldoutGuard(), allowed_splits=("Validation",))

    def test_resegmentation_and_polarity_invariants(self):
        # Single-pass max 1 merge per pair (no triple chaining).
        rules = {"rules_1": [["o", "k"]], "rules_2": []}
        lines = [{"words": ["do", "ko", "ko", "da"]}]
        r1, merges = popt.apply_r1_merge(lines, rules)
        self.assertEqual(merges, 1)
        self.assertEqual(r1[0]["words"], ["doko", "ko", "da"])

        # R2 split qo only when len >= 4.
        r2, splits = popt.apply_r2_split_qo([{"words": ["qo", "qok", "qoke", "qokeedy", "doko"]}])
        self.assertEqual(splits, 2)
        self.assertEqual(r2[0]["words"], ["qo", "qok", "qo", "ke", "qo", "keedy", "doko"])

        # Lossless atomic EVA tokenization.
        for w in ("cthy", "ckhedy", "qokeedy", "daiin", "shedy", "@175;a"):
            toks = popt.tokenize_atomic(w)
            self.assertEqual("".join(toks), w)
        self.assertEqual(popt.tokenize_atomic("qokeedy"), ("q", "o", "k", "ee", "d", "y"))
        self.assertEqual(popt.tokenize_atomic("ckhedy"), ("ckh", "e", "d", "y"))

        # Class-preserving V/C shuffle keeps exact Pole-V / Pole-C positions.
        sample = [popt.tokenize_atomic(w) for w in ("qokeedy", "chedy", "shedy", "daiin")]
        shuf = popt.shuffled_polarity(sample, "unit", 1, "Development")
        for orig, perm in zip(sample, shuf):
            self.assertEqual(len(orig), len(perm))
            for a, b in zip(orig, perm):
                self.assertEqual(a in popt.POLE_V, b in popt.POLE_V)
                self.assertEqual(a in popt.POLE_C, b in popt.POLE_C)

        # Polarity lock strictly restricts Pole-V -> TARGET_VOWELS and Pole-C -> consonants.
        alphabet, specs = models()
        model = opt.Model(alphabet, *specs[("dictionary", "tur")][:2])
        prep = opt.Prepared(sample * 10, opt.slots(sample * 10, "F1"))
        learned = popt.fit_constrained(
            prep, model, "unit", 0, polarity=True, restarts=2, steps=20
        )
        for sign, target_char in learned["mapping_dict"].items():
            if sign in popt.POLE_V:
                self.assertIn(target_char, popt.TARGET_VOWELS)
            elif sign in popt.POLE_C:
                self.assertNotIn(target_char, popt.TARGET_VOWELS)

        # Fast utility matches opt.Prepared.evaluate within machine epsilon.
        fast_fn = popt._make_fast_utility(prep, model)
        v = np.array(learned["values"], dtype=np.int32)
        padded = np.append(v, model.unknown).astype(np.int32)
        self.assertAlmostEqual(fast_fn(padded), prep.evaluate(v, model)["utility"], places=12)

    def test_published_outputs_integrity_and_hygiene(self):
        out = exp14.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        self.assertTrue(summary_path.is_file())
        self.assertTrue(csv_path.is_file())

        # Canonical LF check.
        self.assertNotIn(b"\r\n", summary_path.read_bytes())
        self.assertNotIn(b"\r\n", csv_path.read_bytes())

        summary = json.loads(summary_path.read_text("utf-8"))
        self.assertEqual(summary["protocol_sha256"], exp14.PROTOCOL)
        self.assertEqual(summary["seed"], 20261224)
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["stage1_deferred_loci"], 926)
        self.assertEqual(summary["stage2_deferred_loci"], 3332)
        self.assertEqual(summary["dev_groups"], 31)
        self.assertEqual(summary["val_groups"], 10)
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )

        with csv_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        # 6 Part 1 rows + 55 Part 2 rows = 61 rows.
        self.assertEqual(len(rows), 61)
        for r in rows:
            if r["component"] == "Part1_Resegmentation":
                self.assertEqual(r["p_adjusted"], "", "Unadjusted Part 1 row must leave p_adjusted empty")
            else:
                q = float(r["p_adjusted"])
                p = float(r["p_value"])
                self.assertGreaterEqual(q, 0.0)
                self.assertLessEqual(q, 1.0)
                self.assertGreaterEqual(q + 1e-12, p)

        # Size and .jsonl hygiene.
        self.assertFalse(list(out.rglob("*.jsonl")))
        for p in out.rglob("*"):
            if p.is_file():
                self.assertLess(p.stat().st_size, 5 * 1024 ** 2)

        # Zero local drive paths and zero private terms across V12.0 artifacts.
        drive_pat = re.compile(r"[A-Za-z]:\\")
        private_terms = []
        pt_env = os.environ.get("VOYNICH_PRIVATE_TERMS")
        if pt_env and Path(pt_env).is_file():
            private_terms = [
                ln.strip() for ln in Path(pt_env).read_text("utf-8").splitlines()
                if ln.strip() and not ln.strip().startswith("#")
            ]
        check_files = [
            exp14.H12,
            ROOT / "src/voynich/mapping/polarity_optimizer.py",
            ROOT / "experiments/exp14_v12_0_resegment_polarity/run.py",
            summary_path,
            csv_path,
            ROOT / "docs/en/v12-0-resegment-polarity.md",
            ROOT / "docs/tr/v12-0-resegment-polarity.md",
        ]
        for fp in check_files:
            if not fp.is_file():
                continue
            txt = fp.read_text("utf-8")
            self.assertIsNone(drive_pat.search(txt), f"Local drive path found in {fp.name}")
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
                        "experiments/exp14_v12_0_resegment_polarity/run.py",
                        "--workers",
                        "24",
                        "--out",
                        str(dest),
                    ],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp14 complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp14.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh rerun")


if __name__ == "__main__":
    unittest.main()
