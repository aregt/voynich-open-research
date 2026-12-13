"""H6.2 / Exp05: GREEN lexicons, budgets, scorer, statistics, hold-out immunity, results."""
import csv
import hashlib
import json
import subprocess
import sys
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from random import Random
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "scripts")]

from experiments.exp03_v6_0_lossless import run as exp03
from experiments.exp04_v6_1_controls.scoring import Scorer as ReferenceScorer
from experiments.exp05_v6_2_cross_language import run as exp
from experiments.exp05_v6_2_cross_language.scoring import PrefixIndex, Scorer
from voynich.evaluation.holdout import HOLDOUT, HoldoutGuard
from voynich.lexicon import multilingual as ml
from voynich.lexicon.match import Matcher
from voynich.statistics.null_models import random_alphabet

import fetch_green_lexicons as fetch

CACHE = all((fetch.CACHE / ml.folder_name(d) / f).exists() for d in ml.DATASETS for f in ml.FILES)
MIB = 1024 * 1024


class Normalization(unittest.TestCase):
    def test_table(self):
        self.assertEqual(ml.normalize("tʃ a ɟ øː z"), "çagöz")
        self.assertEqual(ml.normalize("d ʒ"), "dj")
        self.assertEqual(ml.normalize("dʒ a n + ɯ"), "canı")
        self.assertEqual(ml.normalize("ʔ a ħ m aː d"), "ahmad")
        self.assertEqual(ml.normalize("k ɔ r ʋ ɑ"), "korva")
        self.assertEqual(ml.normalize("ʃ ɪʊ̃"), "şiu")
        self.assertEqual(ml.normalize("x/h a"), "ha")
        with self.assertRaises(ml.NormalizationError):
            ml.normalize("ʘ a")
        self.assertEqual(ml.canonical_v6("taŋ"), "tan")
        self.assertEqual(ml.canonical_v6("xan"), "han")
        with self.assertRaises(ml.NormalizationError):
            ml.canonical_v6("qa1")
        self.assertTrue(set("".join(map(ml.segment_key, ml.CHARS))) <= ml.ALPHABET)

    def test_balance_rule(self):
        sets = {"x": {"ab", "abc", "abcd", "abce", "abcdefghi"},
                "y": {"zz", "zy", "zzz", "zzzz", "zzzzzzzz"}}
        target = ml.targets(sets)
        self.assertEqual(target, {2: 1, 3: 1, 4: 1, 8: 1})
        a = ml.subsample("P", "x", sets["x"], target)
        self.assertEqual(a, ml.subsample("P", "x", sets["x"], target))
        self.assertEqual(Counter(map(ml.length_bin, a)), Counter(target))
        with self.assertRaises(ValueError):
            ml.subsample("P", "x", {"ab"}, {2: 2})


