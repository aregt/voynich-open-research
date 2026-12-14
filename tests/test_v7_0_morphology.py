"""Gate 3.1 reproducibility, guard, exact estimators and blind prediction checks."""
import csv
import itertools
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from collections import Counter
from http.server import ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "tests")]

from experiments.exp06_v7_0_morphology import run, tasks
from scripts import fetch_green_transcriptions as fetch
from test_v6_0_core import MockBecda, banned_patterns
from voynich.evaluation.holdout import HoldoutAccessError, HoldoutGuard, HOLDOUT
from voynich.evaluation.ledger import replay_metrics
from voynich.morphology import structure as st
from voynich.transcription import ivtff


class Scope(unittest.TestCase):
    def test_protocol(self):
        self.assertEqual(run.digest(run.H7.read_bytes().replace(b"\r\n", b"\n")), run.PROTOCOL)
        self.assertEqual((st.SEED, st.DRAWS), (20261216, 199))
        self.assertIn(fetch.PIN, run.H7.read_text("utf8"))
        if (ROOT / ".git").exists():
            git = lambda *args: subprocess.check_output(["git", *args], cwd=ROOT)
            commit = "30f06e84024380f7887cf950342281aea6e6a899"
            self.assertEqual(run.digest(git("show", commit + ":" + run.H7.relative_to(ROOT).as_posix())),
                             run.PROTOCOL)
            self.assertEqual(set(git("diff", "--name-only", commit+"^", commit).decode().splitlines()),
                             {"data/manifests/holdout_access_log.json", run.H7.relative_to(ROOT).as_posix()})
            self.assertFalse(git("ls-tree", "-r", commit, "experiments/exp06_v7_0_morphology",
                                 "results/v7_0_morphology", "src/voynich/morphology/structure.py"))

    def test_all_closed_groups_poisoned(self):
        g = HoldoutGuard()
        pages = [p for p, status in g.status.items() if status == HOLDOUT]
        self.assertEqual(len({g.groups[p] for p in pages}), 11)
        raw = b"".join(b"<"+p.encode()+b".1>\xff\n" for p in pages) + b"<1r.1>x\n"
        kept, n = run.exp03.records(g, raw)
        self.assertEqual((len(kept), n, kept[0][1].raw_line), (1, len(pages), len(pages)+1))
        raw = b"".join(b"<f"+p.encode()+b">\xff\n<f"+p.encode()+b".1,@P0>\xff\n#\xff\n"
                       for p in pages) + b"<f1r>\n<f1r.1,@P0>ok\n"
        meta, rows, counts = ivtff.parse(raw, g)
        self.assertEqual((list(meta), len(rows), counts["closed_loci"]), (["1r"], 1, len(pages)))
        self.assertEqual(rows[0].raw_line, len(pages)*3+2)
        self.assertFalse(g.log)

    def test_unknown_and_mismatched_pages(self):
        for raw in (b"<f999r>\xff\n", b"<f17r>\xff\n<f1r.1,@L0>\xff\n", b"broken\n"):
            with self.assertRaises(HoldoutAccessError):
                ivtff.parse(raw, HoldoutGuard())
        _, rows, counts = ivtff.parse(b"<f116v>\xff\n<f116v.1,@Lx>\xff", HoldoutGuard())
        self.assertEqual((rows, counts["outside_loci"]), ([], 1))

    def test_reversible_and_projection(self):
        page = b"<f101v> <! $L=B $H=2 $I=H>\r\n"
        loc = b"<f101v.1,@L0>  <%>a[bc:d:e].{xy},?@194;<!note><->z<$>\r\n"
        meta, (r,), c = ivtff.parse(page+loc, HoldoutGuard())
        self.assertEqual(meta["101v2-v1"].raw+r.encode(), page+loc)
        self.assertEqual((r.layer, r.meta.currier, r.meta.hand, r.meta.section), ("L", "B", "2", "H"))
        self.assertEqual(ivtff.project(r.body, c), [tuple("abc"), tuple("xy"), ("?", "@194;"), ("z",)])
        self.assertEqual(c["unused_readings"], 2)
        with self.assertRaises(ValueError):
            ivtff.project("a!bad", Counter())

    def test_source_pins(self):
        with self.assertRaises(ValueError):
            fetch.checked(b"bad")
        if fetch.FILE.exists():
            fetch.checked(fetch.FILE.read_bytes())
        doc = json.loads(fetch.MANIFEST.read_text("utf8"))
        self.assertEqual((doc["license"], doc["sha256"]), ("CC0-1.0", fetch.PIN))


