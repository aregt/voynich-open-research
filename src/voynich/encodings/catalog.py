"""Fixed H8.0 simulations, not reconstructions of historical scripts.

One Unicode scalar denotes one sign. The private-use blocks below merely name
disjoint sign sets. Tokens and component tables never cross split boundaries
except for the D-fitted codebooks. The caller supplies normalized Latin text.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from unicodedata import normalize

MECHANISMS = ("M01", "M02", "M03", "M04", "M05", "M06A", "M06B",
              "M06B_hom", "M07B", "M08", "M09", "M11", "M12", "H-V8")
SEED = 20261217
MERGE = str.maketrans("dguepz", "tkoabs")
FRONT = "eiöüőűæœy"
# Finnish y is a vowel. The same orthographic proxy applies in all four texts.
VOWELS = FRONT + "aouıå"


def _base(c):
    return c if c in VOWELS else normalize("NFD", c)[0]


def _vowel(c):
    return _base(c) in VOWELS


def syllables(word):
    """One nucleus per written vowel, last intervocalic consonant joins next."""
    start, previous = 0, None
    for i, c in enumerate(word):
        if _vowel(c):
            if previous is not None:
                end = max(previous + 1, i - 1)
                yield word[start:previous], word[previous:end]
                start = end
            previous = i
    if previous is None:
        yield word, ""
    else:
        yield word[start:previous], word[previous:]


def _ranks(items):
    counts = Counter(items)
    return {x: i for i, x in enumerate(sorted(counts, key=lambda x: (-counts[x], x)))}


@lru_cache(maxsize=8)
def _tables(train):
    letters = _ranks("".join(train))
    pairs = [pair for word in train for pair in syllables(word)]
    return letters, tuple(_ranks(p[role] for p in pairs) for role in (0, 1))


def _choice(position, index, role, n):
    key = f"{SEED}|{position}|{index}|{role}"
    return int.from_bytes(sha256(key.encode()).digest()[:8], "big") % n


def _block(part, table, role, variant, width):
    """Base eight, disjoint onset/rime and positional digits.

    The second variant adds one slot, the third removes one when it fits.
    Rank itself stays recoverable. Unseen strings use a literal escape.
    """
    origin = 0xE000 + 256 * role
    if part not in table:
        return chr(origin + 255 - variant) + part
    rank = table[part]
    width += (0, 1, -1)[variant]
    digits = []
    while rank or len(digits) < width:
        rank, d = divmod(rank, 8)
        digits.append(chr(origin + 64 * variant + 8 * len(digits) + d))
    return "".join(reversed(digits))


def _fan(word, tables, position, variants):
    for j, pair in enumerate(syllables(word)):
        yield "".join(_block(part, tables[r], r, _choice(position, j, r, variants)
                             if variants > 1 else 0, 2 + r)
                      for r, part in enumerate(pair))


def _abugida(onset, rime):
    stem = onset or chr(0xE300)
    if not rime:
        return stem
    mark = "" if rime[0] == "a" else chr(0x10000 + ord(rime[0]))
    return stem + mark + rime[1:]


def _numeric(c, letters):
    # Positional decimal alphabets. Reserve a separate high digit for OOV.
    if c not in letters:
        return chr(0xE4FF) + c
    a, b = divmod(letters[c], 10)
    return chr(0xE400 + a) + chr(0xE500 + b)


def _word(m, w, i, letters, tables, suffixes):
    if m == "M01":
        return (w,)
    if m == "M02":
        return ("".join(chr(0x10000 + ord(c)) for c in w),)
    if m == "M03":
        return (w[0] + "".join(c for c in w[1:] if not _vowel(c)),)
    if m == "M04":
        return ("".join(chr(ord(c) + (1 if j == 0 else 3 if j == len(w)-1 else 2)
                            * 0x10000) for j, c in enumerate(w.translate(MERGE))),)
    if m == "M05":
        front = next((_base(c) in FRONT for c in w if _vowel(c)), False)
        return ("".join(c if _vowel(c) else chr((1 + front) * 0x10000 + ord(c))
                        for j, c in enumerate(w) if not (0 < j < len(w)-1 and c in "ae")),)
    if m == "M07B":
        return tuple(_abugida(*p) for p in syllables(w))
    if m == "M09":
        return ("".join(_numeric(c, letters) for c in w),)
    if m == "M11":
        return (w[::-1],)
    if m in ("M12", "H-V8"):
        suffix = suffixes.get(w[-2:], "") if len(w) > 2 else ""
        stem = (w[:-2] if suffix else w).translate(MERGE)
        if m == "M12":
            return (stem + suffix,)
        blocks = tuple(_fan(stem, tables, i, 2))
        return blocks[:-1] + (blocks[-1] + suffix,)
    blocks = tuple(_fan(w, tables, i, 3 if m == "M06B_hom" else 1))
    return ("".join(blocks),) if m == "M06A" else blocks


def encode(mechanism, train_words, words):
    """Return [(plaintext unit, tuple of emitted tokens)] in input order."""
    if mechanism not in MECHANISMS:
        raise ValueError(mechanism)
    train = tuple(train_words)
    words = tuple(words)
    if not train or any(not w or not w.isalpha() or not w.isascii() and
                        any(ord(c) >= 0x10000 for c in w) for w in train + words):
        raise ValueError("Expected nonempty BMP alphabetic words and a training set")
    suffixes = {}
    if mechanism in ("M12", "H-V8"):
        ranked = _ranks(w[-2:] for w in train if len(w) > 2)
        suffixes = {s: chr(0xE600 + k) for s, k in ranked.items() if k < 12}
        if mechanism == "H-V8":
            train = tuple((w[:-2] if len(w) > 2 and w[-2:] in suffixes else w)
                          .translate(MERGE) for w in train)
    letters, tables = _tables(train)
    if mechanism == "M08":
        stream = "".join(words)
        result = []
        lookup = {**letters, "": len(letters)}
        for i in range(0, len(stream), 2):
            pair = stream[i:i+2]
            block = "".join(_block(pair[r:r+1], lookup, r, _choice(i//2, 0, r, 2), 2)
                            for r in (0, 1))
            result.append((pair, (block,)))
        return result
    return [(w, _word(mechanism, w, i, letters, tables, suffixes))
            for i, w in enumerate(words)]


def decode(mechanism, train_words, blocks):
    """Inverse for emitted units of the lossless controls, with known boundaries."""
    letters, tables = _tables(tuple(train_words))
    word = "".join(blocks)
    if mechanism == "M01":
        return word
    if mechanism == "M11":
        return word[::-1]
    if mechanism == "M02":
        return "".join(chr(ord(c) - 0x10000) for c in word)
    if mechanism == "M09":
        lookup = list(letters)
        return "".join(b if ord(a) == 0xE4FF else lookup[
            10 * (ord(a) - 0xE400) + ord(b) - 0xE500]
            for a, b in zip(word[::2], word[1::2]))
    if mechanism not in ("M06A", "M06B", "M06B_hom", "M08"):
        raise ValueError("No general inverse claimed for this mechanism")
    lookups = ([*letters, ""],) * 2 if mechanism == "M08" else tuple(map(list, tables))
    recovered = []
    role = 0
    start = 0
    for j in range(1, len(word) + 1):
        other = 0xE000 + 256 * (1 - role)
        if j == len(word) or other <= ord(word[j]) < other + 256:
            part = word[start:j]
            if 0xE0FD <= ord(part[0]) - 256 * role <= 0xE0FF:
                recovered.append(part[1:])
            else:
                rank = 0
                for d in part:
                    rank = 8 * rank + ord(d) % 8
                recovered.append(lookups[role][rank])
            role, start = 1 - role, j
    return "".join(recovered)
