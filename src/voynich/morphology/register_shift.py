"""Within-Currier-B cross-section stem-suffix register shift & Validation generalization (H11.0 / Exp12).

Implements two-stage isolated parsing, frozen Stage-1 section classifiers (Test 1),
Mantel-Haenszel same-stem cross-section suffix-shift and Davis-hand confound tests (Test 2),
and GREEN natural-language consecutive-block JSD / L1 benchmarks (Test 3).
"""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import itertools
import json
import math
from pathlib import Path
from random import Random
import re

from voynich.encodings.compound import encode_compound, fit_compound_tables
from voynich.evaluation.holdout import DEFAULT as DEFAULT_SPLIT_CSV
from voynich.transcription import ivtff

SEED = 20261222
N_PERM = 1000
ALPHA = 0.5

SECTIONS = ("Herbal", "Biological", "Astro-Cosmo-Zodiac", "Pharma-Recipes")
SECTION_MAP = {
    "Herbal": "Herbal",
    "Biological": "Biological",
    "Astronomical": "Astro-Cosmo-Zodiac",
    "Cosmological/Rosettes": "Astro-Cosmo-Zodiac",
    "Pharmaceutical": "Pharma-Recipes",
    "Recipes": "Pharma-Recipes",
}

FROZEN_STEMS = ("qok", "ok", "ot", "ch", "sh", "ol", "lk", "qo")
FROZEN_SUFFIXES = ("aiin", "edy", "eey", "ain", "dy", "ky", "ar", "al", "ol", "or")
SUFFIX_CLASSES_11 = FROZEN_SUFFIXES + ("OTHER",)

TRACKS = ("P_only", "P_plus_L")
CLASSIFIER_MODELS = ("word_nb", "suffix_nb", "combined_nb")
GREEN_LANGUAGES = ("tr", "la", "it", "fi")

_FOLIO_NUM_RE = re.compile(r"^(\d+)")


def canonical_sha256(obj):
    """Canonical ASCII JSON SHA-256 digest."""
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def stream_rng(seed, *parts):
    """Deterministic independent PRNG stream derived from SHA-256(seed|parts)."""
    key = "|".join([str(seed), *(str(p) for p in parts)])
    return Random(int.from_bytes(sha256(key.encode("utf8")).digest(), "big"))


def folio_sort_key(page):
    """Deterministic folio ordering key."""
    m = _FOLIO_NUM_RE.match(page)
    num = int(m[1]) if m else 86
    return (num, page)


def is_clean_token(word, min_len=3):
    """True iff token has no uncertain (?) or numeric escape (@) signs and length >= min_len."""
    return bool(word and len(word) >= min_len and "?" not in word and "@" not in word)


def match_stem(word, stems=FROZEN_STEMS):
    """Longest-first prefix stem match requiring strictly positive remainder."""
    for st in stems:
        if word.startswith(st) and len(word) > len(st):
            return st
    return None


def match_suffix_11(word, suffixes=FROZEN_SUFFIXES):
    """Longest-first suffix class match over 10 canonical suffixes + OTHER."""
    for sf in suffixes:
        if word.endswith(sf) and len(word) > len(sf):
            return sf
    return "OTHER"


def match_nonoverlapping_stem_suffix(word, stems=FROZEN_STEMS, suffixes=FROZEN_SUFFIXES):
    """Assign (stem, suffix) iff both match and len(word) >= len(stem) + len(suffix)."""
    st = match_stem(word, stems=stems)
    if st is None:
        return None, None
    sf = match_suffix_11(word, suffixes=suffixes)
    if sf == "OTHER" or len(word) < len(st) + len(sf):
        return None, None
    return st, sf


def load_split_metadata(split_path=DEFAULT_SPLIT_CSV):
    """Read page -> (section, raw_section, group, quire, status) from split_locked.csv."""
    text = Path(split_path).read_bytes().decode("utf8")
    meta = {}
    groups_by_split = defaultdict(list)
    for row in csv.DictReader(io.StringIO(text)):
        sec4 = SECTION_MAP[row["section"]]
        pages = row["pages"].split("|")
        groups_by_split[row["status"]].append({
            "group": row["group"],
            "quire": int(row["quire"]),
            "raw_section": row["section"],
            "section": sec4,
            "pages": pages,
        })
        for p in pages:
            meta[p] = {
                "page": p,
                "group": row["group"],
                "quire": int(row["quire"]),
                "raw_section": row["section"],
                "section": sec4,
                "status": row["status"],
            }
    return meta, dict(groups_by_split)


def extract_currier_b_pages(raw_bytes, guard, split_meta, *, allowed_splits):
    """Parse permitted splits via HoldoutGuard + ivtff.parse and aggregate Currier B pages.

    Closed Hold-out (1,126 loci), f116v (1 locus), and deferred split bodies remain undecoded.
    """
    pages, loci, counts = ivtff.parse(raw_bytes, guard, allowed_splits=allowed_splits)
    if (
        counts["closed_loci"] != 1126
        or counts["outside_loci"] != 1
        or len(guard.holdout_groups) != 11
        or guard.log
    ):
        raise ValueError(
            f"ZL3b guard/scope mismatch: {dict(counts)}, holdout={len(guard.holdout_groups)}"
        )

    p_tokens_by_page = defaultdict(list)
    pl_tokens_by_page = defaultdict(list)
    all_tokens_by_page = defaultdict(list)
    loci_by_page_layer = defaultdict(Counter)
    excluded_currier = defaultdict(lambda: {"pages": set(), "clean_len3_tokens": 0, "loci": 0})

    proj_counts = Counter()
    for loc in loci:
        pmeta = pages[loc.page]
        proj = ivtff.project(loc.body, proj_counts)
        words = ["".join(tok) for tok in proj]
        clean3 = [w for w in words if is_clean_token(w, min_len=3)]
        if pmeta.currier != "B":
            excluded_currier[pmeta.currier]["pages"].add(loc.page)
            excluded_currier[pmeta.currier]["clean_len3_tokens"] += len(clean3)
            excluded_currier[pmeta.currier]["loci"] += 1
            continue

        loci_by_page_layer[loc.page][loc.layer] += 1
        all_tokens_by_page[loc.page].extend(clean3)
        if loc.layer == "P":
            p_tokens_by_page[loc.page].extend(clean3)
            pl_tokens_by_page[loc.page].extend(clean3)
        elif loc.layer == "L":
            pl_tokens_by_page[loc.page].extend(clean3)

    b_page_names = sorted(
        [p for p, pm in pages.items() if pm.currier == "B"],
        key=lambda p: (split_meta[p]["quire"], folio_sort_key(p)),
    )

    page_records = []
    for p in b_page_names:
        smeta = split_meta[p]
        pmeta = pages[p]
        tokens_map = {
            "P_only": p_tokens_by_page[p],
            "P_plus_L": pl_tokens_by_page[p],
            "all_layers": all_tokens_by_page[p],
        }
        if not tokens_map["all_layers"] and sum(loci_by_page_layer[p].values()) == 0:
            continue
        track_summaries = {}
        for trk in ("P_only", "P_plus_L", "all_layers"):
            toks = tokens_map[trk]
            suf11 = Counter()
            stem_suf = {st: Counter() for st in FROZEN_STEMS}
            n_nonov = 0
            for w in toks:
                suf11[match_suffix_11(w)] += 1
                st, sf = match_nonoverlapping_stem_suffix(w)
                if st is not None:
                    stem_suf[st][sf] += 1
                    n_nonov += 1
            track_summaries[trk] = {
                "tokens": toks,
                "n_tokens": len(toks),
                "n_stem_suffix": n_nonov,
                "suffix11": {c: suf11[c] for c in SUFFIX_CLASSES_11},
                "stem_suffix": {
                    st: {sf: stem_suf[st][sf] for sf in FROZEN_SUFFIXES}
                    for st in FROZEN_STEMS
                },
            }
        page_records.append({
            "page": p,
            "split": smeta["status"],
            "group": smeta["group"],
            "quire": smeta["quire"],
            "raw_section": smeta["raw_section"],
            "section": smeta["section"],
            "currier": pmeta.currier,
            "hand": pmeta.hand,
            "illustration": pmeta.section,
            "loci_by_layer": {k: loci_by_page_layer[p][k] for k in ("P", "L", "U")},
            "tracks": track_summaries,
        })

    excl_summary = {
        cur: {
            "pages": len(info["pages"]),
            "loci": info["loci"],
            "clean_len3_tokens": info["clean_len3_tokens"],
        }
        for cur, info in sorted(excluded_currier.items())
    }
    return page_records, dict(counts), excl_summary


