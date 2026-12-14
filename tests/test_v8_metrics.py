"""Small, hand-countable Exp07 fixtures independent of the research data."""
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.exp07_v8_0_encodings.metrics import GROUPS, decoding, distance, measure


class Metrics(unittest.TestCase):
    def test_conditionals_slots_and_order(self):
        row = measure(["ab", "ac"])
        self.assertEqual(row["h2_in"], 1)
        self.assertEqual(row["h2_sp"], .5)
        self.assertEqual(row["H_slot"], 0)
        self.assertEqual(row["pairs_order"], 2)
        self.assertEqual(row["OrdViol"], 0)
        row = measure(["aba", "b"])
        self.assertEqual(row["H_slot"], 1)
        self.assertEqual(row["OrdViol"], .5)
        self.assertEqual(row["MeanL"], 2)
        self.assertEqual(row["SD_L"], 1)

    def test_pair_marginals_and_empty_support(self):
        for d in (2, 3, 4):
            row = measure(["a"* (d+1), "b"* (d+1)])
            self.assertEqual(row[f"pairs_d{d}"], 2)
            self.assertEqual(row[f"MI_d{d}"], 1)
        row = measure(["x"])
        for k in ("pairs_in", "pairs_sp", "pairs_order", "pairs_d2", "pairs_d3",
                  "pairs_d4", "repeat_trials", "h2_in", "h2_sp", "MI_d4", "OrdViol"):
            self.assertEqual(row[k], 0)
        for words in ([], [""], ["a b"]):
            with self.assertRaises(ValueError):
                measure(words)

    def test_reflow_and_ranks(self):
        row = measure(["a"]*10 + ["b"]*20 + ["a", "x", "x"] + ["y"]*7 + ["a", "b"])
        self.assertEqual(row["repeat_trials"], 12)
        self.assertEqual(row["local_repeat_3line"], 3/12)
        self.assertEqual(measure(["x", "x", "y"])["Zipf"], -1)
        self.assertEqual(measure([str(i) for i in range(101)])["top100"], 100/101)

    def test_bijection(self):
        words = ["bac", "cbba", "aac", "abc", "ccc", "aca", "ab"] * 10
        renamed = [w.translate(str.maketrans("abc", "zyc")) for w in words]
        self.assertEqual(measure(words), measure(renamed))

    def test_weighting_and_corner(self):
        zeros = {k: 0 for g in GROUPS for k, _ in g}
        bands = {k: t for g in GROUPS for k, t in g}
        self.assertEqual(distance(zeros, zeros), (0, True))
        self.assertEqual(distance(bands, zeros), (1, True))
        dist, inside = distance(dict(zeros, h2_in=.5), zeros)
        self.assertFalse(inside)
        self.assertAlmostEqual(dist, math.sqrt(2/7))

    def test_collisions_preserve_boundaries(self):
        pairs = [("x", ("ab",)), ("y", ("ab",)), ("x", ("a", "b"))]
        row = decoding(pairs)
        self.assertEqual(row["cipher_types"], 2)
        self.assertEqual(row["unique"], 1/3)
        self.assertEqual(row["collision"], 2/3)
        self.assertEqual(row["entropy"], 2/3)
        self.assertEqual(decoding(pairs[1:])["entropy"], 0)
