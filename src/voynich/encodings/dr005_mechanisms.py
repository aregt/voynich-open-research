"""DR-005 Historical Encoding Mechanisms & D03 Controls (H11.1 / Exp13).

Implements:
- D01: 1446-1447 Milanese Visconti-Sforza VC (vowel-consonant) syllabic +
  nomenclator cipher, learned strictly on Development prose and frozen via
  canonical SHA-256.
- D02: Cappelli / Notae Tironianae medical tachygraphy (brevigraph function
  words, brevigraph prefixes, medial vowel contraction, suffix suspension) +
  right-margin continuing line-end suspension, learned strictly on Development.
- D03a: Illustrated (Biological + Herbal-B) vs. Unillustrated (Recipes,
  Quire 20) Currier B P-layer line-end m/g internal control.
- D03b: Within-line adjacent-word edge-glyph mutual information I_edge (bits)
  with within-line word-shuffle permutation null.
"""
from collections import Counter
from hashlib import sha256
import json
import math
from random import Random

from voynich.encodings.catalog import _vowel

TOP_NOMENCLATOR = 80
TOP_VC = 32
TOP_FUNC = 12
TOP_PREFIX = 12
TOP_SUFFIX = 12

DEFAULT_SEED = 20261223
PERM_DRAWS = 199


def _canonical_sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def _stream_rng(seed, *parts):
    key = "|".join([str(seed), *(str(p) for p in parts)])
    return Random(int.from_bytes(sha256(key.encode("utf8")).digest(), "big"))


