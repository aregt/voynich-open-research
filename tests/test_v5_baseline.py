"""Quick consistency checks. No legacy files or experiments needed."""
import csv
import hashlib
import json
import statistics
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/v5_1_baseline"
sys.path.insert(0, str(ROOT / "experiments/exp00_v5_baseline"))
from reports import render


class Baseline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((RESULTS / "baseline.json").read_text("utf8"))

    def test_observation(self):
        data = self.doc
        self.assertEqual((data["schema"], data["seed"], data["projected_types"]),
                         (1, 20261213, 272))
        b = data["baseline"]
        self.assertEqual([b[k] for k in ("lines", "tokens", "matches",
                         "dropped_alpha_matches", "do_matches", "v4_matches")],
                         [111, 915, 446, 358, 63, 445])
        self.assertTrue(b["archived_text_equal"])
        self.assertEqual(b["gains"], [dict(label="108r.37", raw_line=3897,
                                            ordinal=10, stem="AŞU")])
        hashes = {s[66:]: s[:64] for s in
                  (ROOT / "data/manifests/manifest.sha256").read_text("utf8").splitlines()}
        self.assertEqual(len(data["input_sha256"]), 19)
        for k, v in data["input_sha256"].items():
            self.assertEqual(hashes[k], v)
        self.assertEqual(data["environment"]["dependencies"], "stdlib only")

    def test_runs(self):
        # Pin the new WP-0.3 run order, not an unavailable historical vector.
        self.assertEqual(hashlib.sha256((RESULTS / "runs.csv").read_bytes()).hexdigest(),
                         "14c945f4b20797f4f02f73d55225ad5d3ea1f411abafd3457cbc100cf90660a4")
        with (RESULTS / "runs.csv").open(encoding="utf8", newline="") as stream:
            csv_rows = list(csv.reader(stream))
        self.assertEqual(csv_rows[0], ["experiment", "run", "score"])
        rows = self.doc["runs"]
        self.assertEqual(len(rows), 1000)
        self.assertEqual(rows, [dict(experiment=e, run=int(i), score=int(s))
                                for e, i, s in csv_rows[1:]])
        for idx, row in enumerate(rows):
            self.assertEqual(row["experiment"], "AB"[idx // 500])
            self.assertEqual(row["run"], idx % 500 + 1)
            self.assertIs(type(row["score"]), int)
            self.assertTrue(0 <= row["score"] <= 915)
        for key, ref in {"A": [128,305.5,553,35], "B": [224,300,400,0]}.items():
            scores = [r["score"] for r in rows if r["experiment"] == key]
            summary = self.doc["experiments"][key]
            exceed = sum(s >= 446 for s in scores)
            self.assertEqual([min(scores), statistics.median(scores), max(scores), exceed], ref)
            self.assertEqual(summary["n"], 500)
            self.assertTrue(summary["reference_equal"])
            for name, value in zip(("min","median","max","at_least_observed"), ref):
                self.assertEqual(summary[name], value)
                self.assertEqual(summary["reference"][name], value)
            self.assertEqual(summary["p_corrected"], (exceed+1)/501)
            self.assertEqual(summary["mean"], statistics.mean(scores))

    def test_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("docs/tr", "docs/en", "results/v5_1_baseline"):
                (root / folder).mkdir(parents=True)
            render(root, self.doc)
            paths = [p.relative_to(root) for p in root.rglob("*.md")]
            self.assertEqual(len(paths), 5)
            for path in paths:
                self.assertEqual((ROOT / path).read_bytes(), (root / path).read_bytes())


if __name__ == "__main__":
    unittest.main()
