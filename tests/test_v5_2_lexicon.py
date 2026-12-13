import csv
import hashlib
import json
import re
import statistics
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.exp01_v5_2_lexicon_audit.run import OUT, save, render
from voynich.lexicon.audit import ATA, CLAUSON, STAR, DIRIM, SINGLE, risk, unique


class Lexicon(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(risk("do", 4, "to do", "do"), "english_infinitive")
        self.assertEqual(risk("ing", 5, "making", "ing"), "regex_prefix_loss")
        self.assertEqual(risk("word", 5, "word", "word"), "unmarked_or_gloss")
        self.assertEqual(risk("ar", 5, "a:ar", "ar"), "split_fragment")
        self.assertIsNone(risk("er", 5, "1 er-", "er"))
        for bad in ("2", "a!?", "a4b", "a::b", "a b", "ya da", "e)"):
            self.assertIsNone(re.fullmatch(DIRIM, bad))
        self.assertTrue(re.fullmatch(DIRIM, "1 apa:"))
        self.assertTrue(re.fullmatch(SINGLE, "ab (Orkh.)"))
        self.assertIsNone(re.fullmatch(SINGLE, "ab, av"))
        with self.assertRaises(ValueError):
            unique([("a", 1), ("a", 2)])

    def test_quarantine(self):
        q = json.loads((OUT/"quarantine_summary.json").read_text("utf8"))
        for source in q["sources"].values():
            self.assertIn(source["origin"], (ATA, CLAUSON, STAR))
            groups = source["rejected_ordinals"]
            self.assertEqual(source["reason_counts"], {k: len(v) for k, v in groups.items()})
            ids = [i for group in groups.values() for i in group]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(all(type(i) is int and 1 <= i <= source["total"] for i in ids))
            self.assertEqual(source["accepted"] + len(ids), source["total"])
        clean = q["sources"]["old_turkic_clean.json"]
        self.assertIn(q["do_clean_ordinal"], clean["rejected_ordinals"]["english_infinitive"])
        self.assertEqual(q["csv_replayed"], clean["total"])
        self.assertEqual(q["sources"]["old_turkic_clean_v2.json"]["reason_counts"],
                         {"byte_copy": clean["total"]})
        self.assertEqual(sum(q["independent_layers"].values()), 1426)

    def test_controls(self):
        doc = json.loads((OUT/"metrics.json").read_text("utf8"))
        s = doc["scenarios"]
        self.assertEqual([s[k]["matches"] for k in ("S0", "S1", "S2", "S3")], [446,383,178,97])
        self.assertEqual(s["S1"]["transition"], dict(lost=63, switched=0, gained=0))
        self.assertEqual(s["S3"]["manual_winners"], 0)
        self.assertEqual(doc["seed"], 20261213)
        path = OUT/"runs.csv"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                         "5a8403afea48b7ed5bc448dcf82e5c63077035658998e6e934e25e54dffd0483")
        with path.open(encoding="utf8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 2000)
        for arm in ("S2", "S3"):
            self.assertEqual(sum(s[arm]["winner_origins"].values()), s[arm]["matches"])
            for mode in "AB":
                trials = [r for r in rows if r["scenario"] == arm and r["experiment"] == mode]
                self.assertEqual([int(r["run"]) for r in trials], list(range(1, 501)))
                scores = [int(r["score"]) for r in trials]
                exceed = sum(x >= s[arm]["matches"] for x in scores)
                self.assertEqual(s[arm]["controls"][mode], dict(
                    n=500, min=min(scores), median=statistics.median(scores), max=max(scores),
                    mean=statistics.mean(scores), at_least_observed=exceed,
                    p_corrected=(exceed+1)/501))

    def test_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            render(Path(tmp), OUT)
            for lang in ("en", "tr"):
                path = f"docs/{lang}/v5-2-lexicon-audit.md"
                self.assertEqual((ROOT/path).read_bytes(), (Path(tmp)/path).read_bytes())

    @unittest.skipUnless((ROOT.parent/"archive/legacy-v1-v5").is_dir(), "private archive required")
    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"results/v5_2_lexicon"
            save(out, Path(tmp))
            for name in ("metrics.json", "quarantine_summary.json", "runs.csv"):
                self.assertEqual((out/name).read_bytes(), (OUT/name).read_bytes(), name)


if __name__ == "__main__":
    unittest.main()
