"""Exp06: annotation-free sign sequences. All estimates are empirical bits."""
import hashlib
from collections import Counter, defaultdict, deque
from math import fsum, log2
from random import Random
from statistics import mean, pstdev

import numpy as np

from .order import order_counts

SEED = 20261216
DRAWS = 199


def seed(key, test):
    return int.from_bytes(hashlib.sha256(f"{SEED}|{key}|{test}".encode()).digest(), "big")


def entropy(counts):
    n = sum(counts)
    if not n:
        return None
    return fsum(-c/n * log2(c/n) for c in counts if c)


def conditional(pairs):
    """H(second | first)."""
    counts = Counter(pairs)
    if not counts:
        return None
    marginal = Counter()
    for (left, _), n in counts.items():
        marginal[left] += n
    return entropy(counts.values()) - entropy(marginal.values())


def slot(words):
    return conditional((g, 0 if i == 0 else 2 if i == len(w)-1 else 1)
                       for w in words for i, g in enumerate(w))


def ordering(words, key):
    rng = Random(seed(key, "shuffle"))
    shuffled = [tuple(rng.sample(w, len(w))) for w in words]
    obs, n = order_counts(words)
    null, check = order_counts(shuffled)
    if n != check:
        raise ValueError("Shuffle changed pair count")
    return dict(H_slot=slot(words), H_slot_shuffle=slot(shuffled), order_pairs=n,
                reversed_pairs=obs, reversed_shuffle=null, OrdViol=obs/n if n else None,
                OrdViol_shuffle=null/n if n else None)


def profile(words):
    counts = Counter(words)
    lengths = list(map(len, words))
    y = [log2(n) for n in sorted(counts.values(), reverse=True)]
    x = [log2(i+1) for i in range(len(y))]
    slope = None
    if len(y) > 1:
        mx, my = mean(x), mean(y)
        slope = fsum((a-mx)*(b-my) for a, b in zip(x, y)) / fsum((a-mx)**2 for a in x)
    return dict(tokens=len(words), V=len(counts), glyphs=sum(lengths),
                h1=entropy(Counter(g for w in words for g in w).values()),
                h2_in=conditional(pair for w in words for pair in zip(w, w[1:])),
                MeanL=mean(lengths) if words else None, SD=pstdev(lengths) if words else None,
                zipf=slope, top100=sum(n for _, n in counts.most_common(100))/len(words)
                if words else None)


def branching(pairs):
    if not pairs:
        return None
    return (conditional(pairs) + conditional((b, a) for a, b in pairs)) / 2


def boundaries(lines, key):
    rng = Random(seed(key, "cuts"))
    pairs = {k: [] for k in ("space", "inside", "bigram", "random")}
    history = defaultdict(lambda: deque(maxlen=2))
    repeats = tokens = 0
    for page, words in lines:
        prev = history[page]
        repeats += sum(any(word in old for old in prev) for word in words)
        tokens += len(words)
        prev.append(set(words))
        signs, cuts = [], set()
        for w in words:
            if signs:
                cuts.add(len(signs))
            signs.extend(w)
        random_cuts = set(rng.sample(range(1, len(signs)), len(cuts)))
        for i, pair in enumerate(zip(signs, signs[1:]), 1):
            pairs["space" if i in cuts else "inside"].append(pair)
            if i % 2 == 0:
                pairs["bigram"].append(pair)
            if i in random_cuts:
                pairs["random"].append(pair)
    result = dict(h2_sp=conditional(pairs["space"]), local_repeat=repeats/tokens if tokens else None)
    for name, sample in pairs.items():
        result["cuts_" + name] = len(sample)
        result["branch_" + name] = branching(sample)
    gaps = []
    for name in ("inside", "bigram", "random"):
        a, b = result["branch_space"], result["branch_" + name]
        gap = None if a is None or b is None else a - b
        result["delta_" + name] = gap
        gaps.append(gap)
    result["above_all"] = None if None in gaps else min(gaps) > 0
    return result


