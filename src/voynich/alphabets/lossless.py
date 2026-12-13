"""Lossless sign segmentation with explicit rule profiles (V6.0, WP-6.1).

Layer 1 is the raw v101/EVA code sequence. Layer 2 is an explicit, hashed rule
profile. Layer 3 (candidates, search freedom) lives in voynich.phonetics.

Invariant: "".join(s.glyph for s in segment(word, p)) == word, for every
profile and every word. A code the profile does not map becomes the single
explicit option UNMAPPED(<glyph>). Nothing is dropped and no non-empty word
collapses to an empty sequence.
"""
import hashlib
import json
from dataclasses import dataclass, field

from voynich.alphabets.audit import EVIDENCE


class LossError(ValueError):
    """Raised when an undeclared character loss or empty collapse is detected."""


def unmapped(glyph):
    return f"UNMAPPED({glyph})"


@dataclass(frozen=True)
class Profile:
    """An explicit rule profile. Option order is the declared preference order."""
    id: str
    version: str
    description: str
    rules: dict
    origins: dict = field(default_factory=dict)

    def __post_init__(self):
        for sign, options in self.rules.items():
            if not sign or not options or len(set(options)) != len(options):
                raise ValueError(f"Invalid options for {sign!r} in {self.id}")
            if any(not o or o.startswith("UNMAPPED(") for o in options):
                raise ValueError(f"Reserved or empty option for {sign!r} in {self.id}")

    def canonical(self):
        return dict(id=self.id, version=self.version, description=self.description,
                    rules={k: list(v) for k, v in sorted(self.rules.items())},
                    origins=dict(sorted(self.origins.items())))

    @property
    def sha256(self):
        data = json.dumps(self.canonical(), ensure_ascii=False, sort_keys=True,
                          separators=(",", ":")).encode("utf8")
        return hashlib.sha256(data).hexdigest()

    @property
    def longest(self):
        return max(map(len, self.rules), default=1)


@dataclass(frozen=True)
class Segment:
    glyph: str
    options: tuple
    mapped: bool


def segment(word, profile):
    """Greedy longest-match segmentation. Unknown code points stay explicit."""
    out, i = [], 0
    while i < len(word):
        for size in range(min(profile.longest, len(word) - i), 0, -1):
            glyph = word[i:i+size]
            if glyph in profile.rules:
                out.append(Segment(glyph, tuple(profile.rules[glyph]), True))
                break
        else:
            glyph = word[i]
            out.append(Segment(glyph, (unmapped(glyph),), False))
        i += len(glyph)
    check(word, out)
    return out


def check(word, segments):
    if "".join(s.glyph for s in segments) != word:
        raise LossError(f"Undeclared loss in {word!r}")
    if word and not segments:
        raise LossError(f"Empty collapse of {word!r}")


# Layer 2 profiles. Sounds are lowercase, as in results/v5_3_alphabet/rules.csv.
_V5 = {"o": ("o", "ö"), "a": ("a", "e"), "y": ("y", "iy"), "8": ("s", "ş"),
       "d": ("s", "ş"), "9": ("u", "ü"), "4": ("d",), "2": ("k", "ki"),
       "1": ("b", "bi", "v"), "7": ("y", "ye"), "s": ("g", "ğ"), "k": ("k", "q"),
       "m": ("m",), "n": ("n",), "r": ("r", "ar")}

V5_LEGACY = Profile(
    "v5-legacy", "5.3", "Inherited V5 engine mapping, all options in engine order.",
    _V5, {s: f"V5 engine; AhmetArdic.pdf p{p} {c}; {n}" for s, (p, c, n) in EVIDENCE.items()})

# Only the comparators printed in the source document. No project alias for d,
# no truncation of the p5 word examples, no added q or ar. 3 has no value there.
_ARDIC = {"o": ("o", "ö"), "a": ("ə", "a", "e"), "y": ("y", "iy"), "8": ("s", "ş"),
          "9": ("u", "ü"), "4": ("d",), "2": ("eki",), "1": ("bar", "var"),
          "7": ("yedi", "yeti"), "s": ("g", "ğ"), "k": ("k",), "m": ("m",),
          "n": ("n",), "r": ("r",)}

ARDIC_ORIGINAL = Profile(
    "ardic-original", "1.0",
    "Source drawing comparators (AhmetArdic.pdf p3-p5) as printed. Raw code bridge unverified.",
    _ARDIC, {s: f"AhmetArdic.pdf p{EVIDENCE[s][0]} {EVIDENCE[s][1]}; raw code bridge unverified"
             for s in _ARDIC})

# Controls. Neutral: one opaque symbol per sign, no phonetic claim (1 path).
NEUTRAL = Profile(
    "neutral-identity", "1.0", "Each V5 sign maps to itself. Phonetics-free baseline.",
    {s: (f"<{s}>",) for s in _V5}, {s: "control: identity" for s in _V5})

# Rotated: V5 option sets shifted by one sign in sorted order. The option sets
# are the same, but they sit on signs with other frequencies, so the total path
# count differs (292,825 against 334,191 for v5-legacy). It is one rotation of
# the 14 possible, not a distribution. The description string below is part of
# the hashed profile and stays unchanged; read "budget-matched" there as
# "same option sets" only.
_signs = sorted(_V5)
ROTATED = Profile(
    "control-rotated", "1.0", "V5 option sets rotated by one sign. Budget-matched control.",
    {s: _V5[_signs[(i + 1) % len(_signs)]] for i, s in enumerate(_signs)},
    {s: f"control: options of {_signs[(i + 1) % len(_signs)]}" for i, s in enumerate(_signs)})

PROFILES = {p.id: p for p in (V5_LEGACY, ARDIC_ORIGINAL, NEUTRAL, ROTATED)}
