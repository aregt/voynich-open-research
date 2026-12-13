"""WP-6.2: Gate 2.1 P1/P2 fixes, clean A-Z lexicon, lossless experiment and ledger.

Fixture tests need no private data. Result checks read the committed
aggregates; ledger replay checks run when the local ledgers exist."""
import argparse
import csv
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from voynich.alphabets.lossless import NEUTRAL, PROFILES, V5_LEGACY, Profile
from voynich.evaluation.engine import (ABSTAIN, DecisionEngine, Decision, Example,
                                       NullReferenceEngine, tenant_id)
from voynich.evaluation.holdout import HoldoutAccessError, HoldoutGuard
from voynich.evaluation.ledger import (EvidenceLedger, LedgerError, RecordedFailure,
                                       RecordingEngine, ReplayEngine, ReplayMismatch,
                                       manifest_path, metrics, replay_metrics, verify)
from voynich.lexicon import clean_az as lex
from voynich.lexicon.match import BUDGET, Matcher, tally
from voynich.transcription.schema import parse

DEV = "1r"
OUT = ROOT / "results/v6_0_lossless"


def split_page(status):
    with (ROOT / "data/manifests/split_locked.csv").open(encoding="utf8") as f:
        return next(r["pages"].split("|")[0] for r in csv.DictReader(f) if r["status"] == status)


VAL, HOLD = split_page("Validation"), split_page("Prospective Hold-out")