def candidates(word):
    yield word[:0], word, word[:0]
    for p in range(3):
        for s in range(4):
            if p+s and len(word)-p-s >= 2:
                end = len(word)-s
                yield word[:p], word[p:end], word[end:]


def segment(words):
    freq, support = Counter(words), Counter()
    choices = {w: list(candidates(w)) for w in freq}
    for w, options in choices.items():
        for stem in {item[1] for item in options}:
            support[stem] += freq[w]

    def score(item):
        p, stem, s = item
        cost = len(p) + len(s)
        return support[stem] / (2**cost), -cost, -len(p)

    selected = {w: max(options, key=score) for w, options in choices.items()}
    endings, beginnings, families = Counter(), Counter(), defaultdict(Counter)
    split = 0
    for w, (p, stem, s) in selected.items():
        if p + stem + s != w:
            raise ValueError("Segmentation lost signs")
        paradigm = families[stem]
        if s:
            paradigm["".join(s)] += freq[w]
            endings["".join(s)] += freq[w]
        if p:
            beginnings["".join(p)] += freq[w]
        if p or s:
            split += freq[w]
    hist = Counter(len(s) for s in families.values())
    # Publish distributions, without stem text or reversible record identifiers.
    paradigms = sorted((dict(sorted(v.items())) for v in families.values() if len(v) >= 2),
                       key=lambda v: (-len(v), -sum(v.values()), tuple(v.items())))
    info = dict(types=len(freq), alternatives=sum(map(len, choices.values())), segmented=split,
                segmented_share=split/len(words) if words else None, stems=len(families),
                prefix_counts=beginnings, suffix_counts=endings,
                suffixes_per_stem={str(k): v for k, v in hist.items()},
                multi_ending_stems=len(paradigms), multi_ending_paradigms=paradigms)
    return selected, info


def permutation(rows, key, test, draws=DRAWS):
    """Permute within strata. Marginals are fixed, only joint entropy changes."""
    strata = defaultdict(list)
    left, right = {}, {}
    for group, a, b in rows:
        strata[group].append((left.setdefault(a, len(left)), right.setdefault(b, len(right))))
    n = sum(map(len, strata.values()))
    out = dict(test=test, pairs=n, strata=len(strata), draws=draws, MI=None, null_mean=None,
               null_sd=None, excess=None, exceedances=None, p=None, p_bonferroni=None)
    if not n:
        return out
    x, y = np.array([row for group in strata.values() for row in group], dtype=np.int64).T.copy()
    rng = np.random.default_rng(seed(key, test))
    # Precompute c log(c) and use the same marginal term for every permutation.
    lookup = np.arange(n+1, dtype=float)
    lookup *= np.log2(np.maximum(lookup, 1))
    constant = entropy(Counter(x).values()) + entropy(Counter(y).values()) - log2(n)
    x *= len(right)

    def mi():
        return round(float(constant + lookup[np.bincount(x+y)].sum()/n), 12)

    observed = mi()
    chunks, pos = [], 0
    for group in strata.values():
        if len(group) > 1:
            chunks.append(y[pos:pos+len(group)])
        pos += len(group)
    null = []
    for _ in range(draws):
        for chunk in chunks:
            rng.shuffle(chunk)
        null.append(mi())
    k = sum(v >= observed for v in null)
    p = (1+k)/(1+draws)
    out.update(MI=observed, null_mean=mean(null), null_sd=pstdev(null),
               excess=observed-mean(null), exceedances=k, p=p, p_bonferroni=min(1., 4*p))
    return out


def harmony(words, chosen, key):
    for d in (2, 3, 4):
        yield permutation((((len(w), i), w[i], w[i+d]) for w in words
                           for i in range(len(w)-d)), key, f"d{d}")
    yield permutation((((len(stem), len(s)), stem[0], s) for w in words
                       for _, stem, s in [chosen[w]] if s), key, "stem_suffix")
