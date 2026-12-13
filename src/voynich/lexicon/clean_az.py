"""Clean A-Z historical Old Turkic lexicon layer (V6.0, WP-6.2).

Built from scratch, without the legacy regex (src/clean_dictionary.py) and
without its derived files (old_turkic_clean*.json, old_turkic_merged.json).
Only headword forms, origins and counts are kept. No gloss or definition text
leaves the source file; the lexicon itself stays local (YELLOW sources).

Sources and families:
  clauson_edt          Clauson EDT (TurkicWorld text), all letters   family clauson
  dirim_330933         Dirim thesis exports, Clauson A/E/É section    family clauson
  starling_old_turkic  Starling "Old Turkic" column                  family starling
  ata_hypothesis_manual  33 manual ATA words: a separate layer, never in
                         the clean lexicon (Rule 5, no circular evidence).

A Dirim form whose key Clauson also gives is one entry with two sources of
one family. It is never counted twice.
"""
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict

CLAUSON, DIRIM, STARLING, ATA = ("clauson_edt", "dirim_330933", "starling_old_turkic",
                                 "ata_hypothesis_manual")
FAMILY = {CLAUSON: "clauson_family", DIRIM: "clauson_family", STARLING: "starling"}

# Declared normalization to one comparison key. Length marks, homonym numbers
# and morpheme hyphens are removed; transliteration variants are merged.
COMMON = str.maketrans({"č": "ç", "š": "ş", "ž": "j", "ɣ": "ğ", "ɨ": "ı",
                        "ï": "ı", "ĭ": "ı", "î": "i", "é": "e", "ä": "e", "ə": "e",
                        "ḏ": "d", "ẓ": "z", "ṣ": "s", "ś": "s", "ṭ": "t", "ā": "a",
                        "ī": "i", "ū": "u", "ō": "o", "ē": "e", "ñ": "n", "q": "k"})
