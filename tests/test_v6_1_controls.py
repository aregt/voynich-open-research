"""Exp04 invariants, public score replay, restricted input routing and V6.0 P2."""
import csv
import hashlib
import json
import sys
import unittest
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp03_v6_0_lossless import run as exp03
from experiments.exp04_v6_1_controls import run as exp
from experiments.exp04_v6_1_controls.scoring import Counts, Scorer, reference
from voynich.alphabets.lossless import ARDIC_ORIGINAL, V5_LEGACY, segment
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError, HoldoutGuard
from voynich.evaluation.ledger import (EvidenceLedger, LedgerError, manifest_path,
                                       replay_metrics)
from voynich.lexicon.match import Matcher
from voynich.statistics.corrections import adjust, compare
from voynich.statistics.null_models import (Markov2, NO_WHOLE_WORDS, Slots,
                                            random_alphabet, stream)


class Generators(unittest.TestCase):
    def test_ablation_preserves_glyphs(self):
        expected = {g: v for g, v in ARDIC_ORIGINAL.rules.items() if g not in "127"}
        self.assertEqual(NO_WHOLE_WORDS.rules, expected)
        parts = segment("o127a", NO_WHOLE_WORDS)
        self.assertEqual("".join(s.glyph for s in parts), "o127a")
        self.assertEqual([s.mapped for s in parts], [True, False, False, False, True])
        self.assertEqual(Matcher(["bar", "a"]).token("1a", NO_WHOLE_WORDS)["root"], 0)

    def test_a_preserves_arity_and_ordered_bundles(self):
        for p in exp.PROFILES:
            hashes = set()
            for draw in range(1, 21):
                a = random_alphabet(p, stream("A", draw, p.id))
                self.assertEqual(a, random_alphabet(p, stream("A", draw, p.id)))
                self.assertEqual(Counter(a.rules.values()), Counter(p.rules.values()))
                self.assertEqual({g: len(v) for g, v in a.rules.items()},
                                 {g: len(v) for g, v in p.rules.items()})
                hashes.add(a.sha256)
            self.assertGreater(len(hashes), 1)

    def test_b_all_slots(self):
        words = ["a", "x", "abc", "def", "uvw", "12", "34", "5678"]
        slots = Slots(words)
        def marginals(ws):
            return Counter((len(w), i, c) for w in ws for i, c in enumerate(w))
        sample = slots.sample(Random(52))
        self.assertEqual(list(map(len, words)), list(map(len, sample)))
        self.assertEqual(marginals(sample), marginals(words))
        self.assertNotEqual(sample, words)
        self.assertEqual(sample, slots.sample(Random(52)))

    def test_c_conditional_probabilities_and_boundaries(self):
        # P(abc), P(abd), P(xbe) are each 1/4 before conditioning on length 3.
        m = Markov2(["abc", "abd", "xbe", "abca"])
        choices, cdf = m.tables[3][m.start]
        self.assertEqual([v[0] for v in choices], ["a", "x"])
        self.assertAlmostEqual(cdf[0] / cdf[-1], 2/3)
        self.assertEqual(m.sample(Random(9)), m.sample(Random(9)))
        rng = Random(2)
        for _ in range(50):
            a, b, c, d = m.sample(rng)
            self.assertTrue({a, b, c} <= {"abc", "abd", "xbe"})
            self.assertEqual(d, "abca")
        m = Markov2(["a", "xabz", "yabc"])
        samples = {tuple(m.sample(rng)) for _ in range(40)}
        self.assertTrue(any("xabc" in row for row in samples))
        self.assertTrue(all(row[0] == "a" for row in samples))
        with self.assertRaises(ValueError):
            Markov2([""])

    def test_draw_scorer_matches_reference(self):
        words = ["1", "1", "1?2", "m", "7", "a?11111", "?aaaa", "k", "8a1r",
                 "o", "d", "s", "os", "aa111111", "2a", "Ω", "2a1", "8a?11"]
        keys = ["a", "e", "o", "bar", "yedi", "ki", "k", "sab", "eki", "şeb", "aab"]
        matcher = Matcher(keys)
        for p in exp.PROFILES:
            for profile in [p] + [random_alphabet(p, Random(i)) for i in range(5)]:
                scorer = Scorer(profile, matcher, set("".join(words)))
                self.assertEqual(scorer.tally(Counter(words)), reference(words, profile, matcher))
                for w in set(words):
                    self.assertEqual(scorer.tally({w: 1}), reference([w], profile, matcher))
        # The suffix consumes all 64 paths before option e can be reached.
        score = Scorer(V5_LEGACY, Matcher(["e"]), set("a?1"))
        self.assertEqual(score.tally({"a?11111": 1}).any_root, 0)


