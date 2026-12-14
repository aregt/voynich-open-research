"""Exp07 plug-in statistics. A sign is one code point, space is reserved."""
from collections import Counter
from itertools import combinations, pairwise
from math import fsum, log2, sqrt


# Each group gets 1/7 of the squared distance, divided among its members.
GROUPS = (
    (("h2_in", .25), ("h2_sp", .25)),
    (("MeanL", .5), ("SD_L", .5)),
    (("H_slot", .15),),
    (("OrdViol", .05),),
    (("Zipf", .15), ("top100", .05)),
    (("local_repeat_3line", .05),),
    (("MI_d2", .25), ("MI_d3", .25), ("MI_d4", .25)),
)


def distance(row, target):
    groups = [[abs(row[k] - target[k]) / width for k, width in group]
              for group in GROUPS]
    squares = [fsum(z*z for z in g) / len(g) for g in groups]
    return sqrt(fsum(squares) / len(groups)), all(max(g) <= 1 for g in groups)


def _bits(joint, *, mi=False):
    """H(right | left) or I(left;right), with pair-specific marginals."""
    n = joint.total()
    if not n:
        return 0.0
    left, right = Counter(), Counter()
    for (a, b), count in joint.items():
        left[a] += count
        right[b] += count
    if mi:
        return fsum(c * log2(c*n / (left[a]*right[b]))
                    for (a, b), c in joint.items()) / n
    return fsum(c * log2(left[a] / c) for (a, _), c in joint.items()) / n


def decoding(pairs):
    """All occurrences of an ambiguous cipher unit count as collisions."""
    joint = Counter((tuple(cipher), plain) for plain, cipher in pairs)
    n = joint.total()
    if not n:
        raise ValueError("No decoding units")
    choices = Counter(cipher for cipher, _ in joint)
    unique = sum(c for (cipher, _), c in joint.items() if choices[cipher] == 1)
    return dict(units=n, cipher_types=len(choices), unique=unique/n,
                collision=(n-unique)/n, entropy=_bits(joint))


def _order(tokens):
    """Net wins, first occurrence ties, then strict adjacent improvements.

    Every swap decreases total violations. Only neighbours of the swapped
    pair can become newly improvable. No global minimum is assumed.
    """
    votes = Counter((a, b) for word in tokens for a, b in combinations(word, 2) if a != b)
    n = votes.total()
    if not n:
        return 0.0, 0
    net = dict.fromkeys("".join(tokens), 0)
    for (a, b), c in votes.items():
        net[a] += c
        net[b] -= c
    order = sorted(net, key=net.get, reverse=True)
    i = 0
    while i + 1 < len(order):
        a, b = order[i:i+2]
        if votes[b, a] > votes[a, b]:
            order[i:i+2] = b, a
            i = max(0, i-1)
        else:
            i += 1
    rank = {a: i for i, a in enumerate(order)}
    return sum(c for (a, b), c in votes.items() if rank[a] > rank[b]) / n, n


def _zipf(counts):
    if len(counts) < 2:
        return 0.0
    xs = [log2(i) for i in range(1, len(counts)+1)]
    ys = [log2(c) for c in counts]
    xbar, ybar = fsum(xs)/len(xs), fsum(ys)/len(ys)
    return (fsum((x-xbar)*(y-ybar) for x, y in zip(xs, ys)) /
            fsum((x-xbar)**2 for x in xs))


def measure(tokens):
    words = list(tokens)
    n = len(words)
    if not n or any(not w or any(c.isspace() for c in w) for w in words):
        raise ValueError("Expected nonempty tokens without whitespace")
    counts = sorted(Counter(words).values(), reverse=True)
    glyphs = sum(map(len, words))
    mean = glyphs/n
    sd = sqrt(fsum((len(w)-mean)**2 for w in words)/n)
    inside = Counter(p for w in words for p in pairwise(w))
    spaced = Counter(pairwise(" ".join(words)))
    slots = Counter((a, 0 if i == 0 else 2 if i == len(w)-1 else 1)
                    for w in words for i, a in enumerate(w))
    violation, support = _order(words)
    repeats = 0
    for start in range(30, n, 10):
        previous = set(words[start-30:start])
        repeats += sum(w in previous for w in words[start:start+10])
    trials = max(0, n-30)
    result = dict(tokens=n, types=len(counts), glyphs=glyphs,
                  pairs_in=inside.total(), pairs_sp=spaced.total(),
                  pairs_order=support, repeat_trials=trials,
                  h2_in=_bits(inside), h2_sp=_bits(spaced),
                  MeanL=mean, SD_L=sd, H_slot=_bits(slots), OrdViol=violation,
                  Zipf=_zipf(counts), top100=sum(counts[:100])/n,
                  local_repeat_3line=repeats/trials if trials else 0.0)
    for d in (2, 3, 4):
        pairs = Counter(p for w in words for p in zip(w, w[d:]))
        result[f"MI_d{d}"] = _bits(pairs, mi=True)
        result[f"pairs_d{d}"] = pairs.total()
    return result
