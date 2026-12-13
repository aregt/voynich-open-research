"""H6.2 scorer: one pass over a token's first 64 paths scores every lexicon.

Each lexicon is one bit. A prefix table maps every prefix of every key to the
bits of the keys that end there (any length, and length >= 3). Paths are
walked depth first in declared Cartesian order, exactly the order of
itertools.product used by V6.0 and Exp04. A branch whose string is no longer a
prefix of any key, or that reaches the first UNMAPPED glyph, ends every path
below it at once: those paths keep the masks gathered so far and are charged
in full to the 64-path budget. The result equals Exp04's Scorer per lexicon,
which the runner checks on the observed data.
"""
from voynich.alphabets.lossless import segment
from voynich.lexicon.match import BUDGET, norm


class PrefixIndex:
    def __init__(self, lexicons):
        """lexicons: ordered mapping id -> keys. Bit i belongs to the i-th id."""
        self.ids = list(lexicons)
        self.table = {"": [0, 0]}
        for bit, keys in enumerate(lexicons.values()):
            for key in keys:
                if not key:
                    raise ValueError("Empty key")
                for i in range(1, len(key) + 1):
                    self.table.setdefault(key[:i], [0, 0])
                entry = self.table[key]
                entry[0] |= 1 << bit
                if len(key) >= 3:
                    entry[1] |= 1 << bit
        self.table = {k: tuple(v) for k, v in self.table.items()}


class Scorer:
    """Per profile. tally() needs no lexicon re-scan for a new alphabet."""
    def __init__(self, profile, index, alphabet, budget=BUDGET):
        if profile.longest != 1:
            raise ValueError("H6.2 requires single-sign profiles")
        self.table, self.budget = index.table, budget
        self.options = {}
        for ch in alphabet:
            sign, = segment(ch, profile)
            self.options[ch] = tuple(map(norm, sign.options)) if sign.mapped else None
        self.cache = {}

    def token(self, word):
        """(any_mask, ge3_mask, paths, searched, unmapped_chars)."""
        hit = self.cache.get(word)
        if hit is not None:
            return hit
        opts = [self.options[ch] for ch in word]
        n = len(opts)
        leaves = [1] * (n + 1)
        for i in range(n - 1, -1, -1):
            leaves[i] = leaves[i + 1] * (len(opts[i]) if opts[i] else 1)
        table, left = self.table, [min(leaves[0], self.budget)]
        searched = left[0]
        out = [0, 0]

        def walk(i, prefix, any_mask, ge3_mask):
            if i == n or opts[i] is None or prefix is None:
                out[0] |= any_mask
                out[1] |= ge3_mask
                left[0] -= min(left[0], leaves[i])
                return
            for option in opts[i]:
                if not left[0]:
                    return
                s, a, g = prefix, any_mask, ge3_mask
                for ch in option:
                    s += ch
                    entry = table.get(s)
                    if entry is None:
                        s = None
                        break
                    a |= entry[0]
                    g |= entry[1]
                walk(i + 1, s, a, g)

        walk(0, "", 0, 0)
        if not word:
            raise ValueError("Empty token")
        unknown = sum(o is None for o in opts)
        hit = (out[0], out[1], leaves[0], searched, unknown)
        self.cache[word] = hit
        return hit
