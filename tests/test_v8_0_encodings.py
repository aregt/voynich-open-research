"""Gate 3.2 regression and complete offline replay."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.exp07_v8_0_encodings import run
from experiments.exp05_v6_2_cross_language import run as source
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError
from voynich.encodings.catalog import decode, encode
from scripts import fetch_green_corpora as green


class Exp07(unittest.TestCase):
    def test_protocol(self):
        data = (ROOT/"hypotheses/H8.0-encoding-discovery.md").read_bytes()
        self.assertEqual(sha256(data.replace(b"\r\n", b"\n")).hexdigest(), run.PROTOCOL)
        self.assertEqual(run.SEED, 20261217)

    def test_budget_and_inverse(self):
        controls = green.load()
        self.assertEqual(set(controls), {"tr", "la", "it", "fi"})
        for words in controls.values():
            self.assertEqual(len(words), 5000)
            train = tuple(words[:4000])
            for m in ("M01","M02","M06A","M06B","M06B_hom","M08","M09","M11"):
                for part in (train, words[4000:]):
                    for plain, blocks in encode(m, train, part):
                        self.assertEqual(decode(m, train, blocks), plain, m)

    def test_scope(self):
        guard = run.HoldoutGuard()
        closed = next(p for p,s in guard.status.items() if s == HOLDOUT)
        raw = f"<{closed}.1>".encode()+b"\xff\xfe\n"
        with patch.object(source, "SOURCE", sha256(raw).hexdigest()):
            self.assertEqual(run.transcription(guard, raw)[1], 1)
        for page in ("116v", "f116v", "unknown"):
            with self.assertRaises(HoldoutAccessError):
                list(guard.permitted_lines(f"<{page}.1>".encode()+b"\xff\n"))
        self.assertFalse(guard.log)

    def test_no_alphabet_in_features(self):
        self.assertEqual(run.fields("ababcc"), run.fields("xyxyzz"))
        self.assertNotEqual(run.fields("ababcc"), run.fields("aabbcc"))

    def test_outputs(self):
        summary = json.loads((run.OUT/"summary.json").read_bytes())
        for name, digest in summary["files"].items():
            path = run.OUT/name
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), digest)
            with path.open(encoding="utf8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 56 + int(name == "encoding_matrix.csv"))
            self.assertEqual(len(set((r["language"],r["mechanism"]) for r in rows)), len(rows))
        self.assertEqual(len(summary["tasks"]), 12)
        self.assertFalse(summary["holdout_access"])
        self.assertEqual(summary["excluded"], 962)
        for t in summary["tasks"].values():
            self.assertTrue(t["replay_identical"])
            self.assertEqual(t["train"], 8000)
            self.assertEqual(t["decisions"]["records"], 2000)
            self.assertEqual(t["decisions"]["errors"], 0)

    def test_ledger_privacy(self):
        with self.assertRaises(ValueError):
            run.main(["--ledgers", str(ROOT)])
        with self.assertRaises(ValueError):
            run.main(["--engine", "becda"])
        self.assertFalse(list(run.OUT.rglob("*.jsonl")))
        for path in run.OUT.rglob("*"):
            if path.is_file():
                self.assertLess(path.stat().st_size, 5*1024**2)

    @unittest.skipUnless(run.RAW.exists(), "private v101 required")
    def test_complete_reproduction(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"out"
            run.main(["--out",str(out)])
            for name in ("summary.json", "encoding_matrix.csv", "decodability.csv",
                         "joint_criteria_ranking.csv"):
                self.assertEqual((out/name).read_bytes(), (run.OUT/name).read_bytes(), name)
