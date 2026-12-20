"""Deterministic non-linguistic generators (H8.2) calibrated on ZL3b Development.

Implements:
- G01_timm_schinner: copy-and-mutate self-citation generator (previous 3 lines).
- G02_cardan_grille: Rugg-style 12x12 (prefix, core, suffix) grille generator.
"""
from collections import Counter, deque
from hashlib import sha256
import json
from random import Random

DEFAULT_SEED = 20261220
GENERATORS = ("G01_timm_schinner", "G02_cardan_grille")


def _canonical_sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def _stream_rng(seed, *parts):
    key = "|".join([str(seed), *(str(p) for p in parts)])
    return Random(int.from_bytes(sha256(key.encode("utf8")).digest(), "big"))


def _split_three_chunks(signs):
    """Split a sign sequence deterministically into (prefix, core, suffix) tuples."""
    n = len(signs)
    if n <= 2:
        return (signs[0],) if n >= 1 else (), (), (signs[1],) if n == 2 else ()
    if n == 3:
        return (signs[0],), (signs[1],), (signs[2],)
    p = max(1, min(2, n // 3))
    s = max(1, min(2, n // 3))
    return tuple(signs[:p]), tuple(signs[p:n - s]), tuple(signs[n - s:])


def _top_chunks(counter, k=12, fallback=(("o",),)):
    ranked = sorted(counter, key=lambda c: (-counter[c], c))[:k]
    if not ranked:
        ranked = list(fallback)
    while len(ranked) < k:
        ranked.append(ranked[len(ranked) % len(ranked)])
    return [list(c) for c in ranked]


def calibrate_generators(dev_lines, seed=DEFAULT_SEED):
    """Calibrate generator tables strictly from ZL3b Development lines."""
    glyph_counts = Counter()
    length_counts = Counter()
    prefixes, cores, suffixes = Counter(), Counter(), Counter()
    all_words = []

    for line in dev_lines:
        for w in line["words"]:
            if not w:
                continue
            signs = tuple(w) if isinstance(w, (list, tuple)) else tuple(w)
            glyph_counts.update(signs)
            length_counts[len(signs)] += 1
            p, c, s = _split_three_chunks(signs)
            if p:
                prefixes[p] += 1
            if c:
                cores[c] += 1
            if s:
                suffixes[s] += 1
            all_words.append(list(signs))

    if not glyph_counts or not all_words:
        raise ValueError("Empty Development lines for generator calibration")

    sorted_glyphs = sorted(glyph_counts)
    glyph_weights = [glyph_counts[g] for g in sorted_glyphs]
    sorted_lengths = sorted(length_counts)
    length_weights = [length_counts[L] for L in sorted_lengths]

    # Deterministic 100-word starter lexicon drawn from Development distributions.
    rng = _stream_rng(seed, "starter_lexicon")
    starter_lexicon = []
    for _ in range(100):
        length = rng.choices(sorted_lengths, weights=length_weights, k=1)[0]
        word = rng.choices(sorted_glyphs, weights=glyph_weights, k=length)
        starter_lexicon.append(word)

    params = {
        "seed": seed,
        "glyphs": sorted_glyphs,
        "glyph_weights": glyph_weights,
        "lengths": sorted_lengths,
        "length_weights": length_weights,
        "starter_lexicon": starter_lexicon,
        "p_copy": 0.85,
        "p_exact_copy": 0.25,
        "grille_size": 12,
        "prefixes": _top_chunks(prefixes, 12, fallback=(("o",),)),
        "cores": _top_chunks(cores, 12, fallback=(("e",),)),
        "suffixes": _top_chunks(suffixes, 12, fallback=(("y",),)),
    }
    return {"params": params, "sha256": _canonical_sha256(params)}


def _mutate_word(word, rng, glyphs, glyph_weights):
    w = list(word)
    n_mut = rng.choice((1, 2))
    for _ in range(n_mut):
        if not w:
            w.append(rng.choices(glyphs, weights=glyph_weights, k=1)[0])
            continue
        pos = rng.randrange(len(w))
        w[pos] = rng.choices(glyphs, weights=glyph_weights, k=1)[0]
    return w


def _generate_timm_schinner(line_specs, params, split_name, seed):
    rng = _stream_rng(seed, "G01_timm_schinner", split_name)
    glyphs = params["glyphs"]
    glyph_weights = params["glyph_weights"]
    starter = params["starter_lexicon"]
    p_copy = params["p_copy"]
    p_exact = params["p_exact_copy"]
    history = deque(maxlen=3)
    out_lines = []

    for spec in line_specs:
        n = spec["n_words"]
        recent = [w for prev_line in history for w in prev_line]
        words = []
        for _ in range(n):
            if recent and rng.random() < p_copy:
                base = rng.choice(recent)
                if rng.random() < p_exact:
                    w = list(base)
                else:
                    w = _mutate_word(base, rng, glyphs, glyph_weights)
            else:
                base = rng.choice(starter)
                w = _mutate_word(base, rng, glyphs, glyph_weights)
            words.append("".join(w))
        history.append([list(w) for w in words])
        out_lines.append({
            "page": spec["page"],
            "group": spec["group"],
            "split": split_name,
            "currier": spec["currier"],
            "layer": spec["layer"],
            "is_para_end": spec["is_para_end"],
            "words": words,
        })
    return out_lines


def _generate_cardan_grille(line_specs, params, split_name, seed):
    rng = _stream_rng(seed, "G02_cardan_grille", split_name)
    size = params["grille_size"]
    prefixes = params["prefixes"]
    cores = params["cores"]
    suffixes = params["suffixes"]

    # Deterministic 12x12 grille offset per split; sliding window steps through cells.
    row = rng.randrange(size)
    col = rng.randrange(size)
    step = 0
    out_lines = []

    for spec in line_specs:
        n = spec["n_words"]
        words = []
        for _ in range(n):
            # Sliding grille window over (prefix, core, suffix) slots.
            p = prefixes[(row + step) % size]
            c = cores[(col + step * 3 + (step // size)) % size]
            s = suffixes[(row + col + step * 5) % size]
            words.append("".join(p + c + s))
            step += 1
            if step % size == 0:
                row = (row + 1) % size
                col = (col + rng.choice((1, 2, 3))) % size
        out_lines.append({
            "page": spec["page"],
            "group": spec["group"],
            "split": split_name,
            "currier": spec["currier"],
            "layer": spec["layer"],
            "is_para_end": spec["is_para_end"],
            "words": words,
        })
    return out_lines


def generate_corpus(name, line_specs, frozen_params, split_name, seed=DEFAULT_SEED):
    """Generate a deterministic synthetic corpus matching ZL3b line/paragraph specs."""
    if name not in GENERATORS:
        raise ValueError(f"Unknown generator: {name}")
    params = frozen_params["params"]
    if name == "G01_timm_schinner":
        return _generate_timm_schinner(line_specs, params, split_name, seed)
    return _generate_cardan_grille(line_specs, params, split_name, seed)