class GreenData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(exp.PANEL_FILE.read_text("utf8"))
        cls.manifest = json.loads(exp.MANIFEST.read_text("utf8"))

    def test_pins_and_licence(self):
        self.assertEqual(ml.canonical_sha256(self.doc), exp.PANELS_SHA)
        self.assertEqual(self.manifest["derived"]["canonical_sha256"], exp.PANELS_SHA)
        self.assertEqual(self.doc["license"], "CC-BY-4.0")
        for d in self.manifest["datasets"]:
            self.assertEqual((d["license"], d["class_"]), ("CC-BY-4.0", "GREEN"))
            self.assertEqual(d["tag"], ml.DATASETS[d["id"]]["tag"])
            self.assertEqual([f["path"] for f in d["files"]], list(ml.FILES))

    def test_equal_budget(self):
        for panel, (concepts, k, n) in {"A": (175, 71, 11), "B": (954, 482, 9)}.items():
            p = self.doc["panels"][panel]
            self.assertEqual((p["concepts"], p["k"], len(p["members"])), (concepts, k, n))
            target = Counter({int(b): v for b, v in p["target_by_length"].items()})
            for lid, keys in p["lexicons"].items():
                self.assertEqual(len(set(keys)), k, lid)
                self.assertEqual(Counter(map(ml.length_bin, keys)), target, lid)
                self.assertTrue(set("".join(keys)) <= ml.ALPHABET, lid)
        members = {m["language_id"] for m in self.doc["panels"]["A"]["members"]}
        self.assertGreaterEqual(len(members), 10)
        self.assertTrue({"tur", "fin", "hun", "khk", "lat", "ita", "deu", "pes", "arb",
                         "OldUyghur", "CodexCumanicus"} <= members)

    @unittest.skipUnless(CACHE, "GREEN cache absent (run scripts/fetch_green_lexicons.py)")
    def test_cache_hashes_and_rebuild(self):
        for d in self.manifest["datasets"]:
            for f in d["files"]:
                data = (fetch.CACHE / ml.folder_name(d["id"]) / f["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), f["sha256"], f["path"])
        self.assertEqual(fetch.panels_doc(), self.doc)

    @unittest.skipUnless(CACHE, "GREEN cache absent")
    def test_every_segment_declared(self):
        langs = {(m["dataset"], m["language_id"]) for p in self.doc["panels"].values()
                 for m in p["members"]}
        for ds in ml.DATASETS:
            for lang, _, segments, _ in ml.read_dataset(fetch.CACHE / ml.folder_name(ds)):
                if (ds, lang) in langs:
                    ml.normalize(segments)


class Scoring(unittest.TestCase):
    def test_matches_exp04_reference(self):
        rng = Random(5)
        glyphs = list("oay8d942178skmnr") + list("ehcf?Ω")
        words = sorted({"".join(rng.choice(glyphs) for _ in range(rng.randint(1, 9)))
                        for _ in range(1500)} | {"1", "7a", "2o", "a?11111"})
        letters = sorted(ml.ALPHABET)
        lex = {f"L{i}": {"".join(rng.choice(letters) for _ in range(rng.randint(2, 7)))
                         for _ in range(150)} | {"bar", "yedi", "eki", "sa", "oda"}
               for i in range(5)}
        index = PrefixIndex(lex)
        alphabet = set("".join(words))
        for p in exp.PROFILES:
            for profile in (p, random_alphabet(p, Random(2))):
                fast = Scorer(profile, index, alphabet)
                for bit, keys in enumerate(lex.values()):
                    ref = ReferenceScorer(profile, Matcher(keys), alphabet)
                    for w in words:
                        u, paths, searched, _, a, g = ref.token(w)
                        A, G, P, S, U = fast.token(w)
                        self.assertEqual((a, g, paths, searched, u),
                                         ((A >> bit) & 1, (G >> bit) & 1, P, S, U), (w, bit))

    def test_draw_stream_and_shared_assignment(self):
        a = random_alphabet(exp.V5_LEGACY, exp.stream(7, "v5-legacy"))
        self.assertEqual(a, random_alphabet(exp.V5_LEGACY, exp.stream(7, "v5-legacy")))
        self.assertNotEqual(a, random_alphabet(exp.V5_LEGACY, exp.stream(8, "v5-legacy")))

    def test_specificity_is_exact_and_paired(self):
        self.assertEqual(exp.specificity([5, 1, 3, 100], [0, 1, 2], 0), Fraction(3))
        self.assertEqual(exp.specificity([5, 1, 3, 100], [0, 1, 2], 3), Fraction(97))


class Summary(unittest.TestCase):
    def synthetic(self, n=40):
        """A toy schedule with the real family layout; lexicon A-tur is boosted."""
        doc = json.loads(exp.PANEL_FILE.read_text("utf8"))
        lexmeta, order = {}, []
        for panel in ("A", "B"):
            for m in doc["panels"][panel]["members"]:
                lexmeta[m["lexicon"]] = dict(m, panel=panel, green=True, k=1)
                order.append(m["lexicon"])
            lid = f"{panel}-{ml.OLD_TURKIC_V6}"
            lexmeta[lid] = dict(lexicon=lid, panel=panel, green=False, label="OT", family="Turkic", k=1)
            order.append(lid)
        rng = Random(1)
        runs, observed = {}, {}
        for p in exp.PROFILES:
            for i in range(1, n + 1):
                runs[p.id, i] = {s: (tuple(rng.randint(10, 20) for _ in order),
                                     tuple(rng.randint(5, 10) for _ in order)) for s in exp.SPLITS}
            for s in exp.SPLITS:
                for lid in order:
                    boost = lid == "A-tur" and p.id == "ardic-original"
                    observed[p.id, s, lid] = dict(tokens=1000, types=100, searched=5000,
                                                  ge3=60 if boost else 15,
                                                  ge3_types=30 if boost else 7, any=0)
        lex = {lid: () for lid in order}
        return observed, runs, lex, dict(lexicons=lexmeta)

    def test_families_and_decision(self):
        observed, runs, lex, meta = self.synthetic()
        with patch.object(exp, "N", 40):
            tests, decision, verdict = exp.summarize(observed, runs, lex, meta)
        sizes = Counter((t["split"], t["family_name"]) for t in tests)
        for s in exp.SPLITS:
            self.assertEqual(sizes[s, "primary"], 66)
            self.assertEqual(sizes[s, "B-specificity"], 54)
            self.assertEqual(sizes[s, "oldturkic-v6"], 24)
        # 40 draws cannot reach the Bonferroni threshold: honest failure, no pass.
        self.assertFalse(any(any(d.values()) for d in decision.values()))
        self.assertTrue(verdict["h0_retained"])
        best = min(t["p"] for t in tests if t["lexicon"] == "A-tur" and t["primary"]
                   and t["profile"] == "ardic-original")
        self.assertEqual(best, 1 / 41)

    def test_resolution_allows_k_above_zero(self):
        m = 66
        self.assertLessEqual((6 + 1) / (exp.N + 1) * m, 0.05)
        self.assertGreater((7 + 1) / (exp.N + 1) * m, 0.05)


class HoldoutImmunity(unittest.TestCase):
    """Permanent test: a closed record with invalid UTF-8 must never be decoded."""
    def raw(self):
        g = HoldoutGuard()
        closed = next(p for p, s in g.status.items() if s == HOLDOUT)
        dev = next(p for p, s in sorted(g.status.items()) if s == "Development")
        val = next(p for p, s in sorted(g.status.items()) if s == "Validation")
        return (f"<{dev}.1>ok.dy\n<{closed}.2>".encode() + b"\xff\xfe\x80broken\n" +
                f"<{val}.3>qo\n".encode()), dev, val

    def test_exp03_routes_before_decode(self):
        raw, dev, val = self.raw()
        g = HoldoutGuard()
        kept, excluded = exp03.records(g, raw)
        self.assertEqual(excluded, 1)
        self.assertEqual([(s, r.page, r.raw_line) for s, r in kept],
                         [("Development", dev, 1), ("Validation", val, 3)])
        self.assertEqual(kept[0][1].source_sha256, hashlib.sha256(raw).hexdigest())
        self.assertFalse(g.log)

    def test_exp05_routes_before_decode(self):
        raw, dev, val = self.raw()
        g = HoldoutGuard()
        with patch.object(exp, "SOURCE", hashlib.sha256(raw).hexdigest()):
            out, excluded = exp.transcription(g, raw)
        self.assertEqual(excluded, 1)
        self.assertEqual([r.raw_line for r in out["Development"]], [1])
        self.assertEqual([r.raw_line for r in out["Validation"]], [3])
        self.assertFalse(g.log)

    def test_exp03_never_parses_whole_source(self):
        raw, *_ = self.raw()
        with patch.object(exp03, "parse", wraps=exp03.parse) as spy:
            exp03.records(HoldoutGuard(), raw)
        self.assertTrue(all(b"\xff" not in c.args[0] for c in spy.call_args_list))

    @unittest.skipUnless(exp.RAW.exists(), "private transcription absent")
    def test_real_scope(self):
        kept, excluded = exp03.records(HoldoutGuard())
        self.assertEqual(excluded, 962)
        self.assertEqual(Counter(s for s, _ in kept), {"Development": 2838, "Validation": 686})


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = exp.OUT / "summary.json"
        if not path.exists():
            raise unittest.SkipTest("Exp05 not run")
        cls.s = json.loads(path.read_text("utf8"))

    def test_pins_scope_and_access(self):
        s = self.s
        self.assertEqual((s["seed"], s["n"], s["budget"]), (20261215, 10_000, 64))
        self.assertEqual(s["protocol_sha256"], exp.protocol_sha())
        self.assertEqual(s["panels_sha256"], exp.PANELS_SHA)
        self.assertEqual(s["guard"], HoldoutGuard().manifest())
        self.assertEqual((s["holdout_access"], s["holdout_records_excluded"]), ([], 962))
        self.assertEqual(s["profiles"], {p.id: p.sha256 for p in exp.PROFILES})
        for led in s["ledgers"].values():
            self.assertEqual((led["holdout_access"], led["status"]), ([], "complete"))
            self.assertTrue(led["replay_identical"])

    def test_public_draws_replay_every_test(self):
        order = self.s["order"]
        path = exp.OUT / "null_draws.csv.gz"
        import gzip
        with gzip.open(path, "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), self.s["runs_sha256"])
        runs = exp.read_runs(path, order)
        observed = {(r["profile"], r["split"], r["lexicon"]):
                    {k: v for k, v in r.items() if k not in ("profile", "split", "lexicon")}
                    for r in self.s["observed"]}
        lex = {lid: () for lid in order}
        tests, decision, verdict = exp.summarize(observed, runs, lex, self.s)
        self.assertEqual(json.loads(json.dumps(tests)), self.s["tests"])
        self.assertEqual(decision, self.s["preferred"])
        self.assertEqual(verdict, self.s["verdict"])
        self.assertEqual(sum(t["primary"] for t in tests), 132)

    def test_outputs_small_and_consistent(self):
        for name in ("summary.json", "language_comparison.csv", "lexicon_profiles.json",
                     "null_draws.csv.gz"):
            self.assertLess((exp.OUT / name).stat().st_size, 5 * MIB, name)
        with (exp.OUT / "language_comparison.csv").open(encoding="utf8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 3 * 2 * 22)
        prof = json.loads((exp.OUT / "lexicon_profiles.json").read_text("utf8"))
        self.assertEqual(len(prof["lexicons"]), 22)
        for lid, p in prof["lexicons"].items():
            self.assertEqual(p["keys"], 71 if p["panel"] == "A" else 482, lid)

    def test_ledgers_local_only(self):
        try:
            tracked = subprocess.run(["git", "ls-files", "-co", "--exclude-standard",
                                      "results/v6_2_cross_language", "data/lexicons"], cwd=ROOT,
                                     capture_output=True, text=True, check=True).stdout.split()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git unavailable")
        self.assertFalse([f for f in tracked if f.endswith(".jsonl") or "/cache/" in f])
        self.assertEqual(sum(f.endswith(".manifest.json") for f in tracked), 12)


if __name__ == "__main__":
    unittest.main()
