"""WP-6.1: lossless engine, HoldoutGuard, BECDA /v2 adapter on a local mock,
Evidence Ledger Record-Replay. No private corpus and no BECDA access needed."""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from collections import defaultdict, Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from math import prod
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]
from voynich.alphabets.lossless import (ARDIC_ORIGINAL, NEUTRAL, PROFILES, ROTATED, V5_LEGACY,
                                        LossError, Profile, check, segment)
from voynich.evaluation.becda import MIB, BecdaHttpV2Engine, NeuralLayerError, split_batches
from voynich.evaluation.engine import (DecisionEngine, Example, NullReferenceEngine, canonical,
                                       fixed_date, tenant_id)
from voynich.evaluation.holdout import HoldoutAccessError, HoldoutGuard, HoldoutOverride
from voynich.evaluation.ledger import (LedgerError, RecordingEngine, ReplayEngine,
                                       ReplayMismatch, replay_metrics, verify)
from voynich.phonetics.candidates import analyze, corpus, summarize
from voynich.transcription.schema import parse

DEV, HOLD = "1r", "79r"  # Development group 1-8, Prospective Hold-out group 79-80
UNSEEN = [Example(DEV, 999, 1, {"first": "zz"}, code="A")]
FLAG = "VY_TEST_SEMANTIC_FLAG"  # neutral test name; no service-internal name in public code


class Lossless(unittest.TestCase):
    words = ["ccc", "o8a", "4oh9", "1c,7", "C=e-h", "Ωé", "s", "9", "2k7r1"]

    def test_zero_loss_every_profile(self):
        for p in PROFILES.values():
            for w in self.words:
                segs = segment(w, p)
                self.assertEqual("".join(s.glyph for s in segs), w)
                self.assertTrue(segs)
                for s in segs:
                    self.assertEqual(s.mapped, s.glyph in p.rules)
                    if not s.mapped:
                        self.assertEqual(s.options, (f"UNMAPPED({s.glyph})",))

    def test_v5_empty_collapse_is_gone(self):
        # V5 dropped c, e, h and C silently; "ccc" became an empty sequence.
        a = analyze("ccc", V5_LEGACY)
        c = a["candidates"]
        self.assertEqual(c["top_k"][0]["text"], "UNMAPPED(c)" * 3)
        self.assertEqual((c["total_paths"], c["coverage"], c["unmapped_ratio"]), (1, 0.0, 1.0))
        self.assertEqual(c["unmapped"], ["c", "c", "c"])

    def test_candidates_and_freedom(self):
        a = analyze("o8a1", V5_LEGACY, k=5)
        c = a["candidates"]
        self.assertEqual(c["total_paths"], 2 * 2 * 2 * 3)
        self.assertEqual(c["distinct_candidates"], 24)
        self.assertEqual([x["text"] for x in c["top_k"]],
                         ["osab", "osabi", "osav", "oseb", "osebi"])
        self.assertEqual(c["top_k"][1]["choice"], [0, 0, 0, 1])
        self.assertEqual((c["glyphs"], c["mapped_glyphs"], c["coverage"]), (4, 4, 1.0))
        self.assertEqual(a["profile"]["sha256"], V5_LEGACY.sha256)
        self.assertEqual(a["raw"]["glyphs"], list("o8a1"))
        self.assertEqual(analyze("o8a1", V5_LEGACY, k=5), a)  # deterministic

    def test_mixed_word(self):
        c = analyze("4oh9", ARDIC_ORIGINAL, k=100)["candidates"]
        self.assertEqual(c["total_paths"], 4)
        self.assertEqual(c["unmapped_glyphs"], 1)
        self.assertEqual(c["top_k"][0]["text"], "doUNMAPPED(h)u")
        self.assertEqual(c["unmapped_ratio"], 0.25)

    def test_profiles(self):
        self.assertNotIn("d", ARDIC_ORIGINAL.rules)            # project alias excluded
        self.assertEqual(ARDIC_ORIGINAL.rules["2"], ("eki",))   # no truncation
        self.assertEqual(V5_LEGACY.rules["2"], ("k", "ki"))
        self.assertEqual(len({p.sha256 for p in PROFILES.values()}), 4)
        self.assertEqual(sorted(map(len, ROTATED.rules.values())),
                         sorted(map(len, V5_LEGACY.rules.values())))
        self.assertTrue(all(len(v) == 1 for v in NEUTRAL.rules.values()))
        self.assertTrue(all(V5_LEGACY.origins[s] and ARDIC_ORIGINAL.origins.get(s, "x")
                            for s in V5_LEGACY.rules))
        with self.assertRaises(ValueError):
            Profile("x", "1", "", {"a": ("UNMAPPED(a)",)})
        with self.assertRaises(LossError):
            check("ab", [])

    def test_multichar_longest_match(self):
        p = Profile("t", "1", "", {"ch": ("x",), "c": ("y",)})
        self.assertEqual([s.glyph for s in segment("chcz", p)], ["ch", "c", "z"])

    def test_corpus_accounting(self):
        raw = "<1r.1>ccc.o8a,4oh\n<1r.2>9.Ωé\n<79r.1>1\n".encode()
        items = list(corpus(parse(raw), V5_LEGACY, k=3))
        self.assertEqual([(i["raw"]["folio_id"], i["raw"]["line_id"], i["raw"]["token_idx"])
                          for i in items], [("1r", 1, 1), ("1r", 1, 2), ("1r", 2, 1),
                                            ("1r", 2, 2), ("79r", 3, 1)])
        s = summarize(items)
        self.assertEqual((s["undeclared_chars_lost"], s["empty_sequences"]), (0, 0))
        self.assertEqual(s["token_chars"], 3 + 7 + 1 + 2 + 1)
        self.assertEqual(s["unmapped_chars"], 3 + 2 + 2)  # ccc ; ',' 'h' ; Ω é


