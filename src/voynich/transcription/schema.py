"""Private, reversible UTF-8 records. Offsets are Unicode code points in body."""
import hashlib
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Token:
    ordinal: int
    start: int
    end: int
    text: str


@dataclass(frozen=True)
class Record:
    source_sha256: str
    raw_line: int
    label: str
    body: str
    ending: str
    image_ref: str | None = None

    @property
    def key(self):
        return f"{self.source_sha256}:{self.raw_line}"

    @property
    def page(self):
        return self.label.split(".", 1)[0]

    @property
    def layout(self):
        locus = self.label.split(".", 1)[1]
        if locus.isdecimal():
            return "running"
        for marker, kind in (("label", "label"), ("ring", "circular"),
                             ("spiral", "spiral"), ("radial", "radial")):
            if marker in locus:
                return kind
        return "other"

    @property
    def layer(self):
        return {"running": "P", "label": "L"}.get(self.layout, "U")

    def tokens(self):
        for i, m in enumerate(re.finditer(r"[^.\s]+", self.body), 1):
            yield Token(i, m.start(), m.end(), m[0])

    def encode(self):
        return f"<{self.label}>{self.body}{self.ending}".encode("utf8")


def parse(data):
    sha = hashlib.sha256(data).hexdigest()
    for n, raw in enumerate(data.splitlines(keepends=True), 1):
        match = re.fullmatch(r"<([^<>.\s]+\.[^<>\s]+)>([^<>\r\n]*)(\r\n?|\n)?",
                             raw.decode("utf8"))
        if not match:
            raise ValueError(f"Invalid record at {n}")
        yield Record(sha, n, *match.groups(""))