def bh_fdr(p_values):
    """Benjamini-Hochberg step-up FDR adjustment preserving input order."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda kv: (kv[1], kv[0]))
    adjusted = [0.0] * m
    running_min = 1.0
    for rank_idx in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_idx]
        rank = rank_idx + 1
        val = min(running_min, (p * m) / rank)
        running_min = min(1.0, val)
        adjusted[orig_idx] = running_min
    return adjusted


# ---------------------------------------------------------------------------
# D01: 1446-1447 Milanese Visconti-Sforza VC-Syllabic + Nomenclator Cipher
# ---------------------------------------------------------------------------

def fit_d01_tables(dev_prose_by_lang, *, top_nomenclator=TOP_NOMENCLATOR, top_vc=TOP_VC):
    """Fit Milanese VC-bigram and nomenclator tables strictly on Development prose."""
    tables = {}
    for lang in sorted(dev_prose_by_lang):
        words = list(dev_prose_by_lang[lang])
        if not words or any(not w or not w.isalpha() for w in words):
            raise ValueError(f"Expected nonempty alphabetic Development words for {lang}")

        word_counts = Counter(w for w in words if len(w) >= 3)
        ranked_nom = sorted(word_counts, key=lambda w: (-word_counts[w], w))[:top_nomenclator]
        nomenclator = {w: i for i, w in enumerate(ranked_nom)}

        vc_counts = Counter()
        for w in words:
            for i in range(len(w) - 1):
                if _vowel(w[i]) and not _vowel(w[i + 1]):
                    vc_counts[w[i : i + 2]] += 1
        ranked_vc = sorted(vc_counts, key=lambda bg: (-vc_counts[bg], bg))[:top_vc]
        vc_table = {bg: i for i, bg in enumerate(ranked_vc)}

        tables[lang] = {
            "nomenclator": nomenclator,
            "vc_table": vc_table,
            "n_dev_words": len(words),
        }
    return {"tables": tables, "sha256": _canonical_sha256(tables)}


def encode_d01(lang, words, frozen_d01):
    """Encode words with Development-frozen Milanese VC + nomenclator tables."""
    lang_tbl = frozen_d01["tables"][lang]
    nomenclator = lang_tbl["nomenclator"]
    vc_table = lang_tbl["vc_table"]

    encoded = []
    for w in words:
        if not w or not w.isalpha():
            raise ValueError(f"Expected nonempty alphabetic word, got {w!r}")
        nom_idx = nomenclator.get(w)
        if nom_idx is not None:
            encoded.append(chr(0xE800 + nom_idx))
            continue
        out = []
        i = 0
        n = len(w)
        while i < n:
            if i + 1 < n:
                vc_idx = vc_table.get(w[i : i + 2])
                if vc_idx is not None:
                    out.append(chr(0xE700 + vc_idx))
                    i += 2
                    continue
            out.append(w[i])
            i += 1
        encoded.append("".join(out))
    return encoded


# ---------------------------------------------------------------------------
# D02: Cappelli / Notae Tironianae Medical Tachygraphy
# ---------------------------------------------------------------------------

def fit_d02_tables(
    dev_prose_by_lang,
    *,
    top_func=TOP_FUNC,
    top_prefix=TOP_PREFIX,
    top_suffix=TOP_SUFFIX,
):
    """Fit Cappelli brevigraph/prefix/suffix tables strictly on Development prose."""
    tables = {}
    for lang in sorted(dev_prose_by_lang):
        words = list(dev_prose_by_lang[lang])
        if not words or any(not w or not w.isalpha() for w in words):
            raise ValueError(f"Expected nonempty alphabetic Development words for {lang}")

        func_counts = Counter(w for w in words if 2 <= len(w) <= 3)
        ranked_func = sorted(func_counts, key=lambda w: (-func_counts[w], w))[:top_func]
        func_words = {w: i for i, w in enumerate(ranked_func)}

        pref_counts = Counter(w[:2] for w in words if len(w) >= 4)
        ranked_pref = sorted(pref_counts, key=lambda p: (-pref_counts[p], p))[:top_prefix]
        prefix_map = {p: i for i, p in enumerate(ranked_pref)}

        suf_counts = Counter(w[-2:] for w in words if len(w) >= 4)
        ranked_suf = sorted(suf_counts, key=lambda s: (-suf_counts[s], s))[:top_suffix]
        suffix_map = {s: i for i, s in enumerate(ranked_suf)}

        tables[lang] = {
            "func_words": func_words,
            "prefix_map": prefix_map,
            "suffix_map": suffix_map,
            "n_dev_words": len(words),
        }
    return {"tables": tables, "sha256": _canonical_sha256(tables)}


def _contract_medial_vowels(stem):
    """Cappelli contraction: retain first/last signs of stem, drop interior vowels."""
    if len(stem) <= 2:
        return stem
    interior = "".join(c for c in stem[1:-1] if not _vowel(c))
    return stem[0] + interior + stem[-1]


def encode_d02_words(lang, words, frozen_d02):
    """Apply Cappelli brevigraphs, contraction, and suffix suspension (word-level)."""
    lang_tbl = frozen_d02["tables"][lang]
    func_words = lang_tbl["func_words"]
    prefix_map = lang_tbl["prefix_map"]
    suffix_map = lang_tbl["suffix_map"]

    encoded = []
    for w in words:
        if not w or not w.isalpha():
            raise ValueError(f"Expected nonempty alphabetic word, got {w!r}")
        fn_idx = func_words.get(w)
        if fn_idx is not None:
            encoded.append(chr(0xE920 + fn_idx))
            continue

        suf_sign = ""
        body = w
        if len(w) >= 4:
            s_idx = suffix_map.get(w[-2:])
            if s_idx is not None:
                suf_sign = chr(0xE940 + s_idx)
                body = w[:-2]

        pref_sign = ""
        mid = body
        if len(body) >= 3:
            p_idx = prefix_map.get(body[:2])
            if p_idx is not None:
                pref_sign = chr(0xE900 + p_idx)
                mid = body[2:]

        contracted = _contract_medial_vowels(mid)
        encoded.append(pref_sign + contracted + suf_sign)
    return encoded


# ---------------------------------------------------------------------------
# D03a: Illustrated (Biological + Herbal-B) vs. Unillustrated (Recipes) Control
# ---------------------------------------------------------------------------

def _mg_diff_pp(end_signs, para_flags):
    n_cont = n_para = h_cont = h_para = 0
    for s, is_para in zip(end_signs, para_flags):
        hit = 1 if s in ("m", "g") else 0
        if is_para:
            n_para += 1
            h_para += hit
        else:
            n_cont += 1
            h_cont += hit
    cont_pct = (100.0 * h_cont / n_cont) if n_cont else 0.0
    para_pct = (100.0 * h_para / n_para) if n_para else 0.0
    return cont_pct, para_pct, cont_pct - para_pct, n_cont, n_para


def evaluate_illustrated_vs_recipes(
    lines,
    section_by_group,
    split_name,
    *,
    seed=DEFAULT_SEED,
    draws=PERM_DRAWS,
):
    """Compare Round 7 Currier B P-layer line-end m/g asymmetry across
    Illustrated (Biological + Herbal-B) vs. Unillustrated (Recipes, Quire 20) pages.
    """
    strata = {"Illustrated": [], "Recipes": []}
    for ln in lines:
        if ln["currier"] != "B" or ln["layer"] != "P" or not ln["words"]:
            continue
        sec = section_by_group[ln["group"]]
        if sec in ("Biological", "Herbal"):
            strata["Illustrated"].append(ln)
        elif sec == "Recipes":
            strata["Recipes"].append(ln)

    results = {}
    raw_ps = []
    stratum_names = ("Illustrated", "Recipes")
    for name in stratum_names:
        slines = strata[name]
        end_signs = [ln["words"][-1][-1] for ln in slines]
        para_flags = [bool(ln["is_para_end"]) for ln in slines]
        cont_pct, para_pct, diff_pp, n_cont, n_para = _mg_diff_pp(end_signs, para_flags)

        rng = _stream_rng(seed, "d03a", split_name, name)
        perm_flags = list(para_flags)
        ge = 0
        for _ in range(draws):
            rng.shuffle(perm_flags)
            _, _, d, _, _ = _mg_diff_pp(end_signs, perm_flags)
            if d >= diff_pp - 1e-12:
                ge += 1
        perm_p = (1 + ge) / (1 + draws)
        raw_ps.append(perm_p)
        results[name] = {
            "n_lines": len(slines),
            "n_cont": n_cont,
            "n_para": n_para,
            "mg_cont_pct": cont_pct,
            "mg_para_pct": para_pct,
            "mg_diff_pp": diff_pp,
            "perm_p": perm_p,
            "p_bonf_2": min(1.0, 2.0 * perm_p),
            "passed": bool(diff_pp >= 5.0 and perm_p <= 0.05),
            "groups": sorted({ln["group"] for ln in slines}),
        }

    bh_qs = bh_fdr(raw_ps)
    for name, q in zip(stratum_names, bh_qs):
        results[name]["bh_q"] = q

    results["illus_minus_recipes_pp"] = (
        results["Illustrated"]["mg_diff_pp"] - results["Recipes"]["mg_diff_pp"]
    )
    return results


# ---------------------------------------------------------------------------
# D03b: Adjacent-Word Edge-Glyph Mutual Information (I_edge, bits)
# ---------------------------------------------------------------------------

def _mi_bits_from_pairs(pairs):
    n = len(pairs)
    if n == 0:
        return 0.0
    joint = Counter(pairs)
    cx = Counter()
    cy = Counter()
    for (x, y), c in joint.items():
        cx[x] += c
        cy[y] += c
    mi = 0.0
    log_n = math.log2(n)
    for (x, y), c in joint.items():
        mi += (c / n) * (math.log2(c) + log_n - math.log2(cx[x]) - math.log2(cy[y]))
    return max(0.0, mi)


def compute_edge_mi(lines, key, *, seed=DEFAULT_SEED, draws=PERM_DRAWS):
    """Compute within-line adjacent-word edge-glyph MI I(w_i[-1]; w_{i+1}[0])
    in bits, with within-line word-shuffle permutation null.
    """
    multi_lines = [
        [(w[0], w[-1]) for w in ln["words"] if w]
        for ln in lines
    ]
    multi_lines = [edges for edges in multi_lines if len(edges) >= 2]

    obs_pairs = [
        (edges[i][1], edges[i + 1][0])
        for edges in multi_lines
        for i in range(len(edges) - 1)
    ]
    i_obs = _mi_bits_from_pairs(obs_pairs)

    rng = _stream_rng(seed, key, "i_edge_perm")
    shuf_vals = []
    ge = 0
    for _ in range(draws):
        perm_pairs = []
        for edges in multi_lines:
            shuffled = list(edges)
            rng.shuffle(shuffled)
            for i in range(len(shuffled) - 1):
                perm_pairs.append((shuffled[i][1], shuffled[i + 1][0]))
        val = _mi_bits_from_pairs(perm_pairs)
        shuf_vals.append(val)
        if val >= i_obs - 1e-12:
            ge += 1

    i_shuf_mean = (sum(shuf_vals) / len(shuf_vals)) if shuf_vals else 0.0
    delta = i_obs - i_shuf_mean
    perm_p = (1 + ge) / (1 + draws)
    return {
        "n_lines_multi": len(multi_lines),
        "n_pairs": len(obs_pairs),
        "I_obs_bits": i_obs,
        "I_shuf_mean_bits": i_shuf_mean,
        "Delta_I_edge_bits": delta,
        "perm_p": perm_p,
    }
