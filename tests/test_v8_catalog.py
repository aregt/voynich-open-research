"""Unit-level invariants for the fourteen H8.0 mechanisms."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from voynich.encodings.catalog import MECHANISMS, decode, encode, syllables


class Catalog(unittest.TestCase):
    train = "taş ev ara ala ala ara kar kitap süt taş ora aka a".split()
    words = "a å ş ı üç yüz dört sekiz ev gül ada brahm ī ā zz".split()

    def test_all_deterministic_and_nonempty(self):
        self.assertEqual(len(set(MECHANISMS)), 14)
        for m in MECHANISMS:
            with self.subTest(m=m):
                out = encode(m, self.train, self.words)
                self.assertEqual(out, encode(m, self.train, self.words))
                self.assertEqual("".join(w for w, _ in out), "".join(self.words))
                self.assertTrue(all(t and all(t) for _, t in out))

    def test_control_inverses_include_held_out_signs(self):
        for m in ("M01", "M02", "M06A", "M06B", "M06B_hom", "M08", "M09", "M11"):
            for w, blocks in encode(m, self.train, self.train + self.words):
                with self.subTest(m=m, w=w):
                    self.assertEqual(decode(m, self.train, blocks), w)
        last = encode("M08", self.train, ["abc"])[-1]
        self.assertEqual(decode("M08", self.train, last[1]), "c")

    def test_merger_and_suppression(self):
        def first(m, w):
            return encode(m, self.train, [w])[0][1][0]

        self.assertEqual(first("M03", "ayçiçeği"), "aççğ")
        self.assertEqual(first("M04", "dguepz"), first("M04", "tkoabs"))
        self.assertEqual(len(set(first("M04", "aaa"))), 3)
        self.assertNotEqual(first("M05", "tak")[0], first("M05", "tek")[0])
        self.assertEqual(len(first("M05", "tek")), 2)
        self.assertEqual(first("M07B", "ka"), "k")
        self.assertEqual(len(first("M09", "kalem")), 10)
        self.assertEqual(first("M12", "dara")[:-1], "ta")
        self.assertEqual(first("M12", "dara")[-1], first("M12", "kara")[-1])
        with self.assertRaises(ValueError):
            decode("M03", self.train, ["k"])

    def test_segmentation_and_variants(self):
        self.assertEqual(list(syllables("kitap")), [("k", "i"), ("t", "ap")])
        joined = encode("M06A", self.train, self.words)
        spaced = encode("M06B", self.train, self.words)
        self.assertEqual([t[0] for _, t in joined], ["".join(t) for _, t in spaced])
        for m, count in (("M06B_hom", 9), ("M08", 4), ("H-V8", 4)):
            out = encode(m, self.train, ["ev"] * 200)
            self.assertEqual(len(set(t for _, t in out)), count)

    def test_validation_tail_does_not_fit_tables(self):
        for m in MECHANISMS:
            prefix = ["ev", "taş", "ara"]
            expected = encode(m, self.train, prefix)
            out = encode(m, self.train, prefix + ["zzz"] * 500)
            self.assertEqual(out[:len(expected)], expected)
        with self.assertRaises(ValueError):
            encode("M10", self.train, self.words)