class Mathematics(unittest.TestCase):
    def test_entropy_and_position(self):
        self.assertEqual(st.entropy([1, 1]), 1)
        self.assertIsNone(st.entropy([]))
        self.assertEqual(st.conditional(["ab", "ac"]), 1)
        self.assertEqual(st.slot(["ab", "ab"]), 0)
        self.assertEqual(st.slot(["aa"]), 1)
        p = st.profile(["ab", "a", "ab", "a"])
        self.assertEqual((p["MeanL"], p["SD"], p["V"], p["zipf"]), (1.5, .5, 2, 0))
        self.assertEqual(st.order_counts(["aa"]), (0, 0))

    def test_order_against_exhaustive_search(self):
        for words in (["ab", "bc", "ca"], ["abcde", "da", "ba", "ead", "ce", "bdc", "ce"],
                      ["baa", "abc", "ba", "ca", "ab"]):
            alphabet = sorted(set("".join(words)))
            pairs = [(a, b) for w in words for a, b in itertools.combinations(w, 2) if a != b]
            exact = min(sum(p.index(a) > p.index(b) for a, b in pairs)
                        for p in itertools.permutations(alphabet))
            self.assertEqual(st.order_counts(words), (exact, len(pairs)))

    def test_fixed_strata_and_mi(self):
        self.assertEqual(st.permutation([], "a", "d2")["MI"], None)
        pairs = [(i, i, i) for i in (0, 1)] * 30
        result = st.permutation(pairs, "a", "d3")
        self.assertEqual((result["MI"], result["null_mean"], result["p"]), (1, 1, 1))
        shuffled = st.permutation([(0, a, b) for _, a, b in pairs], "a", "d3")
        self.assertEqual((shuffled["MI"], shuffled["p_bonferroni"]), (1, .02))

    def test_boundaries_and_locality(self):
        lines = [("a", ["ab", "cd"]), ("a", ["x"]), ("a", ["ab"]), ("b", ["ab"])]
        result = st.boundaries(lines, "k")
        self.assertEqual(result["local_repeat"], .2)
        self.assertEqual((result["cuts_space"], result["cuts_random"], result["cuts_inside"],
                          result["cuts_bigram"]), (1, 1, 4, 1))
        self.assertEqual(st.branching(["ab", "ac"]), .5)
        self.assertIsNone(st.boundaries([("a", ["xy"])], "k")["h2_sp"])

    def test_paradigms(self):
        words = ["abx", "aby", "abz", "x"]
        chosen, info = st.segment(words)
        self.assertEqual(chosen["abx"], ("", "ab", "x"))
        self.assertEqual(chosen["x"], ("", "x", ""))
        self.assertEqual(info["suffixes_per_stem"], {"3": 1, "0": 1})
        self.assertEqual(info["multi_ending_stems"], 1)
        self.assertEqual(info["multi_ending_paradigms"], [{"x": 1, "y": 1, "z": 1}])

    def test_repeat(self):
        words = ["bcda", "bcdx", "abc", "edcb", "bcda"]
        def compute():
            return st.ordering(words, "k"), list(st.harmony(words, st.segment(words)[0], "k"))
        self.assertEqual(compute(), compute())


