"""Orthographic resegmentation, atomic EVA tokenization, and V/C polarity-constrained
character mapping optimizer (H12.0 / Exp14).

Extends ``voynich.mapping.optimizer`` (Prepared, Model, evaluate) with:
- Development-only unsupervised edge-PMI resegmentation (R1_merge, R2_merge_split_qo).
- Greedy left-to-right atomic EVA tokenization (cth, ckh, cph, cfh, ch, sh, ee, ii).
- Vowel/Consonant polarity-locked simulated annealing (Pole-V -> target vowels,
  Pole-C -> target consonants).
- Standard within-word and class-preserving within-word V/C shuffled null controls.
"""
from collections import Counter
from hashlib import sha256
import json
import math
from random import Random

import numpy as np

from voynich.encodings.dr005_mechanisms import compute_edge_mi
from voynich.mapping import optimizer as opt
from voynich.transcription import ivtff

SEED = 20261224
RESTARTS = 4
STEPS = 120
N_NULL = 199
PERM_DRAWS = 199

MIN_EDGE_COUNT = 20
MIN_EDGE_PMI = 1.50

TARGET_VOWELS = frozenset("aeiouàâäèìîòöùûüı")
POLE_V = frozenset({"a", "e", "ee", "o", "y", "i", "ii"})
POLE_C = frozenset({
    "k", "t", "p", "f", "d", "l", "r", "s", "n", "m", "q",
    "ch", "sh", "cth", "ckh", "cph", "cfh",
    "h", "g", "c", "x", "v",
})
ATOMIC_3 = frozenset({"cth", "ckh", "cph", "cfh"})
ATOMIC_2 = frozenset({"ch", "sh", "ee", "ii"})