class Statistics(unittest.TestCase):
    def test_upper_tail_and_ties(self):
        x = compare(Fraction(1, 2), [Fraction(2, 4), 0, 0, 1])
        self.assertEqual((x["k"], x["p"], x["cliffs_delta"]), (2, 3/5, 0.25))
        self.assertEqual(compare(1, [0]*500)["p"], 1/501)
        self.assertIsNone(compare(2, [2, 2])["z"])
        self.assertEqual(compare(3, [1, 2, 3])["z"], 1)

    def test_adjustment_order_ties_and_bounds(self):
        pairs = adjust([.04, .01, .03, .01, .8])
        for (q, b), (want_q, want_b) in zip(pairs, [(.05, .2), (.025, .05),
                                                    (.05, .15), (.025, .05), (.8, 1)]):
            self.assertAlmostEqual(q, want_q)
            self.assertAlmostEqual(b, want_b)
        with self.assertRaises(ValueError):
            adjust([1.2])

    def test_guard_routes_before_decode(self):
        g = HoldoutGuard()
        closed = next(p for p, s in g.status.items() if s == HOLDOUT)
        raw = f"<{closed}.1>".encode() + b"\xff\n<1r.1>ok\n"
        self.assertEqual(b"".join(g.permitted_lines(raw)).decode(), "\n<1r.1>ok\n")
        self.assertFalse(g.log)
        with self.assertRaises(HoldoutAccessError):
            list(g.permitted_lines(raw, [closed]))
        with self.assertRaises(HoldoutAccessError):
            list(g.permitted_lines(b"<unknown.1>no\n"))

    def test_public_scores_replay(self):
        summary = json.loads((exp.OUT / "summary.json").read_text("utf8"))
        csv_path = exp.OUT / "runs.csv"
        self.assertEqual(hashlib.sha256(csv_path.read_bytes()).hexdigest(), summary["runs_sha256"])
        self.assertLess(csv_path.stat().st_size, 5_000_000)
        self.assertEqual((summary["seed"], summary["n"], summary["budget"]), (20261214, 500, 64))
        self.assertEqual((summary["keys"], summary["ata_specific_words"]), (7638, False))
        self.assertEqual(summary["guard"], HoldoutGuard().manifest())
        self.assertEqual((summary["holdout_access"], summary["holdout_records_excluded"]), ([], 962))
        self.assertEqual(summary["profiles"], {p.id: p.sha256 for p in exp.PROFILES})
        protocol = (ROOT / "hypotheses/H6.1-null-controls.md").read_bytes()
        self.assertEqual(hashlib.sha256(protocol.replace(b"\r\n", b"\n")).hexdigest(),
                         summary["protocol_sha256"])
        def unpack(row):
            key = row["profile"], row["split"], row["layer"]
            return key, Counts(*(int(row[k]) for k in Counts._fields))
        obs = dict(map(unpack, summary["observed"]))
        runs = defaultdict(dict)
        with csv_path.open(encoding="utf8", newline="") as f:
            for row in csv.DictReader(f):
                group = runs[row["control"], int(row["draw"])]
                key, counts = unpack(row)
                self.assertNotIn(key, group)
                group[key] = counts
                for name, value in exp.ratios(counts).items():
                    self.assertEqual(float(row[name]), float(value))
        self.assertEqual(sum(map(len, runs.values())), 36000)
        for group in [obs, *runs.values()]:
            for profile in exp.PROFILES:
                for split in exp.SPLITS:
                    self.assertEqual(group[profile.id, split, "all"], Counts.combine(
                        group[profile.id, split, l] for l in "PLU"))
        tests, decisions = exp.summarize(obs, runs)
        self.assertEqual(len(tests), 216)
        self.assertEqual(sum(t["primary"] for t in tests), 36)
        self.assertEqual(tests, summary["tests"])
        self.assertEqual(decisions, summary["passes_all_primary"])
        self.assertFalse(any(decisions.values()))
        self.assertEqual([t["k"] for t in tests if t["primary"] and t["profile"] == "v5-legacy"
                          and t["metric"] == "ge3_rate" and t["control"] == "A"], [309, 315])


class HygieneP2(unittest.TestCase):
    def test_error_calls_do_not_invent_predictions(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "test.jsonl"
            with EvidenceLedger(path, {}) as ledger:
                ledger.append("error", None, {"op": "health"}, {})
                ledger.append("error", "t", {"op": "predict"}, {})
                ledger.append("error", "t", {"op": "learn"}, {})
            result = replay_metrics(path)
            self.assertEqual(result["call_errors"], {"health": 1, "learn": 1, "predict": 1})
            m = result["tenants"]["t"]
            self.assertEqual((m["errors"], m["call_errors"], m["records"], m["scored"]),
                             (2, 2, 0, 0))
            self.assertEqual(set(result["tenants"]), {"t"})

    def test_partial_errors_require_explicit_opt_in(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "test.jsonl"
            with self.assertRaises(RuntimeError):
                with EvidenceLedger(path, {}) as ledger:
                    ledger.append("error", "t", {"op": "status"}, {})
                    raise RuntimeError("abort")
            with self.assertRaises(LedgerError):
                replay_metrics(path)
            self.assertEqual(replay_metrics(path, allow_partial=True)["tenants"]["t"]["errors"], 1)

    def test_exp03_preflight_before_dictionary_and_profile(self):
        for engine in ("null", "becda"):
            for stale in (False, True):
                with TemporaryDirectory() as tmp, patch.object(exp03, "OUT", Path(tmp)), \
                        patch.object(exp03, "LOCAL_LEXICON", Path(tmp)/"local.json"), \
                        patch.object(exp03, "inputs") as load:
                    last = list(exp03.PROFILES)[-1]
                    p = Path(tmp) / f"ledger_{engine}_{last}.jsonl"
                    target = manifest_path(p) if stale else p
                    for path in (target, exp03.LOCAL_LEXICON, exp03.OUT / "lexicon_profile.json"):
                        path.write_bytes(b"unchanged")
                    with self.assertRaises(FileExistsError):
                        exp03.main(["--engine", engine])
                    load.assert_not_called()
                    self.assertTrue(all(f.read_bytes() == b"unchanged" for f in Path(tmp).iterdir()))
