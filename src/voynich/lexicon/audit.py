"""Private source replay. Only ordinals, counts and provenance leave memory."""
import csv
import hashlib
import json
import re
import runpy
from collections import Counter, defaultdict
from pathlib import Path

CLAUSON = "independent_clauson_family"
STAR = "independent_starling"
ATA = "ata_hypothesis_manual"
DIRIM = r"(?:[1-9] )?[aeé](?::?[a-zçğıöşüéŋḏġñĭ])*:?"
SINGLE = r"([a-zčšŋɣɨäöü]+)-?(?: \((?:Orkh\.|OUygh\.|Yen\.)(?:, (?:Orkh\.|OUygh\.|Yen\.))*\))?"


def unique(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("Duplicate JSON field, review input")
    return obj


def trace(path, parser):
    """Replay the greedy legacy parser, retaining the physical origin of each winner."""
    found = {}
    limit = csv.field_size_limit(10**7)
    try:
        with path.open(encoding="utf8", newline="") as stream:
            records = csv.DictReader(stream)
            if records.fieldnames != ["url", "title", "text"]:
                raise ValueError("CSV schema")
            pages = list(records)
    finally:
        csv.field_size_limit(limit)
    for page, row in enumerate(pages, 1):
        if not row["url"] or not row["text"] or None in row:
            raise ValueError("CSV record")
        heads, gloss = [], []
        for raw in row["text"].splitlines() + [None]:
            line = " ".join(raw.split()) if raw is not None else ""
            if raw is not None and parser["is_header_line"](line):
                continue
            new = parser["parse_headwords"](line)
            if new or raw is None:
                if gloss:
                    for head in heads:
                        key = parser["normalize_word"](head)
                        if not parser["should_skip_word"](key):
                            found.setdefault(key, (" ".join(gloss), page, title, head))
                heads, gloss, title = new, [], line
            elif heads:
                gloss.append(line)
    return found, len(pages)


def risk(key, page, title, head):
    if title == "to do" or re.fullmatch(r"to [a-z]+", title):
        return "english_infinitive"
    if page <= 3:
        return "front_matter"
    if "/" in title or ":" in title[:-1]:
        return "split_fragment"
    if re.sub(r"^[1-9] ", "", title).rstrip(":-") != head:
        return "regex_prefix_loss"
    if head != key:
        return "lossy_normalization"
    if not re.fullmatch(r"(?:[1-9] )?[a-zçğıöşü]+[-:]", title):
        return "unmarked_or_gloss"
    return None


def audit(base, dictionary, manual):
    hashes = base.inputs()
    manifest = {s[66:]: s[:64] for s in
                (base.ROOT/"data/manifests/manifest.sha256").read_text("utf8").splitlines()}
    parser = "src/clean_dictionary.py"
    star = "starling_turkic_etymology.json"
    clean = base.D + "old_turkic_clean.json"
    twin = base.D + "old_turkic_clean_v2.json"
    merged = "data/old_turkic_merged.json"
    first, second = "data/330933_entries.json", "data/330933 (1)_entries.json"
    csv_name = base.D + "clauson_edt.csv"
    sources = [first, second, clean, twin, merged, star, csv_name]
    for name in sources + [parser]:
        raw = (base.ARCHIVE/name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        base.require(hashes[name] == manifest[name], name)
        if name != parser:
            base.require(raw == (base.ROOT.parent/"resources/dictionaries"/name).read_bytes(), name)
    base.require(hashes[clean] == hashes[twin], "copy")
    thesis = base.read("data/330933.txt")[:1000]
    base.require(all(t in thesis for t in ("GÜLŞEN DİRİM", "CLAUSON", "A, E, É")), "family")
    data = {p: json.loads(base.read(p), object_pairs_hook=unique) for p in sources[:-1]}
    for p in sources[:-2]:
        base.require(isinstance(data[p], dict) and
                     all(isinstance(v, str) and v.strip() for v in data[p].values()), p)
    traced, pages = trace(base.ARCHIVE/csv_name, runpy.run_path(str(base.ARCHIVE/parser)))
    base.require({k: v[0] for k, v in traced.items()} == data[clean], "CSV replay")
    base.require(all(any(data[p].get(k) == v for p in (first, second, clean))
                     for k, v in data[merged].items()), "unknown merged source")
    origins = defaultdict(set)
    ledger = {}

    def process(name, family, entries):
        rejected = defaultdict(list)
        accepted = 0
        for i, (key, reason) in enumerate(entries, 1):
            if not reason and key not in dictionary.merged_entries:
                reason = "outside_v5"
            if not reason and family in origins[key]:
                reason = "family_duplicate"
            if reason:
                rejected[reason].append(i)
            else:
                origins[key].add(family)
                accepted += 1
        ledger[Path(name).name] = dict(origin=family, accepted=accepted,
                                       total=accepted + sum(map(len, rejected.values())),
                                       reason_counts={r: len(ids) for r, ids in rejected.items()},
                                       rejected_ordinals=rejected)

    for p in (first, second):
        process(p, CLAUSON, ((dictionary._normalize_key(k),
                              None if re.fullmatch(DIRIM, k) else "invalid_dirim_head")
                             for k in data[p]))
    process(clean, CLAUSON, ((k, risk(k, *traced[k][1:])) for k in data[clean]))
    for p, reason in [(twin, "byte_copy"), (merged, "derived_union")]:
        process(p, CLAUSON, ((k, reason) for k in data[p]))

    def starling():
        base.require(isinstance(data[star], list), star)
        for row in data[star]:
            base.require(isinstance(row, dict) and isinstance(row.get("Proto-Turkic"), str), star)
            value = row.get("Old Turkic")
            if value is None:
                yield None, "no_old_turkic"
            elif match := re.fullmatch(SINGLE, value):
                yield match[1], None
            else:
                yield None, "ambiguous_old_turkic"

    process(star, STAR, starling())
    base.require("do" not in origins and traced["do"][2] == "to do", "DO provenance")
    layers = Counter("+".join(sorted(v)) for v in origins.values())
    for key in manual:
        origins[key].add(ATA)
    ledger["ATA_SPECIFIC_WORDS"] = dict(origin=ATA, total=len(manual), accepted=len(manual),
                                        reason_counts={}, rejected_ordinals={})
    return origins, dict(schema=1, sources=ledger, csv_pages=pages, csv_replayed=len(traced),
                         do_clean_ordinal=list(data[clean]).index("do") + 1,
                         input_sha256=hashes, independent_layers=layers,
                         dirim_shared_raw_keys=len(data[first].keys() & data[second].keys()),
                         manual_overlap=sum(len(origins[k]) > 1 for k in manual))
