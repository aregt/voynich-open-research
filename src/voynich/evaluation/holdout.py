"""HoldoutGuard: code-level access gate for the locked split (ADR-001).

Development and calibration runs may not touch Prospective Hold-out pages.
Unknown pages fail closed. Access requires an explicit HoldoutOverride, which
is logged. A hash mismatch of split_locked.csv stops the run.
"""
import csv
import hashlib
import io
import re
from dataclasses import asdict, dataclass
from pathlib import Path

PIN = "fe165b54e2d78581cb1ded2d8fdc8b8a687480995d8b995daff0e719a4da86b2"
HOLDOUT = "Prospective Hold-out"
DEFAULT = Path(__file__).resolve().parents[3] / "data/manifests/split_locked.csv"


class HoldoutAccessError(PermissionError):
    pass


@dataclass(frozen=True)
class HoldoutOverride:
    actor: str
    purpose: str
    authorization: str  # gate or approval reference, e.g. "Gate 10 / V10 evaluator"

    def __post_init__(self):
        if not all(s.strip() for s in (self.actor, self.purpose, self.authorization)):
            raise ValueError("Override needs actor, purpose and authorization")


class HoldoutGuard:
    def __init__(self, path=DEFAULT, pin=PIN, override=None):
        data = Path(path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if pin not in (digest, hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()):
            raise HoldoutAccessError(f"split_locked.csv hash {digest} does not match pin")
        self.sha256, self.override, self.log = pin, override, []
        self.status, self.groups = {}, {}
        for row in csv.DictReader(io.StringIO(data.decode("utf8"))):
            for page in row["pages"].split("|"):
                self.status[page] = row["status"]
                self.groups[page] = row["group"]
        self.holdout_groups = sorted({self.groups[p] for p, s in self.status.items()
                                      if s == HOLDOUT})

    def manifest(self):
        return dict(split_sha256=self.sha256, holdout_groups=len(self.holdout_groups),
                    override=asdict(self.override) if self.override else None)

    def check(self, pages):
        pages = list(pages)
        unknown = sorted({p for p in pages if p not in self.status})
        if unknown:
            raise HoldoutAccessError(f"Pages outside the lock: {unknown[:5]}")
        hit = sorted({p for p in pages if self.status[p] == HOLDOUT})
        if hit:
            if self.override is None:
                raise HoldoutAccessError(
                    f"Prospective Hold-out access blocked: {len(hit)} pages "
                    f"in {sorted({self.groups[p] for p in hit})}")
            self.log.append(dict(asdict(self.override), pages=hit))
        return pages

    def allowed(self, records):
        """Filter helper for development code: drop nothing silently, refuse instead."""
        records = list(records)
        self.check(r.page for r in records)
        return records

    def permitted_lines(self, raw, pages=None):
        """Route on page bytes only. Never decode a closed record body.

        Return a blank line for each excluded row to preserve physical keys
        even in historical scanners that number lines themselves.
        """
        if self.override is not None:
            raise HoldoutAccessError("No override in a restricted run")
        selected = set(self.check(pages)) if pages is not None else None
        for line in raw.splitlines(keepends=True):
            match = re.match(rb"<([^<>.\s]+)\.", line)
            if not match:
                raise HoldoutAccessError("Invalid page header")
            page = match[1].decode("utf8")
            if self.status.get(page) == HOLDOUT:
                yield b"\n"
                continue
            self.check([page])
            if self.status[page] not in ("Development", "Validation"):
                raise HoldoutAccessError("Unexpected split")
            yield line if selected is None or page in selected else b"\n"