class Holdout(unittest.TestCase):
    def test_guard(self):
        g = HoldoutGuard()
        self.assertEqual(len(g.holdout_groups), 11)
        g.check([DEV, "rose", "67v2"])
        for pages in ([HOLD], [DEV, "104v"], ["nowhere"]):
            with self.assertRaises(HoldoutAccessError):
                g.check(pages)
        o = HoldoutOverride("evaluator", "V10 frozen protocol", "Gate 10")
        g2 = HoldoutGuard(override=o)
        g2.check([HOLD])
        self.assertEqual(g2.log[0]["pages"], [HOLD])
        with self.assertRaises(ValueError):
            HoldoutOverride("x", " ", "y")

    def test_override_is_logged_in_ledger(self):
        o = HoldoutOverride("evaluator", "V10 frozen protocol", "Gate 10")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "l.jsonl"
            rec = RecordingEngine(NullReferenceEngine(), path, HoldoutGuard(override=o), {})
            rec.learn(tenant_id("tr", "v10"), [Example(HOLD, 1, 1, {"g": "o"}, "A")])
            doc = rec.close()
            self.assertEqual(doc["run"]["guard"]["override"]["authorization"], "Gate 10")
            self.assertEqual(verify(path)[0]["run"]["holdout_access"][0]["pages"], [HOLD])

    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "split.csv"
            p.write_bytes((ROOT / "data/manifests/split_locked.csv").read_bytes() + b"\n")
            with self.assertRaises(HoldoutAccessError):
                HoldoutGuard(p)

    def test_recording_blocks_before_engine(self):
        class Spy(NullReferenceEngine):
            calls = 0

            def learn(self, *a, **k):
                Spy.calls += 1
                return super().learn(*a, **k)

        with tempfile.TemporaryDirectory() as d:
            rec = RecordingEngine(Spy(), Path(d) / "l.jsonl", HoldoutGuard(), dict(run="t"))
            with self.assertRaises(HoldoutAccessError):
                rec.learn(tenant_id("tr", "t"), [Example(HOLD, 1, 1, {"g": "o"}, "A")])
            self.assertEqual(Spy.calls, 0)
            rec.close()
            with self.assertRaises(ValueError):
                RecordingEngine(Spy(), Path(d) / "m.jsonl", None, {})


