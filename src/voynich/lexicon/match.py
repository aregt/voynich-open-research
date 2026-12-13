"""Lossless lexicon matching over Layer-3 candidate paths (V6.0, WP-6.2).

A candidate path is read left to right. Its phonetic prefix ends at the first
UNMAPPED element, because an unmapped glyph has no sound. The longest lexicon
key that starts that prefix is the path's root. A token's outcome is the
longest root over its first ``budget`` paths (declared order; ties: first
path). Nothing is dropped: tokens with no root, budget-capped tokens and
unmapped glyphs are all counted.

This measures how often a profile can reach a dictionary root, and how long
those roots are. It is not a reading and not a score of a reading.
"""
from collections import Counter
from itertools import islice, product

from voynich.alphabets.lossless import segment
from voynich.lexicon.clean_az import COMMON

BUDGET = 64          # same per-token path budget for every profile
ROOT_BINS = ("r0", "r1", "r2", "r3", "r4", "r5+")


def norm(text):
    return text.lower().translate(COMMON)


class Matcher:
    def __init__(self, keys, budget=BUDGET):
        self.keys = frozenset(keys)
        self.longest = max(map(len, self.keys), default=0)
        self.budget = budget
        self.cache = {}

    def root(self, prefix):
        for size in range(min(len(prefix), self.longest), 0, -1):
            if prefix[:size] in self.keys:
                return size
        return 0

    def token(self, word, profile):
        cached = self.cache.get((profile.sha256, word))
        if cached is not None:
            return cached
        segs = segment(word, profile)
        options = [s.options if s.mapped else (None,) for s in segs]
        paths = 1
        for o in options:
            paths *= len(o)
        best = matched = exact = 0
        for path in islice(product(*options), self.budget):
            prefix, full = [], True
            for x in path:
                if x is None:
                    full = False
                    break
                prefix.append(x)
            prefix = norm("".join(prefix))
            size = self.root(prefix)
            matched += size > 0
            exact += full and bool(prefix) and prefix in self.keys
            best = max(best, size)
        result = dict(glyphs=len(segs), mapped=sum(s.mapped for s in segs),
                      unmapped_chars=sum(len(s.glyph) for s in segs if not s.mapped),
                      lost=len(word) - len("".join(s.glyph for s in segs)),
                      paths=paths, searched=min(paths, self.budget),
                      capped=paths > self.budget, matched_paths=matched,
                      exact_paths=exact, root=best,
                      lead_option=max(map(len, segs[0].options)) if segs and segs[0].mapped else 0)
        self.cache[(profile.sha256, word)] = result
        return result


def root_bin(size):
    return ROOT_BINS[min(size, 5)]


def tally(results):
    """Aggregate token results. Every token counts, matched or not."""
    c = Counter()
    for r in results:
        c["tokens"] += 1
        c["glyphs"] += r["glyphs"]
        c["unmapped_chars"] += r["unmapped_chars"]
        c["undeclared_chars_lost"] += r["lost"]
        c["empty_sequences"] += r["glyphs"] == 0
        c["paths"] += r["paths"]
        c["searched_paths"] += r["searched"]
        c["budget_capped_tokens"] += r["capped"]
        c["matched_paths"] += r["matched_paths"]
        c["exact_paths"] += r["exact_paths"]
        c["tokens_exact"] += r["exact_paths"] > 0
        c[root_bin(r["root"])] += 1
        c["root_letters"] += r["root"]
        # Long roots reached because the first option is itself a word (e.g. "yedi").
        c["root_ge3_word_option_led"] += r["root"] >= 3 and r["lead_option"] >= 3
    n = c["tokens"]
    out = {k: c[k] for k in ("tokens", "glyphs", "unmapped_chars", "undeclared_chars_lost",
                             "empty_sequences", "paths", "searched_paths",
                             "budget_capped_tokens", "matched_paths", "exact_paths",
                             "tokens_exact", "root_letters", "root_ge3_word_option_led")}
    out["root_length"] = {b: c[b] for b in ROOT_BINS}
    hit = n - c["r0"]
    long_ = c["r3"] + c["r4"] + c["r5+"]
    out.update(
        tokens_matched=hit, tokens_root_ge3=long_,
        match_rate=round(hit / n, 6) if n else None,
        match_rate_root_ge3=round(long_ / n, 6) if n else None,
        short_root_share=round((c["r1"] + c["r2"]) / hit, 6) if hit else None,
        mean_root_letters=round(c["root_letters"] / n, 6) if n else None,
        matched_path_share=round(c["matched_paths"] / c["searched_paths"], 6)
        if c["searched_paths"] else None)
    return out