class StructuralPrediction(unittest.TestCase):
    def setUp(self):
        self.rows = [run.Line("1r", i, "P", "A", [tuple("abx")]) for i in range(1, 5)]
        self.rows += [run.Line("9r", 5, "L", "B", [tuple("aby")])]
        self.guard = HoldoutGuard()

    def test_target_mask(self):
        f = tasks.fields(["a", "abc", "d"], 1, "P")
        self.assertEqual(set(f), {"prefix1", "prefix2", "suffix1", "suffix2", "suffix3",
                                  "core_glyph", "length_bin", "line_pos_bin", "prev_suffix",
                                  "next_prefix", "layer"})
        self.assertEqual((f["prev_suffix"], f["next_prefix"]), ("a", "d"))
        _, test = tasks.examples(self.rows, self.guard, tasks.TASKS[1])
        self.assertNotIn("layer", test[0].fields)
        train, test = tasks.examples(self.rows, self.guard, tasks.TASKS[2])
        self.assertEqual((train[0].code, test[0].code), ("x", "OTHER"))
        self.assertEqual(test[0].fields, tasks.fields(["abx"], 0, "L", stem_only=True))
        self.assertEqual(test[0].fields["suffix1"], "b")

    def test_local_replay(self):
        with tempfile.TemporaryDirectory() as d:
            args = SimpleNamespace(engine="null")
            folder = Path(d)
            summary, docs = tasks.evaluate({"test": self.rows}, self.guard, args,
                                           "offline", folder, {}, run.PROTOCOL)
            self.assertEqual(len(docs), 3)
            for result in summary["test"].values():
                path = folder / (result["tenant"] + ".jsonl")
                self.assertEqual(replay_metrics(path)["sha256"], result["metrics_sha256"])

    def test_http_tasks(self):
        MockBecda.memory.clear()
        MockBecda.busy_once.clear()
        with ThreadingHTTPServer(("127.0.0.1", 0), MockBecda) as server, \
                tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"TEST_LOCAL": MockBecda.key}):
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                args = SimpleNamespace(engine="becda", becda_key_env="TEST_LOCAL", semantic_env=None,
                                       becda_url=f"http://127.0.0.1:{server.server_port}")
                _, docs = tasks.evaluate({"test": self.rows}, self.guard, args,
                                         "mock", Path(d), {}, run.PROTOCOL)
                self.assertEqual(len(docs), 3)
                self.assertEqual(len(MockBecda.memory), 3)
            finally:
                server.shutdown()


class PublicResults(unittest.TestCase):
    @unittest.skipUnless(fetch.FILE.exists() and (run.exp03.ARCHIVE/run.exp03.RAW).exists(),
                         "Exp06 needs the pinned input files")
    def test_full_offline_reproduction(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            subprocess.run([sys.executable, "-B", run.__file__, "--out", str(out)], check=True,
                           cwd=ROOT, env=dict(os.environ, PYTHONHASHSEED="217"))
            self.assertEqual(sorted(p.name for p in run.OUT.iterdir()), sorted(p.name for p in out.iterdir()))
            for p in run.OUT.iterdir():
                self.assertTrue(p.read_bytes() == (out/p.name).read_bytes(), p.name)

    def test_hygiene_and_completeness(self):
        s = json.loads((run.OUT/"summary.json").read_text("utf8"))
        self.assertEqual((s["holdout_access"], s["v101_excluded"], s["engine"]), ([], 962, "null"))
        self.assertEqual(s["projection"]["closed_loci"], 1126)
        self.assertEqual(set(s["sha256"]), {p.name for p in run.OUT.iterdir()} - {"summary.json"})
        banned = banned_patterns()
        for name, pin in s["sha256"].items():
            raw = (run.OUT/name).read_bytes()
            self.assertEqual(run.digest(raw), pin)
            self.assertFalse(name.endswith(".jsonl"))
            self.assertLess(len(raw), 5_000_000)
            self.assertIsNone(banned.search(raw))
        for name, size in (("layer_metrics.csv", 40), ("harmony_mi.csv", 160)):
            with (run.OUT/name).open(encoding="utf8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), size)
            self.assertEqual(sum(r["unit"] == "text" for r in rows), size//2)
        self.assertEqual(len(s["tasks"]), 2)
        for source, results in s["tasks"].items():
            self.assertEqual(set(results), set(tasks.TASKS))
            for result in results.values():
                m = result["metrics"]
                self.assertEqual(m["scored"] + m["abstained"], m["records"])
                self.assertEqual(sum(row["records"] for row in result["by_target"].values()), m["records"])
                self.assertEqual(sum(result["training_support"].values()), result["learned"])
                doc = json.loads((run.OUT/result["manifest"]).read_text("utf8"))
                self.assertEqual((doc["status"], doc["entries"], doc["run"]["source"]),
                                 ("complete", 4, source))
                self.assertEqual(doc["run"]["holdout_access"], [])
                self.assertEqual(doc["run"]["protocol_sha256"], run.PROTOCOL)


if __name__ == "__main__":
    unittest.main()