class MockBecda(BaseHTTPRequestHandler):
    """Local stand-in for the public /v2 contract. Majority-code memory."""
    key = "test-key"
    memory = defaultdict(lambda: defaultdict(Counter))
    log = []
    busy_once = set()

    def log_message(self, *a):
        pass

    def reply(self, status, body, headers=()):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def error(self, status, code):
        self.reply(status, {"error": {"code": code, "message": code}})

    def auth(self):
        if self.headers.get("Authorization") != f"Bearer {self.key}":
            self.error(401, "unauthorized")
            return False
        return True

    def do_GET(self):
        if self.path == "/v2/health":
            return self.reply(200, {"status": "ok", "tenant_count": len(self.memory)})
        parts = self.path.split("/")
        if not self.auth():
            return
        if len(parts) == 5 and parts[4] == "status":
            t = parts[3]
            n = sum(sum(c.values()) for c in self.memory[t].values())
            return self.reply(200, {"tenant_id": t, "observations": n, "text_observations": 0,
                                    "cold_start": n < 3, "alarm": False, "closed_codes": []})
        self.error(404, "not_found")

    def do_POST(self):
        if not self.auth():
            return
        if self.headers.get("Content-Type") != "application/json":
            return self.error(415, "unsupported_media_type")
        size = int(self.headers["Content-Length"])
        body = self.rfile.read(size)
        if size >= MIB:
            return self.error(413, "body_too_large")
        records = json.loads(body)["records"]
        if len(records) > 1000:
            return self.error(413, "too_many_records")
        _, _, _, tenant, op = self.path.split("/")
        if op in self.busy_once:
            self.busy_once.discard(op)
            return self.reply(503, {"error": {"code": "server_busy", "message": "busy"}},
                              [("Retry-After", "0")])
        self.log.append(dict(op=op, size=size, n=len(records),
                             idem=self.headers.get("Idempotency-Key"),
                             ids=[r.get("item_id") for r in records],
                             dates={r.get("date") for r in records}))
        mem = self.memory[tenant]
        results = []
        for r in records:
            sig = json.dumps(r.get("fields"), sort_keys=True)
            if op == "learn-batch":
                if "code" not in r:
                    results.append({"index": len(results),
                                    "error": {"code": "invalid_record", "message": "code"}})
                    continue
                mem[sig][r["code"]] += 1
                results.append({"status": "learned"})
            elif op == "predict-batch":
                c = mem.get(sig)
                if not c:
                    results.append(dict(tenant_id=tenant, code=None, confidence=0.0,
                                        auto_approved=False, route="no_suggestion",
                                        reason="No matching history.", audit=False,
                                        alarm=False, code_change_notice=False, cold_start=True))
                    continue
                code, n = max(c.items(), key=lambda kv: kv[1])
                conf = round(n / sum(c.values()), 6)
                results.append(dict(tenant_id=tenant, code=code, confidence=conf,
                                    auto_approved=conf >= .9, audit=False, alarm=False,
                                    route="confident" if conf >= .9 else "ask_human",
                                    reason=f"{n} agree.", code_change_notice=False,
                                    cold_start=False))
            else:
                return self.error(404, "not_found")
        self.reply(200, {"processed": len(records),
                         "succeeded": sum("error" not in x for x in results), "results": results})


def examples(n, folio=DEV, text=None):
    # Deliberately non-canonical input order; adapters must sort.
    out = [Example(folio, 1 + i // 7, 1 + i % 7, {"first": "o8a"[i % 3], "len": i % 4},
                   code="ABC"[(i % 3 + (i % 11 == 0)) % 3], text=text) for i in range(n)]
    return out[::-1]