def canonical_bytes(obj):
    return (
        json.dumps(
            obj,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def canonical_sha256(obj):
    return sha256(canonical_bytes(obj)).hexdigest()


def stream_rng(seed, *parts):
    key = "|".join(map(str, (seed, *parts)))
    return Random(int.from_bytes(sha256(key.encode("utf-8")).digest(), "big"))


# ---------------------------------------------------------------------------
# Part 1: Unsupervised Orthographic Resegmentation (Development-only fitting)
# ---------------------------------------------------------------------------

def fit_reseg_rules(dev_p_lines, *, min_count=MIN_EDGE_COUNT, min_pmi=MIN_EDGE_PMI):
    """Learn 1-char and 2-char adjacent-word merge rules strictly on Development P-layer lines."""
    c_left1, c_right1, c_pair1 = Counter(), Counter(), Counter()
    c_left2, c_right2, c_pair2 = Counter(), Counter(), Counter()
    n1 = 0
    n2 = 0

    for ln in dev_p_lines:
        words = ln["words"]
        for a, b in zip(words, words[1:]):
            if a and b:
                c_left1[a[-1]] += 1
                c_right1[b[0]] += 1
                c_pair1[(a[-1], b[0])] += 1
                n1 += 1
            if len(a) >= 2 and len(b) >= 2:
                c_left2[a[-2:]] += 1
                c_right2[b[:2]] += 1
                c_pair2[(a[-2:], b[:2])] += 1
                n2 += 1

    rules_1 = []
    details_1 = []
    if n1 > 0:
        for (l, r), cnt in sorted(c_pair1.items()):
            if cnt >= min_count:
                pmi = math.log2((cnt * n1) / (c_left1[l] * c_right1[r]))
                if pmi >= min_pmi:
                    rules_1.append([l, r])
                    details_1.append({"left": l, "right": r, "count": cnt, "pmi_bits": pmi})

    rules_2 = []
    details_2 = []
    if n2 > 0:
        for (l, r), cnt in sorted(c_pair2.items()):
            if cnt >= min_count:
                pmi = math.log2((cnt * n2) / (c_left2[l] * c_right2[r]))
                if pmi >= min_pmi:
                    rules_2.append([l, r])
                    details_2.append({"left": l, "right": r, "count": cnt, "pmi_bits": pmi})

    details_1.sort(key=lambda d: (-d["pmi_bits"], -d["count"], d["left"], d["right"]))
    details_2.sort(key=lambda d: (-d["pmi_bits"], -d["count"], d["left"], d["right"]))

    payload = {
        "min_count": min_count,
        "min_pmi": min_pmi,
        "n_pairs_1": n1,
        "n_pairs_2": n2,
        "rules_1": rules_1,
        "rules_2": rules_2,
    }
    return {
        **payload,
        "details_1": details_1,
        "details_2": details_2,
        "sha256": canonical_sha256(payload),
    }


def apply_r1_merge(lines, frozen_rules):
    """Apply frozen R1_merge rules within each line (left-to-right, single pass, max 1 merge/pair)."""
    r1 = {tuple(x) for x in frozen_rules["rules_1"]}
    r2 = {tuple(x) for x in frozen_rules["rules_2"]}
    out = []
    merges = 0
    for ln in lines:
        words = ln["words"]
        merged = []
        i = 0
        n = len(words)
        while i < n:
            if i + 1 < n:
                a, b = words[i], words[i + 1]
                hit = (a[-1], b[0]) in r1 or (
                    len(a) >= 2 and len(b) >= 2 and (a[-2:], b[:2]) in r2
                )
                if hit:
                    merged.append(a + b)
                    merges += 1
                    i += 2
                    continue
            merged.append(words[i])
            i += 1
        new_ln = dict(ln)
        new_ln["words"] = merged
        out.append(new_ln)
    return out, merges


def apply_r2_split_qo(r1_lines):
    """Apply R2_merge_split_qo on top of R1_merge: split 'qo...' (len >= 4) into 'qo' + rest."""
    out = []
    splits = 0
    for ln in r1_lines:
        new_words = []
        for w in ln["words"]:
            if len(w) >= 4 and w.startswith("qo"):
                new_words.append("qo")
                new_words.append(w[2:])
                splits += 1
            else:
                new_words.append(w)
        new_ln = dict(ln)
        new_ln["words"] = new_words
        out.append(new_ln)
    return out, splits


def char_conditional_entropies(words):
    """Compute within-word raw-character bigram H(c_i | c_{i-1}) and trigram H(c_i | c_{i-2}, c_{i-1}) in bits."""
    c1 = Counter()
    c2 = Counter()
    c3 = Counter()
    n2 = 0
    n3 = 0
    for w in words:
        L = len(w)
        if L >= 2:
            for i in range(L - 1):
                c1[w[i]] += 1
                c2[w[i : i + 2]] += 1
                n2 += 1
        if L >= 3:
            for i in range(L - 2):
                c3[w[i : i + 3]] += 1
                n3 += 1

    # Conditional entropy H(Y|X) = -sum P(x,y) log2 P(y|x)
    h2 = 0.0
    if n2 > 0:
        ctx2 = Counter()
        for bg, cnt in c2.items():
            ctx2[bg[0]] += cnt
        for bg, cnt in c2.items():
            h2 -= (cnt / n2) * math.log2(cnt / ctx2[bg[0]])

    h3 = 0.0
    if n3 > 0:
        ctx3 = Counter()
        for tg, cnt in c3.items():
            ctx3[tg[:2]] += cnt
        for tg, cnt in c3.items():
            h3 -= (cnt / n3) * math.log2(cnt / ctx3[tg[:2]])

    return h2, h3


def structural_metrics(lines, key, *, seed=SEED, draws=PERM_DRAWS):
    """Compute all Part 1 structural metrics on a line-segmented corpus."""
    words = [w for ln in lines for w in ln["words"] if w]
    n_tokens = len(words)
    n_types = len(set(words))
    ttr = (n_types / n_tokens) if n_tokens else 0.0
    mean_len = (sum(len(w) for w in words) / n_tokens) if n_tokens else 0.0
    h2, h3 = char_conditional_entropies(words)
    edge = compute_edge_mi(lines, key, seed=seed, draws=draws)
    return {
        "n_lines": len(lines),
        "tokens": n_tokens,
        "types": n_types,
        "ttr": ttr,
        "mean_len": mean_len,
        "H2_bits": h2,
        "H3_bits": h3,
        **edge,
    }


# ---------------------------------------------------------------------------
# Part 2: Atomic EVA Tokenization, Shuffled Nulls & Polarity-Locked Optimizer
# ---------------------------------------------------------------------------

def tokenize_atomic(word):
    """Greedy left-to-right atomic EVA tokenizer (cth/ckh/cph/cfh, ch/sh/ee/ii, then single signs)."""
    if isinstance(word, str):
        raw_signs = ivtff.SIGN.findall(word)
        if "".join(raw_signs) != word:
            raise ValueError(f"Unrecognized sign in word: {word!r}")
    else:
        raw_signs = list(word)

    out = []
    i = 0
    n = len(raw_signs)
    while i < n:
        if i + 3 <= n:
            s3 = "".join(raw_signs[i : i + 3])
            if s3 in ATOMIC_3:
                out.append(s3)
                i += 3
                continue
        if i + 2 <= n:
            s2 = "".join(raw_signs[i : i + 2])
            if s2 in ATOMIC_2:
                out.append(s2)
                i += 2
                continue
        out.append(raw_signs[i])
        i += 1
    return tuple(out)


def shuffled_free(atomic_words, model_name, draw, split, *, seed=SEED):
    """Standard within-word atomic-sign shuffle."""
    r = stream_rng(seed, "shuffle_free", model_name, draw, split)
    result = []
    for word in atomic_words:
        chars = list(word)
        r.shuffle(chars)
        result.append(tuple(chars))
    return result


def shuffled_polarity(atomic_words, model_name, draw, split, *, seed=SEED):
    """Class-preserving within-word V/C shuffle (preserves exact Pole-V / Pole-C skeleton)."""
    r = stream_rng(seed, "shuffle_polarity", model_name, draw, split)
    result = []
    for word in atomic_words:
        chars = list(word)
        v_idx = [i for i, c in enumerate(chars) if c in POLE_V]
        c_idx = [i for i, c in enumerate(chars) if c in POLE_C]
        if len(v_idx) > 1:
            v_vals = [chars[i] for i in v_idx]
            r.shuffle(v_vals)
            for idx, val in zip(v_idx, v_vals):
                chars[idx] = val
        if len(c_idx) > 1:
            c_vals = [chars[i] for i in c_idx]
            r.shuffle(c_vals)
            for idx, val in zip(c_idx, c_vals):
                chars[idx] = val
        result.append(tuple(chars))
    return result


def allowed_target_indices(slot_list, alphabet, *, polarity=False):
    """Return allowed target alphabet index tuples for each base slot."""
    all_idx = tuple(range(len(alphabet)))
    if not polarity:
        return [all_idx for _ in slot_list]
    v_idx = tuple(i for i, c in enumerate(alphabet) if c in TARGET_VOWELS)
    c_idx = tuple(i for i, c in enumerate(alphabet) if c not in TARGET_VOWELS)
    if not v_idx or not c_idx:
        raise ValueError("Target alphabet must contain both vowels and consonants")
    allowed = []
    for tag, sign in slot_list:
        if tag != "base":
            allowed.append(all_idx)
        elif sign in POLE_V:
            allowed.append(v_idx)
        elif sign in POLE_C:
            allowed.append(c_idx)
        else:
            allowed.append(all_idx)
    return allowed


def _make_fast_utility(prepared, model):
    """Build an exact, mathematically equivalent vectorized utility evaluator for SA inner loops."""
    mT = np.ascontiguousarray(prepared.matrix.T)
    lengths = prepared.lengths
    n_words = len(lengths)
    wf = prepared.weights.astype(np.float64) / prepared.n
    inv_types = 1.0 / n_words

    g2, w2 = prepared.grams[0]
    g3, w3 = prepared.grams[1]
    has_g2 = len(g2) > 0
    has_g3 = len(g3) > 0
    if has_g2:
        g2_0 = np.ascontiguousarray(g2[:, 0])
        g2_1 = np.ascontiguousarray(g2[:, 1])
        w2n = w2.astype(np.float64) / w2.sum()
    if has_g3:
        g3_0 = np.ascontiguousarray(g3[:, 0])
        g3_1 = np.ascontiguousarray(g3[:, 1])
        g3_2 = np.ascontiguousarray(g3[:, 2])
        w3n = w3.astype(np.float64) / w3.sum()

    A = model.unknown + 1
    t2f = np.ascontiguousarray(model.loss[0].ravel())
    t3f = np.ascontiguousarray(model.loss[1].ravel())
    trie = model.trie
    trie_f = np.ascontiguousarray(trie.ravel())
    term = model.terminal
    count = min(mT.shape[0], model.depth)

    def eval_utility(padded):
        hits = np.zeros(n_words, dtype=bool)
        if count > 0:
            state = trie[1, padded[mT[0]]]
            if term[state].any():
                hits |= term[state] & (lengths > 0)
            active = np.flatnonzero(state)
            if active.size:
                st = state[active]
                for j in range(1, count):
                    st = trie_f[st * A + padded[mT[j, active]]]
                    nz = st != 0
                    if not nz.any():
                        break
                    active = active[nz]
                    st = st[nz]
                    tm = term[st] & (lengths[active] > j)
                    if tm.any():
                        hits[active[tm]] = True
        x = float(wf[hits].sum()) if hits.any() else 0.0
        y = int(hits.sum()) * inv_types
        ce2 = float(np.dot(t2f[padded[g2_0] * A + padded[g2_1]], w2n)) if has_g2 else 0.0
        ce3 = float(np.dot(t3f[(padded[g3_0] * A + padded[g3_1]) * A + padded[g3_2]], w3n)) if has_g3 else 0.0
        return 2.0 * (x + y) - 0.5 * (ce2 + ce3)

    return eval_utility


def fit_constrained(
    prepared,
    model,
    model_name,
    draw,
    *,
    polarity=False,
    seed=SEED,
    restarts=RESTARTS,
    steps=STEPS,
):
    """Deterministic simulated annealing with optional V/C polarity lock.

    Only a Development ``opt.Prepared`` object should be passed by the caller.
    """
    a = len(model.alphabet)
    if a < 2 or restarts < 1 or steps < 2:
        raise ValueError("Invalid optimizer budget")

    allowed = allowed_target_indices(prepared.slot_list, model.alphabet, polarity=polarity)
    n_slots = len(prepared.slot_list)
    mutable_slots = [j for j in range(n_slots) if len(allowed[j]) > 1]
    if not mutable_slots:
        raise ValueError("No mutable slots")

    eval_utility = _make_fast_utility(prepared, model)
    padded = np.empty(n_slots + 1, dtype=np.int32)
    padded[n_slots] = model.unknown

    best = None
    best_values = None
    selected = None
    evaluations = 0

    for restart in range(restarts):
        r = stream_rng(seed, "anneal", model_name, draw, restart)
        for j in range(n_slots):
            padded[j] = allowed[j][r.randrange(len(allowed[j]))]
        score = eval_utility(padded)
        evaluations += 1
        if best is None or score > best:
            best, best_values, selected = score, padded[:n_slots].copy(), [restart, -1]

        for step in range(steps):
            j = mutable_slots[r.randrange(len(mutable_slots))]
            old = int(padded[j])
            choices = allowed[j]
            k = len(choices)
            pick = r.randrange(k - 1)
            nxt = choices[pick]
            if nxt == old:
                nxt = choices[k - 1]
            padded[j] = nxt
            candidate = eval_utility(padded)
            evaluations += 1
            temp = 0.5 * (0.01 / 0.5) ** (step / (steps - 1))
            u = r.random()
            accept = candidate >= score or u < math.exp((candidate - score) / temp)
            if accept:
                score = candidate
                if score > best:
                    best, best_values, selected = score, padded[:n_slots].copy(), [restart, step]
            else:
                padded[j] = old

    mapping_dict = {
        sign: model.alphabet[int(val)]
        for (_, sign), val in zip(prepared.slot_list, best_values)
    }
    return {
        "slots": [list(s) for s in prepared.slot_list],
        "values": best_values.tolist(),
        "mapping": "".join(model.alphabet[int(i)] for i in best_values),
        "mapping_dict": mapping_dict,
        "D": prepared.evaluate(best_values, model),
        "selected": selected,
        "evaluations": evaluations,
        "polarity": polarity,
    }


def decode_word_atomic(word, learned):
    """Decode a raw Voynich word string using a frozen atomic mapping_dict."""
    md = learned["mapping_dict"]
    return "".join(md.get(tok, opt.UNKNOWN) for tok in tokenize_atomic(word))
