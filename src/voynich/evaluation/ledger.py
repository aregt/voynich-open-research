"""JSONL Evidence Ledger with SHA-256 manifest and Record-Replay.

RecordingEngine wraps any DecisionEngine. Every call is checked by the
HoldoutGuard, then written as one canonical JSON line with a hash chain.
ReplayEngine answers the same call sequence from the ledger alone, so a
reviewer without BECDA access can recompute every metric byte for byte.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from voynich.evaluation.engine import ABSTAIN, FIXED_DATE, Decision, canonical, fixed_date

GENESIS = "0" * 64
SCHEMA = "voynich-evidence-ledger/1"


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf8")).hexdigest()


class LedgerError(ValueError):
    pass


class ReplayMismatch(LedgerError):
    pass


def manifest_path(path):
    path = Path(path)
    return path.with_name(path.name + ".manifest.json")


class EvidenceLedger:
    """Append-only, hash-chained JSONL. Fail-closed: never overwrites a ledger.

    Use as a context manager. On an exception the file handle is closed and the
    ledger is sealed with an explicit ``abort`` entry and status "aborted", so a
    partial run can never pass as a complete one.
    """

    def __init__(self, path, run):
        self.path, self.run = Path(path), dict(run)
        self.head, self.seq, self.status = GENESIS, 0, "open"
        if manifest_path(self.path).exists():
            raise FileExistsError(f"Ledger manifest already exists: {manifest_path(self.path).name}")
        self.file = self.path.open("x", encoding="utf8", newline="\n")  # "x": no overwrite

    def __enter__(self):
        return self

    def __exit__(self, kind, exc, tb):
        if not self.file.closed:
            self.close() if kind is None else self.abort(exc)
        return False

    def append(self, op, tenant, request, response):
        if self.file.closed:
            raise LedgerError("Ledger is sealed")
        entry = dict(seq=self.seq, op=op, tenant=tenant, request=request,
                     request_sha256=sha(dumps(request)), response=response, prev=self.head)
        line = dumps(entry)
        self.file.write(line + "\n")
        self.head, self.seq = sha(line), self.seq + 1

    def abort(self, exc):
        """Record why the run stopped, then seal the ledger as partial."""
        self.append("abort", None, {}, failure(exc))
        return self._seal("aborted")

    def close(self):
        return self._seal("complete")

    def _seal(self, status):
        self.file.close()
        self.status = status
        data = self.path.read_bytes()
        doc = dict(schema=SCHEMA, ledger=self.path.name, sha256=sha(data), entries=self.seq,
                   head=self.head, status=status, run=self.run)
        with manifest_path(self.path).open("x", encoding="utf8", newline="\n") as f:
            f.write(dumps(doc) + "\n")
        return doc


def failure(exc):
    return dict(error=type(exc).__name__, message=str(exc)[:500])


def verify(path, allow_partial=False):
    """Check file hash, entry count and hash chain. Return parsed entries.

    An aborted (partial) ledger is refused unless allow_partial is set."""
    path = Path(path)
    doc = json.loads(manifest_path(path).read_text("utf8"))
    data = path.read_bytes()
    if doc.get("schema") != SCHEMA or sha(data) != doc["sha256"]:
        raise LedgerError("Ledger bytes do not match manifest")
    if doc.get("status") != "complete" and not allow_partial:
        raise LedgerError(f"Ledger status is {doc.get('status')!r}, not 'complete'")
    entries, head = [], GENESIS
    for i, line in enumerate(data.decode("utf8").splitlines()):
        e = json.loads(line)
        if e["seq"] != i or e["prev"] != head or e["request_sha256"] != sha(dumps(e["request"])):
            raise LedgerError(f"Broken chain at entry {i}")
        if dumps(e) != line:
            raise LedgerError(f"Non-canonical entry {i}")
        head = sha(line)
        entries.append(e)
    if len(entries) != doc["entries"] or head != doc["head"]:
        raise LedgerError("Entry count or head mismatch")
    return doc, entries


class RecordingEngine:
    """Wrap an engine. Guard, canonical order and fixed date are mandatory.

    Use as a context manager: an exception seals the ledger as "aborted".
    A failing engine call is written as an ``error`` entry before it is re-raised.
    """

    def __init__(self, engine, ledger_path, guard, run, date=FIXED_DATE):
        if guard is None:
            raise ValueError("A HoldoutGuard is mandatory")
        self.engine, self.guard, self.date = engine, guard, fixed_date(date)
        self.name = f"recording:{engine.name}"
        self.families = {}
        run = dict(run, date=self.date, order="(folio_id, line_id, token_idx)",
                   engine=engine.manifest(), guard=guard.manifest())
        self.ledger = EvidenceLedger(ledger_path, run)

    def __enter__(self):
        return self

    def __exit__(self, kind, exc, tb):
        if not self.ledger.file.closed:
            if kind is None:
                self.close()
            else:
                self.ledger.run["holdout_access"] = list(self.guard.log)
                self.ledger.abort(exc)
        return False

    def manifest(self):
        return self.ledger.run

    def _tenant(self, tenant, family):
        if self.families.setdefault(tenant, family) != family:
            raise ValueError(f"Tenant {tenant} reused across families")

    def _call(self, op, tenant, request, call):
        try:
            return call()
        except Exception as exc:
            self.ledger.append("error", tenant, dict(op=op, request_sha256=sha(dumps(request))),
                               failure(exc))
            raise

    def health(self):
        res = self._call("health", None, {}, self.engine.health)
        self.ledger.append("health", None, {}, res)
        return res

    def status(self, tenant):
        res = self._call("status", tenant, {}, lambda: self.engine.status(tenant))
        self.ledger.append("status", tenant, {}, res)
        return res

    def learn(self, tenant, examples, date=None, family="default"):
        if date is not None and fixed_date(date) != self.date:
            raise ValueError(f"date {date} differs from the run constant {self.date}")
        self._tenant(tenant, family)
        examples = canonical(examples)
        self.guard.check(e.folio_id for e in examples)
        request = dict(family=family, date=self.date, examples=[e.as_dict() for e in examples])
        res = self._call("learn", tenant, request,
                         lambda: self.engine.learn(tenant, examples, date=self.date))
        self.ledger.append("learn", tenant, request, res)
        return res

    def predict(self, tenant, examples, family="default"):
        self._tenant(tenant, family)
        examples = canonical(examples)
        self.guard.check(e.folio_id for e in examples)
        request = dict(family=family, examples=[e.as_dict() for e in examples])

        def call():
            res = self.engine.predict(tenant, examples)
            if [d.record_id for d in res] != [e.record_id for e in examples]:
                raise LedgerError("Engine changed record order")
            return res

        res = self._call("predict", tenant, request, call)
        self.ledger.append("predict", tenant, request, [d.as_dict() for d in res])
        return res

    def close(self):
        self.ledger.run["holdout_access"] = list(self.guard.log)
        return self.ledger.close()


class RecordedFailure(LedgerError):
    """Replay reached a call that failed during recording."""


class ReplayEngine:
    """Serve recorded responses. Any deviation in call sequence is an error.

    Implements the DecisionEngine protocol, including learn(tenant, examples, date)."""
    name = "replay"

    def __init__(self, path):
        self.doc, self.entries = verify(path)
        self.pos = 0

    def manifest(self):
        return self.doc["run"]

    def _next(self, op, tenant, request):
        if self.pos >= len(self.entries):
            raise ReplayMismatch("Ledger exhausted")
        e = self.entries[self.pos]
        digest = sha(dumps(request))
        if e["op"] == "error" and (e["request"]["op"], e["tenant"],
                                   e["request"]["request_sha256"]) == (op, tenant, digest):
            self.pos += 1
            raise RecordedFailure(f"Call {self.pos - 1} failed when recorded: {e['response']}")
        if (e["op"], e["tenant"], e["request_sha256"]) != (op, tenant, digest):
            raise ReplayMismatch(f"Call {self.pos} differs from ledger ({e['op']})")
        self.pos += 1
        return e["response"]

    def health(self):
        return self._next("health", None, {})

    def status(self, tenant):
        return self._next("status", tenant, {})

    def learn(self, tenant, examples, date=None, family="default"):
        recorded = self.doc["run"]["date"]
        if date is not None and fixed_date(date) != recorded:
            raise ReplayMismatch(f"date {date} differs from the recorded {recorded}")
        examples = canonical(examples)
        return self._next("learn", tenant, dict(family=family, date=recorded,
                          examples=[e.as_dict() for e in examples]))

    def predict(self, tenant, examples, family="default"):
        examples = canonical(examples)
        res = self._next("predict", tenant, dict(family=family,
                         examples=[e.as_dict() for e in examples]))
        return [Decision.from_dict(d) for d in res]


def metrics(entries):
    """Recompute decision and abstention accounting from ledger entries only.

    Abstentions (ABSTAIN routes, including rule_human_review and rule_reject)
    are counted explicitly. They are never scored as right or wrong."""
    out = {}
    call_errors = Counter()
    for e in entries:
        if e["op"] not in ("predict", "error"):
            continue
        if e["op"] == "error":
            call_errors[e["request"]["op"]] += 1
            if e["tenant"] is None:  # e.g. health, outside tenant accounting
                continue
        m = out.setdefault(e["tenant"], Counter(dict.fromkeys(
            ("records", "errors", "auto_approved", "audit", "abstained", "scored", "correct"), 0)))
        if e["op"] == "error":
            # A failed call is one error. Its batch size is unknown.
            m["errors"] += 1
            m["call_errors"] += 1
            continue
        gold = {x["record_id"]: x.get("code") for x in e["request"]["examples"]}
        for d in e["response"]:
            m["records"] += 1
            if d["error"] is not None:
                m["errors"] += 1
                continue
            m[f"route:{d['route']}"] += 1
            m["auto_approved"] += d["auto_approved"]
            m["audit"] += d["audit"]
            if d["route"] in ABSTAIN:
                m["abstained"] += 1
            elif gold.get(d["record_id"]) is not None:
                m["scored"] += 1
                m["correct"] += d["code"] == gold[d["record_id"]]
    result = {}
    for tenant, m in sorted(out.items()):
        r = dict(sorted(m.items()))
        r["abstention_rate"] = round(m["abstained"] / m["records"], 8) if m["records"] else 0.0
        r["accuracy_on_scored"] = round(m["correct"] / m["scored"], 8) if m["scored"] else None
        result[tenant] = r
    if call_errors:
        payload = dict(tenants=result, call_errors=dict(sorted(call_errors.items())))
        return dict(payload, sha256=sha(dumps(payload)))
    return dict(tenants=result, sha256=sha(dumps(result)))


def replay_metrics(path, allow_partial=False):
    _, entries = verify(path, allow_partial=allow_partial)
    return metrics(entries)
