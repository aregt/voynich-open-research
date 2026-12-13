"""Observe the frozen V5 engine. Never emit words, stems or ordered text."""
from collections import Counter, defaultdict
from math import ceil, prod
from statistics import median

# PDF page, sound evidence, limitation. No raw code bridge is authenticated.
EVIDENCE = {
    "o": (3, "O/Ö", "visual analogy"),
    "a": (3, "Ə/A/E", "subset, omits Ə"),
    "y": (4, "Y/IY", "syllable analogy, vowel interpretation"),
    "8": (3, "S/Ş", "shape analogy"),
    "d": (3, "S/Ş", "project alias of 8"),
    "9": (3, "U/Ü", "shape analogy"),
    "4": (3, "D", "shape analogy"),
    "2": (5, "EKİ", "project truncation"),
    "1": (5, "BAR/VAR", "project substitution, BI on p4 is a separate example"),
    "7": (5, "YEDİ/YETİ", "project truncation"),
    "s": (3, "G and Ğ separate", "project merger and visual guess"),
    "k": (3, "K", "project adds q"),
    "m": (3, "M", "sound only"),
    "n": (3, "N", "sound only"),
    "r": (3, "R", "project adds ar"),
}


def rules(mapping):
    if mapping.keys() != EVIDENCE.keys():
        raise ValueError("Unreviewed alphabet")
    for sign, sounds in mapping.items():
        page, evidence, note = EVIDENCE[sign]
        yield dict(sign=sign, sounds="|".join(sounds), pdf_page=page,
                   pdf_comparator=evidence, project_interpretation=note,
                   raw_code_bridge="unverified")


def stats(values):
    a = sorted(values)
    return dict(min=a[0], median=median(a), p95=a[ceil(.95*len(a))-1], max=a[-1])


def position(i, size):
    if size == 1:
        return "single"
    return "initial" if not i else "final" if i == size-1 else "medial"


def measure(records, engine, morph, dictionary=None):
    mapping = engine.mapping
    chars, locations = Counter(), defaultdict(Counter)
    words, projected, stripped = set(), set(), set()
    counts, unique, roots, real = [], [], [], []
    totals, bins, lengths = Counter(), defaultdict(Counter), defaultdict(Counter)
    markers = str.maketrans("", "", ",-=")
    cache = {}
    for row in records:
        chars.update(row.body)
        for token in row.tokens():
            word = token.text
            words.add(word)
            stripped.add(word.translate(markers))
            kept = "".join(c for c in word if c in mapping)
            projected.add(kept)
            dropped = 0
            for i, c in enumerate(word):
                locations[c][position(i, len(word))] += 1
                if c not in mapping:
                    dropped += 1
                    totals["alpha_chars_lost"] += c.isalpha()
            totals["token_chars"] += len(word)
            totals["chars_lost"] += dropped
            totals["affected"] += bool(dropped)
            totals["alpha_affected"] += any(c.isalpha() and c not in mapping for c in word)
            totals["empty"] += not kept
            if kept not in cache:
                candidates = engine.transcribe(word)
                if len(candidates) != prod(len(mapping[c]) for c in kept):
                    raise ValueError("Candidate product mismatch")
                analyses = [morph.analyze(c) for c in candidates]
                stems = {s for s, _, _ in analyses}
                hits = Counter()
                if dictionary is not None:
                    best = -1
                    for stem, suffix, _ in analyses:
                        found, entry = dictionary.lookup(stem, fuzzy=False)
                        if found:
                            score = (20 if entry.get("source") == "ATA_Thesis" else 10)
                            score += 3 * bool(suffix)
                            hits["short_paths"] += 1 <= len(stem) <= 2
                            if score > best:
                                best = score
                                hits["matched"] = 1
                                hits["selected_short"] = int(1 <= len(stem) <= 2)
                                hits["selected_one"] = int(len(stem) == 1)
                                hits["selected_two"] = int(len(stem) == 2)
                    hits["any_short"] = int(hits["short_paths"] > 0)
                cache[kept] = (len(candidates), len(set(candidates)-{""}),
                               len(stems-{""}), hits)
            n, distinct, stem_count, hits = cache[kept]
            counts.append(n)
            unique.append(distinct)
            roots.append(stem_count)
            real.append(n if kept else 0)
            bins[n]["tokens"] += 1
            bins[n].update(hits)
            if dictionary is not None:
                lengths[len(kept), n]["tokens"] += 1
                lengths[len(kept), n].update(hits)
            totals.update(hits)
    totals.update(lines=len(records), tokens=len(counts), raw_types=len(words),
                  projected_types=len(projected), paths=sum(counts))
    summary = dict(totals, type_loss=round(1-len(projected)/len(words), 8),
                   types_without_markers=len(stripped),
                   type_loss_without_markers=round(1-len(projected)/len(stripped), 8),
                   char_loss=round(totals["chars_lost"]/totals["token_chars"], 8),
                   legacy_paths=stats(counts), nonempty_paths=stats(real),
                   distinct_nonempty_sounds=stats(unique), distinct_nonempty_stems=stats(roots))
    inventory = []
    for c in sorted(chars):
        loc = locations[c]
        inventory.append(dict(codepoint=f"U+{ord(c):04X}", char=c, body=chars[c],
                              alpha=int(c.isalpha()), action="separator" if not loc else
                              "mapped" if c in mapping else "dropped",
                              **{p:loc[p] for p in ("initial","medial","final","single")}))
    hist = []
    for n, b in sorted(bins.items()):
        item = dict(paths=n, tokens=b["tokens"])
        if dictionary is not None:
            item.update({k:b[k] for k in ("matched","any_short","selected_short","short_paths")})
        hist.append(item)
    conditional = [dict(retained_length=k, paths=n, tokens=b["tokens"],
                        matched=b["matched"], selected_short=b["selected_short"])
                   for (k,n), b in sorted(lengths.items())]
    return summary, inventory, hist, conditional