# ---------------------------------------------------------------------------
# Test 1: Stage-1 Frozen Section Classifier & Dev -> Val Evaluation
# ---------------------------------------------------------------------------


def fit_section_classifier(dev_pages, track, *, alpha=ALPHA):
    """Fit 4-section lexical and 11-class suffix Naive Bayes tables strictly on Development."""
    eligible = [pg for pg in dev_pages if pg["tracks"][track]["n_tokens"] >= 1]
    total_wc = Counter()
    sec_wc = {s: Counter() for s in SECTIONS}
    sec_sc = {s: Counter() for s in SECTIONS}
    sec_pages = Counter()
    sec_tokens = Counter()

    for pg in eligible:
        sec = pg["section"]
        sec_pages[sec] += 1
        toks = pg["tracks"][track]["tokens"]
        sec_tokens[sec] += len(toks)
        for w in toks:
            total_wc[w] += 1
            sec_wc[sec][w] += 1
        for c, cnt in pg["tracks"][track]["suffix11"].items():
            sec_sc[sec][c] += cnt

    vocab = sorted(w for w, cnt in total_wc.items() if cnt >= 2)
    v_size = len(vocab)

    word_log_probs = {}
    suffix_log_probs = {}
    for sec in SECTIONS:
        denom_w = sum(sec_wc[sec][w] for w in vocab) + alpha * v_size
        if v_size > 0 and denom_w > 0:
            word_log_probs[sec] = {
                w: math.log((sec_wc[sec][w] + alpha) / denom_w) for w in vocab
            }
        else:
            word_log_probs[sec] = {}

        denom_s = sum(sec_sc[sec][c] for c in SUFFIX_CLASSES_11) + alpha * len(SUFFIX_CLASSES_11)
        suffix_log_probs[sec] = {
            c: math.log((sec_sc[sec][c] + alpha) / denom_s) for c in SUFFIX_CLASSES_11
        }

    table = {
        "track": track,
        "alpha": alpha,
        "sections": list(SECTIONS),
        "dev_pages_per_section": {s: sec_pages[s] for s in SECTIONS},
        "dev_tokens_per_section": {s: sec_tokens[s] for s in SECTIONS},
        "vocab_size": v_size,
        "vocab": vocab,
        "suffix_counts_per_section": {
            s: {c: sec_sc[s][c] for c in SUFFIX_CLASSES_11} for s in SECTIONS
        },
        "word_counts_in_vocab_per_section": {
            s: {w: sec_wc[s][w] for w in vocab if sec_wc[s][w] > 0} for s in SECTIONS
        },
        "word_log_probs": word_log_probs,
        "suffix_log_probs": suffix_log_probs,
    }
    public_hash_payload = {
        "track": track,
        "alpha": alpha,
        "sections": list(SECTIONS),
        "dev_pages_per_section": table["dev_pages_per_section"],
        "dev_tokens_per_section": table["dev_tokens_per_section"],
        "vocab": vocab,
        "suffix_counts_per_section": table["suffix_counts_per_section"],
        "word_counts_in_vocab_per_section": table["word_counts_in_vocab_per_section"],
    }
    table["sha256"] = canonical_sha256(public_hash_payload)
    table["public_payload"] = public_hash_payload
    return table


def predict_page_section(tokens, model_table, mode):
    """Predict 4-class section for a page's tokens using frozen Stage-1 log-likelihoods."""
    if mode not in CLASSIFIER_MODELS:
        raise ValueError(f"Unknown classifier mode: {mode}")
    if not tokens:
        raise ValueError("Cannot classify empty token list")

    w_lp = model_table["word_log_probs"]
    s_lp = model_table["suffix_log_probs"]
    vset = set(model_table["vocab"])
    in_vocab = [w for w in tokens if w in vset]
    suf_seq = [match_suffix_11(w) for w in tokens]

    scores = {}
    for sec in SECTIONS:
        ll_w = (sum(w_lp[sec][w] for w in in_vocab) / len(in_vocab)) if in_vocab else 0.0
        ll_s = sum(s_lp[sec][c] for c in suf_seq) / len(suf_seq)
        if mode == "word_nb":
            sc = ll_w
        elif mode == "suffix_nb":
            sc = ll_s
        else:
            sc = 0.5 * (ll_w + ll_s)
        scores[sec] = sc

    # Lexical tie-break on section name if scores tie within 1e-15 (H11.0 Sec 2).
    best_sec = None
    best_score = None
    for sec in sorted(SECTIONS):
        sc = scores[sec]
        if best_sec is None or sc > best_score + 1e-15:
            best_sec = sec
            best_score = sc
    return best_sec, scores, len(in_vocab)


