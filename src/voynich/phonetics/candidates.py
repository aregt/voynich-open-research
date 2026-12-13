"""Layer 3: deterministic Top-K phonetic candidates and search freedom (Rule 6).

Rank is the enumeration order of the declared option order (first option of
every sign first). It is a preference order, never a score. Unmapped glyphs
contribute exactly one explicit path element, UNMAPPED(<glyph>).
"""
from itertools import islice, product
from math import prod

from voynich.alphabets.lossless import segment

DISTINCT_LIMIT = 65536


def canonical_key(record, token):
    """(folio_id, line_id, token_idx). line_id is the 1-based physical line."""
    return record.page, record.raw_line, token.ordinal


def analyze(word, profile, k=10):
    if k < 1:
        raise ValueError("k must be positive")
    segs = segment(word, profile)
    options = [s.options for s in segs]
    paths = prod(len(o) for o in options)
    top = [dict(rank=i, text="".join(c), choice=[o.index(x) for o, x in zip(options, c)])
           for i, c in enumerate(islice(product(*options), k), 1)]
    distinct = (len({"".join(c) for c in product(*options)})
                if paths <= DISTINCT_LIMIT else None)
    mapped = sum(s.mapped for s in segs)
    n = len(segs)
    return dict(
        raw=dict(text=word, glyphs=[s.glyph for s in segs]),
        profile=dict(id=profile.id, version=profile.version, sha256=profile.sha256,
                     rules={s.glyph: list(s.options) for s in segs if s.mapped}),
        candidates=dict(k=k, top_k=top, total_paths=paths, distinct_candidates=distinct,
                        glyphs=n, mapped_glyphs=mapped, unmapped_glyphs=n - mapped,
                        coverage=round(mapped / n, 8) if n else 0.0,
                        unmapped_ratio=round((n - mapped) / n, 8) if n else 0.0,
                        unmapped=[s.glyph for s in segs if not s.mapped]))


def corpus(records, profile, k=10):
    """Yield canonical-key ordered analyses for every token of every record."""
    rows = [(canonical_key(r, t), r, t) for r in records for t in r.tokens()]
    rows.sort(key=lambda x: x[0])
    for key, r, t in rows:
        item = analyze(t.text, profile, k)
        item["raw"].update(key=r.key, folio_id=key[0], line_id=key[1], token_idx=key[2],
                           label=r.label, start=t.start, end=t.end)
        yield item


def summarize(items):
    tokens = chars = unmapped = empty = paths = 0
    lost = 0
    for it in items:
        raw, c = it["raw"], it["candidates"]
        tokens += 1
        chars += len(raw["text"])
        lost += len(raw["text"]) - len("".join(raw["glyphs"]))
        unmapped += sum(len(g) for g in c["unmapped"])
        empty += not c["top_k"] or any(not x["text"] for x in c["top_k"])
        paths += c["total_paths"]
    return dict(tokens=tokens, token_chars=chars, undeclared_chars_lost=lost,
                empty_sequences=empty, unmapped_chars=unmapped, paths=paths,
                unmapped_char_ratio=round(unmapped / chars, 8) if chars else 0.0)