def ex(n, folio=DEV):
    return [Example(folio, 1 + i // 5, 1 + i % 5, {"f": "abc"[i % 3]}, code="XY"[i % 2 == 0])
            for i in range(n)]


class LedgerP1(unittest.TestCase):
    def test_fail_closed_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            with EvidenceLedger(path, {}) as led:
                led.append("health", None, {}, {"status": "ok"})
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                EvidenceLedger(path, {})
            path.unlink()  # a stale manifest alone also blocks a new ledger
            with self.assertRaises(FileExistsError):
                EvidenceLedger(path, {})
            self.assertFalse(path.exists())
            self.assertTrue(manifest_path(path).exists())
            self.assertTrue(before)

    def test_context_manager_aborts_on_exception(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            t = tenant_id("tr", "abort")
            with self.assertRaises(RuntimeError):
                with RecordingEngine(NullReferenceEngine(), path, HoldoutGuard(), {}) as rec:
                    rec.learn(t, ex(10))
                    raise RuntimeError("interrupted batch")
            self.assertTrue(rec.ledger.file.closed)
            with self.assertRaises(LedgerError):
                verify(path)
            with self.assertRaises(LedgerError):
                ReplayEngine(path)
            doc, entries = verify(path, allow_partial=True)
            self.assertEqual(doc["status"], "aborted")
            self.assertEqual([e["op"] for e in entries], ["learn", "abort"])
            self.assertEqual(entries[-1]["response"]["error"], "RuntimeError")

    def test_complete_ledger_status(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            with RecordingEngine(NullReferenceEngine(), path, HoldoutGuard(), {}) as rec:
                rec.health()
            self.assertEqual(verify(path)[0]["status"], "complete")
            with self.assertRaises(LedgerError):
                rec.ledger.append("health", None, {}, {})

    def test_engine_failure_is_recorded_and_replayed(self):
        class Broken(NullReferenceEngine):
            def predict(self, tenant, examples):
                raise ConnectionError("server gone")

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            t = tenant_id("tr", "fail")
            with RecordingEngine(Broken(), path, HoldoutGuard(), {}) as rec:
                rec.learn(t, ex(10))
                with self.assertRaises(ConnectionError):
                    rec.predict(t, ex(4))
                rec.status(t)
            _, entries = verify(path)
            self.assertEqual([e["op"] for e in entries], ["learn", "error", "status"])
            r = ReplayEngine(path)
            r.learn(t, ex(10))
            with self.assertRaises(RecordedFailure):
                r.predict(t, ex(4))
            r.status(t)

    def test_guard_blocks_before_ledger_and_engine(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            with RecordingEngine(NullReferenceEngine(), path, HoldoutGuard(), {}) as rec:
                with self.assertRaises(HoldoutAccessError):
                    rec.learn(tenant_id("tr", "h"), ex(3, HOLD))
            self.assertEqual(verify(path)[1], [])


class P2(unittest.TestCase):
    def test_replay_learn_date(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            t = tenant_id("tr", "date")
            with RecordingEngine(NullReferenceEngine(), path, HoldoutGuard(), {}) as rec:
                rec.learn(t, ex(6), 20260101)
                with self.assertRaises(ValueError):
                    rec.learn(t, ex(6), 20250101)
            r = ReplayEngine(path)
            self.assertIsInstance(r, DecisionEngine)
            with self.assertRaises(ReplayMismatch):
                r.learn(t, ex(6), date=20250101)
            self.assertEqual(r.learn(t, ex(6), 20260101)["status"], "learned")

    def test_rule_routes_are_abstentions(self):
        self.assertTrue({"rule_human_review", "rule_reject"} <= set(ABSTAIN))
        routes = ["confident", "rule_human_review", "rule_reject", "rule_override", "ask_human"]
        exs = [dict(record_id=f"r{i}", code="A") for i in range(5)]
        res = [Decision(f"r{i}", "A" if i != 3 else "B", 1.0, False, route, "", False).as_dict()
               for i, route in enumerate(routes)]
        m = metrics([dict(op="predict", tenant="t", request=dict(examples=exs),
                          response=res)])["tenants"]["t"]
        self.assertEqual((m["abstained"], m["scored"], m["correct"]), (3, 2, 1))
        self.assertEqual(m["route:rule_reject"], 1)
        self.assertTrue(Decision("x", None, 0, False, "rule_reject", "", False).abstained)


class Normalization(unittest.TestCase):
    def test_keys(self):
        k = lex.key
        self.assertEqual(k("1 ege:-"), "ege")
        self.assertEqual(k("ešimsin-"), "eşimsin")
        self.assertEqual(k("čarğ"), "çarğ")
        self.assertEqual(k("jajqa-n-", lex.STARLING), "yaykan")
        self.assertEqual(k("tumlɨɣ", lex.STARLING), "tumlığ")
        self.assertEqual(k("éġetlik", lex.DIRIM), "egetlik")
        self.assertEqual(k("eġ", lex.CLAUSON), None)   # ġ is a Dirim spelling only
        self.assertIsNone(k("antakı’a"))
        self.assertIsNone(k("al-bfmatu'l"))
        self.assertEqual(lex.initial_az("şaŋ"), "S")
        self.assertEqual(lex.initial_az("ıdık"), "I")


PAGE = "\n".join([
    "D", "ege:-", "(grind, file)", "text Kaš. III 254.",
    "VU", "ögi:-", "(grind)", "survives in NE. Kaš. III 254 (ögi:r).",
    "Caus. f. of", "uk-", "(see, understand)",           # cross reference
    "one says ‘to", "take", "(1are an)",                   # English inside quotation
    "Xak.", "xııı", "(sic)",                               # century numeral
    "D", "*egegle:-", "(file)",                            # reconstructed
    "Dis. V. BRG", "ačar/ečer", "(open)",                  # slash variants
    "PU", "1 ekeč", "Hap. leg.; Dim. f. of",               # marker head without gloss
    "words like", "deeply", "(thinking)",                  # prose before plain word
    "end.",
])


class Lexicon(unittest.TestCase):
    def pages(self):
        return [dict(text="D\nfront\n(x)\n")] * 3 + [dict(text=PAGE)]

    def test_clauson_parser(self):
        acc, reasons, legacy = lex.clauson(self.pages(), legacy=lambda line: {line[1:]})
        self.assertEqual([k for _, k, _ in acc], ["ege", "ögi", "açar", "eçer", "ekeç"])
        self.assertEqual(reasons["front_matter_page"], 3)
        for r in ("cross_reference_or_prose", "inside_quotation", "century_numeral",
                  "reconstructed_form"):
            self.assertEqual(reasons[r], 1, r)
        self.assertEqual(reasons["unmarked_ascii_form"], 1)  # "deeply" after prose
        self.assertEqual(reasons["slash_variant_lines"], 1)
        self.assertEqual(acc[-1][2]["homonym"], "1")
        self.assertEqual(sum(legacy.values()), 5)

    def test_dirim_rules(self):
        acc, r = lex.dirim([("a", ["ege:", "ya da arsıl(", "arsal )", "amtıkan, amtıkına",
                                   "acı ğ", "2", "ıŋra:", "éġetlik"])])
        self.assertEqual([k for _, k, _ in acc],
                         ["ege", "arsıl", "arsal", "amtıkan", "amtıkına", "egetlik"])
        self.assertEqual((r["a"]["ya_da_alternate"], r["a"]["stray_parenthesis_removed"],
                          r["a"]["comma_variant_rows"], r["a"]["space_inside"],
                          r["a"]["no_letters"], r["a"]["outside_thesis_scope"]), (1, 2, 1, 1, 1, 1))

    def test_starling_multi_form(self):
        rows = [{"Old Turkic": "jabɨz 1 (Orkh.), javɨz 1 (OUygh.), jablaq (Orkh.) 3"},
                {"Old Turkic": "teblig 'tricky' (Orkh., OUygh.), teb (OUygh.)"},
                {"Old Turkic": "(?) arč- (OUygh. - USp. )"},
                {"Old Turkic": "bü/ögde (OUygh.)"}, {"Proto-Turkic": "*x"}]
        acc, r = lex.starling(rows)
        self.assertEqual([k for _, k, _ in acc],
                         ["yabız", "yavız", "yablak", "teblig", "teb", "arç"])
        self.assertEqual((r["multi_form_rows"], r["single_form_rows"], r["no_old_turkic"],
                          r["slash_alternation"], r["uncertain_rows"]), (2, 2, 1, 1, 1))

    def test_build_no_double_count_and_ata_separate(self):
        entries, ledger = lex.build(self.pages(), [("d1", ["ege:", "ekeç", "abla:n"]),
                                                   ("d2", ["ege:"])],
                                    [{"Old Turkic": "ege- (OUygh.)"}], {"ege": "x", "zz": "y"})
        self.assertEqual(entries["ege"]["sources"], [lex.CLAUSON, lex.DIRIM, lex.STARLING])
        self.assertEqual(entries["ege"]["families"], ["clauson_family", "starling"])
        self.assertEqual(len(entries), 6)  # ege ögi açar eçer ekeç ablan
        self.assertEqual(ledger[lex.DIRIM]["shared_with_clauson"], 2)
        self.assertEqual(ledger[lex.DIRIM]["new_keys"], 1)
        self.assertNotIn("zz", entries)
        self.assertEqual(ledger[lex.ATA]["overlap_with_clean_keys"], 1)
        p = lex.profile(entries, ledger)
        text = json.dumps(p, ensure_ascii=False)
        self.assertNotIn('"forms"', text)
        self.assertNotIn("abla:n", text)
        self.assertEqual(sum(p["initial_az"].values()), 6)
        self.assertEqual(p["a_e_share"]["a_e"], 5)


class Matching(unittest.TestCase):
    def test_root_prefix_and_unmapped(self):
        m = Matcher({"os", "osab", "ok", "o"})
        r = m.token("o8a1", V5_LEGACY)
        self.assertEqual((r["root"], r["paths"], r["searched"], r["lost"]), (4, 24, 24, 0))
        r = m.token("ohk", V5_LEGACY)            # h unmapped: prefix stops at "o"
        self.assertEqual((r["root"], r["unmapped_chars"], r["exact_paths"]), (1, 1, 0))
        self.assertEqual(m.token("ccc", V5_LEGACY)["root"], 0)
        self.assertEqual(m.token("o8", NEUTRAL)["root"], 0)

    def test_budget_and_tally(self):
        p = Profile("wide", "1", "", {"a": ("a", "e", "i", "o")})
        m = Matcher({"eeee"}, budget=BUDGET)
        r = m.token("aaaa", p)
        self.assertEqual((r["paths"], r["searched"], r["capped"]), (256, BUDGET, True))
        self.assertEqual(r["root"], 0)  # "eeee" is path 86, outside the first 64
        t = tally([m.token(w, V5_LEGACY) for w in ("o", "ccc", "o8a")])
        self.assertEqual(t["tokens"], 3)
        self.assertEqual(sum(t["root_length"].values()), 3)
        self.assertEqual(t["undeclared_chars_lost"], 0)


class EndToEnd(unittest.TestCase):
    """The runner's analyse/record path on synthetic records, no private data."""

    def test_record_replay_runner(self):
        from experiments.exp03_v6_0_lossless import run
        raw = (f"<{DEV}.1>o8a.okam.ccc.4oh9\n<{DEV}.2>o8a.okam.daiin\n"
               f"<{DEV}.label1>o8a\n<{VAL}.1>o8a.okam.qokeedy\n").encode()
        kept = [("Development" if r.page == DEV else "Validation", r) for r in parse(raw)]
        analysed = run.analyse(kept, Matcher({"os", "ok", "o", "osa"}))
        self.assertEqual(set(analysed), set(PROFILES))
        args = argparse.Namespace(engine="null")
        with tempfile.TemporaryDirectory() as d:
            s = run.record(args, analysed, HoldoutGuard, Path(d))
            again = tempfile.mkdtemp(dir=d)
            run.record(args, run.analyse(kept, Matcher({"os", "ok", "o", "osa"})),
                       HoldoutGuard, Path(again))
            for pid in PROFILES:
                name = f"ledger_null_{pid}.jsonl"
                self.assertEqual((Path(d) / name).read_bytes(), (Path(again) / name).read_bytes())
                self.assertTrue(s[pid]["replay_identical"])
                self.assertEqual(s[pid]["status"], "complete")
                self.assertEqual(s[pid]["decisions"]["records"], 3)
            with self.assertRaises(FileExistsError):   # fail-closed rerun
                run.record(args, analysed, HoldoutGuard, Path(d))
        for pid, (groups, _) in analysed.items():
            self.assertEqual(groups["all/all"]["undeclared_chars_lost"], 0)
            self.assertEqual(groups["all/L"]["tokens"], 1)


class LiveTenants(unittest.TestCase):
    """Consecutive live runs must never share engine memory."""

    def test_run_label(self):
        from experiments.exp03_v6_0_lossless import run
        null = run.parse_args([])
        self.assertEqual(run.run_label(null), "wp62-null")  # committed ledgers stay identical
        a, b = (run.parse_args(["--engine", "becda"]) for _ in range(2))
        self.assertNotEqual(run.run_label(a), run.run_label(b))
        self.assertEqual(run.run_label(run.parse_args(["--engine", "becda", "--run-id", "r7"])),
                         "wp62-becda-r7")
        for bad in ("a/b", "x" * 40):  # refused before any ledger is touched
            with self.assertRaises(ValueError):
                run.parse_args(["--engine", "becda", "--run-id", bad])

    def test_two_becda_runs_do_not_share_memory(self):
        from experiments.exp03_v6_0_lossless import run
        from test_v6_0_core import MockBecda
        server = ThreadingHTTPServer(("127.0.0.1", 0), MockBecda)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        MockBecda.memory.clear()
        raw = f"<{DEV}.1>o8a.okam\n<{VAL}.1>o8a\n".encode()
        kept = [("Development" if r.page == DEV else "Validation", r) for r in parse(raw)]
        analysed = run.analyse(kept, Matcher({"os", "ok"}))
        tenants, sizes = [], []
        for _ in range(2):
            args = run.parse_args(["--engine", "becda", "--becda-url",
                                   f"http://127.0.0.1:{server.server_address[1]}"])
            with tempfile.TemporaryDirectory() as d, \
                    mock.patch.dict("os.environ", {args.becda_key_env: MockBecda.key}):
                t = run.record(args, analysed, HoldoutGuard, Path(d))["v5-legacy"]["tenant"]
            tenants.append(t)
            sizes.append(sum(sum(c.values()) for c in MockBecda.memory[t].values()))
        self.assertNotEqual(*tenants)
        self.assertEqual(sizes, [2, 2])


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = json.loads((OUT / "metrics.json").read_text("utf8"))
        cls.p = json.loads((OUT / "lexicon_profile.json").read_text("utf8"))

    def test_holdout_closed(self):
        self.assertEqual(self.m["holdout_access"], [])
        self.assertEqual(self.m["holdout_records_excluded"], 962)
        self.assertEqual(self.m["records"], {"Development": 2838, "Validation": 686})
        for p in self.m["profiles"].values():
            self.assertEqual(p["ledger"]["holdout_access"], [])
            self.assertEqual(p["ledger"]["status"], "complete")
            self.assertTrue(p["ledger"]["replay_identical"])

    def test_lossless_and_complete_accounting(self):
        for pid, p in self.m["profiles"].items():
            for g, t in p["groups"].items():
                self.assertEqual(t["undeclared_chars_lost"], 0, (pid, g))
                self.assertEqual(t["empty_sequences"], 0, (pid, g))
                self.assertEqual(sum(t["root_length"].values()), t["tokens"], (pid, g))
            a = p["groups"]
            self.assertEqual(a["Development/all"]["tokens"] + a["Validation/all"]["tokens"],
                             a["all/all"]["tokens"])
            self.assertEqual(sum(a[f"all/{x}"]["tokens"] for x in "LPU" if f"all/{x}" in a),
                             a["all/all"]["tokens"])
        self.assertEqual(self.m["profiles"]["neutral-identity"]["groups"]["all/all"]
                         ["tokens_matched"], 0)

    def test_lexicon_balance(self):
        ref = self.p["v5_2_reference"]
        self.assertEqual((ref["a_e"], ref["keys"], ref["share"]), (1132, 1426, 0.793829))
        self.assertLess(self.p["a_e_share"]["share"], 0.30)
        self.assertGreaterEqual(len(self.p["initial_az"]), 20)
        self.assertEqual(sum(self.p["initial_az"].values()), self.p["entries"])
        self.assertEqual(sum(self.p["root_length"].values()), self.p["entries"])
        self.assertEqual(self.m["lexicon"]["sha256"], self.p["lexicon_sha256"])
        ata = self.p["sources"][lex.ATA]
        self.assertEqual((ata["words"], ata["in_clean_lexicon"]), (33, False))
        s = self.p["sources"][lex.STARLING]
        self.assertEqual(s["v5_2_ambiguous_rows"], 530)
        self.assertGreater(s["v5_2_ambiguous_rows_recovered"], 0)

    def test_local_ledgers_replay(self):
        for pid, p in self.m["profiles"].items():
            path = OUT / p["ledger"]["ledger"]
            if not path.exists():
                self.skipTest("local ledgers absent (YELLOW data stays local)")
            doc, _ = verify(path)
            self.assertEqual(doc["sha256"], p["ledger"]["ledger_sha256"])
            self.assertEqual(replay_metrics(path)["tenants"][p["ledger"]["tenant"]],
                             p["ledger"]["decisions"])

    def test_ledgers_not_public(self):
        try:
            tracked = subprocess.run(["git", "ls-files", "-co", "--exclude-standard",
                                      "results/v6_0_lossless", "data/dictionaries"], cwd=ROOT,
                                     capture_output=True, text=True, check=True).stdout.split()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git unavailable")
        self.assertFalse([f for f in tracked if f.endswith(".jsonl")])
        self.assertNotIn("data/dictionaries/clean_az_v6.json", tracked)
        self.assertEqual(sum(f.endswith(".manifest.json") for f in tracked), 4)


if __name__ == "__main__":
    unittest.main()