def classification_metrics(y_true, y_pred):
    """Compute accuracy, per-class precision/recall/F1, macro_f1_present, and macro_f1_active."""
    n = len(y_true)
    if n == 0:
        return {
            "n_pages": 0,
            "accuracy": 0.0,
            "macro_f1_present": 0.0,
            "macro_f1_active": 0.0,
            "present_sections": [],
            "active_sections": [],
            "per_section": {},
            "confusion": {},
        }
    acc = sum(1 for t, p in zip(y_true, y_pred) if t == p) / n
    per_sec = {}
    confusion = {s: {s2: 0 for s2 in SECTIONS} for s in SECTIONS}
    for t, p in zip(y_true, y_pred):
        confusion[t][p] += 1

    present = []
    active = []
    for sec in SECTIONS:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == sec and p == sec)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != sec and p == sec)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == sec and p != sec)
        t_sup = tp + fn
        p_sup = tp + fp
        prec = (tp / p_sup) if p_sup > 0 else 0.0
        rec = (tp / t_sup) if t_sup > 0 else 0.0
        f1 = (2.0 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0
        if t_sup > 0:
            present.append(sec)
        if t_sup > 0 or p_sup > 0:
            active.append(sec)
        per_sec[sec] = {
            "true_support": t_sup,
            "pred_support": p_sup,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": prec,
            "recall": rec,
            "f1": f1,
        }

    f1_present = (sum(per_sec[s]["f1"] for s in present) / len(present)) if present else 0.0
    f1_active = (sum(per_sec[s]["f1"] for s in active) / len(active)) if active else 0.0
    return {
        "n_pages": n,
        "accuracy": acc,
        "macro_f1_present": f1_present,
        "macro_f1_active": f1_active,
        "present_sections": present,
        "active_sections": active,
        "per_section": per_sec,
        "confusion": confusion,
    }


def _fast_acc_and_f1_present(y_true, y_pred, present_secs):
    n = len(y_true)
    correct = 0
    tp = Counter()
    fp = Counter()
    fn = Counter()
    for t, p in zip(y_true, y_pred):
        if t == p:
            correct += 1
            tp[t] += 1
        else:
            fp[p] += 1
            fn[t] += 1
    acc = correct / n
    f1_sum = 0.0
    for s in present_secs:
        denom = 2 * tp[s] + fp[s] + fn[s]
        if denom > 0:
            f1_sum += (2.0 * tp[s]) / denom
    return acc, (f1_sum / len(present_secs) if present_secs else 0.0)


def evaluate_classifier(eval_pages, model_table, track, mode, *, seed=SEED, n_perm=N_PERM):
    """Evaluate frozen Stage-1 classifier on Validation pages + 1,000 page & group permutations."""
    eligible = [pg for pg in eval_pages if pg["tracks"][track]["n_tokens"] >= 1]
    if not eligible:
        return {
            "track": track,
            "mode": mode,
            "n_pages": 0,
            "n_groups": 0,
            "present_sections": [],
            "metrics": classification_metrics([], []),
            "perm_page": None,
            "perm_group": None,
            "page_predictions": [],
        }

    y_true = []
    y_pred = []
    page_preds = []
    groups_map = {}
    for pg in eligible:
        toks = pg["tracks"][track]["tokens"]
        pred, scores, n_invocab = predict_page_section(toks, model_table, mode)
        y_true.append(pg["section"])
        y_pred.append(pred)
        groups_map[pg["group"]] = pg["section"]
        page_preds.append({
            "page": pg["page"],
            "group": pg["group"],
            "quire": pg["quire"],
            "hand": pg["hand"],
            "n_tokens": len(toks),
            "n_in_vocab": n_invocab,
            "true_section": pg["section"],
            "pred_section": pred,
            "correct": bool(pred == pg["section"]),
            "scores": scores,
        })

    metrics = classification_metrics(y_true, y_pred)
    obs_acc = metrics["accuracy"]
    obs_f1 = metrics["macro_f1_present"]
    present_secs = metrics["present_sections"]

    # 1,000 page-label permutations (H11.0 Sec 2 Test 1).
    rng = stream_rng(seed, "test1", track, mode)
    perm_labels = list(y_true)
    ge_acc = 0
    ge_f1 = 0
    acc_samples = []
    f1_samples = []
    for _ in range(n_perm):
        rng.shuffle(perm_labels)
        pa, pf = _fast_acc_and_f1_present(perm_labels, y_pred, present_secs)
        acc_samples.append(pa)
        f1_samples.append(pf)
        if pa >= obs_acc - 1e-12:
            ge_acc += 1
        if pf >= obs_f1 - 1e-12:
            ge_f1 += 1

    perm_page = {
        "n_perm": n_perm,
        "p_acc": (1 + ge_acc) / (n_perm + 1),
        "p_f1": (1 + ge_f1) / (n_perm + 1),
        "null_acc_mean": sum(acc_samples) / len(acc_samples),
        "null_f1_mean": sum(f1_samples) / len(f1_samples),
        "null_acc_max": max(acc_samples),
        "null_f1_max": max(f1_samples),
    }

    # Physical folio-group label permutation control (1,000 MC + exact G! if G <= 7).
    group_ids = sorted(groups_map)
    group_true_vec = [groups_map[g] for g in group_ids]
    page_group_idx = [group_ids.index(pg["group"]) for pg in eligible]
    rng_g = stream_rng(seed, "test1_group", track, mode)
    perm_g_vec = list(group_true_vec)
    ge_g_acc = 0
    ge_g_f1 = 0
    for _ in range(n_perm):
        rng_g.shuffle(perm_g_vec)
        gy_true = [perm_g_vec[idx] for idx in page_group_idx]
        ga, gf = _fast_acc_and_f1_present(gy_true, y_pred, present_secs)
        if ga >= obs_acc - 1e-12:
            ge_g_acc += 1
        if gf >= obs_f1 - 1e-12:
            ge_g_f1 += 1

    exact_group = None
    if 1 <= len(group_ids) <= 7:
        tot_p = 0
        ex_ge_acc = 0
        ex_ge_f1 = 0
        for pvec in itertools.permutations(group_true_vec):
            tot_p += 1
            gy_true = [pvec[idx] for idx in page_group_idx]
            ga, gf = _fast_acc_and_f1_present(gy_true, y_pred, present_secs)
            if ga >= obs_acc - 1e-12:
                ex_ge_acc += 1
            if gf >= obs_f1 - 1e-12:
                ex_ge_f1 += 1
        exact_group = {
            "n_permutations_total": tot_p,
            "exact_p_acc": ex_ge_acc / tot_p,
            "exact_p_f1": ex_ge_f1 / tot_p,
        }

    perm_group = {
        "n_groups": len(group_ids),
        "n_perm": n_perm,
        "p_acc_mc": (1 + ge_g_acc) / (n_perm + 1),
        "p_f1_mc": (1 + ge_g_f1) / (n_perm + 1),
        "exact": exact_group,
    }

    return {
        "track": track,
        "mode": mode,
        "n_pages": len(eligible),
        "n_groups": len(group_ids),
        "present_sections": present_secs,
        "metrics": metrics,
        "perm_page": perm_page,
        "perm_group": perm_group,
        "page_predictions": page_preds,
    }


def evaluate_dev_logo(dev_pages, track):
    """Leave-One-Group-Out cross-validation across Development Currier B physical groups."""
    eligible = [pg for pg in dev_pages if pg["tracks"][track]["n_tokens"] >= 1]
    groups = sorted({pg["group"] for pg in eligible})
    results = {}
    for mode in CLASSIFIER_MODELS:
        y_true_all, y_pred_all = [], []
        y_true_multi, y_pred_multi = [], []
        for grp in groups:
            train_pgs = [pg for pg in eligible if pg["group"] != grp]
            test_pgs = [pg for pg in eligible if pg["group"] == grp]
            train_secs = {pg["section"] for pg in train_pgs}
            model = fit_section_classifier(train_pgs, track)
            for pg in test_pgs:
                pred, _, _ = predict_page_section(pg["tracks"][track]["tokens"], model, mode)
                y_true_all.append(pg["section"])
                y_pred_all.append(pred)
                if len(train_secs) == len(SECTIONS):
                    y_true_multi.append(pg["section"])
                    y_pred_multi.append(pred)
        m_all = classification_metrics(y_true_all, y_pred_all)
        m_multi = classification_metrics(y_true_multi, y_pred_multi)
        results[mode] = {
            "all_13_groups": {
                "n_pages": m_all["n_pages"],
                "accuracy": m_all["accuracy"],
                "macro_f1_present": m_all["macro_f1_present"],
            },
            "4class_supported_12_groups": {
                "n_pages": m_multi["n_pages"],
                "accuracy": m_multi["accuracy"],
                "macro_f1_present": m_multi["macro_f1_present"],
            },
        }
    return results


# ---------------------------------------------------------------------------
# Test 2: Same-Stem Cross-Section Suffix Shift & Scribe/Hand Confound Control
# ---------------------------------------------------------------------------


def aggregate_stem_suffix(pages, track):
    """Aggregate non-overlapping stem x suffix counts and 11-class suffix counts over pages."""
    stem_suf = {st: Counter() for st in FROZEN_STEMS}
    suf11 = Counter()
    n_tokens = 0
    n_nonov = 0
    for pg in pages:
        td = pg["tracks"][track]
        n_tokens += td["n_tokens"]
        n_nonov += td["n_stem_suffix"]
        for c, cnt in td["suffix11"].items():
            suf11[c] += cnt
        for st in FROZEN_STEMS:
            for sf, cnt in td["stem_suffix"][st].items():
                stem_suf[st][sf] += cnt
    return {
        "n_pages": len(pages),
        "n_groups": len({pg["group"] for pg in pages}),
        "groups": sorted({pg["group"] for pg in pages}),
        "hands": sorted({pg["hand"] for pg in pages}),
        "n_tokens": n_tokens,
        "n_stem_suffix": n_nonov,
        "suffix11": {c: suf11[c] for c in SUFFIX_CLASSES_11},
        "stem_suffix": {
            st: {sf: stem_suf[st][sf] for sf in FROZEN_SUFFIXES}
            for st in FROZEN_STEMS
        },
    }


def _mh_stat_from_agg(agg_a, agg_b, kind):
    """Compute Mantel-Haenszel stem-stratified suffix shift between strata A and B.

    Kinds:
      - 'edy_vs_eey': p_edy(A, s) - p_edy(B, s) over {-edy, -eey}
      - 'eey10_B_minus_A': p_eey10(B, s) - p_eey10(A, s) over 10 canonical suffixes
      - 'edy10_A_minus_B': p_edy10(A, s) - p_edy10(B, s) over 10 canonical suffixes
      - 'dyky10_A_minus_B': p_dyky10(A, s) - p_dyky10(B, s) over 10 canonical suffixes
    """
    num = 0.0
    den = 0.0
    for st in FROZEN_STEMS:
        ca = agg_a["stem_suffix"][st]
        cb = agg_b["stem_suffix"][st]
        if kind == "edy_vs_eey":
            na = ca["edy"] + ca["eey"]
            nb = cb["edy"] + cb["eey"]
            if na == 0 or nb == 0:
                continue
            pa = ca["edy"] / na
            pb = cb["edy"] / nb
            diff = pa - pb
        else:
            na = sum(ca[sf] for sf in FROZEN_SUFFIXES)
            nb = sum(cb[sf] for sf in FROZEN_SUFFIXES)
            if na == 0 or nb == 0:
                continue
            if kind == "eey10_B_minus_A":
                diff = (cb["eey"] / nb) - (ca["eey"] / na)
            elif kind == "edy10_A_minus_B":
                diff = (ca["edy"] / na) - (cb["edy"] / nb)
            elif kind == "dyky10_A_minus_B":
                diff = ((ca["dy"] + ca["ky"]) / na) - ((cb["dy"] + cb["ky"]) / nb)
            else:
                raise ValueError(f"Unknown MH kind: {kind}")
        w = (na * nb) / (na + nb)
        num += w * diff
        den += w
    return (num / den) if den > 0.0 else 0.0


def bh_fdr_adjust(p_values_by_key):
    """Deterministic Benjamini-Hochberg FDR q-values and Bonferroni p-values."""
    m = len(p_values_by_key)
    if m == 0:
        return {}, {}
    ranked = sorted(p_values_by_key.items(), key=lambda kv: (kv[1], kv[0]))
    raw_q = {}
    running_min = 1.0
    for rank_rev in range(m, 0, -1):
        key, pval = ranked[rank_rev - 1]
        val = min(1.0, pval * m / rank_rev)
        running_min = min(running_min, val)
        raw_q[key] = running_min
    bonf = {k: min(1.0, p * m) for k, p in p_values_by_key.items()}
    return raw_q, bonf


def compare_strata_stem_shift(
    pages_a,
    pages_b,
    track,
    comparison_key,
    *,
    seed=SEED,
    n_perm=N_PERM,
):
    """Full Mantel-Haenszel + per-stem shift analysis between two page strata."""
    agg_a = aggregate_stem_suffix(pages_a, track)
    agg_b = aggregate_stem_suffix(pages_b, track)

    kinds = ("edy_vs_eey", "eey10_B_minus_A", "edy10_A_minus_B", "dyky10_A_minus_B")
    obs_mh = {k: _mh_stat_from_agg(agg_a, agg_b, k) for k in kinds}
    obs_abs_edy_eey = abs(obs_mh["edy_vs_eey"])

    # Per-stem breakdown (both {-edy, -eey} and 10-suffix shares).
    per_stem = {}
    eligible_edy_eey_stems = []
    eligible_eey10_stems = []
    pos_stems_edy_eey = 0
    pos_stems_eey10 = 0

    for st in FROZEN_STEMS:
        ca = agg_a["stem_suffix"][st]
        cb = agg_b["stem_suffix"][st]
        na_ee = ca["edy"] + ca["eey"]
        nb_ee = cb["edy"] + cb["eey"]
        pa_ee = (ca["edy"] / na_ee) if na_ee > 0 else None
        pb_ee = (cb["edy"] / nb_ee) if nb_ee > 0 else None
        diff_ee = (pa_ee - pb_ee) if (pa_ee is not None and pb_ee is not None) else None
        if diff_ee is not None and diff_ee > 0:
            pos_stems_edy_eey += 1
        elig_ee = bool(na_ee >= 5 and nb_ee >= 5)
        if elig_ee:
            eligible_edy_eey_stems.append(st)

        na_10 = sum(ca[sf] for sf in FROZEN_SUFFIXES)
        nb_10 = sum(cb[sf] for sf in FROZEN_SUFFIXES)
        pa_eey10 = (ca["eey"] / na_10) if na_10 > 0 else None
        pb_eey10 = (cb["eey"] / nb_10) if nb_10 > 0 else None
        diff_eey10 = (
            (pb_eey10 - pa_eey10) if (pa_eey10 is not None and pb_eey10 is not None) else None
        )
        if diff_eey10 is not None and diff_eey10 > 0:
            pos_stems_eey10 += 1
        elig_10 = bool(na_10 >= 5 and nb_10 >= 5)
        if elig_10:
            eligible_eey10_stems.append(st)

        pa_dyky10 = ((ca["dy"] + ca["ky"]) / na_10) if na_10 > 0 else None
        pb_dyky10 = ((cb["dy"] + cb["ky"]) / nb_10) if nb_10 > 0 else None
        diff_dyky10 = (
            (pa_dyky10 - pb_dyky10) if (pa_dyky10 is not None and pb_dyky10 is not None) else None
        )

        per_stem[st] = {
            "A_edy": ca["edy"],
            "A_eey": ca["eey"],
            "A_dy": ca["dy"],
            "A_ky": ca["ky"],
            "A_n_edy_eey": na_ee,
            "A_n10": na_10,
            "B_edy": cb["edy"],
            "B_eey": cb["eey"],
            "B_dy": cb["dy"],
            "B_ky": cb["ky"],
            "B_n_edy_eey": nb_ee,
            "B_n10": nb_10,
            "p_edy_A": pa_ee,
            "p_edy_B": pb_ee,
            "diff_edy_vs_eey": diff_ee,
            "eligible_edy_eey_ge5": elig_ee,
            "p_eey10_A": pa_eey10,
            "p_eey10_B": pb_eey10,
            "diff_eey10_B_minus_A": diff_eey10,
            "eligible_10_ge5": elig_10,
            "p_dyky10_A": pa_dyky10,
            "p_dyky10_B": pb_dyky10,
            "diff_dyky10_A_minus_B": diff_dyky10,
        }

    # 1,000 page-level permutations for omnibus MH statistics and per-stem shifts.
    pooled = list(pages_a) + list(pages_b)
    n_a = len(pages_a)
    rng_p = stream_rng(seed, "test2_page", track, comparison_key)
    perm_pool = list(pooled)

    ge_mh = Counter()
    ge_abs_ee = 0
    ge_stem_ee = Counter()
    ge_stem_eey10 = Counter()

    for _ in range(n_perm):
        rng_p.shuffle(perm_pool)
        pa = aggregate_stem_suffix(perm_pool[:n_a], track)
        pb = aggregate_stem_suffix(perm_pool[n_a:], track)
        for k in kinds:
            val = _mh_stat_from_agg(pa, pb, k)
            if val >= obs_mh[k] - 1e-12:
                ge_mh[k] += 1
            if k == "edy_vs_eey" and abs(val) >= obs_abs_edy_eey - 1e-12:
                ge_abs_ee += 1

        for st in eligible_edy_eey_stems:
            pca = pa["stem_suffix"][st]
            pcb = pb["stem_suffix"][st]
            pna = pca["edy"] + pca["eey"]
            pnb = pcb["edy"] + pcb["eey"]
            pdiff = ((pca["edy"] / pna) - (pcb["edy"] / pnb)) if (pna > 0 and pnb > 0) else -1.0
            if pdiff >= per_stem[st]["diff_edy_vs_eey"] - 1e-12:
                ge_stem_ee[st] += 1

        for st in eligible_eey10_stems:
            pca = pa["stem_suffix"][st]
            pcb = pb["stem_suffix"][st]
            pna = sum(pca[sf] for sf in FROZEN_SUFFIXES)
            pnb = sum(pcb[sf] for sf in FROZEN_SUFFIXES)
            pdiff = ((pcb["eey"] / pnb) - (pca["eey"] / pna)) if (pna > 0 and pnb > 0) else -1.0
            if pdiff >= per_stem[st]["diff_eey10_B_minus_A"] - 1e-12:
                ge_stem_eey10[st] += 1

    page_p = {k: (1 + ge_mh[k]) / (n_perm + 1) for k in kinds}
    page_p["abs_edy_vs_eey_two_sided"] = (1 + ge_abs_ee) / (n_perm + 1)

    stem_ee_p = {st: (1 + ge_stem_ee[st]) / (n_perm + 1) for st in eligible_edy_eey_stems}
    stem_ee_bh, stem_ee_bonf = bh_fdr_adjust(stem_ee_p)
    for st in FROZEN_STEMS:
        per_stem[st]["p_page_edy_eey"] = stem_ee_p.get(st)
        per_stem[st]["q_bh_edy_eey"] = stem_ee_bh.get(st)
        per_stem[st]["p_bonf_edy_eey"] = stem_ee_bonf.get(st)

    stem_eey10_p = {st: (1 + ge_stem_eey10[st]) / (n_perm + 1) for st in eligible_eey10_stems}
    stem_eey10_bh, stem_eey10_bonf = bh_fdr_adjust(stem_eey10_p)
    for st in FROZEN_STEMS:
        per_stem[st]["p_page_eey10"] = stem_eey10_p.get(st)
        per_stem[st]["q_bh_eey10"] = stem_eey10_bh.get(st)
        per_stem[st]["p_bonf_eey10"] = stem_eey10_bonf.get(st)

    # Physical folio-group permutation control (1,000 MC + exact enumeration if C(G, G_A) <= 5000).
    groups_a = sorted({pg["group"] for pg in pages_a})
    groups_b = sorted({pg["group"] for pg in pages_b})
    overlap_groups = sorted(set(groups_a) & set(groups_b))
    group_perm = None
    if not overlap_groups and groups_a and groups_b:
        by_grp = defaultdict(list)
        for pg in pooled:
            by_grp[pg["group"]].append(pg)
        all_groups = groups_a + groups_b
        g_a = len(groups_a)
        n_comb = math.comb(len(all_groups), g_a)

        rng_g = stream_rng(seed, "test2_group", track, comparison_key)
        perm_grps = list(all_groups)
        ge_grp_mc = Counter()
        for _ in range(n_perm):
            rng_g.shuffle(perm_grps)
            ga_pgs = [pg for g in perm_grps[:g_a] for pg in by_grp[g]]
            gb_pgs = [pg for g in perm_grps[g_a:] for pg in by_grp[g]]
            ga_agg = aggregate_stem_suffix(ga_pgs, track)
            gb_agg = aggregate_stem_suffix(gb_pgs, track)
            for k in kinds:
                if _mh_stat_from_agg(ga_agg, gb_agg, k) >= obs_mh[k] - 1e-12:
                    ge_grp_mc[k] += 1

        exact_comb = None
        if n_comb <= 5000:
            ge_exact = Counter()
            gt_exact = Counter()
            all_set = set(all_groups)
            for comb_a in itertools.combinations(all_groups, g_a):
                set_a = set(comb_a)
                comb_b = [g for g in all_groups if g not in set_a]
                ga_pgs = [pg for g in comb_a for pg in by_grp[g]]
                gb_pgs = [pg for g in comb_b for pg in by_grp[g]]
                ga_agg = aggregate_stem_suffix(ga_pgs, track)
                gb_agg = aggregate_stem_suffix(gb_pgs, track)
                for k in kinds:
                    val = _mh_stat_from_agg(ga_agg, gb_agg, k)
                    if val >= obs_mh[k] - 1e-12:
                        ge_exact[k] += 1
                    if val > obs_mh[k] + 1e-12:
                        gt_exact[k] += 1
            exact_comb = {
                "n_combinations": n_comb,
                "exact_p": {k: ge_exact[k] / n_comb for k in kinds},
                "rank": {k: 1 + gt_exact[k] for k in kinds},
                "ties_or_above": {k: ge_exact[k] for k in kinds},
            }

        # Evaluate H11.0 DQ2 GROUP_PASS rule for edy_vs_eey.
        if n_comb >= 20:
            p_grp_eval = (
                exact_comb["exact_p"]["edy_vs_eey"]
                if exact_comb is not None
                else (1 + ge_grp_mc["edy_vs_eey"]) / (n_perm + 1)
            )
            group_pass_edy_eey = bool(p_grp_eval <= 0.05)
        elif 2 <= n_comb < 20 and exact_comb is not None:
            group_pass_edy_eey = bool(
                exact_comb["ties_or_above"]["edy_vs_eey"] == 1
                and page_p["edy_vs_eey"] <= 0.01
            )
        else:
            group_pass_edy_eey = False

        group_perm = {
            "n_groups_A": g_a,
            "n_groups_B": len(groups_b),
            "n_combinations": n_comb,
            "p_group_mc": {k: (1 + ge_grp_mc[k]) / (n_perm + 1) for k in kinds},
            "exact": exact_comb,
            "group_pass_edy_eey": group_pass_edy_eey,
        }

    return {
        "comparison": comparison_key,
        "track": track,
        "stratum_A": {
            "n_pages": agg_a["n_pages"],
            "n_groups": agg_a["n_groups"],
            "groups": agg_a["groups"],
            "hands": agg_a["hands"],
            "n_tokens": agg_a["n_tokens"],
            "n_stem_suffix": agg_a["n_stem_suffix"],
            "edy_count": agg_a["suffix11"]["edy"],
            "eey_count": agg_a["suffix11"]["eey"],
            "dy_count": agg_a["suffix11"]["dy"],
            "ky_count": agg_a["suffix11"]["ky"],
        },
        "stratum_B": {
            "n_pages": agg_b["n_pages"],
            "n_groups": agg_b["n_groups"],
            "groups": agg_b["groups"],
            "hands": agg_b["hands"],
            "n_tokens": agg_b["n_tokens"],
            "n_stem_suffix": agg_b["n_stem_suffix"],
            "edy_count": agg_b["suffix11"]["edy"],
            "eey_count": agg_b["suffix11"]["eey"],
            "dy_count": agg_b["suffix11"]["dy"],
            "ky_count": agg_b["suffix11"]["ky"],
        },
        "delta_mh": obs_mh,
        "page_perm_p": page_p,
        "group_perm": group_perm,
        "positive_stems_edy_eey": pos_stems_edy_eey,
        "eligible_stems_edy_eey_count": len(eligible_edy_eey_stems),
        "bh_sig_stems_edy_eey_q05": sorted(
            st for st, q in stem_ee_bh.items() if q <= 0.05
        ),
        "bonf_sig_stems_edy_eey_p05": sorted(
            st for st, p in stem_ee_bonf.items() if p <= 0.05
        ),
        "positive_stems_eey10": pos_stems_eey10,
        "eligible_stems_eey10_count": len(eligible_eey10_stems),
        "bh_sig_stems_eey10_q05": sorted(
            st for st, q in stem_eey10_bh.items() if q <= 0.05
        ),
        "per_stem": per_stem,
        "jsd_10_bits": jsd_bits(agg_a["suffix11"], agg_b["suffix11"], FROZEN_SUFFIXES),
        "l1_10": l1_distance(agg_a["suffix11"], agg_b["suffix11"], FROZEN_SUFFIXES),
        "jsd_11_bits": jsd_bits(agg_a["suffix11"], agg_b["suffix11"], SUFFIX_CLASSES_11),
        "l1_11": l1_distance(agg_a["suffix11"], agg_b["suffix11"], SUFFIX_CLASSES_11),
    }


def build_folio_group_table(pages, track):
    """Build physical folio-group table across Currier B pages for Scribe/Hand control."""
    by_grp = defaultdict(list)
    for pg in pages:
        if pg["tracks"][track]["n_tokens"] >= 1:
            by_grp[(pg["split"], pg["quire"], pg["group"], pg["section"])].append(pg)

    table = []
    for (split, quire, grp, sec), gpages in sorted(
        by_grp.items(), key=lambda kv: (0 if kv[0][0] == "Development" else 1, kv[0][1], kv[0][2])
    ):
        agg = aggregate_stem_suffix(gpages, track)
        ntok = agg["n_tokens"]
        s11 = agg["suffix11"]
        edy_ee = s11["edy"] + s11["eey"]
        p_edy_raw = (s11["edy"] / edy_ee) if edy_ee > 0 else None

        stem_ratios = []
        for st in FROZEN_STEMS:
            c = agg["stem_suffix"][st]
            n_st = c["edy"] + c["eey"]
            if n_st > 0:
                stem_ratios.append(c["edy"] / n_st)
        p_edy_stem_mean = (sum(stem_ratios) / len(stem_ratios)) if stem_ratios else None

        table.append({
            "split": split,
            "group": grp,
            "quire": quire,
            "section": sec,
            "hands": "+".join(agg["hands"]),
            "folios": "|".join(pg["page"] for pg in gpages),
            "n_pages": agg["n_pages"],
            "n_tokens": ntok,
            "n_stem_suffix": agg["n_stem_suffix"],
            "edy_count": s11["edy"],
            "eey_count": s11["eey"],
            "dy_count": s11["dy"],
            "ky_count": s11["ky"],
            "edy_per_1k": (1000.0 * s11["edy"] / ntok) if ntok else 0.0,
            "eey_per_1k": (1000.0 * s11["eey"] / ntok) if ntok else 0.0,
            "dy_per_1k": (1000.0 * s11["dy"] / ntok) if ntok else 0.0,
            "ky_per_1k": (1000.0 * s11["ky"] / ntok) if ntok else 0.0,
            "p_edy_vs_eey_raw": p_edy_raw,
            "p_edy_vs_eey_stem_unweighted": p_edy_stem_mean,
        })
    return table


def evaluate_hand_confound(dev_pages, val_pages, track, *, seed=SEED, n_perm=N_PERM):
    """Evaluate within-hand cross-section suffix shifts and Bio-vs-Pharma hand overlap."""
    dev_el = [pg for pg in dev_pages if pg["tracks"][track]["n_tokens"] >= 1]
    val_el = [pg for pg in val_pages if pg["tracks"][track]["n_tokens"] >= 1]
    all_el = dev_el + val_el

    bio_hands = sorted({pg["hand"] for pg in all_el if pg["section"] == "Biological"})
    pharma_hands_dev = sorted({pg["hand"] for pg in dev_el if pg["section"] == "Pharma-Recipes"})
    pharma_hands_val = sorted({pg["hand"] for pg in val_el if pg["section"] == "Pharma-Recipes"})
    pharma_hands_all = sorted({pg["hand"] for pg in all_el if pg["section"] == "Pharma-Recipes"})
    bio_pharma_overlap_hands = sorted(set(bio_hands) & set(pharma_hands_all))

    def _within_hand_pairs(pages_pool, scope_label):
        by_hand_sec = defaultdict(lambda: defaultdict(list))
        for pg in pages_pool:
            by_hand_sec[pg["hand"]][pg["section"]].append(pg)
        out = []
        for hand in sorted(by_hand_sec):
            secs_present = [s for s in SECTIONS if by_hand_sec[hand][s]]
            if len(secs_present) < 2:
                continue
            for i in range(len(secs_present)):
                for j in range(i + 1, len(secs_present)):
                    s_a, s_b = secs_present[i], secs_present[j]
                    # Orient Biological first if present so +Delta_MH means higher -edy in Bio.
                    if s_b == "Biological":
                        s_a, s_b = s_b, s_a
                    key = f"{scope_label}_H{hand}_{s_a}_vs_{s_b}"
                    res = compare_strata_stem_shift(
                        by_hand_sec[hand][s_a],
                        by_hand_sec[hand][s_b],
                        track,
                        key,
                        seed=seed,
                        n_perm=n_perm,
                    )
                    res["hand"] = hand
                    res["section_A"] = s_a
                    res["section_B"] = s_b
                    res["scope"] = scope_label
                    out.append(res)
        return out

    dev_within_hand = _within_hand_pairs(dev_el, "Development")
    val_within_hand = _within_hand_pairs(val_el, "Validation")
    pooled_within_hand = _within_hand_pairs(all_el, "DevPlusVal")

    # Check H11.0 DQ2 condition (iii):
    # |Delta_MH_edy_eey| >= 0.10 and two-sided / directional page perm p <= 0.05
    # within a single Davis hand across unseen Validation sections, OR overlapping hand between Bio and Pharma.
    val_within_hand_edy_eey_pass = any(
        abs(r["delta_mh"]["edy_vs_eey"]) >= 0.10
        and min(r["page_perm_p"]["edy_vs_eey"], r["page_perm_p"]["abs_edy_vs_eey_two_sided"]) <= 0.05
        for r in val_within_hand
    )
    bio_pharma_same_hand_pass = any(
        {r["section_A"], r["section_B"]} == {"Biological", "Pharma-Recipes"}
        and r["delta_mh"]["edy_vs_eey"] >= 0.10
        and r["page_perm_p"]["edy_vs_eey"] <= 0.05
        for r in pooled_within_hand
    )

    return {
        "biological_hands": bio_hands,
        "pharma_recipes_hands_dev": pharma_hands_dev,
        "pharma_recipes_hands_val": pharma_hands_val,
        "pharma_recipes_hands_all": pharma_hands_all,
        "bio_pharma_overlapping_hands": bio_pharma_overlap_hands,
        "within_hand_comparisons_dev": dev_within_hand,
        "within_hand_comparisons_val": val_within_hand,
        "within_hand_comparisons_pooled": pooled_within_hand,
        "condition_iii_val_within_hand_pass": bool(
            val_within_hand_edy_eey_pass or bio_pharma_same_hand_pass
        ),
    }


# ---------------------------------------------------------------------------
# Test 3: Natural-Language Consecutive-Block Suffix JSD & L1 Benchmark
# ---------------------------------------------------------------------------


def jsd_bits(counts_a, counts_b, keys):
    """Jensen-Shannon divergence in bits (log2, bounded in [0, 1]) over keys."""
    tot_a = sum(counts_a.get(k, 0) for k in keys)
    tot_b = sum(counts_b.get(k, 0) for k in keys)
    if tot_a == 0 or tot_b == 0:
        return 0.0
    pa = [counts_a.get(k, 0) / tot_a for k in keys]
    pb = [counts_b.get(k, 0) / tot_b for k in keys]
    m = [0.5 * (a + b) for a, b in zip(pa, pb)]
    kl_a = sum(a * math.log2(a / mv) for a, mv in zip(pa, m) if a > 0.0 and mv > 0.0)
    kl_b = sum(b * math.log2(b / mv) for b, mv in zip(pb, m) if b > 0.0 and mv > 0.0)
    return 0.5 * (kl_a + kl_b)


def l1_distance(counts_a, counts_b, keys):
    """L1 total-variation distance sum_k |P(k) - Q(k)| (bounded in [0, 2]) over keys."""
    tot_a = sum(counts_a.get(k, 0) for k in keys)
    tot_b = sum(counts_b.get(k, 0) for k in keys)
    if tot_a == 0 or tot_b == 0:
        return 0.0
    return sum(
        abs((counts_a.get(k, 0) / tot_a) - (counts_b.get(k, 0) / tot_b)) for k in keys
    )


def fit_green_suffix_tables(dev_prose_by_lang):
    """Freeze top-10 2-char word-final suffixes and V8.0 M12 tables on first 4,000 Dev words."""
    raw_top10 = {}
    for lang in GREEN_LANGUAGES:
        words = dev_prose_by_lang[lang]
        counts = Counter(w[-2:] for w in words if len(w) >= 3)
        top10 = [sf for sf, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]]
        raw_top10[lang] = top10
    m12_frozen = fit_compound_tables(dev_prose_by_lang)
    payload = {
        "raw_top10_2char": raw_top10,
        "m12_compound_sha256": m12_frozen["sha256"],
    }
    return {
        "raw_top10_2char": raw_top10,
        "m12_frozen": m12_frozen,
        "sha256": canonical_sha256(payload),
    }


