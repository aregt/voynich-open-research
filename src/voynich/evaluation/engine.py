"""Open DecisionEngine protocol and the open-source NullReferenceEngine.

Any engine (open reference, BECDA over HTTP /v2, or a replayed ledger) exposes
the same five calls. Learning order is canonical: (folio_id, line_id,
token_idx). The record date is a fixed run constant, never the wall clock.
"""
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

FIXED_DATE = 20260101
ROUTES = ("confident", "known_pattern", "ask_human", "no_suggestion",
          "rule_override", "rule_human_review", "rule_reject")
# Explicit abstentions: never scored as a prediction, never dropped.
ABSTAIN = ("ask_human", "no_suggestion", "rule_human_review", "rule_reject")
TENANT = re.compile(r"[A-Za-z0-9_-]{1,64}")


def tenant_id(family, run):
    """One isolated tenant per language/hypothesis family and run."""
    tid = f"vy6-{family}-{run}"
    if not TENANT.fullmatch(tid):
        raise ValueError(f"Invalid tenant id {tid!r}")
    return tid


def fixed_date(value=FIXED_DATE):
    """Accept only an explicit YYYYMMDD integer constant."""
    if not isinstance(value, int) or isinstance(value, bool) or not 19000101 <= value <= 29991231:
        raise ValueError("date must be a fixed YYYYMMDD integer")
    return value


@dataclass(frozen=True)
class Example:
    folio_id: str
    line_id: int
    token_idx: int
    fields: dict
    code: str | None = None
    text: str | None = None

    @property
    def sort_key(self):
        return self.folio_id, self.line_id, self.token_idx

    @property
    def record_id(self):
        return f"{self.folio_id}:{self.line_id}:{self.token_idx}"

    def as_dict(self):
        d = dict(record_id=self.record_id, folio_id=self.folio_id, line_id=self.line_id,
                 token_idx=self.token_idx, fields=dict(sorted(self.fields.items())))
        if self.code is not None:
            d["code"] = self.code
        if self.text is not None:
            d["text"] = self.text
        return d


def canonical(examples):
    """Sort by canonical key and refuse duplicate keys."""
    out = sorted(examples, key=lambda e: e.sort_key)
    for a, b in zip(out, out[1:]):
        if a.sort_key == b.sort_key:
            raise ValueError(f"Duplicate canonical key {a.record_id}")
    return out


@dataclass(frozen=True)
class Decision:
    record_id: str
    code: str | None
    confidence: float
    auto_approved: bool
    route: str
    reason: str
    audit: bool
    raw: dict = field(default_factory=dict)
    error: dict | None = None

    @property
    def abstained(self):
        return self.error is None and self.route in ABSTAIN

    def as_dict(self):
        return dict(record_id=self.record_id, code=self.code, confidence=self.confidence,
                    auto_approved=self.auto_approved, route=self.route, reason=self.reason,
                    audit=self.audit, raw=self.raw, error=self.error)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@runtime_checkable
class DecisionEngine(Protocol):
    name: str

    def manifest(self) -> dict: ...
    def health(self) -> dict: ...
    def learn(self, tenant: str, examples: list, date: int = FIXED_DATE) -> dict: ...
    def predict(self, tenant: str, examples: list) -> list: ...
    def status(self, tenant: str) -> dict: ...


def signature(fields):
    return tuple(sorted(fields.items()))


class NullReferenceEngine:
    """Open reference. Exact field-signature memory, majority code, no learning
    beyond counting. Ties resolve to the code learned first. It is a baseline
    for the ledger and replay machinery, not a model of BECDA."""
    name = "null-reference"
    version = "1.0"

    def __init__(self, confident_at=0.9, min_support=3):
        self.confident_at, self.min_support = confident_at, min_support
        self.memory = defaultdict(lambda: defaultdict(Counter))

    def manifest(self):
        return dict(engine=self.name, version=self.version, confident_at=self.confident_at,
                    min_support=self.min_support, neural=False)

    def health(self):
        return dict(status="ok", tenant_count=len(self.memory))

    def learn(self, tenant, examples, date=FIXED_DATE):
        fixed_date(date)
        tenant_id_check(tenant)
        for e in canonical(examples):
            if e.code is None:
                raise ValueError(f"No code for {e.record_id}")
            self.memory[tenant][signature(e.fields)][e.code] += 1
        return dict(status="learned", observations=self.observations(tenant))

    def predict(self, tenant, examples):
        tenant_id_check(tenant)
        out = []
        for e in canonical(examples):
            counts = self.memory[tenant].get(signature(e.fields))
            if not counts:
                out.append(Decision(e.record_id, None, 0.0, False, "no_suggestion",
                                    "No learned record with these fields.", False))
                continue
            total = sum(counts.values())
            code, n = max(counts.items(), key=lambda kv: kv[1])  # first max wins
            conf = round(n / total, 6)
            sure = conf >= self.confident_at and total >= self.min_support
            out.append(Decision(e.record_id, code, conf, sure,
                                "confident" if sure else "ask_human",
                                f"{n} of {total} learned records agree.", False))
        return out

    def status(self, tenant):
        tenant_id_check(tenant)
        return dict(tenant_id=tenant, observations=self.observations(tenant),
                    cold_start=self.observations(tenant) < self.min_support)

    def observations(self, tenant):
        return sum(sum(c.values()) for c in self.memory[tenant].values())


def tenant_id_check(tenant):
    if not TENANT.fullmatch(tenant):
        raise ValueError(f"Invalid tenant id {tenant!r}")
