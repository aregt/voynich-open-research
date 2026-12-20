"""V8.2 / Exp10 tests: protocol lock, HoldoutGuard poisoning immunity,
Development-only freeze invariance, published outputs integrity, and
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

from experiments.exp10_v8_2_compound_boundary import run as exp10
from scripts import fetch_green_corpora as green_corpora
from voynich.encodings.compound import encode_compound, fit_compound_tables, wrap_to_template
from voynich.evaluation.boundary_battery import extract_zl3b_lines
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.transcription import ivtff
from scripts import fetch_green_transcriptions as green_tx


class TestV82CompoundAndBoundary(unittest.TestCase):
    def test_protocol_and_seed(self):
        data = exp10.H82.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(data).hexdigest(), exp10.PROTOCOL)
        self.assertEqual(exp10.SEED, 20261220)

    def test_holdout_poisoning_immunity_and_f116v(self):
        guard = HoldoutGuard()
        closed_page = next(p for p, s in guard.status.items() if s == HOLDOUT)
        dev_page = next(p for p, s in guard.status.items() if s == "Development")
        # Construct synthetic IVTFF 2.0 stream with invalid UTF-8 bytes in a Hold-out body
        # and in f116v; both must be skipped before decoding.
        raw = (
            f"<f{dev_page}> $L=B $H=2 $I=H\n".encode("ascii")
            + f"<f{dev_page}.1,+P0>daiin.chedy\n".encode("ascii")
            + f"<f{closed_page}>\n".encode("ascii")
            + f"<f{closed_page}.1,+P0>".encode("ascii") + b"\xff\xfe\x80\n"
            + b"<f116v>\n"
            + b"<f116v.1,@Lx>" + b"\xff\xfe\x81\n"
        )
        pages, loci, counts = ivtff.parse(raw, guard)
        self.assertEqual(counts["closed_pages"], 1)
        self.assertEqual(counts["closed_loci"], 1)
        self.assertEqual(counts["outside_pages"], 1)
        self.assertEqual(counts["outside_loci"], 1)
        self.assertEqual(list(pages.keys()), [dev_page])
        self.assertEqual(len(loci), 1)
        self.assertFalse(guard.log)

        # Any other unknown page must fail closed.
        bad_raw = b"<f999z>\n<f999z.1,+P0>daiin\n"
        with self.assertRaises(HoldoutAccessError):
            ivtff.parse(bad_raw, HoldoutGuard())

    def test_wrap_to_template_single_pass_no_repetition(self):
        words = [f"w{i}" for i in range(5)]
        templates = [
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": False, "n_words": 3},
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": False, "n_words": 4},
            {"page": "1r", "group": "g1", "split": "Development", "currier": "B", "layer": "P", "is_para_end": True, "n_words": 3},
        ]
        lines = wrap_to_template(words, templates)
        emitted = [w for ln in lines for w in ln["words"]]
        self.assertEqual(emitted, words)
        self.assertEqual(len(emitted), len(set(emitted)))
        self.assertEqual(len(lines), 2)
        self.assertEqual([len(ln["words"]) for ln in lines], [3, 2])

    def test_validation_poisoning_immunity_stage1(self):
        raw_clean = green_tx.checked(green_tx.FILE.read_bytes())
        guard = HoldoutGuard()
        poisoned_lines = []
        current = None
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
            if m[2] is None:
                current = page
            if guard.status.get(page) == "Validation" and m[2] is not None:
                poisoned_lines.append(m[0] + b"\xff\xfe\x80\n")
                poisoned_count += 1
            else:
                poisoned_lines.append(line)
        self.assertGreater(poisoned_count, 0)
        raw_poisoned = b"".join(poisoned_lines)

        corpora = green_corpora.load()
        dev_prose = {lang: corpora[lang][:4000] for lang in exp10.LANGUAGES}

        stage1_clean = exp10.fit_and_freeze_development(raw_clean, HoldoutGuard(), dev_prose)
        stage1_poisoned = exp10.fit_and_freeze_development(raw_poisoned, HoldoutGuard(), dev_prose)

        self.assertEqual(stage1_clean["frozen_tables_sha256"], stage1_poisoned["frozen_tables_sha256"])
        self.assertEqual(stage1_clean["frozen_bundle"], stage1_poisoned["frozen_bundle"])
        self.assertGreater(stage1_poisoned["dev_tx_counts"]["deferred_loci"], 0)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        with self.assertRaises(UnicodeDecodeError):
            extract_zl3b_lines(raw_poisoned, HoldoutGuard(), allowed_splits=("Validation",))

    def test_dev_only_freeze_invariance(self):
        corpora = green_corpora.load()
        dev = {lang: corpora[lang][:4000] for lang in exp10.LANGUAGES}
        val_a = {lang: corpora[lang][4000:] for lang in exp10.LANGUAGES}
        val_b = {lang: ["zzzzz" if i % 2 == 0 else "qqqqq" for i in range(1000)] for lang in exp10.LANGUAGES}

        frozen_a = fit_compound_tables(dev)
        # Verify encoding Val_a vs Val_b uses identical frozen Development table hash.
        _ = encode_compound("C01", "tr", val_a["tr"], frozen_a)
        _ = encode_compound("C01", "tr", val_b["tr"], frozen_a)
        frozen_b = fit_compound_tables(dev)
        self.assertEqual(frozen_a["sha256"], frozen_b["sha256"])

        # Full experiment freeze hash must remain identical when Validation words change.
        with TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "a"
            out_b = Path(tmp) / "b"
            sa = exp10.run_experiment(out_a)
            sb = exp10.run_experiment(out_b, val_words_override=val_b)
            self.assertEqual(sa["frozen_tables_sha256"], sb["frozen_tables_sha256"])
            self.assertEqual(sa["frozen_tables"], sb["frozen_tables"])

    def test_published_outputs_integrity(self):
        out = exp10.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        self.assertTrue(summary_path.is_file())
        self.assertTrue(csv_path.is_file())
        summary = json.loads(summary_path.read_text("utf8"))
        self.assertEqual(summary["protocol_sha256"], exp10.PROTOCOL)
        self.assertEqual(summary["seed"], 20261220)
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["dev_groups"], 31)
        self.assertEqual(summary["val_groups"], 10)
        self.assertEqual(summary["val_currier_b_lines"], 207)
        self.assertIn("enriched_perm_p", summary["real_zl3b"]["Development"]["axis1"])
        self.assertIn("enriched_perm_p", summary["real_zl3b"]["Validation"]["axis1"])
        self.assertIn("zl3b_dev_top2_enriched_perm_p", summary["round7_reference"])
        self.assertIn("zl3b_val_top2_enriched_perm_p", summary["round7_reference"])
        for w in summary["complete_winners_4_of_4"]:
            self.assertIn(w["family"], ("FamilyA_Compound", "FamilyB_Generator"))
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )
        with csv_path.open(encoding="utf8") as f:
            reader = csv.DictReader(f)
            self.assertIn("a1_enriched_perm_p", reader.fieldnames)
            rows = list(reader)
        # (1 Real + 3 Baseline*4 + 3 Compound*4 + 2 Generator) * 2 splits = 27 * 2 = 54 rows.
        self.assertEqual(len(rows), 54)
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
                    [sys.executable, "-B", "experiments/exp10_v8_2_compound_boundary/run.py", "--out", str(dest)],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp10 complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp10.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh rerun")


if __name__ == "__main__":
    unittest.main()