class Becda(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), MockBecda)
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        MockBecda.memory.clear()
        MockBecda.log.clear()

    def engine(self, **kw):
        return BecdaHttpV2Engine(self.url, api_key=MockBecda.key, **kw)

    def test_protocol_and_health(self):
        e = self.engine()
        self.assertIsInstance(e, DecisionEngine)
        self.assertIsInstance(NullReferenceEngine(), DecisionEngine)
        self.assertEqual(e.health()["status"], "ok")
        m = e.manifest()
        self.assertEqual(m["semantic_expected"], "0")
        self.assertFalse(m["neural_allowed"])
        self.assertFalse(m["semantic_flag_checked"])
        with mock.patch.dict(os.environ, {FLAG: "0"}):
            self.assertTrue(self.engine(semantic_env=FLAG).manifest()["semantic_flag_checked"])
        self.assertTrue(self.engine(allow_semantic=True).manifest()["neural_allowed"])
        self.assertNotIn("neural", m)  # no fixed neural=False claim

    def test_batches_canonical_and_fixed_date(self):
        e = self.engine()
        t = tenant_id("tr-hist", "b1")
        res = e.learn(t, examples(2500))
        self.assertEqual((res["processed"], res["succeeded"], res["batches"]), (2500, 2500, 3))
        self.assertEqual([x["n"] for x in MockBecda.log], [1000, 1000, 500])
        ids = [i for x in MockBecda.log for i in x["ids"]]
        self.assertEqual(ids, [x.record_id for x in canonical(examples(2500))])
        self.assertTrue(all(x["dates"] == {20260101} and len(x["idem"]) == 64
                            for x in MockBecda.log))
        self.assertEqual(e.status(t)["observations"], 2500)

    def test_byte_limit(self):
        e = self.engine()
        e.learn(tenant_id("tr-hist", "big"), examples(2500, text="x" * 1200))
        self.assertGreater(len(MockBecda.log), 3)
        self.assertTrue(all(x["size"] < MIB and x["n"] <= 1000 for x in MockBecda.log))
        self.assertEqual(sum(x["n"] for x in MockBecda.log), 2500)
        with self.assertRaises(ValueError):
            list(split_batches([{"text": "x" * MIB}]))
        with self.assertRaises(ValueError):
            self.engine(batch_records=100)

    def test_predict_fields_and_retry(self):
        e = self.engine()
        t = tenant_id("tr-hist", "p")
        e.learn(t, examples(300))
        MockBecda.busy_once.add("predict-batch")
        out = e.predict(t, examples(300) + [Example(DEV, 999, 1, {"first": "zz"})])
        self.assertEqual(len(out), 301)
        self.assertEqual(out[-1].route, "no_suggestion")
        self.assertTrue(out[-1].abstained)
        for d in out:
            for k in ("code", "confidence", "auto_approved", "route", "reason", "audit"):
                self.assertIn(k, d.raw)
        self.assertEqual(Counter(d.route for d in out)["confident"] +
                         Counter(d.route for d in out)["ask_human"], 300)

    def test_neural_guard(self):
        os.environ[FLAG] = "1"
        try:
            with self.assertRaises(NeuralLayerError):
                self.engine(semantic_env=FLAG)
            self.engine()  # no flag configured: nothing to check locally
            self.assertTrue(self.engine(semantic_env=FLAG, allow_semantic=True)
                            .manifest()["neural_allowed"])
        finally:
            del os.environ[FLAG]
        with self.assertRaises(NeuralLayerError):
            self.engine()._decision("r", dict(code="A", confidence=1, auto_approved=True,
                                              route="confident", reason="", audit=False,
                                              suggestions=[{"code": "A", "rank": 1,
                                                            "source": "semantic"}]))

    def test_unset_semantic_flag_is_not_checked(self):
        with mock.patch.dict(os.environ):
            os.environ.pop(FLAG, None)
            with self.assertRaises(NeuralLayerError):
                self.engine(semantic_env=FLAG)
            m = self.engine(semantic_env=FLAG, allow_semantic=True).manifest()
            self.assertFalse(m["semantic_flag_checked"])
        with mock.patch.dict(os.environ, {FLAG: "1"}):
            m = self.engine(semantic_env=FLAG, allow_semantic=True).manifest()
            self.assertFalse(m["semantic_flag_checked"])

    def run_session(self, engine, path, tenant):
        rec = RecordingEngine(engine, path, HoldoutGuard(), dict(run="wp61-test"))
        rec.health()
        rec.learn(tenant, examples(1400)[200:], family="tr-hist")
        out = rec.predict(tenant, examples(1400)[:200] + UNSEEN, family="tr-hist")
        rec.status(tenant)
        rec.close()
        return out

    def replay_session(self, path, tenant):
        r = ReplayEngine(path)
        r.health()
        r.learn(tenant, examples(1400)[200:], family="tr-hist")
        out = r.predict(tenant, examples(1400)[:200] + UNSEEN, family="tr-hist")
        r.status(tenant)
        return out

    def test_record_replay(self):
        t = tenant_id("tr-hist", "rr")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "ledger.jsonl"
            live = self.run_session(self.engine(), path, t)
            live_metrics = replay_metrics(path)
            self.server.shutdown()  # BECDA offline from here on
            self.server.server_close()
            try:
                replayed = self.replay_session(path, t)
                self.assertEqual([x.as_dict() for x in replayed], [x.as_dict() for x in live])
                again = replay_metrics(path)
                self.assertEqual(again, live_metrics)
                m = again["tenants"][t]
                self.assertEqual(m["records"], 201)
                self.assertEqual(m["route:no_suggestion"], 1)
                self.assertEqual(m["abstained"] + m["scored"], 201)
                self.assertEqual(m["abstention_rate"], round(m["abstained"] / 201, 8))
                doc, entries = verify(path)
                self.assertEqual([e["op"] for e in entries],
                                 ["health", "learn", "predict", "status"])
                self.assertEqual(doc["run"]["engine"]["engine"], "becda-http-v2")
                self.assertEqual(doc["run"]["date"], 20260101)
                with self.assertRaises(ReplayMismatch):
                    ReplayEngine(path).learn(t, examples(10))
                data = path.read_bytes()
                path.write_bytes(data.replace(b'"code":"A"', b'"code":"B"', 1))
                with self.assertRaises(LedgerError):
                    verify(path)
            finally:
                self.__class__.setUpClass()

    def test_null_engine_byte_determinism(self):
        t = tenant_id("control-rot", "det")
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.jsonl", Path(d) / "b.jsonl"
            self.run_session(NullReferenceEngine(), a, t)
            rec = RecordingEngine(NullReferenceEngine(), b, HoldoutGuard(), dict(run="wp61-test"))
            rec.health()
            rec.learn(t, list(reversed(examples(1400)[200:])), family="tr-hist")
            rec.predict(t, UNSEEN + sorted(examples(1400)[:200], key=lambda e: e.token_idx),
                        family="tr-hist")
            rec.status(t)
            rec.close()
            self.assertEqual(a.read_bytes(), b.read_bytes())
            self.assertEqual(replay_metrics(a), replay_metrics(b))
            rec2 = RecordingEngine(NullReferenceEngine(), Path(d) / "c.jsonl", HoldoutGuard(), {})
            rec2.learn(t, examples(3), family="tr-hist")
            with self.assertRaises(ValueError):
                rec2.learn(t, examples(3), family="latin")
            rec2.close()

    def test_rules(self):
        with self.assertRaises(ValueError):
            fixed_date("2026-01-01")
        with self.assertRaises(ValueError):
            tenant_id("bad/family", "x")
        with self.assertRaises(ValueError):
            canonical([Example(DEV, 1, 1, {}), Example(DEV, 1, 1, {})])


