"""Verification suite for Exp18 (V14.0): Calibrated 3-Slot Polyalphabetic & 38-40 Unit Syllabary."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from voynich.evaluation.calibrated_medical import LANGS, load_v13_corpora
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.poly_syllabary import (
    build_slot_lang_model,
    build_syllabary_model,
    evaluate_stage2_validation_v14,
    fit_and_freeze_stage1_v14,
)

ZL3B_PATH = REPO_ROOT / "data" / "transcriptions" / "ZL3b-n.txt"
SPLIT_PATH = REPO_ROOT / "data" / "manifests" / "split_locked.csv"
RES_DIR = REPO_ROOT / "results" / "v14_0_poly_syllabary"


def _poison_splits(zl3b_bytes: bytes, target_splits: set[str], include_f116v: bool = False) -> tuple[bytes, int]:
    guard = HoldoutGuard(SPLIT_PATH)
    out = []
    n_poisoned = 0
    for line in zl3b_bytes.splitlines(keepends=True):
        m = re.match(rb"^<f([^<>.\s]+)\.", line)
        if m:
            page = m.group(1).decode("ascii")
            is_f116v = line.startswith(b"<f116v.")
            if (is_f116v and include_f116v) or (page in guard.status and guard.status[page] in target_splits):
                hdr_end = line.find(b">") + 1
                out.append(line[:hdr_end] + b"\t\xff\xfe\xfdPOISON\n")
                n_poisoned += 1
                continue
        out.append(line)
    return b"".join(out), n_poisoned


class TestV140PolySyllabary(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
        with (RES_DIR / "metrics.csv").open("r", encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))

    def test_preregistration_and_calibration_passed(self) -> None:
        h14_bytes = (REPO_ROOT / "hypotheses" / "H14.0-polyalphabetic-and-syllabary.md").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(h14_bytes).hexdigest(), self.summary["preregistration_sha256"])
        cal = self.summary["calibration"]
        self.assertTrue(cal["pc_p_ok"])
        self.assertEqual(cal["pc_p_passed"], 3)
        self.assertTrue(cal["pc_s_ok"])
        self.assertEqual(cal["pc_s_passed"], 4)
        self.assertEqual(self.summary["decision"], "H0_RETAINED_CALIBRATED_FALSIFICATION")

    def test_two_stage_isolation_counts(self) -> None:
        s1 = self.summary["stage1_development"]["audit"]
        s2 = self.summary["stage2_validation"]["audit"]
        self.assertEqual(s1["holdout_access"], [])
        self.assertEqual(s2["holdout_access"], [])
        self.assertEqual(s1["deferred_loci_skipped"], 926)
        self.assertEqual(s2["deferred_loci_skipped"], 3332)
        self.assertEqual(s1["closed_loci_skipped"], 1126)
        self.assertEqual(s2["closed_loci_skipped"], 1126)
        self.assertEqual(s1["outside_loci_skipped"], 1)
        self.assertEqual(s2["outside_loci_skipped"], 1)

    def test_csv_lf_and_consistency(self) -> None:
        s_bytes = (RES_DIR / "summary.json").read_bytes()
        c_bytes = (RES_DIR / "metrics.csv").read_bytes()
        self.assertNotIn(b"\r\n", s_bytes)
        self.assertNotIn(b"\r\n", c_bytes)
        self.assertEqual(hashlib.sha256(c_bytes).hexdigest(), self.summary["metrics_csv_sha256"])
        self.assertEqual(len(self.csv_rows), 4 + 4 + 6 + 6)
        for row in self.csv_rows:
            if row["p_value"]:
                self.assertGreaterEqual(float(row["p_adjusted"]), float(row["p_value"]) - 1e-9)

    def test_validation_poisoning_immunity_stage1(self) -> None:
        raw = ZL3B_PATH.read_bytes()
        poisoned_val, n_poisoned = _poison_splits(raw, {"Validation"}, include_f116v=False)
        self.assertEqual(n_poisoned, 926)
        corpora, _ = load_v13_corpora(REPO_ROOT)
        slot_models, syl_models = {}, {}
        for lang in LANGS:
            w = corpora[lang]
            tr_w = w[: int(len(w) * 0.60)]
            slot_models[lang] = build_slot_lang_model(tr_w)
            syl_models[lang] = build_syllabary_model(tr_w, n_bpe=14)

        s1 = fit_and_freeze_stage1_v14(poisoned_val, SPLIT_PATH, slot_models, syl_models, seed=20261227)
        self.assertEqual(s1["frozen_stage1_sha256"], self.summary["stage1_development"]["frozen_stage1_sha256"])
        with self.assertRaises(UnicodeDecodeError):
            evaluate_stage2_validation_v14(poisoned_val, SPLIT_PATH, s1, slot_models, syl_models, n_perm=5, seed=20261227)

    def test_holdout_and_f116v_poisoning_immunity(self) -> None:
        raw = ZL3B_PATH.read_bytes()
        poisoned, n_poisoned = _poison_splits(raw, {"Prospective Hold-out"}, include_f116v=True)
        self.assertEqual(n_poisoned, 1127)
        with tempfile.TemporaryDirectory() as td:
            p_zl = Path(td) / "ZL3b-poison.txt"
            p_zl.write_bytes(poisoned)
            out_dir = Path(td) / "out"
            from experiments.exp18_v14_0_poly_syllabary.run import run_exp18
            run_exp18(out_dir=out_dir, zl3b_path=p_zl)
            self.assertEqual((out_dir / "summary.json").read_bytes(), (RES_DIR / "summary.json").read_bytes())
            self.assertEqual((out_dir / "metrics.csv").read_bytes(), (RES_DIR / "metrics.csv").read_bytes())

    def test_cross_hashseed_byte_identical_reproduction(self) -> None:
        pub_s = (RES_DIR / "summary.json").read_bytes()
        pub_c = (RES_DIR / "metrics.csv").read_bytes()
        for hseed in ("17", "83"):
            with tempfile.TemporaryDirectory() as td:
                env = dict(os.environ, PYTHONHASHSEED=hseed, PYTHONDONTWRITEBYTECODE="1")
                code = (
                    "from pathlib import Path; "
                    "from experiments.exp18_v14_0_poly_syllabary.run import run_exp18; "
                    f"run_exp18(out_dir=Path({td!r}))"
                )
                proc = subprocess.run(
                    [sys.executable, "-B", "-c", code],
                    cwd=str(REPO_ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("H0_RETAINED_CALIBRATED_FALSIFICATION", proc.stdout)
                self.assertEqual((Path(td) / "summary.json").read_bytes(), pub_s)
                self.assertEqual((Path(td) / "metrics.csv").read_bytes(), pub_c)


if __name__ == "__main__":
    unittest.main()
