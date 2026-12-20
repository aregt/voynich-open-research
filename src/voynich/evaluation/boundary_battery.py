"""4-Axis Unified Boundary + V7.0/V8.0 Evaluation Battery (H8.2).

Combines:
- Axis 1: Round 7 Currier B P-layer continuing line-end vs paragraph-end asymmetry.
- Axis 2: Round 7 within-line word-boundary transition (n -> o/qo vs l -> o/qo and
          alphabet-invariant Development-frozen equivalent).
- Axis 3: V7.0 OrdViol ([0.12, 0.20]) + stratified permutation distant MI (d=2,3,4).
- Axis 4: Exact V8.0 (exp07) 7-metric structural distance against ZL3b targets.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from random import Random

from experiments.exp07_v8_0_encodings.metrics import distance as v8_distance
from experiments.exp07_v8_0_encodings.metrics import measure as v8_measure
from voynich.morphology.order import order_counts
from voynich.morphology.structure import permutation as stratified_mi
from voynich.transcription import ivtff

DEFAULT_SEED = 20261220
PERM_DRAWS = 199
MI_DRAWS = 199


def _canonical_sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def _stream_rng(seed, *parts):
    key = "|".join([str(seed), *(str(p) for p in parts)])
    return Random(int.from_bytes(sha256(key.encode("utf8")).digest(), "big"))


def _to_signs(word):
    """Represent a token as a tuple of individual signs (str chars or atomic IVTFF tokens)."""
    if isinstance(word, tuple):
        return word
    return tuple(word)


def extract_zl3b_lines(raw_bytes, guard, *, allowed_splits=("Development", "Validation")):
    """Parse ZL3b through HoldoutGuard with zero Hold-out decoding."""
    pages, loci, counts = ivtff.parse(raw_bytes, guard, allowed_splits=allowed_splits)
    if (counts["closed_loci"] != 1126 or counts["outside_loci"] != 1
            or len(guard.holdout_groups) != 11 or guard.log):
        raise ValueError(f"ZL3b guard/scope mismatch: {dict(counts)}, holdout={len(guard.holdout_groups)}")

    lines = []
    for r in loci:
        proj = ivtff.project(r.body, counts)
        if not proj:
            continue
        lines.append({
            "page": r.page,
            "group": guard.groups[r.page],
            "split": guard.status[r.page],
            "currier": r.meta.currier,
            "layer": r.layer,
            "is_para_end": ("<$>" in r.body),
            "words": ["".join(tok) for tok in proj],
            "sign_tuples": proj,
        })
    return lines, counts


def fit_boundary_classes(dev_lines):
    """Freeze Axis 1 and Axis 2 sign classes strictly on Development lines."""
    cont_ends, para_ends = Counter(), Counter()
    n_cont = n_para = 0
    for line in dev_lines:
        if line["currier"] != "B" or line["layer"] != "P" or not line["words"]:
            continue
        last_sign = line["words"][-1][-1]
        if line["is_para_end"]:
            para_ends[last_sign] += 1
            n_para += 1
        else:
            cont_ends[last_sign] += 1
            n_cont += 1

    top2_end_signs = [s for s, _ in sorted(cont_ends.items(), key=lambda kv: (-kv[1], kv[0]))[:2]]

    all_end_signs = sorted(set(cont_ends) | set(para_ends))
    enriched_candidates = []
    for s in all_end_signs:
        total = cont_ends[s] + para_ends[s]
        if total < 10:
            continue
        diff = ((cont_ends[s] / n_cont) if n_cont else 0.0) - ((para_ends[s] / n_para) if n_para else 0.0)
        enriched_candidates.append((diff, total, s))
    enriched_candidates.sort(key=lambda x: (-x[0], -x[1], x[2]))
    top2_enriched_signs = [s for _, _, s in enriched_candidates[:2]]
    if not top2_enriched_signs:
        top2_enriched_signs = list(top2_end_signs)

    # Alphabet-invariant Axis 2 equivalent boundary contrast:
    # top-2 word-final signs (f1, f2) and top-1 initial sign (i1) + top-1 2-char prefix ending in i1.
    final_counts = Counter()
    init_counts = Counter()
    pref2_counts = Counter()
    pairs = []
    for line in dev_lines:
        words = line["words"]
        for w in words:
            final_counts[w[-1]] += 1
            init_counts[w[0]] += 1
            if len(w) >= 2:
                pref2_counts[w[:2]] += 1
        for a, b in zip(words, words[1:]):
            pairs.append((a, b))

    top2_finals = [s for s, _ in sorted(final_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:2]]
    if len(top2_finals) < 2:
        top2_finals = (top2_finals + top2_finals)[:2]
    i1 = sorted(init_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    p2_cands = [(cnt, p) for p, cnt in pref2_counts.items() if p[1] == i1]
    p2 = sorted(p2_cands, key=lambda kv: (-kv[0], kv[1]))[0][1] if p2_cands else i1

    f1, f2 = top2_finals[0], top2_finals[1]

    def _rate(fin):
        hit = tot = 0
        for a, b in pairs:
            if a[-1] == fin:
                tot += 1
                if b.startswith(i1) or b.startswith(p2):
                    hit += 1
        return (hit / tot) if tot else 0.0

    # Orient strictly on Development so P(init | f1) >= P(init | f2).
    if _rate(f2) > _rate(f1):
        f1, f2 = f2, f1

    classes = {
        "top2_end_signs": top2_end_signs,
        "top2_enriched_signs": top2_enriched_signs,
        "equiv_boundary": {"f1": f1, "f2": f2, "i1": i1, "p2": p2},
        "dev_n_cont": n_cont,
        "dev_n_para": n_para,
    }
    return {"classes": classes, "sha256": _canonical_sha256(classes)}


def _axis1_diff_pp(end_signs, flags, target_set):
    n_cont = n_para = h_cont = h_para = 0
    for sign, is_para in zip(end_signs, flags):
        hit = 1 if sign in target_set else 0
        if is_para:
            n_para += 1
            h_para += hit
        else:
            n_cont += 1
            h_cont += hit
    cont_pct = (100.0 * h_cont / n_cont) if n_cont else 0.0
    para_pct = (100.0 * h_para / n_para) if n_para else 0.0
    return cont_pct, para_pct, cont_pct - para_pct, n_cont, n_para


def _axis2_raw_oqo(lines, currier_filter=None):
    n_tot = n_oqo = l_tot = l_oqo = 0
    for line in lines:
        if currier_filter is not None and line["currier"] != currier_filter:
            continue
        words = line["words"]
        for a, b in zip(words, words[1:]):
            is_oqo = b.startswith("o") or b.startswith("qo")
            if a.endswith("n"):
                n_tot += 1
                n_oqo += int(is_oqo)
            elif a.endswith("l"):
                l_tot += 1
                l_oqo += int(is_oqo)
    n_pct = (100.0 * n_oqo / n_tot) if n_tot else 0.0
    l_pct = (100.0 * l_oqo / l_tot) if l_tot else 0.0
    return {
        "n_hits": n_oqo,
        "n_total": n_tot,
        "n_pct": n_pct,
        "l_hits": l_oqo,
        "l_total": l_tot,
        "l_pct": l_pct,
        "diff_pp": n_pct - l_pct,
    }


def _axis2_equiv_diff(prev_finals, next_inits, f1, f2):
    f1_tot = f1_hit = f2_tot = f2_hit = 0
    for pf, ni in zip(prev_finals, next_inits):
        if pf == f1:
            f1_tot += 1
            f1_hit += ni
        elif pf == f2:
            f2_tot += 1
            f2_hit += ni
    r1 = (100.0 * f1_hit / f1_tot) if f1_tot else 0.0
    r2 = (100.0 * f2_hit / f2_tot) if f2_tot else 0.0
    return r1, r2, r1 - r2, f1_tot, f2_tot


def exact_sign_flip_p(diffs):
    """Exact one-sided sign-flip test (P[mean >= obs]) over all 2^n sign flips."""
    n = len(diffs)
    if n == 0:
        return 1.0
    obs = sum(diffs)
    # Enumerate all 2^n assignments (fast for n=10: 1024).
    ge = 0
    total = 1 << n
    for mask in range(total):
        s = 0.0
        for i, d in enumerate(diffs):
            s += -d if (mask & (1 << i)) else d
        if s >= obs - 1e-12:
            ge += 1
    return ge / total


def group_consistency(lines, use_raw_oqo=True, equiv_cfg=None):
    """Compute physical folio-group consistency for Axis 2 word-boundary transition."""
    by_group = defaultdict(list)
    for line in lines:
        by_group[line["group"]].append(line)

    diffs = []
    details = {}
    for grp in sorted(by_group):
        glines = by_group[grp]
        if use_raw_oqo:
            res = _axis2_raw_oqo(glines)
            if res["n_total"] > 0 and res["l_total"] > 0:
                diffs.append(res["diff_pp"])
                details[grp] = res["diff_pp"]
        else:
            f1, f2, i1, p2 = equiv_cfg["f1"], equiv_cfg["f2"], equiv_cfg["i1"], equiv_cfg["p2"]
            pfs, nis = [], []
            for ln in glines:
                ws = ln["words"]
                for a, b in zip(ws, ws[1:]):
                    pfs.append(a[-1])
                    nis.append(1 if (b.startswith(i1) or b.startswith(p2)) else 0)
            _, _, d, t1, t2 = _axis2_equiv_diff(pfs, nis, f1, f2)
            if t1 > 0 and t2 > 0:
                diffs.append(d)
                details[grp] = d

    pos = sum(1 for d in diffs if d > 0)
    mean_diff = (sum(diffs) / len(diffs)) if diffs else 0.0
    p_val = exact_sign_flip_p(diffs) if len(diffs) <= 16 else None
    return {
        "groups_evaluated": len(diffs),
        "positive_groups": pos,
        "mean_diff_pp": mean_diff,
        "sign_flip_p": p_val,
        "group_diffs_pp": details,
    }


def evaluate_4_axes(lines, target_v8_metrics, frozen_boundary, key, *,
                    seed=DEFAULT_SEED, voynich_alphabet=False, compute_exact_order=False):
    """Evaluate all 4 preregistered H8.2 axes on a split's lines."""
    cls = frozen_boundary["classes"]

    # --- Axis 1: Currier B P-layer continuing vs paragraph-final line ends ---
    b_p_lines = [ln for ln in lines if ln["currier"] == "B" and ln["layer"] == "P" and ln["words"]]
    end_signs = [ln["words"][-1][-1] for ln in b_p_lines]
    para_flags = [bool(ln["is_para_end"]) for ln in b_p_lines]

    mg_cont, mg_para, mg_diff, n_cont, n_para = _axis1_diff_pp(end_signs, para_flags, {"m", "g"})
    t2_cont, t2_para, t2_diff, _, _ = _axis1_diff_pp(end_signs, para_flags, set(cls["top2_end_signs"]))
    en_cont, en_para, en_diff, _, _ = _axis1_diff_pp(end_signs, para_flags, set(cls["top2_enriched_signs"]))

    # Permutation p-value for Axis 1 (one-sided: permuted >= observed).
    axis1_target_set = {"m", "g"} if voynich_alphabet else set(cls["top2_enriched_signs"])
    obs_axis1 = mg_diff if voynich_alphabet else en_diff
    rng1 = _stream_rng(seed, key, "axis1_perm")
    perm_flags = list(para_flags)
    ge1 = 0
    for _ in range(PERM_DRAWS):
        rng1.shuffle(perm_flags)
        _, _, d, _, _ = _axis1_diff_pp(end_signs, perm_flags, axis1_target_set)
        if d >= obs_axis1 - 1e-12:
            ge1 += 1
    axis1_perm_p = (1 + ge1) / (1 + PERM_DRAWS)

    if voynich_alphabet:
        enriched_set = set(cls["top2_enriched_signs"])
        rng1_en = _stream_rng(seed, key, "axis1_enriched_perm")
        perm_flags_en = list(para_flags)
        ge1_en = 0
        for _ in range(PERM_DRAWS):
            rng1_en.shuffle(perm_flags_en)
            _, _, d, _, _ = _axis1_diff_pp(end_signs, perm_flags_en, enriched_set)
            if d >= en_diff - 1e-12:
                ge1_en += 1
        axis1_enriched_perm_p = (1 + ge1_en) / (1 + PERM_DRAWS)
    else:
        axis1_enriched_perm_p = axis1_perm_p

    axis1_pass = bool(obs_axis1 >= 5.0 and axis1_perm_p <= 0.05)

    # --- Axis 2: Within-line word-boundary transitions ---
    raw_all = _axis2_raw_oqo(lines, currier_filter=None)
    raw_b = _axis2_raw_oqo(lines, currier_filter="B")

    eb = cls["equiv_boundary"]
    f1, f2, i1, p2 = eb["f1"], eb["f2"], eb["i1"], eb["p2"]
    prev_finals, next_inits = [], []
    for ln in lines:
        ws = ln["words"]
        for a, b in zip(ws, ws[1:]):
            prev_finals.append(a[-1])
            next_inits.append(1 if (b.startswith(i1) or b.startswith(p2)) else 0)
    eq_r1, eq_r2, eq_diff, eq_n1, eq_n2 = _axis2_equiv_diff(prev_finals, next_inits, f1, f2)

    rng2 = _stream_rng(seed, key, "axis2_perm")
    perm_inits = list(next_inits)
    ge2 = 0
    for _ in range(PERM_DRAWS):
        rng2.shuffle(perm_inits)
        _, _, d, _, _ = _axis2_equiv_diff(prev_finals, perm_inits, f1, f2)
        if d >= eq_diff - 1e-12:
            ge2 += 1
    axis2_perm_p = (1 + ge2) / (1 + PERM_DRAWS)
    axis2_pass = bool(eq_diff >= 5.0 and axis2_perm_p <= 0.05)

    # --- Axis 3: V7.0 Slot Grammar (OrdViol) & Stratified Distant MI (d=2,3,4) ---
    all_words = [w for ln in lines for w in ln["words"] if w]
    v8_vals = v8_measure(all_words)
    ordviol = v8_vals["OrdViol"]
    ordviol_in_band = bool(0.12 <= ordviol <= 0.20)

    exact_ordviol = None
    if compute_exact_order:
        word_tuples = [ln["sign_tuples"] for ln in lines]
        flat_tuples = [t for group in word_tuples for t in group if t]
        obs_rev, total_pairs = order_counts(flat_tuples)
        exact_ordviol = (obs_rev / total_pairs) if total_pairs else 0.0

    mi_results = {}
    mi_all_pass = True
    for d in (2, 3, 4):
        rows = (((len(w), i), w[i], w[i + d]) for w in all_words for i in range(len(w) - d))
        res = stratified_mi(rows, f"{seed}|{key}", f"d{d}", draws=MI_DRAWS)
        p_bonf = min(1.0, 3.0 * res["p"]) if res["p"] is not None else 1.0
        res["p_bonferroni_3"] = p_bonf
        passed = bool(res["excess"] is not None and res["excess"] > 0.0 and p_bonf <= 0.05)
        res["passed"] = passed
        if not passed:
            mi_all_pass = False
        mi_results[f"d{d}"] = res

    axis3_pass = bool(ordviol_in_band and mi_all_pass)

    # --- Axis 4: Exact V8.0 (exp07) 7-metric distance ---
    if target_v8_metrics is None:
        v8_dist = 0.0
        v8_all_inside = True
    else:
        v8_dist, v8_all_inside = v8_distance(v8_vals, target_v8_metrics)

    return {
        "axis1": {
            "n_cont": n_cont,
            "n_para": n_para,
            "mg_cont_pct": mg_cont,
            "mg_para_pct": mg_para,
            "mg_diff_pp": mg_diff,
            "top2_end_cont_pct": t2_cont,
            "top2_end_para_pct": t2_para,
            "top2_end_diff_pp": t2_diff,
            "top2_enriched_cont_pct": en_cont,
            "top2_enriched_para_pct": en_para,
            "top2_enriched_diff_pp": en_diff,
            "enriched_perm_p": axis1_enriched_perm_p,
            "perm_p": axis1_perm_p,
            "passed": axis1_pass,
        },
        "axis2": {
            "raw_all": raw_all,
            "raw_currier_b": raw_b,
            "equiv_f1_pct": eq_r1,
            "equiv_f2_pct": eq_r2,
            "equiv_f1_total": eq_n1,
            "equiv_f2_total": eq_n2,
            "equiv_boundary_diff_pp": eq_diff,
            "perm_p": axis2_perm_p,
            "passed": axis2_pass,
        },
        "axis3": {
            "OrdViol": ordviol,
            "OrdViol_exact": exact_ordviol,
            "ordviol_in_band": ordviol_in_band,
            "mi": mi_results,
            "mi_all_pass": mi_all_pass,
            "passed": axis3_pass,
        },
        "axis4": {
            "v8_distance": v8_dist,
            "v8_all_inside": v8_all_inside,
            "metrics": v8_vals,
        },
    }