# Public patterns only: local paths and secrets by shape. Project-private terms
# are never listed here. A developer may keep them in an untracked file (one
# literal per line) and name it in PRIVATE_TERMS_ENV.
PRIVATE_TERMS_ENV = "VOYNICH_PRIVATE_TERMS"
PUBLIC_PATTERNS = (
    rb"[a-z]:[\\/]+users[\\/]+[\w.-]",          # Windows profile path
    rb"(?<![\w.])/(?:home|users)/[\w.-]+/",     # POSIX home path
    rb"workspace[\\/]+\w",                       # local research folder
    rb"bearer\s+[a-z0-9._~+/-]{16,}",           # literal bearer token
    rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
)


def banned_patterns():
    parts = list(PUBLIC_PATTERNS)
    path = os.environ.get(PRIVATE_TERMS_ENV)
    if path:  # a named but unreadable file is an error, never a silent pass
        terms = [t.strip() for t in Path(path).read_text("utf8").splitlines()]
        parts += [re.escape(t.encode("utf8")) for t in terms if t and not t.startswith("#")]
    return re.compile(b"|".join(parts), re.IGNORECASE)


class Hygiene(unittest.TestCase):
    def test_public_patterns(self):
        sep = chr(92)
        leaks = ["C:" + sep + "Users" + sep + "alice" + sep + "x", "/ho" + "me/alice/x",
                 "work" + "space/notes/x.md", "Authorization: Bear" + "er abcdefghijklmnop123",
                 "-----BEGIN RSA PRIVATE " + "KEY-----"]
        for text in leaks:
            self.assertIsNotNone(banned_patterns().search(text.encode()), text)
        for text in ('f"Bearer {self.key}"', "/work" + "space/\n", "results/home/x"):
            self.assertIsNone(banned_patterns().search(text.encode()), text)

    def test_private_terms_come_from_an_untracked_file(self):
        with tempfile.TemporaryDirectory() as d:
            terms = Path(d) / "terms.txt"
            terms.write_text("# comment\nzz-private.term\n\n", "utf8")
            with mock.patch.dict(os.environ, {PRIVATE_TERMS_ENV: str(terms)}):
                self.assertIsNotNone(banned_patterns().search(b"x ZZ-Private.Term y"))
                self.assertIsNone(banned_patterns().search(b"zz-privateXterm # comment"))
            with mock.patch.dict(os.environ, {PRIVATE_TERMS_ENV: str(terms) + ".missing"}):
                with self.assertRaises(OSError):
                    banned_patterns()

    def test_public_tree(self):
        try:
            files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT,
                                   capture_output=True, text=True, check=True).stdout.split("\n")
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git unavailable")
        banned = banned_patterns()
        for name in filter(None, files):
            p = ROOT / name
            if not p.is_file():
                continue
            self.assertLess(p.stat().st_size, 5 * MIB, name)
            found = banned.search(p.read_bytes())
            self.assertIsNone(found, f"{name}: match at byte {found and found.start()}")


if __name__ == "__main__":
    unittest.main()
