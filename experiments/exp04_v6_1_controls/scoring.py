"""Sufficient counts for H6.1, with a V6.0 reference and a cached draw scorer."""
from functools import lru_cache
from itertools import islice, product
from typing import NamedTuple

from voynich.alphabets.lossless import segment
from voynich.lexicon.match import BUDGET, norm


class Counts(NamedTuple):
    tokens: int
    glyphs: int
    unmapped: int
    paths: int
    searched: int
    capped: int
    any_root: int
    ge3: int

    @classmethod
    def combine(cls, rows):
        return cls(*map(sum, zip(*rows)))


def reference(words, profile, matcher):
    """Use the actual Exp03 matcher for the observed statistics."""
    def rows():
        for word in words:
            v = matcher.token(word, profile)
            if v["lost"] or not v["glyphs"]:
                raise ValueError("Loss or empty token")
            yield Counts(1, v["glyphs"], v["unmapped_chars"], v["paths"], v["searched"],
                         v["capped"], v["root"] > 0, v["root"] >= 3)
    return Counts.combine(rows())


class Scorer:
    """Specialize V6.0 for one-code-point profiles and two binary endpoints.

    After the first UNMAPPED, each prefix repeats once per Cartesian suffix
    in declared order. Skip identical repetitions for root detection only,
    retaining their full multiplicity in the searched-path denominator.
    """
    def __init__(self, profile, matcher, alphabet):
        if profile.longest != 1 or matcher.budget != BUDGET:
            raise ValueError("H6.1 requires single signs and the V6.0 budget")
        self.root = matcher.root
        self.options = {}
        for ch in alphabet:
            sign, = segment(ch, profile)
            self.options[ch] = tuple(map(norm, sign.options)) if sign.mapped else None
        self.token = lru_cache(maxsize=80000)(self._token)
        self.hit = lru_cache(maxsize=16000)(self._hit)

    def _hit(self, prefix, limit):
        best = 0
        for path in islice(product(*map(self.options.__getitem__, prefix)), limit):
            best = max(best, self.root("".join(path)))
            if best >= 3:
                break
        return int(best > 0), int(best >= 3)

    def _token(self, word):
        if not word:
            raise ValueError("Empty token")
        paths = suffix = 1
        end, unknown = len(word), 0
        for i, ch in enumerate(word):
            opts = self.options[ch]
            if opts is None:
                if not unknown:
                    end = i
                unknown += 1
            else:
                paths *= len(opts)
                if unknown:
                    suffix *= len(opts)
        searched = min(paths, BUDGET)
        any_root, ge3 = self.hit(word[:end], (searched + suffix - 1) // suffix)
        return unknown, paths, searched, paths > BUDGET, any_root, ge3

    def tally(self, frequencies):
        tokens = chars = unknown = paths = searched = capped = any_root = ge3 = 0
        for word, count in frequencies.items():
            u, p, s, c, a, h = self.token(word)
            tokens += count
            chars += count * len(word)
            unknown += count * u
            paths += count * p
            searched += count * s
            capped += count * c
            any_root += count * a
            ge3 += count * h
        return Counts(tokens, chars, unknown, paths, searched, capped, any_root, ge3)