STARLING_ONLY = str.maketrans({"j": "y"})  # Starling j = /y/; Clauson y = /y/
# Dirim writes Clauson's front-vowel g as ġ (102 of 114 ġ keys match a Clauson g head).
DIRIM_ONLY = str.maketrans({"ġ": "g"})
VALID = re.compile(r"[a-zçğıöşüŋ]+")
FOLD = str.maketrans({"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "ŋ": "n"})
NORMALIZATION = dict(
    remove=["homonym number prefix", "':' length mark", "'-' verb or morpheme hyphen"],
    common={k: v for k, v in sorted((chr(a), b) for a, b in COMMON.items())},
    starling_only={"j": "y"}, dirim_only={"ġ": "g"},
    valid=VALID.pattern)

# Clauson OCR page structure.
LETTERS = "a-zçğıöşüŋčšñäṣɣïṭîéḏẓ"
CLAUSON_HEAD = re.compile(rf"(?:([1-9]) ?)?(\*?[{LETTERS}][{LETTERS}:]*(?:/[{LETTERS}:]+)*-?)")
MARKER = re.compile(r"\(?\??[A-Z]{1,4}\)?(?: ?\(D\))?(?: \??[A-Z]{1,4})?|\?|\(D\)")
SECTION = re.compile(r"(?:Dis|Mon|Tris|Tetra|Pent)\.? .*|\d{1,4}")
PROSE_END = re.compile(r"(?:\bof|fr\.|[Ss]ee|[Cc]f\.|\bwith|\band|\bor|\bto|\bthe|\bhe|\bit|"
                       r"\bas|\bin|\bfor|\ba|\ban|\bis|\bwas|\bby|\bfrom|,|:|;)$")
CENTURY = re.compile(r"(?:x{1,2}|v|ı?x)?[ıi]{0,3}v?|ff|xx|xıx")
CLAUSON_FRONT_PAGES = 3  # preface, abbreviations, suffixes


def key(form, source=None):
    """Comparison key of a headword form, or None if it is not a lexical form."""
    s = form.strip().lower()
    s = re.sub(r"^[1-9]\s*", "", s).replace(":", "").replace("-", "")
    if source == STARLING:
        s = s.translate(STARLING_ONLY)
    elif source == DIRIM:
        s = s.translate(DIRIM_ONLY)
    s = s.translate(COMMON)
    return s if VALID.fullmatch(s) else None


def initial_az(k):
    """A-Z folded initial letter of a key."""
    c = k[0].translate(FOLD)
    return unicodedata.normalize("NFD", c)[0].upper()


def _lines(text):
    return [line for line in (" ".join(raw.split()) for raw in text.splitlines()) if line]


def clauson(pages, legacy=None):
    """Yield (form, origin) for accepted Clauson headwords; count every decision.

    A candidate is a line that is a single headword form directly followed by an
    English gloss line in parentheses (the TurkicWorld page layout), or one that
    directly follows an etymology marker line (D, VU, PU, S, F ...). The line
    before decides whether the form is an entry head or a word inside prose.
    ``legacy`` is an optional function line -> list of legacy head keys, used
    only to count what the inherited regex cut or missed.
    """
    reasons, recovered = Counter(), Counter()
    accepted = []
    for page, row in enumerate(pages, 1):
        if page <= CLAUSON_FRONT_PAGES:
            reasons["front_matter_page"] += 1
            continue
        lines = _lines(row["text"])
        for i in range(1, len(lines) - 1):
            line, prev = lines[i], lines[i - 1]
            m = CLAUSON_HEAD.fullmatch(line)
            marked = bool(MARKER.fullmatch(prev))
            if not m or not (marked or lines[i + 1].startswith("(")):
                continue
            body = m[2]
            if body.startswith("*"):
                reason = "reconstructed_form"
            elif not m[1] and CENTURY.fullmatch(body.rstrip("-")):
                reason = "century_numeral"
            elif marked or SECTION.fullmatch(prev):
                reason = None
            elif prev.count("‘") > prev.count("’"):
                reason = "inside_quotation"
            elif PROSE_END.search(prev):
                reason = "cross_reference_or_prose"
            elif body.isascii() and ":" not in body and not body.endswith("-"):
                reason = "unmarked_ascii_form"
            else:
                reason = None
            forms = body.split("/")
            keys = [key(f, CLAUSON) for f in forms]
            if reason is None and None in keys:
                reason = "non_lexical_chars"
            if reason:
                reasons[reason] += 1
                continue
            reasons["accepted_lines"] += 1
            reasons["slash_variant_lines"] += len(forms) > 1
            for form, k in zip(forms, keys):
                accepted.append((form, k, dict(page=page, line=i + 1, homonym=m[1])))
            if legacy is not None:
                old = legacy(line)
                for k in keys:
                    if k in old:
                        recovered["legacy_same"] += 1
                    elif any(k.endswith(o) and o != k for o in old):
                        recovered["legacy_prefix_cut"] += 1
                    else:
                        recovered["legacy_missed"] += 1
    return accepted, reasons, recovered


def dirim(exports):
    """exports: list of (name, keys). First export first. Audit parentheses and variants."""
    reasons, accepted = defaultdict(Counter), []
    for name, keys in exports:
        for ordinal, raw in enumerate(keys, 1):
            s = raw.strip()
            r = reasons[name]
            if not re.search(r"[^\W\d_]", s):
                r["no_letters"] += 1
                continue
            if s.startswith("ya da "):  # Turkish "or": an alternate form
                r["ya_da_alternate"] += 1
                s = s[6:]
            if s != s.strip("() "):
                r["stray_parenthesis_removed"] += 1
                s = s.strip("() ")
            parts = [p.strip() for p in s.split(",")]
            r["comma_variant_rows"] += len(parts) > 1
            for p in parts:
                form = re.sub(r"^[1-9] ", "", p)
                k = key(form, DIRIM)
                if " " in form:
                    r["space_inside"] += 1
                elif not form or form[0] not in "aeé":
                    r["outside_thesis_scope"] += 1  # thesis covers Clauson A/E/É
                elif k is None:
                    r["non_lexical_chars"] += 1
                else:
                    r["accepted_forms"] += 1
                    accepted.append((form, k, dict(export=name, ordinal=ordinal)))
    return accepted, {n: dict(sorted(c.items())) for n, c in reasons.items()}


def starling(rows):
    """Old Turkic column only. Multi-form cells are split into variants."""
    reasons, accepted = Counter(), []
    for ordinal, row in enumerate(rows, 1):
        value = (row.get("Old Turkic") or "").strip()
        if not value:
            reasons["no_old_turkic"] += 1
            continue
        uncertain = value.startswith("(?)")
        s = re.sub(r"'[^']*'", " ", value)          # quoted glosses
        while (t := re.sub(r"\([^()]*\)", " ", s)) != s:  # sources, notes, (?)
            s = t
        pieces = [re.sub(r"(?:\s+\d+)+$", "", p.strip()) for p in s.split(",")]
        pieces = [p for p in pieces if p and not p.isdigit()]
        reasons["multi_form_rows" if len(pieces) > 1 else "single_form_rows"] += 1
        reasons["uncertain_rows"] += uncertain
        got = False
        for p in pieces:
            k = key(p, STARLING)
            if "/" in p:
                reasons["slash_alternation"] += 1
            elif " " in p:
                reasons["space_inside"] += 1
            elif k is None:
                reasons["non_lexical_chars"] += 1
            else:
                reasons["accepted_forms"] += 1
                got = True
                accepted.append((p, k, dict(ordinal=ordinal, uncertain=uncertain)))
        reasons["rows_with_accepted_form"] += got
    return accepted, dict(sorted(reasons.items()))


def build(clauson_pages, dirim_exports, starling_rows, ata_words, legacy=None):
    """Return (entries, ledger). entries: key -> {forms, sources, families}."""
    entries = {}
    ledger = {}

    def add(source, items):
        new = dup = 0
        for form, k, _ in items:
            e = entries.setdefault(k, dict(forms=set(), sources=set(), families=set()))
            if not e["sources"]:
                new += 1
            elif source in e["sources"]:
                dup += 1
            e["forms"].add(form)
            e["sources"].add(source)
            e["families"].add(FAMILY[source])
        return new, dup

    items, reasons, recovered = clauson(clauson_pages, legacy)
    new, dup = add(CLAUSON, items)
    ledger[CLAUSON] = dict(family=FAMILY[CLAUSON], accepted_forms=len(items), new_keys=new,
                           repeated_keys=dup, reasons=dict(sorted(reasons.items())),
                           legacy_regex=dict(sorted(recovered.items())))
    items, reasons = dirim(dirim_exports)
    before = {k for k, e in entries.items() if CLAUSON in e["sources"]}
    new, dup = add(DIRIM, items)
    dkeys = {k for _, k, _ in items}
    ledger[DIRIM] = dict(family=FAMILY[DIRIM], accepted_forms=len(items), new_keys=new,
                         repeated_keys=dup, distinct_keys=len(dkeys),
                         shared_with_clauson=len(dkeys & before), reasons=reasons)
    items, reasons = starling(starling_rows)
    new, dup = add(STARLING, items)
    skeys = {k for _, k, _ in items}
    ledger[STARLING] = dict(family=FAMILY[STARLING], accepted_forms=len(items), new_keys=new,
                            repeated_keys=dup, distinct_keys=len(skeys),
                            shared_with_clauson_family=sum(
                                "clauson_family" in entries[k]["families"] for k in skeys),
                            reasons=reasons)
    ata = {key(w) or w for w in ata_words}
    ledger[ATA] = dict(family=ATA, layer="separate", words=len(ata_words),
                       in_clean_lexicon=False, overlap_with_clean_keys=len(ata & entries.keys()))
    for e in entries.values():
        for f in ("forms", "sources", "families"):
            e[f] = sorted(e[f])
    return dict(sorted(entries.items())), ledger


def lexicon_sha256(entries):
    data = json.dumps(entries, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf8")).hexdigest()


def share(keys, letters="ae"):
    keys = list(keys)
    hit = sum(k[0] in letters for k in keys)
    return dict(keys=len(keys), a_e=hit, share=round(hit / len(keys), 6) if keys else None)


def profile(entries, ledger, reference=None):
    """Counts only: initial letters, root lengths, origins. No forms, no glosses."""
    keys = list(entries)
    lengths = Counter(min(len(k), 11) for k in keys)
    origin = Counter("+".join(e["sources"]) for e in entries.values())
    family = Counter("+".join(e["families"]) for e in entries.values())
    doc = dict(
        schema="voynich-lexicon-profile/1", entries=len(keys),
        lexicon_sha256=lexicon_sha256(entries), normalization=NORMALIZATION,
        initial_letter=dict(sorted(Counter(k[0] for k in keys).items())),
        initial_az=dict(sorted(Counter(initial_az(k) for k in keys).items())),
        a_e_share=share(keys),
        root_length={("11+" if n == 11 else str(n)): c for n, c in sorted(lengths.items())},
        origins=dict(sorted(origin.items())), families=dict(sorted(family.items())),
        by_family_a_e_share={f: share(k for k, e in entries.items() if f in e["families"])
                             for f in ("clauson_family", "starling")},
        sources=ledger)
    if reference is not None:
        doc["v5_2_reference"] = reference
    return doc
