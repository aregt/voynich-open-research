"""Three structural contradictions & natural-language separation metrics (H12.2 / Exp16).

Implements pure deterministic evaluators for:
- H12.2-a: Length-entropy contradiction (Development-frozen 14-step BPE vs. raw Validation
  and 4 GREEN natural-language plain + verbose 20-glyph codebook controls).
- H12.2-b: Affix-borne topic signal with matched-vocabulary-size random word-class
  partitioning control (primary Development Hand 2 Bio-B vs. Herbal-B, 999 permutations;
  secondary Validation Currier B Herbal-B vs. Pharma-Recipes-B, exact C(8,4)=70).
- H12.2-c: Absence of adjacent identical-word repetition suppression on unseen Validation
  (R0_raw and Development-frozen R1_merge) vs. 4 GREEN natural-language running texts
  (fixed-8 blocks + Validation line-length template, 199 within-line permutations).
"""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
from random import Random

import numpy as np

SEED = 20261226

# H12.2-a constants
K_BPE = 14
GREEN_LANGS = ("la", "it", "fi", "tr")
GREEN_WORD_COUNT = 4000
VERBOSE_RATIOS = (1.5, 2.0, 2.5)
VERBOSE_REPS = 5
VERBOSE_ALPHABET_SIZE = 20
VERBOSE_LEN_PROBS = {
    1.5: (0.55, 0.40, 0.05),
    2.0: (0.25, 0.50, 0.25),
    2.5: (0.05, 0.40, 0.55),
}
VAL_RAW_H2_MAX = 2.25
VAL_RAW_LEN_MAX = 5.50
VAL_BPE_H2_MIN = 2.90
VAL_BPE_LEN_MAX = 3.40
VAL_BPE_LEN_FAIL = 4.50
GREEN_PLAIN_LEN_MIN = 4.50
GREEN_PLAIN_H2_MIN = 2.90
GREEN_VERBOSE_H2_MAX = 2.25
GREEN_VERBOSE_LEN_MIN = 8.50

# H12.2-b constants
DEV_H2_PERM_DRAWS = 999
N_RAND_PARTITIONS = 25
H12_2B_PERM_P_MAX = 0.01
AFFIX_VIEWS = ("word", "stem", "suffix2", "prefix2")

# H12.2-c constants
ADJ_PERM_DRAWS = 199
ADJ_FIXED_BLOCK = 8
VAL_SUPP_RATIO_MIN = 0.85
GREEN_SUPP_RATIO_MAX = 0.70
GREEN_PARTIAL_MEAN_MAX = 0.50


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
# H12.2-a: Length-Entropy Contradiction (BPE-14 + Verbose Cipher Simulation)
# ---------------------------------------------------------------------------

def sequence_entropy_metrics(seqs):
    """Compute mean_len, vocab_size, unigram H1, and bigram conditional H2 (bits)."""
    n_words = len(seqs)
    if n_words == 0:
        return {
            "n_words": 0,
            "n_units": 0,
            "vocab_size": 0,
            "mean_len": 0.0,
            "H1_bits": 0.0,
            "H2_bits": 0.0,
        }

    c_uni = Counter()
    c_ctx = Counter()
    c_bi = Counter()
    n_units = 0
    n_bi = 0
    for s in seqs:
        L = len(s)
        n_units += L
        for x in s:
            c_uni[x] += 1
        if L >= 2:
            for i in range(L - 1):
                a = s[i]
                b = s[i + 1]
                c_ctx[a] += 1
                c_bi[(a, b)] += 1
                n_bi += 1

    h1 = 0.0
    if n_units > 0:
        for cnt in c_uni.values():
            p = cnt / n_units
            h1 -= p * math.log2(p)

    h2 = 0.0
    if n_bi > 0:
        for (a, _), cnt in c_bi.items():
            h2 -= (cnt / n_bi) * math.log2(cnt / c_ctx[a])

    return {
        "n_words": n_words,
        "n_units": n_units,
        "vocab_size": len(c_uni),
        "mean_len": n_units / n_words,
        "H1_bits": h1,
        "H2_bits": h2,
    }


