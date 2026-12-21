"""Verification suite for Exp17 (V13.0): Calibrated Scale-Matched Medieval Medical Decipherment."""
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

from voynich.evaluation.calibrated_medical import (
    LANGS,
    build_lang_model,
    cappelli_compress,
    evaluate_stage2_validation,
    fit_and_freeze_stage1,
    load_v13_corpora,
)
from voynich.evaluation.holdout import HoldoutGuard

ZL3B_PATH = REPO_ROOT / "data" / "transcriptions" / "ZL3b-n.txt"
SPLIT_PATH = REPO_ROOT / "data" / "manifests" / "split_locked.csv"
RES_DIR = REPO_ROOT / "results" / "v13_0_calibrated_medical"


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


class TestV130CalibratedMedical(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
        with (RES_DIR / "metrics.csv").open("r", encoding="utf-8", newline="") as f:
            cls.csv_rows = list(csv.DictReader(f))

    def test_preregistration_and_calibration_passed(self) -> None:
        h13_bytes = (REPO_ROOT / "hypotheses" / "H13.0-calibrated-medieval-medical.md").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(h13_bytes).hexdigest(), self.summary["preregistration_sha256"])
        cal = self.summary["calibration"]
        self.assertTrue(cal["pc_a_ok"])
        self.assertEqual(cal["pc_a_passed"], 4)
        self.assertTrue(cal["pc_b_ok"])
        self.assertEqual(cal["pc_b_passed"], 3)
        self.assertEqual(self.summary["decision"], "H0_RETAINED_CALIBRATED_FALSIFICATION")

    def test_two_stage_isolation_counts_and_non_collapsing_invariants(self) -> None:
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

        # Every balanced mapping must use all 26 letters (zero 4-letter collapse)
        for lang in LANGS:
            self.assertEqual(self.summary["stage2_validation"]["model_a"][lang]["distinct_letters"], 26)
            self.assertEqual(self.summary["stage2_validation"]["model_b"][lang]["distinct_letters"], 26)

    def test_csv_lf_and_consistency(self) -> None:
        s_bytes = (RES_DIR / "summary.json").read_bytes()
        c_bytes = (RES_DIR / "metrics.csv").read_bytes()
        self.assertNotIn(b"\r\n", s_bytes)
        self.assertNotIn(b"\r\n", c_bytes)
        self.assertEqual(hashlib.sha256(c_bytes).hexdigest(), self.summary["metrics_csv_sha256"])
        self.assertEqual(len(self.csv_rows), 4 + 3 + 6 + 6)
        for row in self.csv_rows:
            if row["p_value"]:
                self.assertGreaterEqual(float(row["p_adjusted"]), float(row["p_value"]) - 1e-9)

    def test_validation_poisoning_immunity_stage1(self) -> None:
        raw = ZL3B_PATH.read_bytes()
        poisoned_val, n_poisoned = _poison_splits(raw, {"Validation"}, include_f116v=False)
        self.assertEqual(n_poisoned, 926)
        corpora, _ = load_v13_corpora(REPO_ROOT)
        models_raw, models_cap = {}, {}
        for lang in LANGS:
            w = corpora[lang]
            tr_w = w[: int(len(w) * 0.70)]
            models_raw[lang] = build_lang_model(tr_w)
            models_cap[lang] = build_lang_model(cappelli_compress(tr_w, lang))

        s1 = fit_and_freeze_stage1(poisoned_val, SPLIT_PATH, models_cap, models_raw, seed=20261224)
        self.assertEqual(s1["frozen_stage1_sha256"], self.summary["stage1_development"]["frozen_stage1_sha256"])
        with self.assertRaises(UnicodeDecodeError):
            evaluate_stage2_validation(poisoned_val, SPLIT_PATH, s1, models_cap, models_raw, n_perm=5, seed=20261224)

    def test_holdout_and_f116v_poisoning_immunity(self) -> None:
        raw = ZL3B_PATH.read_bytes()
        poisoned, n_poisoned = _poison_splits(raw, {"Prospective Hold-out"}, include_f116v=True)
        self.assertEqual(n_poisoned, 1127)
        with tempfile.TemporaryDirectory() as td:
            p_zl = Path(td) / "ZL3b-poison.txt"
            p_zl.write_bytes(poisoned)
            out_dir = Path(td) / "out"
            from experiments.exp17_v13_0_calibrated_medical.run import run_exp17
            run_exp17(out_dir=out_dir, zl3b_path=p_zl)
            self.assertEqual((out_dir / "summary.json").read_bytes(), (RES_DIR / "summary.json").read_bytes())
            self.assertEqual((out_dir / "metrics.csv").read_bytes(), (RES_DIR / "metrics.csv").read_bytes())

    def test_cross_hashseed_byte_identical_reproduction(self) -> None:
        pub_s = (RES_DIR / "summary.json").read_bytes()
        pub_c = (RES_DIR / "metrics.csv").read_bytes()
        for hseed in ("13", "97"):
            with tempfile.TemporaryDirectory() as td:
                env = dict(os.environ, PYTHONHASHSEED=hseed, PYTHONDONTWRITEBYTECODE="1")
                code = (
                    "from pathlib import Path; "
                    "from experiments.exp17_v13_0_calibrated_medical.run import run_exp17; "
                    f"run_exp17(out_dir=Path({td!r}))"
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
