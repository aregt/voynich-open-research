"""V8.3 / Exp11 tests: protocol lock, HoldoutGuard & Stage-1 Validation
poisoning immunity, single-pass (1x) non-repeating invariants, line-end
suspension and boundary transition invariants, Development-only freeze
invariance, published outputs integrity, and cross-PYTHONHASHSEED
byte-identical determinism.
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

from experiments.exp11_v8_3_line_end import run as exp11
from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.encodings.compound import wrap_to_template
from voynich.encodings.line_end import (
    apply_line_end_suspension,
    apply_word_boundary_transition,
    fit_boundary_transition_params,
    fit_line_end_params,
    line_char_width,
)
from voynich.evaluation.boundary_battery import extract_zl3b_lines
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.transcription import ivtff


class TestV83LineEndAbbreviation(unittest.TestCase):
    def test_protocol_and_seed(self):
        data = exp11.H83.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(data).hexdigest(), exp11.PROTOCOL)
        self.assertEqual(exp11.SEED, 20261221)

    def test_holdout_poisoning_immunity_and_f116v(self):
        guard = HoldoutGuard()
        closed_page = next(p for p, s in guard.status.items() if s == HOLDOUT)
        dev_page = next(p for p, s in guard.status.items() if s == "Development")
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
        self.assertGreater(poisoned_count, 0)
        raw_poisoned = b"".join(poisoned_lines)

        corpora = green_corpora.load()
        dev_prose = {lang: corpora[lang][:4000] for lang in exp11.LANGUAGES}

        stage1_clean = exp11.fit_and_freeze_development(raw_clean, HoldoutGuard(), dev_prose)
        stage1_poisoned = exp11.fit_and_freeze_development(raw_poisoned, HoldoutGuard(), dev_prose)

        self.assertEqual(stage1_clean["frozen_tables_sha256"], stage1_poisoned["frozen_tables_sha256"])
        self.assertEqual(stage1_clean["frozen_bundle"], stage1_poisoned["frozen_bundle"])
        self.assertGreater(stage1_poisoned["dev_tx_counts"]["deferred_loci"], 0)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["closed_loci"], 1126)
        self.assertEqual(stage1_poisoned["dev_tx_counts"]["outside_loci"], 1)

        with self.assertRaises(UnicodeDecodeError):
            extract_zl3b_lines(raw_poisoned, HoldoutGuard(), allowed_splits=("Validation",))

    def test_single_pass_no_repetition_and_line_end_invariants(self):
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
        self.assertEqual(len(wrapped), 3)
        self.assertEqual([len(ln["words"]) for ln in wrapped], [2, 4, 1])

        # Verify line-end suspension invariants (no mutation, 0% on para-end, 'm' on >= threshold).
        le_dev = [
            {"currier": "B", "layer": "P", "is_para_end": False, "words": ["aa", "bb"]},
            {"currier": "B", "layer": "P", "is_para_end": False, "words": ["abcd", "efgh"]},
            {"currier": "B", "layer": "P", "is_para_end": False, "words": ["abcde", "fghij"]},
            {"currier": "B", "layer": "P", "is_para_end": True, "words": ["xxxxxx", "yyyyyy"]},
        ]
        le_params = fit_line_end_params(le_dev)
        threshold = le_params["params"]["margin_width_q"]
        suspended = apply_line_end_suspension(le_dev, le_params)

        # Input must not be mutated.
        self.assertEqual(le_dev[2]["words"][-1], "fghij")
        # Exact token count preserved across all lines.
        self.assertEqual(
            [len(ln["words"]) for ln in suspended],
            [len(ln["words"]) for ln in le_dev],
        )
        # Paragraph-final line is never suspended regardless of width.
        self.assertEqual(suspended[3]["words"][-1], "yyyyyy")
        # Every continuing line at/above threshold with len(last_word) >= 3 ends in 'm'.
        for orig, mod in zip(le_dev, suspended):
            if (
                orig["currier"] == "B"
                and orig["layer"] == "P"
                and not orig["is_para_end"]
                and line_char_width(orig["words"]) >= threshold
                and len(orig["words"][-1]) >= 3
            ):
                self.assertTrue(mod["words"][-1].endswith("m"))

        # Verify boundary transition preserves token counts and word lengths.
        bt_dev = [
            {"currier": "B", "layer": "P", "is_para_end": False, "words": ["an", "bx", "bn", "cy", "an", "dz"]},
            {"currier": "B", "layer": "P", "is_para_end": False, "words": ["bn", "bx", "cz", "bw"]},
        ]
        bt_params = fit_boundary_transition_params(bt_dev)
        assimilated = apply_word_boundary_transition(bt_dev, bt_params)
        self.assertEqual(bt_params["params"]["trigger_final"], "n")
        self.assertEqual(bt_params["params"]["target_init"], "b")
        self.assertEqual(bt_params["params"]["assimilated_inits"], ["a", "c"])
        self.assertEqual(
            [[len(w) for w in ln["words"]] for ln in assimilated],
            [[len(w) for w in ln["words"]] for ln in bt_dev],
        )
        self.assertEqual(assimilated[0]["words"][3], "by")
        self.assertEqual(bt_dev[0]["words"][3], "cy")

    def test_dev_only_freeze_invariance(self):
        val_b = {lang: ["zzzzz" if i % 2 == 0 else "qqqqq" for i in range(1000)] for lang in exp11.LANGUAGES}
        with TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "a"
            out_b = Path(tmp) / "b"
            sa = exp11.run_experiment(out_a)
            sb = exp11.run_experiment(out_b, val_words_override=val_b)
            self.assertEqual(sa["frozen_tables_sha256"], sb["frozen_tables_sha256"])
            self.assertEqual(sa["frozen_tables"], sb["frozen_tables"])
            self.assertEqual(sa["frozen_line_end_params"], sb["frozen_line_end_params"])
            self.assertEqual(sa["frozen_boundary_transition_params"], sb["frozen_boundary_transition_params"])

    def test_published_outputs_integrity(self):
        out = exp11.OUT
        summary_path = out / "summary.json"
        csv_path = out / "metrics.csv"
        self.assertTrue(summary_path.is_file())
        self.assertTrue(csv_path.is_file())
        summary = json.loads(summary_path.read_text("utf8"))
        self.assertEqual(summary["protocol_sha256"], exp11.PROTOCOL)
        self.assertEqual(summary["seed"], 20261221)
        self.assertEqual(summary["primary_base"], "M12")
        self.assertEqual(summary["holdout_access"], [])
        self.assertEqual(summary["closed_loci_skipped"], 1126)
        self.assertEqual(summary["outside_loci_skipped"], 1)
        self.assertEqual(summary["stage1_deferred_loci"], 926)
        self.assertEqual(summary["stage2_deferred_loci"], 3332)
        self.assertEqual(summary["dev_groups"], 31)
        self.assertEqual(summary["val_groups"], 10)
        self.assertEqual(summary["val_currier_b_lines"], 207)
        for w in summary["complete_winners_4_of_4"]:
            self.assertIn(w["model"], ("S01", "S02", "S03"))
        self.assertEqual(
            sha256(csv_path.read_bytes()).hexdigest(),
            summary["files"]["metrics.csv"],
        )
        with csv_path.open(encoding="utf8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        # (1 Real + 1 M12*4 + 1 G02 + 1 S01*4 + 1 S02*4 + 1 S03) * 2 splits = 15 * 2 = 30 rows.
        self.assertEqual(len(rows), 30)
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
                    [sys.executable, "-B", "experiments/exp11_v8_3_line_end/run.py", "--out", str(dest)],
                    cwd=str(ROOT),
                    env=env,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("Exp11 complete", proc.stdout)
            for fname in ("summary.json", "metrics.csv"):
                b1 = (out1 / fname).read_bytes()
                b2 = (out2 / fname).read_bytes()
                pub = (exp11.OUT / fname).read_bytes()
                self.assertEqual(b1, b2, f"Mismatch between PYTHONHASHSEED 11 and 99 for {fname}")
                self.assertEqual(b1, pub, f"Published {fname} differs from fresh rerun")


if __name__ == "__main__":
    unittest.main()
