"""H6.1 control generators. A caller supplies exactly one split/layer for B and C."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from random import Random

from voynich.alphabets.lossless import ARDIC_ORIGINAL, Profile

SEED = 20261214
NO_WHOLE_WORDS = Profile(
    "ardic-no-whole-words", "1.0", "H6.1 ablation. 1, 2 and 7 remain UNMAPPED.",
    {g: v for g, v in ARDIC_ORIGINAL.rules.items() if g not in {"1", "2", "7"}},
    {g: v for g, v in ARDIC_ORIGINAL.origins.items() if g not in {"1", "2", "7"}})


def stream(control, draw, *scope):
    key = "|".join(map(str, (SEED, control, draw, *scope))).encode()
    return Random(int.from_bytes(sha256(key).digest(), "big"))


def random_alphabet(profile, rng):
    """A. Exchange whole, ordered option tuples only within equal arity."""
    classes = defaultdict(list)
    for g, options in sorted(profile.rules.items()):
        classes[len(options)].append(g)
    rules, origins = {}, {}
    for glyphs in classes.values():
        sources = glyphs.copy()
        rng.shuffle(sources)
        for dest, src in zip(glyphs, sources):
            rules[dest] = profile.rules[src]
            origins[dest] = f"H6.1 A from {profile.id} glyph {src}"
    return Profile("random-" + profile.id, "1.0", "H6.1 A", rules, origins)


class Slots:
    """B. Preserve slot marginals conditional on length, including singletons."""
    def __init__(self, words):
        self.lengths = tuple(map(len, words))
        self.columns = {}
        for word in words:
            if not word:
                raise ValueError("Empty word")
            if len(word) not in self.columns:
                self.columns[len(word)] = [[] for _ in word]
            for col, ch in zip(self.columns[len(word)], word):
                col.append(ch)

    def sample(self, rng):
        pools = {}
        for size, columns in sorted(self.columns.items()):
            copies = [c.copy() for c in columns]
            for c in copies:
                rng.shuffle(c)
            pools[size] = map("".join, zip(*copies))
        return [next(pools[size]) for size in self.lengths]


class Markov2:
    """C. Sample the fitted chain conditional on ending after exactly L glyphs.

    Z(context, r) is the probability of r more characters followed by EOS.
    Z(c, 0) = P(EOS | c). For r > 0 each character has conditional weight
    P(x | c) Z(next(c, x), r-1). Only the previous Z table is needed.
    Empty strings represent boundaries and cannot be individual code points.
    """
    start = ("", "")

    def __init__(self, words):
        self.lengths = tuple(map(len, words))
        if not self.lengths or not min(self.lengths):
            raise ValueError("Expected nonempty words")
        counts = defaultdict(Counter)
        for w in words:
            ctx = self.start
            for ch in w:
                counts[ctx][ch] += 1
                ctx = ctx[1], ch
            counts[ctx][""] += 1
        totals = {c: row.total() for c, row in counts.items()}
        mass = {c: row[""] / totals[c] for c, row in counts.items()}
        edges = {c: [(x, (c[1], x), n) for x, n in sorted(row.items()) if x]
                 for c, row in counts.items()}
        self.tables = [{}]
        for remaining in range(1, max(self.lengths) + 1):
            table, updated = {}, {}
            for c, row in edges.items():
                choices = [(x, nxt, n * mass[nxt]) for x, nxt, n in row if mass[nxt]]
                updated[c] = 0.0
                if choices:
                    cumulative = tuple(accumulate(weight for _, _, weight in choices))
                    updated[c] = cumulative[-1] / totals[c]
                    table[c] = (choices, cumulative)
            self.tables.append(table)
            mass = updated
        if any(self.start not in self.tables[n] for n in set(self.lengths)):
            raise ValueError("Unsupported length")

    def sample(self, rng):
        result = []
        for size in self.lengths:
            ctx, word = self.start, []
            for remaining in range(size, 0, -1):
                choices, cdf = self.tables[remaining][ctx]
                i = bisect_right(cdf, rng.random() * cdf[-1], 0, len(cdf) - 1)
                ch, ctx, _ = choices[i]
                word.append(ch)
            result.append("".join(word))
        return result
