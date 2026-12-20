"""Byte routing and reversible permitted records for ZL3b (IVTFF 2.0)."""
import hashlib
import re
from collections import Counter
from dataclasses import dataclass

from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError

ALIASES = {"Ros": "rose", "101r": "101r1-r2", "101v": "101v2-v1"}
HEADER = re.compile(rb"<f(\w+)(?:\.(\d+),(.)([A-Z])(\w))?>")
SIGN = re.compile(r"@\d{3};|[A-Za-z?']")


@dataclass(frozen=True)
class Page:
    currier: str
    hand: str
    section: str
    raw: bytes
    raw_line: int


@dataclass(frozen=True)
class Locus:
    source_sha256: str
    raw_line: int
    page: str
    label: str
    layer: str
    meta: Page
    body: str
    ending: str

    def encode(self):
        return f"<{self.label}>{self.body}{self.ending}".encode("ascii")


def permitted_lines(raw, guard, counts, allowed_splits=("Development", "Validation")):
    """Keep locator and original number. Comments are never decoded."""
    if guard.override is not None:
        raise HoldoutAccessError("No override")
    allowed = set(allowed_splits)
    if not allowed or not allowed <= {"Development", "Validation"}:
        raise HoldoutAccessError("Invalid allowed_splits")
    current = None
    for n, line in enumerate(raw.splitlines(keepends=True), 1):
        if line.startswith(b"#"):
            counts["comments"] += 1
            continue
        m = HEADER.match(line)
        if not m:
            raise HoldoutAccessError(f"Invalid IVTFF locator at {n}")
        name = m[1].decode("ascii")
        page = ALIASES.get(name, name)
        if m[2] is None:
            current = page
        elif page != current:
            raise HoldoutAccessError(f"Cross-page locus at {n}")
        if guard.status.get(page) == HOLDOUT:
            counts["closed_loci" if m[2] else "closed_pages"] += 1
            continue
        # The reverse of 116 has no row in the lock. Never substitute 116r.
        if m[0] in (b"<f116v>", b"<f116v.1,@Lx>"):
            counts["outside_loci" if m[2] else "outside_pages"] += 1
            continue
        guard.check([page])
        if guard.status[page] not in ("Development", "Validation"):
            raise HoldoutAccessError("Unexpected split")
        if guard.status[page] not in allowed:
            counts["deferred_loci" if m[2] else "deferred_pages"] += 1
            continue
        yield n, page, m, line


def parse(raw, guard, allowed_splits=("Development", "Validation")):
    digest = hashlib.sha256(raw).hexdigest()
    pages, records, counts = {}, [], Counter()
    for n, page, m, line in permitted_lines(raw, guard, counts, allowed_splits=allowed_splits):
        if m[2] is None:
            if page in pages:
                raise ValueError("Duplicate page")
            tags = dict(re.findall(r"\$(\w)=([^\s>]+)", line.decode("ascii")))
            pages[page] = Page(*(tags.get(k, "U") for k in "LHI"), line, n)
            continue
        label = m[0][1:-1].decode("ascii")
        text = line[m.end():].decode("ascii")
        body = text.rstrip("\r\n")
        layer = m[4].decode("ascii")
        row = Locus(digest, n, page, label, layer if layer in ("P", "L") else "U",
                    pages[page], body, text[len(body):])
        if row.encode() != line:
            raise ValueError(f"IVTFF reconstruction failed at {n}")
        records.append(row)
    return pages, records, counts


def project(body, counts):
    """A separate token view. Keep escape strings atomic, never resolve '?'."""
    text, notes = re.subn(r"<![^>]*>", "", body.strip())
    counts["annotations"] += notes
    text, breaks = re.subn(r"<[-~%$]>", " ", text)
    counts["layout"] += breaks

    def first(m):
        readings = m[1].split(":")
        counts["alternative_sites"] += 1
        counts["unused_readings"] += len(readings) - 1
        return readings[0]

    text = re.sub(r"\[([^\[\]]+)\]", first, text)
    counts["ligatures"] += text.count("{")
    counts["uncertain_spaces"] += text.count(",")
    counts["clear_spaces"] += text.count(".")
    counts["unknown"] += text.count("?")
    words = []
    for token in re.split(r"[.,\s]+", text.replace("{", "").replace("}", "")):
        if token:
            glyphs = tuple(SIGN.findall(token))
            if "".join(glyphs) != token:
                raise ValueError("Unrecognized projected sign")
            counts["numeric_escapes"] += token.count("@")
            words.append(glyphs)
    return words