def _block_suffix_counts(words, top10_list):
    top_set = set(top10_list)
    c = Counter()
    for w in words:
        if len(w) < 3:
            continue
        sf = w[-2:] if w[-2:] in top_set else "OTHER"
        c[sf] += 1
    return c


def _m12_block_suffix_counts(encoded_words, n_pua=10):
    pua_keys = [f"PUA_{i:02d}" for i in range(n_pua)]
    c = Counter()
    for w in encoded_words:
        if len(w) < 1:
            continue
        code = ord(w[-1]) - 0xE600
        if 0 <= code < n_pua:
            c[f"PUA_{code:02d}"] += 1
        else:
            c["OTHER"] += 1
    return c, pua_keys


def evaluate_natural_language_benchmark(
    dev_prose_by_lang,
    val_prose_by_lang,
    frozen_green,
    dev_pages,
    val_pages,
    track="P_only",
):
    """Compare GREEN natural-language block suffix drift against Voynich Currier B shifts."""
    per_lang = {}
    consec_1k_jsd10_all = []
    consec_1k_l1_10_all = []
    consec_300_jsd10_all = []

    for lang in GREEN_LANGUAGES:
        full_words = list(dev_prose_by_lang[lang]) + list(val_prose_by_lang[lang])
        top10 = frozen_green["raw_top10_2char"][lang]
        keys11 = list(top10) + ["OTHER"]

        # 5 consecutive 1,000-word blocks (block 5 = unseen Validation [4000:5000]).
        blocks_1k = [full_words[i * 1000 : (i + 1) * 1000] for i in range(5)]
        bc_1k = [_block_suffix_counts(b, top10) for b in blocks_1k]

        adj_jsd10 = [jsd_bits(bc_1k[i], bc_1k[i + 1], top10) for i in range(4)]
        adj_l1_10 = [l1_distance(bc_1k[i], bc_1k[i + 1], top10) for i in range(4)]
        adj_jsd11 = [jsd_bits(bc_1k[i], bc_1k[i + 1], keys11) for i in range(4)]
        adj_l1_11 = [l1_distance(bc_1k[i], bc_1k[i + 1], keys11) for i in range(4)]

        allpair_jsd10 = [
            jsd_bits(bc_1k[i], bc_1k[j], top10)
            for i in range(5)
            for j in range(i + 1, 5)
        ]
        allpair_l1_10 = [
            l1_distance(bc_1k[i], bc_1k[j], top10)
            for i in range(5)
            for j in range(i + 1, 5)
        ]

        dev_c = _block_suffix_counts(dev_prose_by_lang[lang], top10)
        val_c = _block_suffix_counts(val_prose_by_lang[lang], top10)
        dev_val_jsd10 = jsd_bits(dev_c, val_c, top10)
        dev_val_l1_10 = l1_distance(dev_c, val_c, top10)

        # Folio-sized 300-word consecutive blocks (16 blocks -> 15 adjacent transitions).
        n_b300 = len(full_words) // 300
        bc_300 = [
            _block_suffix_counts(full_words[i * 300 : (i + 1) * 300], top10)
            for i in range(n_b300)
        ]
        adj300_jsd10 = [jsd_bits(bc_300[i], bc_300[i + 1], top10) for i in range(n_b300 - 1)]
        adj300_l1_10 = [l1_distance(bc_300[i], bc_300[i + 1], top10) for i in range(n_b300 - 1)]

        # V8.0 M12-encoded 1,000-word block suffix drift (top-10 PUA suffix tokens).
        enc_full = encode_compound("M12", lang, full_words, frozen_green["m12_frozen"])
        m12_bc = []
        pua_keys = None
        for i in range(5):
            mc, pua_keys = _m12_block_suffix_counts(enc_full[i * 1000 : (i + 1) * 1000], n_pua=10)
            m12_bc.append(mc)
        m12_adj_jsd10 = [jsd_bits(m12_bc[i], m12_bc[i + 1], pua_keys) for i in range(4)]
        m12_adj_l1_10 = [l1_distance(m12_bc[i], m12_bc[i + 1], pua_keys) for i in range(4)]

        mean_j10 = sum(adj_jsd10) / len(adj_jsd10)
        mean_l10 = sum(adj_l1_10) / len(adj_l1_10)
        mean_300_j10 = sum(adj300_jsd10) / len(adj300_jsd10)

        consec_1k_jsd10_all.append(mean_j10)
        consec_1k_l1_10_all.append(mean_l10)
        consec_300_jsd10_all.append(mean_300_j10)

        per_lang[lang] = {
            "top10_2char_suffixes": top10,
            "consec_1000w_mean_jsd10_bits": mean_j10,
            "consec_1000w_max_jsd10_bits": max(adj_jsd10),
            "consec_1000w_mean_l1_10": mean_l10,
            "consec_1000w_max_l1_10": max(adj_l1_10),
            "consec_1000w_mean_jsd11_bits": sum(adj_jsd11) / len(adj_jsd11),
            "consec_1000w_mean_l1_11": sum(adj_l1_11) / len(adj_l1_11),
            "allpair_1000w_mean_jsd10_bits": sum(allpair_jsd10) / len(allpair_jsd10),
            "allpair_1000w_max_jsd10_bits": max(allpair_jsd10),
            "allpair_1000w_max_l1_10": max(allpair_l1_10),
            "dev_vs_val_jsd10_bits": dev_val_jsd10,
            "dev_vs_val_l1_10": dev_val_l1_10,
            "consec_300w_mean_jsd10_bits": mean_300_j10,
            "consec_300w_mean_l1_10": sum(adj300_l1_10) / len(adj300_l1_10),
            "v8_m12_consec_1000w_mean_jsd10_bits": sum(m12_adj_jsd10) / len(m12_adj_jsd10),
            "v8_m12_consec_1000w_mean_l1_10": sum(m12_adj_l1_10) / len(m12_adj_l1_10),
        }

    green_mean_jsd10 = sum(consec_1k_jsd10_all) / len(consec_1k_jsd10_all)
    green_mean_l1_10 = sum(consec_1k_l1_10_all) / len(consec_1k_l1_10_all)
    green_mean_300_jsd10 = sum(consec_300_jsd10_all) / len(consec_300_jsd10_all)

    # Voynich Currier B within-section physical-group pairwise JSD_10 / L1_10.
    dev_el = [pg for pg in dev_pages if pg["tracks"][track]["n_tokens"] >= 1]
    val_el = [pg for pg in val_pages if pg["tracks"][track]["n_tokens"] >= 1]
    all_el = dev_el + val_el

    by_sec_grp = defaultdict(lambda: defaultdict(list))
    for pg in all_el:
        by_sec_grp[pg["section"]][pg["group"]].append(pg)

    within_sec_jsd10 = []
    within_sec_l1_10 = []
    within_sec_by_section = {}
    for sec in SECTIONS:
        grps = sorted(by_sec_grp[sec])
        s_jsds = []
        s_l1s = []
        for i in range(len(grps)):
            for j in range(i + 1, len(grps)):
                a = aggregate_stem_suffix(by_sec_grp[sec][grps[i]], track)["suffix11"]
                b = aggregate_stem_suffix(by_sec_grp[sec][grps[j]], track)["suffix11"]
                j10 = jsd_bits(a, b, FROZEN_SUFFIXES)
                l10 = l1_distance(a, b, FROZEN_SUFFIXES)
                s_jsds.append(j10)
                s_l1s.append(l10)
                within_sec_jsd10.append(j10)
                within_sec_l1_10.append(l10)
        within_sec_by_section[sec] = {
            "n_groups": len(grps),
            "n_pairs": len(s_jsds),
            "mean_jsd10_bits": (sum(s_jsds) / len(s_jsds)) if s_jsds else None,
            "mean_l1_10": (sum(s_l1s) / len(s_l1s)) if s_l1s else None,
        }

    voynich_within_sec_mean_jsd10 = (
        sum(within_sec_jsd10) / len(within_sec_jsd10) if within_sec_jsd10 else 0.0
    )
    voynich_within_sec_mean_l1_10 = (
        sum(within_sec_l1_10) / len(within_sec_l1_10) if within_sec_l1_10 else 0.0
    )

    # Between-section Voynich Currier B JSD_10 / L1_10 (Dev, Val, and Dev-Bio vs Val-Pharma).
    def _pair_div(pgs_a, pgs_b):
        if not pgs_a or not pgs_b:
            return None
        sa = aggregate_stem_suffix(pgs_a, track)["suffix11"]
        sb = aggregate_stem_suffix(pgs_b, track)["suffix11"]
        return {
            "n_tokens_A": sum(sa.values()),
            "n_tokens_B": sum(sb.values()),
            "jsd10_bits": jsd_bits(sa, sb, FROZEN_SUFFIXES),
            "l1_10": l1_distance(sa, sb, FROZEN_SUFFIXES),
            "jsd11_bits": jsd_bits(sa, sb, SUFFIX_CLASSES_11),
            "l1_11": l1_distance(sa, sb, SUFFIX_CLASSES_11),
        }

    dev_by_sec = {s: [pg for pg in dev_el if pg["section"] == s] for s in SECTIONS}
    val_by_sec = {s: [pg for pg in val_el if pg["section"] == s] for s in SECTIONS}

    voynich_pairs = {
        "dev_Bio_vs_dev_Pharma": _pair_div(dev_by_sec["Biological"], dev_by_sec["Pharma-Recipes"]),
        "dev_Herbal_vs_dev_Pharma": _pair_div(dev_by_sec["Herbal"], dev_by_sec["Pharma-Recipes"]),
        "dev_Herbal_vs_dev_Bio": _pair_div(dev_by_sec["Herbal"], dev_by_sec["Biological"]),
        "dev_Bio_vs_val_Pharma": _pair_div(dev_by_sec["Biological"], val_by_sec["Pharma-Recipes"]),
        "val_Herbal_vs_val_Pharma": _pair_div(val_by_sec["Herbal"], val_by_sec["Pharma-Recipes"]),
        "dev_Hand2_Herbal_vs_Hand2_Bio": _pair_div(
            [pg for pg in dev_by_sec["Herbal"] if pg["hand"] == "2"],
            [pg for pg in dev_by_sec["Biological"] if pg["hand"] == "2"],
        ),
    }

    # H11.0 DQ3 Test 3 benchmark criterion:
    # Voynich Currier B between-section JSD_10 (Biological-B <-> Pharma-Recipes-B and
    # Herbal-B <-> Pharma-Recipes-B) > 1.5x 4-language mean consecutive 1,000-word JSD_10
    # AND > Voynich Currier B mean within-section physical-group JSD_10.
    bio_pharma_out = voynich_pairs["dev_Bio_vs_val_Pharma"]
    herb_pharma_out = voynich_pairs["val_Herbal_vs_val_Pharma"]
    bio_pharma_dev = voynich_pairs["dev_Bio_vs_dev_Pharma"]
    herb_pharma_dev = voynich_pairs["dev_Herbal_vs_dev_Pharma"]

    threshold_1_5x = 1.5 * green_mean_jsd10
    min_floor = max(threshold_1_5x, voynich_within_sec_mean_jsd10)

    out_exceeds = bool(
        bio_pharma_out is not None
        and herb_pharma_out is not None
        and bio_pharma_out["jsd10_bits"] > min_floor
        and herb_pharma_out["jsd10_bits"] > min_floor
    )
    dev_exceeds = bool(
        bio_pharma_dev is not None
        and herb_pharma_dev is not None
        and bio_pharma_dev["jsd10_bits"] > min_floor
        and herb_pharma_dev["jsd10_bits"] > min_floor
    )
    benchmark_label = (
        "EXCEEDS_MONO_REGISTER_DRIFT" if out_exceeds else "WITHIN_MONO_REGISTER_DRIFT"
    )

    return {
        "track": track,
        "green_languages": per_lang,
        "green_4lang_mean_consec_1000w_jsd10_bits": green_mean_jsd10,
        "green_4lang_mean_consec_1000w_l1_10": green_mean_l1_10,
        "green_4lang_mean_consec_300w_jsd10_bits": green_mean_300_jsd10,
        "threshold_1_5x_green_jsd10_bits": threshold_1_5x,
        "voynich_within_section_group_pairs": within_sec_by_section,
        "voynich_within_section_mean_jsd10_bits": voynich_within_sec_mean_jsd10,
        "voynich_within_section_mean_l1_10": voynich_within_sec_mean_l1_10,
        "voynich_between_section_pairs": voynich_pairs,
        "out_of_sample_exceeds_floor": out_exceeds,
        "development_exceeds_floor": dev_exceeds,
        "benchmark_label": benchmark_label,
    }