def fit_bpe_merges(words, *, k=K_BPE):
    """Learn deterministic k-step BPE merges strictly on training words.

    At each step, select the within-word adjacent symbol pair maximizing count,
    breaking ties lexicographically ascending on (a, b).
    """
    seqs = [list(w) for w in words if w]
    merges = []
    trajectory = [{"step": 0, **sequence_entropy_metrics(seqs)}]

    for step in range(1, k + 1):
        pair_counts = Counter()
        for s in seqs:
            for i in range(len(s) - 1):
                pair_counts[(s[i], s[i + 1])] += 1
        if not pair_counts:
            break
        (a, b), cnt = min(pair_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ab = a + b
        merges.append({"step": step, "left": a, "right": b, "merged": ab, "dev_count": int(cnt)})

        new_seqs = []
        for s in seqs:
            out = []
            i = 0
            L = len(s)
            while i < L:
                if i + 1 < L and s[i] == a and s[i + 1] == b:
                    out.append(ab)
                    i += 2
                else:
                    out.append(s[i])
                    i += 1
            new_seqs.append(out)
        seqs = new_seqs
        trajectory.append({"step": step, **sequence_entropy_metrics(seqs)})

    freeze_payload = {
        "k": k,
        "merges": [[m["left"], m["right"], m["dev_count"]] for m in merges],
    }
    return {
        "k": k,
        "merges": merges,
        "trajectory": trajectory,
        "sha256": canonical_sha256(freeze_payload),
    }


def apply_bpe_merges(words, frozen_bpe):
    """Apply frozen Stage-1 BPE merge table in exact order (left-to-right non-overlapping)."""
    seqs = [list(w) for w in words if w]
    for m in frozen_bpe["merges"]:
        a = m["left"]
        b = m["right"]
        ab = m["merged"]
        new_seqs = []
        for s in seqs:
            out = []
            i = 0
            L = len(s)
            while i < L:
                if i + 1 < L and s[i] == a and s[i + 1] == b:
                    out.append(ab)
                    i += 2
                else:
                    out.append(s[i])
                    i += 1
            new_seqs.append(out)
        seqs = new_seqs
    return seqs


def verbose_encode_words(words, ratio, rng, *, alphabet_size=VERBOSE_ALPHABET_SIZE):
    """Deterministically verbose-encode words with a 20-glyph 1..3-glyph codebook."""
    letters = sorted({ch for w in words for ch in w})
    glyphs = [chr(ord("A") + i) for i in range(alphabet_size)]
    probs = VERBOSE_LEN_PROBS[ratio]
    lengths = (1, 2, 3)
    codebook = {}
    for ch in letters:
        cw_len = rng.choices(lengths, weights=probs, k=1)[0]
        codebook[ch] = "".join(rng.choice(glyphs) for _ in range(cw_len))
    return ["".join(codebook[ch] for ch in w) for w in words]


def evaluate_green_verbose_controls(corpora, *, seed=SEED, word_count=GREEN_WORD_COUNT):
    """Evaluate 4 GREEN running-text controls (plain + deterministic verbose ratios)."""
    results = {}
    n_pass = 0
    for lang in GREEN_LANGS:
        words = list(corpora[lang][:word_count])
        if len(words) != word_count:
            raise ValueError(f"Expected {word_count} words for GREEN {lang}, got {len(words)}")
        plain = sequence_entropy_metrics([list(w) for w in words])
        plain_ok = (
            plain["mean_len"] >= GREEN_PLAIN_LEN_MIN
            and plain["H2_bits"] >= GREEN_PLAIN_H2_MIN
        )

        ratios_out = {}
        low_h2_ratios = []
        for ratio in VERBOSE_RATIOS:
            r_key = f"{ratio:.1f}"
            rep_lens = []
            rep_h1s = []
            rep_h2s = []
            for rep in range(VERBOSE_REPS):
                rng = stream_rng(seed, "h12_2a_verbose", lang, r_key, rep)
                enc = verbose_encode_words(words, ratio, rng)
                m = sequence_entropy_metrics([list(w) for w in enc])
                rep_lens.append(m["mean_len"])
                rep_h1s.append(m["H1_bits"])
                rep_h2s.append(m["H2_bits"])
            mean_len = sum(rep_lens) / len(rep_lens)
            mean_h1 = sum(rep_h1s) / len(rep_h1s)
            mean_h2 = sum(rep_h2s) / len(rep_h2s)
            reaches_low_h2 = mean_h2 <= GREEN_VERBOSE_H2_MAX
            if reaches_low_h2:
                low_h2_ratios.append((ratio, mean_len, mean_h2))
            ratios_out[r_key] = {
                "ratio": ratio,
                "replicates": VERBOSE_REPS,
                "mean_len": mean_len,
                "mean_len_min": min(rep_lens),
                "mean_len_max": max(rep_lens),
                "H1_bits": mean_h1,
                "H2_bits": mean_h2,
                "H2_bits_min": min(rep_h2s),
                "H2_bits_max": max(rep_h2s),
                "reaches_low_h2": reaches_low_h2,
                "exceeds_len_floor": mean_len >= GREEN_VERBOSE_LEN_MIN,
            }

        verbose_ok = bool(low_h2_ratios) and all(
            ml >= GREEN_VERBOSE_LEN_MIN for _, ml, _ in low_h2_ratios
        )
        contradiction_pass = bool(plain_ok and verbose_ok)
        if contradiction_pass:
            n_pass += 1

        results[lang] = {
            "word_count": word_count,
            "plain": plain,
            "plain_pass": plain_ok,
            "verbose": ratios_out,
            "low_h2_ratios": [f"{r:.1f}" for r, _, _ in low_h2_ratios],
            "min_len_at_low_h2": min((ml for _, ml, _ in low_h2_ratios), default=None),
            "verbose_pass": verbose_ok,
            "contradiction_pass": contradiction_pass,
        }

    return {
        "languages": results,
        "n_passed": n_pass,
        "n_total": len(GREEN_LANGS),
        "all_passed": n_pass == len(GREEN_LANGS),
    }


def evaluate_h12_2a(dev_r0_words, val_r0_words, frozen_bpe14, corpora, *, seed=SEED):
    """Evaluate H12.2-a on Development (descriptive), Validation (confirmatory), and GREEN."""
    dev_raw = sequence_entropy_metrics([list(w) for w in dev_r0_words])
    dev_bpe14 = sequence_entropy_metrics(apply_bpe_merges(dev_r0_words, frozen_bpe14))
    val_raw = sequence_entropy_metrics([list(w) for w in val_r0_words])
    val_bpe14 = sequence_entropy_metrics(apply_bpe_merges(val_r0_words, frozen_bpe14))
    green = evaluate_green_verbose_controls(corpora, seed=seed)

    val_raw_ok = (
        val_raw["H2_bits"] <= VAL_RAW_H2_MAX
        and val_raw["mean_len"] <= VAL_RAW_LEN_MAX
    )
    val_bpe_ok = (
        val_bpe14["H2_bits"] >= VAL_BPE_H2_MIN
        and val_bpe14["mean_len"] <= VAL_BPE_LEN_MAX
    )
    if val_raw_ok and val_bpe_ok and green["all_passed"]:
        verdict = "H12_2A_PASS"
    elif (not val_raw_ok and not val_bpe_ok) or val_bpe14["mean_len"] >= VAL_BPE_LEN_FAIL:
        verdict = "H12_2A_FAIL"
    else:
        verdict = "H12_2A_PARTIAL"

    return {
        "development": {
            "raw": dev_raw,
            "bpe14": dev_bpe14,
        },
        "validation": {
            "raw": val_raw,
            "bpe14": val_bpe14,
            "raw_threshold_pass": val_raw_ok,
            "bpe14_threshold_pass": val_bpe_ok,
        },
        "green_controls": green,
        "decision": {
            "verdict": verdict,
            "val_raw_pass": val_raw_ok,
            "val_bpe14_pass": val_bpe_ok,
            "green_passed": green["n_passed"],
            "green_total": green["n_total"],
        },
    }


# ---------------------------------------------------------------------------
# H12.2-b: Affix-Borne Topic Signal (Matched Vocabulary-Size Control)
# ---------------------------------------------------------------------------

def view_token(word, view_name):
    if view_name == "word":
        return word
    if view_name == "stem":
        return word[:-2] if len(word) > 2 else "_"
    if view_name == "suffix2":
        return word[-2:]
    if view_name == "prefix2":
        return word[:2]
    raise ValueError(f"Unknown view: {view_name!r}")


def _jsd_batch(a_counts, b_counts):
    """Exact base-2 Jensen-Shannon divergence (bits) for batched count matrices."""
    na = a_counts.sum(axis=-1, keepdims=True)
    nb = b_counts.sum(axis=-1, keepdims=True)
    p = np.divide(a_counts, na, out=np.zeros_like(a_counts), where=na > 0.0)
    q = np.divide(b_counts, nb, out=np.zeros_like(b_counts), where=nb > 0.0)
    m = 0.5 * (p + q)
    with np.errstate(divide="ignore", invalid="ignore"):
        tp = np.where(p > 0.0, p * np.log2(p / m), 0.0)
        tq = np.where(q > 0.0, q * np.log2(q / m), 0.0)
    return 0.5 * (tp.sum(axis=-1) + tq.sum(axis=-1))


def _build_page_matrix(page_names, pages_tokens, token_map_fn):
    """Build deterministic (n_pages, K) float64 count matrix for a token view/partition."""
    vocab = sorted({token_map_fn(w) for p in page_names for w in pages_tokens[p]})
    idx = {k: i for i, k in enumerate(vocab)}
    mat = np.zeros((len(page_names), len(vocab)), dtype=np.float64)
    for pi, p in enumerate(page_names):
        for w in pages_tokens[p]:
            mat[pi, idx[token_map_fn(w)]] += 1.0
    return mat, len(vocab)


def _score_matrix_against_masks(mat, obs_mask, perm_masks, *, exact=False):
    """Score observed JSD and permutation null distribution from count matrix + masks."""
    total = mat.sum(axis=0)
    a_obs = obs_mask @ mat
    b_obs = total - a_obs
    jsd_obs = float(_jsd_batch(a_obs, b_obs))

    a_perm = perm_masks @ mat
    b_perm = total[None, :] - a_perm
    jsd_perms = _jsd_batch(a_perm, b_perm)

    null_mean = float(jsd_perms.mean())
    null_sd = float(jsd_perms.std(ddof=1)) if len(jsd_perms) > 1 else 0.0
    null_max = float(jsd_perms.max())
    ge = int(np.sum(jsd_perms >= jsd_obs - 1e-12))
    if exact:
        p_val = ge / len(jsd_perms)
    else:
        p_val = (1 + ge) / (1 + len(jsd_perms))
    ratio = (jsd_obs / null_mean) if null_mean > 0.0 else 0.0
    return {
        "jsd_obs_bits": jsd_obs,
        "jsd_null_mean_bits": null_mean,
        "jsd_null_sd_bits": null_sd,
        "jsd_null_max_bits": null_max,
        "ratio": ratio,
        "n_ge": ge,
        "n_perms": int(len(jsd_perms)),
        "p_perm": float(p_val),
    }


def evaluate_topic_contrast_stratum(
    stratum_id,
    pages_tokens,
    page_labels,
    label_a,
    label_b,
    *,
    exact=False,
    n_perms=DEV_H2_PERM_DRAWS,
    n_rand_part=N_RAND_PARTITIONS,
    seed=SEED,
):
    """Evaluate word/stem/suffix2/prefix2 JSD ratios and matched-K random word partitions."""
    page_names = sorted(pages_tokens.keys())
    labels = [page_labels[p] for p in page_names]
    n_a = sum(1 for l in labels if l == label_a)
    n_b = sum(1 for l in labels if l == label_b)
    if n_a == 0 or n_b == 0 or (n_a + n_b) != len(page_names):
        raise ValueError(f"Invalid stratum {stratum_id}: n_a={n_a}, n_b={n_b}, total={len(page_names)}")

    n_pages = len(page_names)
    obs_mask = np.array([1.0 if l == label_a else 0.0 for l in labels], dtype=np.float64)

    if exact:
        combos = list(itertools.combinations(range(n_pages), n_a))
        perm_masks = np.zeros((len(combos), n_pages), dtype=np.float64)
        for ci, idxs in enumerate(combos):
            for idx_p in idxs:
                perm_masks[ci, idx_p] = 1.0
    else:
        rng = stream_rng(seed, "h12_2b_perm", stratum_id)
        perm_masks = np.zeros((n_perms, n_pages), dtype=np.float64)
        base_idx = list(range(n_pages))
        for pi in range(n_perms):
            pl = list(labels)
            rng.shuffle(pl)
            for j in base_idx:
                if pl[j] == label_a:
                    perm_masks[pi, j] = 1.0

    # Precompute word matrix once so matched-K random word partitions are just matrix projections.
    all_words = sorted({w for p in page_names for w in pages_tokens[p]})
    word_to_idx = {w: i for i, w in enumerate(all_words)}
    word_mat = np.zeros((n_pages, len(all_words)), dtype=np.float64)
    for pi, p in enumerate(page_names):
        for w in pages_tokens[p]:
            word_mat[pi, word_to_idx[w]] += 1.0

    views_out = {}
    for vname in AFFIX_VIEWS:
        if vname == "word":
            mat, k_size = word_mat, len(all_words)
        else:
            mat, k_size = _build_page_matrix(
                page_names, pages_tokens, lambda w, vn=vname: view_token(w, vn)
            )
        stats = _score_matrix_against_masks(mat, obs_mask, perm_masks, exact=exact)
        views_out[vname] = {"vocab_size": k_size, **stats}

    # Matched-vocabulary-size random word-class partitions for suffix2 and prefix2.
    matched_out = {}
    n_words_vocab = len(all_words)
    for target_view in ("suffix2", "prefix2"):
        k_target = views_out[target_view]["vocab_size"]
        if k_target > n_words_vocab:
            raise ValueError(f"Affix vocab {k_target} exceeds word vocab {n_words_vocab}")
        part_ratios = []
        part_obs = []
        part_null = []
        part_ps = []
        for rep in range(n_rand_part):
            rr = stream_rng(seed, "h12_2b_matched_part", stratum_id, target_view, rep)
            word_order = list(range(n_words_vocab))
            rr.shuffle(word_order)
            proj = np.zeros((n_words_vocab, k_target), dtype=np.float64)
            for pos, w_idx in enumerate(word_order):
                cls = pos if pos < k_target else rr.randrange(k_target)
                proj[w_idx, cls] = 1.0
            part_mat = word_mat @ proj
            st = _score_matrix_against_masks(part_mat, obs_mask, perm_masks, exact=exact)
            part_ratios.append(st["ratio"])
            part_obs.append(st["jsd_obs_bits"])
            part_null.append(st["jsd_null_mean_bits"])
            part_ps.append(st["p_perm"])

        mean_ratio = sum(part_ratios) / len(part_ratios)
        sd_ratio = float(np.std(part_ratios, ddof=1)) if len(part_ratios) > 1 else 0.0
        obs_ratio = views_out[target_view]["ratio"]
        n_beaten = sum(1 for r in part_ratios if obs_ratio > r + 1e-12)
        z_vs_part = ((obs_ratio - mean_ratio) / sd_ratio) if sd_ratio > 1e-12 else 0.0
        matched_out[target_view] = {
            "matched_k": k_target,
            "n_partitions": n_rand_part,
            "mean_jsd_obs_bits": sum(part_obs) / len(part_obs),
            "mean_jsd_null_bits": sum(part_null) / len(part_null),
            "mean_ratio": mean_ratio,
            "sd_ratio": sd_ratio,
            "min_ratio": min(part_ratios),
            "max_ratio": max(part_ratios),
            "mean_p_perm": sum(part_ps) / len(part_ps),
            "affix_ratio": obs_ratio,
            "delta_ratio_affix_minus_rand": obs_ratio - mean_ratio,
            "z_affix_vs_rand_partitions": z_vs_part,
            "n_partitions_beaten": n_beaten,
            "affix_exceeds_matched_mean": obs_ratio > mean_ratio,
        }

    tokens_a = sum(len(pages_tokens[p]) for p in page_names if page_labels[p] == label_a)
    tokens_b = sum(len(pages_tokens[p]) for p in page_names if page_labels[p] == label_b)
    return {
        "stratum_id": stratum_id,
        "label_a": label_a,
        "label_b": label_b,
        "n_pages_a": n_a,
        "n_pages_b": n_b,
        "tokens_a": tokens_a,
        "tokens_b": tokens_b,
        "word_vocab_size": n_words_vocab,
        "exact_enumeration": exact,
        "n_perms": int(len(perm_masks)),
        "p_min_combinatorial": (1.0 / len(perm_masks)) if exact else (1.0 / (1 + len(perm_masks))),
        "p_min_symmetric_jsd": (
            (2.0 / len(perm_masks)) if (exact and n_a == n_b) else (1.0 / (1 + len(perm_masks)))
        ),
        "views": views_out,
        "matched_word_rand": matched_out,
    }


def load_split_group_sections(manifest_path):
    """Map physical group -> canonical section from data/manifests/split_locked.csv."""
    group_sec = {}
    with Path(manifest_path).open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            group_sec[row["group"]] = row["section"]
    return group_sec


def evaluate_h12_2b_dev_hand2(dev_p_lines, *, seed=SEED):
    """Primary controlled comparison: Development Hand 2 Bio-B (15 pgs) vs Herbal-B (12 pgs)."""
    pages_tokens = defaultdict(list)
    page_labels = {}
    for ln in dev_p_lines:
        if ln["hand"] == "2" and ln["section"] in ("B", "H"):
            sec_label = "Bio-B" if ln["section"] == "B" else "Herbal-B"
            pages_tokens[ln["page"]].extend(w for w in ln["words"] if w)
            page_labels[ln["page"]] = sec_label

    res = evaluate_topic_contrast_stratum(
        "dev_h2",
        pages_tokens,
        page_labels,
        "Bio-B",
        "Herbal-B",
        exact=False,
        n_perms=DEV_H2_PERM_DRAWS,
        n_rand_part=N_RAND_PARTITIONS,
        seed=seed,
    )
    if res["n_pages_a"] != 15 or res["n_pages_b"] != 12:
        raise ValueError(
            f"Expected Dev Hand-2 15 Bio-B vs 12 Herbal-B pages, got {res['n_pages_a']} vs {res['n_pages_b']}"
        )

    suf_p_ok = res["views"]["suffix2"]["p_perm"] <= H12_2B_PERM_P_MAX
    pre_p_ok = res["views"]["prefix2"]["p_perm"] <= H12_2B_PERM_P_MAX
    suf_beats = res["matched_word_rand"]["suffix2"]["affix_exceeds_matched_mean"]
    pre_beats = res["matched_word_rand"]["prefix2"]["affix_exceeds_matched_mean"]

    if suf_p_ok and pre_p_ok and suf_beats and pre_beats:
        verdict = "H12_2B_PASS"
    elif suf_p_ok and pre_p_ok and (suf_beats or pre_beats):
        verdict = "H12_2B_PARTIAL"
    else:
        verdict = "H12_2B_VOCAB_SIZE_ARTIFACT"

    res["decision"] = {
        "verdict": verdict,
        "suffix2_p_ok": suf_p_ok,
        "prefix2_p_ok": pre_p_ok,
        "suffix2_beats_matched_rand": suf_beats,
        "prefix2_beats_matched_rand": pre_beats,
    }
    return res


def evaluate_h12_2b_val_currier_b(val_p_lines, group_sections, *, seed=SEED):
    """Secondary out-of-sample control: Validation Currier B Herbal-B (4) vs Pharma-Recipes-B (4)."""
    pages_tokens = defaultdict(list)
    page_labels = {}
    page_hands = {}
    for ln in val_p_lines:
        if ln["currier"] != "B":
            continue
        raw_sec = group_sections.get(ln["group"], "")
        if raw_sec == "Herbal":
            sec_label = "Herbal-B"
        elif raw_sec in ("Pharmaceutical", "Recipes"):
            sec_label = "Pharma-Recipes-B"
        else:
            continue
        pages_tokens[ln["page"]].extend(w for w in ln["words"] if w)
        page_labels[ln["page"]] = sec_label
        page_hands[ln["page"]] = ln["hand"]

    res = evaluate_topic_contrast_stratum(
        "val_currier_b",
        pages_tokens,
        page_labels,
        "Herbal-B",
        "Pharma-Recipes-B",
        exact=True,
        n_rand_part=N_RAND_PARTITIONS,
        seed=seed,
    )
    if res["n_pages_a"] != 4 or res["n_pages_b"] != 4:
        raise ValueError(
            f"Expected Val Currier-B 4 Herbal-B vs 4 Pharma-Recipes-B pages, "
            f"got {res['n_pages_a']} vs {res['n_pages_b']}"
        )
    hands_a = sorted({page_hands[p] for p, l in page_labels.items() if l == "Herbal-B"})
    hands_b = sorted({page_hands[p] for p, l in page_labels.items() if l == "Pharma-Recipes-B"})
    res["hands_a"] = hands_a
    res["hands_b"] = hands_b
    res["hand_confounded"] = len(set(hands_a) & set(hands_b)) == 0
    res["note"] = (
        "Secondary out-of-sample control: exact C(8,4)=70 enumeration yields combinatorial "
        "p_min=1/70=0.0143 (symmetric JSD p_min=2/70=0.0286 > 0.01), and Herbal-B ($H=2) vs. "
        "Pharma-Recipes-B ($H=3) is fully confounded with Davis scribe hand."
    )
    return res


# ---------------------------------------------------------------------------
# H12.2-c: Absence of Adjacent Identical-Word Repetition Suppression
# ---------------------------------------------------------------------------

def adjacent_repetition_stats(lines_words, key, *, draws=ADJ_PERM_DRAWS, seed=SEED):
    """Compute observed adjacent identical-word rate vs. within-line permutation expectation."""
    non_empty = [list(ws) for ws in lines_words if ws]
    n_pairs = sum(max(len(ws) - 1, 0) for ws in non_empty)
    obs_hits = sum(a == b for ws in non_empty for a, b in zip(ws, ws[1:]))
    rep_obs = (obs_hits / n_pairs) if n_pairs > 0 else 0.0

    rng = stream_rng(seed, "h12_2c_perm", key)
    null_rates = []
    for _ in range(draws):
        hits_d = 0
        for ws in non_empty:
            if len(ws) < 2:
                continue
            shuf = list(ws)
            rng.shuffle(shuf)
            for i in range(len(shuf) - 1):
                if shuf[i] == shuf[i + 1]:
                    hits_d += 1
        null_rates.append((hits_d / n_pairs) if n_pairs > 0 else 0.0)

    rep_exp = sum(null_rates) / len(null_rates)
    rep_exp_sd = float(np.std(null_rates, ddof=1)) if len(null_rates) > 1 else 0.0
    supp_ratio = (rep_obs / rep_exp) if rep_exp > 0.0 else None
    le_count = sum(1 for x in null_rates if x <= rep_obs + 1e-12)
    p_suppress = (1 + le_count) / (1 + draws)

    return {
        "n_lines": len(non_empty),
        "n_tokens": sum(len(ws) for ws in non_empty),
        "n_pairs": n_pairs,
        "obs_hits": obs_hits,
        "rep_obs": rep_obs,
        "rep_exp": rep_exp,
        "rep_exp_sd": rep_exp_sd,
        "suppression_ratio": supp_ratio,
        "p_suppress": p_suppress,
        "draws": draws,
    }


def partition_fixed_blocks(words, block_size=ADJ_FIXED_BLOCK):
    return [words[i : i + block_size] for i in range(0, len(words), block_size)]


def partition_by_length_template(words, line_lengths):
    """Partition words sequentially cycling through line_lengths until exhausted."""
    valid_lens = [L for L in line_lengths if L > 0]
    if not valid_lens:
        raise ValueError("Empty line-length template")
    out = []
    pos = 0
    idx = 0
    n = len(words)
    m = len(valid_lens)
    while pos < n:
        step = valid_lens[idx % m]
        out.append(words[pos : pos + step])
        pos += step
        idx += 1
    return out


def evaluate_h12_2c(dev_r0_lines, dev_r1_lines, val_r0_lines, val_r1_lines, corpora, *, seed=SEED):
    """Evaluate H12.2-c on Voynich (Val confirmatory + Dev descriptive) and 4 GREEN languages."""
    dev_r0 = adjacent_repetition_stats([ln["words"] for ln in dev_r0_lines], "dev_r0", seed=seed)
    dev_r1 = adjacent_repetition_stats([ln["words"] for ln in dev_r1_lines], "dev_r1", seed=seed)
    val_r0 = adjacent_repetition_stats([ln["words"] for ln in val_r0_lines], "val_r0", seed=seed)
    val_r1 = adjacent_repetition_stats([ln["words"] for ln in val_r1_lines], "val_r1", seed=seed)

    val_line_lens = [len(ln["words"]) for ln in val_r0_lines]
    green_fixed8 = {}
    green_template = {}
    for lang in GREEN_LANGS:
        words = list(corpora[lang][:GREEN_WORD_COUNT])
        if len(words) != GREEN_WORD_COUNT:
            raise ValueError(f"Expected {GREEN_WORD_COUNT} words for GREEN {lang}")
        f8_lines = partition_fixed_blocks(words, ADJ_FIXED_BLOCK)
        tmpl_lines = partition_by_length_template(words, val_line_lens)
        green_fixed8[lang] = adjacent_repetition_stats(f8_lines, f"green_{lang}_fixed8", seed=seed)
        green_template[lang] = adjacent_repetition_stats(tmpl_lines, f"green_{lang}_val_template", seed=seed)

    r0_ok = val_r0["suppression_ratio"] is not None and val_r0["suppression_ratio"] >= VAL_SUPP_RATIO_MIN
    r1_ok = val_r1["suppression_ratio"] is not None and val_r1["suppression_ratio"] >= VAL_SUPP_RATIO_MIN

    f8_ratios = [green_fixed8[lang]["suppression_ratio"] for lang in GREEN_LANGS]
    tmpl_ratios = [green_template[lang]["suppression_ratio"] for lang in GREEN_LANGS]
    green_f8_pass = sum(1 for r in f8_ratios if r is not None and r <= GREEN_SUPP_RATIO_MAX)
    green_tmpl_pass = sum(1 for r in tmpl_ratios if r is not None and r <= GREEN_SUPP_RATIO_MAX)
    green_f8_mean = sum(f8_ratios) / len(f8_ratios)
    green_tmpl_mean = sum(tmpl_ratios) / len(tmpl_ratios)

    min_val_ratio = min(
        r for r in (val_r0["suppression_ratio"], val_r1["suppression_ratio"]) if r is not None
    )
    all_green_below_val = all(r is not None and r < min_val_ratio for r in f8_ratios)

    if r0_ok and r1_ok and green_f8_pass == len(GREEN_LANGS):
        verdict = "H12_2C_PASS"
    elif (
        r0_ok
        and r1_ok
        and green_f8_pass == 3
        and green_f8_mean <= GREEN_PARTIAL_MEAN_MAX
        and all_green_below_val
    ) or ((r0_ok ^ r1_ok) and green_f8_pass >= 3):
        verdict = "H12_2C_PARTIAL"
    else:
        verdict = "H12_2C_FAIL"

    return {
        "development": {
            "R0_raw": dev_r0,
            "R1_merge": dev_r1,
        },
        "validation": {
            "R0_raw": val_r0,
            "R1_merge": val_r1,
        },
        "green_controls": {
            "fixed_8": green_fixed8,
            "val_template": green_template,
            "fixed_8_mean_ratio": green_f8_mean,
            "val_template_mean_ratio": green_tmpl_mean,
            "fixed_8_passed": green_f8_pass,
            "val_template_passed": green_tmpl_pass,
        },
        "decision": {
            "verdict": verdict,
            "val_r0_no_suppression": r0_ok,
            "val_r1_no_suppression": r1_ok,
            "green_fixed_8_passed": green_f8_pass,
            "green_val_template_passed": green_tmpl_pass,
            "green_total": len(GREEN_LANGS),
            "green_fixed_8_mean_ratio": green_f8_mean,
            "all_green_below_val": all_green_below_val,
        },
    }
