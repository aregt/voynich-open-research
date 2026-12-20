"""Two-stage compound historical encodings (H8.2) using V8.0 primitives.

All suffix tables are learned strictly on Development words and frozen via
canonical SHA-256 before any Validation encoding runs.
"""
from collections import Counter
from hashlib import sha256
import json

from voynich.encodings.catalog import FRONT, MERGE, _base, _vowel

SINGLE_BASELINES = ("M03", "M12", "M05")
COMPOUND_MECHANISMS = ("C01", "C02", "C03")
ALL_MECHANISMS = SINGLE_BASELINES + COMPOUND_MECHANISMS


def _canonical_sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def _top12_suffixes(words):
    counts = Counter(w[-2:] for w in words if len(w) > 2)
    ranked = sorted(counts, key=lambda s: (-counts[s], s))[:12]
    return {s: k for k, s in enumerate(ranked)}


def _m03(word):
    return word[0] + "".join(c for c in word[1:] if not _vowel(c))


def _m05_front(word):
    return next((_base(c) in FRONT for c in word if _vowel(c)), False)


def _m05_transform(word, front=None, drop_interior_ae=True):
    if front is None:
        front = _m05_front(word)
    plane = (1 + int(bool(front))) * 0x10000
    last = len(word) - 1
    out = []
    for j, c in enumerate(word):
        if drop_interior_ae and 0 < j < last and c in "ae":
            continue
        out.append(c if _vowel(c) else chr(plane + ord(c)))
    return "".join(out)


def _m12_transform(word, suffix_map):
    suffix_idx = suffix_map.get(word[-2:]) if len(word) > 2 else None
    if suffix_idx is not None:
        stem = word[:-2].translate(MERGE)
        return stem, chr(0xE600 + suffix_idx)
    return word.translate(MERGE), ""


def fit_compound_tables(train_words_by_lang):
    """Fit all suffix lookup tables strictly on Development words."""
    tables = {}
    for lang in sorted(train_words_by_lang):
        train = list(train_words_by_lang[lang])
        if not train or any(not w or not w.isalpha() for w in train):
            raise ValueError(f"Expected nonempty alphabetic training words for {lang}")
        m03_train = [_m03(w) for w in train]
        raw_suffixes = _top12_suffixes(train)
        m03_suffixes = _top12_suffixes(m03_train)
        tables[lang] = {
            "M12": raw_suffixes,
            "C01": m03_suffixes,
            "C03": raw_suffixes,
        }
    return {"tables": tables, "sha256": _canonical_sha256(tables)}


def encode_compound(mechanism, lang, words, frozen_tables):
    """Encode words using only pre-frozen Development tables (never refits)."""
    if mechanism not in ALL_MECHANISMS:
        raise ValueError(f"Unknown mechanism: {mechanism}")
    lang_tables = frozen_tables["tables"][lang]
    encoded = []
    for w in words:
        if not w or not w.isalpha():
            raise ValueError(f"Expected nonempty alphabetic word, got {w!r}")
        if mechanism == "M03":
            encoded.append(_m03(w))
        elif mechanism == "M12":
            stem, suf = _m12_transform(w, lang_tables["M12"])
            encoded.append(stem + suf)
        elif mechanism == "M05":
            encoded.append(_m05_transform(w))
        elif mechanism == "C01":
            # M03 -> M12: skeleton first, then Development-fitted M12 suffix & MERGE.
            skel = _m03(w)
            stem, suf = _m12_transform(skel, lang_tables["C01"])
            encoded.append(stem + suf)
        elif mechanism == "C02":
            # M03 -> M05: skeleton while retaining original word's front/back class.
            front = _m05_front(w)
            skel = _m03(w)
            encoded.append(_m05_transform(skel, front=front, drop_interior_ae=False))
        elif mechanism == "C03":
            # M12 -> M05: MERGE + PUA suffix first, then M05 on stem keeping suffix intact.
            stem, suf = _m12_transform(w, lang_tables["C03"])
            front = _m05_front(stem)
            encoded.append(_m05_transform(stem, front=front, drop_interior_ae=True) + suf)
    return encoded


def wrap_to_template(words, line_templates):
    """Wrap a flat token list deterministically onto (n_words, is_para_end, meta) lines.

    If total template slots exceed len(words), tokens cycle deterministically from
    index 0; in normal Exp10 use, each line keeps exact template length counts.
    """
    if not words:
        raise ValueError("Cannot wrap empty word list")
    lines = []
    pos = 0
    total = len(words)
    for spec in line_templates:
        n = spec["n_words"]
        if n <= 0:
            continue
        chunk = [words[(pos + k) % total] for k in range(n)]
        pos += n
        lines.append({
            "page": spec["page"],
            "group": spec["group"],
            "split": spec["split"],
            "currier": spec["currier"],
            "layer": spec["layer"],
            "is_para_end": spec["is_para_end"],
            "words": chunk,
        })
    return lines
