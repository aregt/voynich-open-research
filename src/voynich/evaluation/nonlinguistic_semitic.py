"""V15.0 / Exp19: Track 1 (Stateful Non-Linguistic / Naibbe 6-Axis Battery) & Track 2 (Calibrated Semitic Abjad).

Strictly deterministic across PYTHONHASHSEED, two-stage byte-level Development -> Validation isolation via HoldoutGuard.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from voynich.evaluation.calibrated_medical import apply_bpe, corpus_stats, learn_bpe
from voynich.evaluation.holdout import HoldoutGuard
from voynich.statistics.corrections import adjust as bh_adjust
from voynich.transcription.ivtff import parse as ivtff_parse, project as ivtff_project

SEMITIC_LANGS = ("heb_abjad", "ara_abjad")


def load_semitic_corpora(repo_root: Path) -> tuple[dict[str, list[str]], dict[str, str]]:
    sdir = repo_root / "data" / "semitic_corpora"
    corpora: dict[str, list[str]] = {}
    hashes: dict[str, str] = {}
    for name in SEMITIC_LANGS:
        b = (sdir / f"{name}.txt").read_bytes()
        hashes[name] = hashlib.sha256(b).hexdigest()
        corpora[name] = [w.strip() for w in b.decode("utf-8").splitlines() if w.strip()]
    return corpora, hashes


def load_voynich_lines_split(zl3b_bytes: bytes, split_path: Path, allowed_split: str) -> tuple[list[list[str]], list[str], dict]:
    guard = HoldoutGuard(split_path)
    pages, records, counts = ivtff_parse(zl3b_bytes, guard, allowed_splits=(allowed_split,))
    pc: Counter[str] = Counter()
    lines: list[list[str]] = []
    words: list[str] = []
    for loc in records:
        if loc.layer == "P":
            ws = []
            for w in ivtff_project(loc.body, pc):
                w_str = "".join(w) if isinstance(w, tuple) else str(w)
                clean = re.sub(r"[^a-z]", "", w_str.lower())
                if clean:
                    ws.append(clean)
                    words.append(clean)
            if len(ws) >= 2:
                lines.append(ws)
    audit = {
        "split": allowed_split,
        "pages": len(pages),
        "loci": len(records),
        "p_lines": len(lines),
        "p_words": len(words),
        "holdout_access": list(guard.log),
        "closed_loci_skipped": counts["closed_loci"],
        "deferred_loci_skipped": counts["deferred_loci"],
        "outside_loci_skipped": counts["outside_loci"],
    }
    return lines, words, audit


# ---------------------------------------------------------------------------
# Track 1: 6-Axis Simultaneous Structural Battery & Generators
# ---------------------------------------------------------------------------
def fit_char_rank(words: list[str]) -> dict[str, float]:
    pos_sum: dict[str, float] = defaultdict(float)
    pos_cnt: dict[str, int] = defaultdict(int)
    for w in words:
        L = len(w)
        if L < 2:
            continue
        for i, c in enumerate(w):
            pos_sum[c] += i / (L - 1)
            pos_cnt[c] += 1
    return {c: round(pos_sum[c] / pos_cnt[c], 6) for c in sorted(pos_cnt.keys())}


def compute_ord_viol(words: list[str], char_rank: dict[str, float]) -> float:
    inv = 0
    tot = 0
    for w in words:
        ranks = [char_rank[c] for c in w if c in char_rank]
        for i in range(len(ranks) - 1):
            tot += 1
            if ranks[i] > ranks[i + 1]:
                inv += 1
    return round(inv / max(tot, 1), 4)


def edge_mi(lines: list[list[str]]) -> float:
    pairs = [(ln[i][-1], ln[i + 1][0]) for ln in lines for i in range(len(ln) - 1) if ln[i] and ln[i + 1]]
    n = len(pairs)
    if not n:
        return 0.0
    c_ab = Counter(pairs)
    c_a = Counter(a for a, _ in pairs)
    c_b = Counter(b for _, b in pairs)
    mi = 0.0
    for (a, b), v in c_ab.items():
        mi += (v / n) * math.log2((v * n) / (c_a[a] * c_b[b]))
    return mi


def line_end_mg_pp(lines: list[list[str]]) -> float:
    end_w = [ln[-1] for ln in lines if len(ln) >= 2]
    mid_w = [w for ln in lines if len(ln) >= 2 for w in ln[:-1]]
    p_end = sum(1 for w in end_w if w.endswith(("m", "g"))) / max(len(end_w), 1)
    p_mid = sum(1 for w in mid_w if w.endswith(("m", "g"))) / max(len(mid_w), 1)
    return (p_end - p_mid) * 100.0


def zipf_slope(words: list[str]) -> float:
    freqs = sorted(Counter(words).values(), reverse=True)
    if len(freqs) < 20:
        return 0.0
    k = min(len(freqs), 500)
    x = np.log(np.arange(1, k + 1, dtype=np.float64))
    y = np.log(np.array(freqs[:k], dtype=np.float64))
    return round(float(np.polyfit(x, y, 1)[0]), 4)


def evaluate_6axes(
    lines: list[list[str]],
    bpe14_merges: list[tuple[str, str, str]],
    char_rank: dict[str, float],
    dev_ord_viol: float,
    seed: int = 20261228,
    n_perm: int = 199,
) -> dict:
    words = [w for ln in lines for w in ln]
    st_raw = corpus_stats(words)
    st_bpe = corpus_stats(apply_bpe(words, bpe14_merges))
    ov = compute_ord_viol(words, char_rank)
    obs_mi = edge_mi(lines)
    obs_mg = line_end_mg_pp(lines)
    zs = zipf_slope(words)

    rng = random.Random(seed)
    shuf_mis: list[float] = []
    ge_mi = 0
    ge_mg = 0
    for _ in range(n_perm):
        sl = []
        for ln in lines:
            c = ln[:]
            rng.shuffle(c)
            sl.append(c)
        smi = edge_mi(sl)
        smg = line_end_mg_pp(sl)
        shuf_mis.append(smi)
        if smi >= obs_mi - 1e-12:
            ge_mi += 1
        if smg >= obs_mg - 1e-12:
            ge_mg += 1
    dmi = round(obs_mi - sum(shuf_mis) / len(shuf_mis), 4)
    p_mi = round((1 + ge_mi) / (n_perm + 1), 6)
    p_mg = round((1 + ge_mg) / (n_perm + 1), 6)
    mg_val = round(obs_mg, 2)

    axes = {
        "A1_raw_len_H2": (1.95 <= st_raw["H2"] <= 2.35) and (4.50 <= st_raw["mean_len"] <= 5.60),
        "A2_bpe14_len_H2": (st_bpe["H2"] >= 2.85) and (st_bpe["mean_len"] <= 3.45),
        "A3_ord_viol": abs(ov - dev_ord_viol) <= 0.06,
        "A4_delta_I_edge": (dmi >= 0.10) and (p_mi <= 0.05),
        "A5_line_end_mg": (mg_val >= 5.0) and (p_mg <= 0.05),
        "A6_zipf": (-1.25 <= zs <= -0.75),
    }
    return {
        "raw_len": st_raw["mean_len"],
        "raw_H2": st_raw["H2"],
        "bpe_len": st_bpe["mean_len"],
        "bpe_H2": st_bpe["H2"],
        "OrdViol": ov,
        "delta_I_edge": dmi,
        "p_delta_I_edge": p_mi,
        "line_end_mg_pp": mg_val,
        "p_line_end_mg": p_mg,
        "zipf": zs,
        "passed_axes": sum(1 for v in axes.values() if v),
        "axes": axes,
    }


def fit_generator_tables(dev_lines: list[list[str]]) -> dict:
    """Learn strictly Development-only tables for N00..N04 (deterministic sorted order)."""
    words = [w for ln in dev_lines for w in ln]
    wc = Counter(words)
    vocab = [w for w, _ in sorted(wc.items(), key=lambda x: (-x[1], x[0]))[:600]]
    edge_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for ln in dev_lines:
        for i in range(len(ln) - 1):
            edge_counts[ln[i][-1]][ln[i + 1][0]] += 1
    edge_next = {
        k: sorted(v.items(), key=lambda x: (-x[1], x[0]))
        for k, v in sorted(edge_counts.items())
    }
    end_mg = sorted([w for w in vocab if w.endswith(("m", "g"))]) or ["dam", "am", "om"]

    # Combinatorial slot components for N04_productive_stateful (prefix2, core, suffix2)
    pref_c: Counter[str] = Counter()
    mid_c: Counter[str] = Counter()
    suf_c: Counter[str] = Counter()
    for w in words:
        if len(w) >= 4:
            pref_c[w[:2]] += 1
            mid_c[w[2:-2]] += 1
            suf_c[w[-2:]] += 1
        elif len(w) == 3:
            pref_c[w[:1]] += 1
            mid_c[w[1:2]] += 1
            suf_c[w[2:]] += 1
    return {
        "vocab": vocab,
        "edge_next": edge_next,
        "end_mg": end_mg,
        "prefs": sorted(pref_c.items(), key=lambda x: (-x[1], x[0]))[:120],
        "mids": sorted(mid_c.items(), key=lambda x: (-x[1], x[0]))[:120],
        "sufs": sorted(suf_c.items(), key=lambda x: (-x[1], x[0]))[:120],
    }


def _weighted_pick(rng: random.Random, pairs: list[tuple[str, int]]) -> str:
    items = [k for k, _ in pairs]
    wts = [v for _, v in pairs]
    return rng.choices(items, weights=wts, k=1)[0]


def generate_all_track1(
    line_lengths: list[int],
    tables: dict,
    med_lat_train: list[str],
    seed: int = 20261228,
) -> dict[str, list[list[str]]]:
    vocab = tables["vocab"]
    edge_next = tables["edge_next"]
    end_mg = tables["end_mg"]
    zipf_wts = [1.0 / (i + 1) for i in range(len(vocab))]

    by_first: dict[str, tuple[list[str], list[float]]] = {}
    for ch in sorted(set(w[0] for w in vocab)):
        ws = [w for w in vocab if w[0] == ch]
        w_wt = [1.0 / (vocab.index(w) + 1) for w in ws]
        by_first[ch] = (ws, w_wt)

    # N00: Stateless Zipf Cardan grille
    rng0 = random.Random(seed + 10)
    n00 = [rng0.choices(vocab, weights=zipf_wts, k=L) for L in line_lengths]

    # N01: Stateful edge-coupled Cardan grille + line-end m/g
    rng1 = random.Random(seed + 20)
    n01 = []
    for L in line_lengths:
        row = []
        for idx in range(L):
            if idx == L - 1 and rng1.random() < 0.12:
                row.append(rng1.choice(end_mg))
            elif idx > 0 and row[-1][-1] in edge_next and rng1.random() < 0.80:
                nxt = _weighted_pick(rng1, edge_next[row[-1][-1]])
                if nxt in by_first:
                    ws, w_wt = by_first[nxt]
                    row.append(rng1.choices(ws, weights=w_wt, k=1)[0])
                else:
                    row.append(rng1.choices(vocab, weights=zipf_wts, k=1)[0])
            else:
                row.append(rng1.choices(vocab, weights=zipf_wts, k=1)[0])
        n01.append(row)

    # N02 & N03: Naibbe-class 6-card verbose cipher over real Latin (plain vs edge-coupled)
    stream = "".join(med_lat_train)
    bgs = [stream[i : i + 2] for i in range(0, len(stream) - 1, 2)]
    bg_cnt = Counter(bgs)
    bg_types = sorted(bg_cnt.keys(), key=lambda x: (-bg_cnt[x], x))
    n_v = len(vocab)
    naibbe_tbl = {bg: [vocab[(r % max(n_v // 6, 1)) * 6 + t] for t in range(6)] for r, bg in enumerate(bg_types)}

    def _run_naibbe(s_seed: int, edge_coupled: bool) -> list[list[str]]:
        rng = random.Random(s_seed)
        out = []
        pos = 0
        for L in line_lengths:
            row = []
            for idx in range(L):
                bg = bgs[pos % len(bgs)]
                pos += 1
                cands = naibbe_tbl[bg]
                if idx == L - 1 and rng.random() < 0.12:
                    tok = rng.choice(end_mg)
                elif edge_coupled and idx > 0 and row[-1][-1] in edge_next:
                    top_nxt = {ch for ch, _ in edge_next[row[-1][-1]][:4]}
                    matching = [c for c in cands if c[0] in top_nxt]
                    tok = rng.choice(matching) if matching else rng.choice(cands)
                else:
                    tok = rng.choice(cands)
                row.append(tok)
            out.append(row)
        return out

    n02 = _run_naibbe(seed + 30, edge_coupled=False)
    n03 = _run_naibbe(seed + 40, edge_coupled=True)

    # N04: Productive combinatorial slot generator + edge coupling + line-end m/g
    rng4 = random.Random(seed + 50)
    prefs = tables["prefs"]
    mids = tables["mids"]
    sufs = tables["sufs"]
    prefs_by_first: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for p, cnt in prefs:
        prefs_by_first[p[0]].append((p, cnt))
    sufs_mg = [(s, cnt) for s, cnt in sufs if s.endswith(("m", "g"))] or [("am", 10), ("om", 10)]

    n04 = []
    for L in line_lengths:
        row = []
        for idx in range(L):
            if idx > 0 and row[-1][-1] in edge_next and rng4.random() < 0.80:
                nxt = _weighted_pick(rng4, edge_next[row[-1][-1]])
                p = _weighted_pick(rng4, prefs_by_first[nxt]) if nxt in prefs_by_first else _weighted_pick(rng4, prefs)
            else:
                p = _weighted_pick(rng4, prefs)
            m = _weighted_pick(rng4, mids) if rng4.random() < 0.65 else ""
            if idx == L - 1 and rng4.random() < 0.14:
                s = _weighted_pick(rng4, sufs_mg)
            else:
                s = _weighted_pick(rng4, sufs)
            row.append(p + m + s)
        n04.append(row)

    return {
        "N00_stateless_grille": n00,
        "N01_stateful_grille": n01,
        "N02_naibbe_lat": n02,
        "N03_naibbe_edge_lat": n03,
        "N04_productive_stateful": n04,
    }


# ---------------------------------------------------------------------------
# Track 2: Calibrated Semitic Consonantal Abjad (Hebrew K=22 & Arabic K=28)
# ---------------------------------------------------------------------------
def build_abjad_model(train_words: list[str]) -> tuple[list[str], np.ndarray, set[str]]:
    c1 = Counter(c for w in train_words for c in w)
    alph = sorted(c1.keys(), key=lambda x: (-c1[x], x))
    A = len(alph)
    a2i = {c: i for i, c in enumerate(alph)}
    counts = np.full((A + 1, A + 1), 0.25, dtype=np.float64)
    for w in train_words:
        if not w:
            continue
        prev = A
        for ch in w:
            idx = a2i[ch]
            counts[prev, idx] += 1.0
            prev = idx
        counts[prev, A] += 1.0
    log_p = np.log(counts / counts.sum(axis=1, keepdims=True))
    wc = Counter(train_words)
    lex = {w for w, c in wc.items() if c >= 2}
    return alph, log_p, lex


def solve_abjad(
    cipher_words: list[str],
    alph: list[str],
    log_p: np.ndarray,
    lex: set[str],
    seed: int,
    n_restarts: int = 14,
    n_steps: int = 2000,
) -> dict[str, str]:
    rng = random.Random(seed)
    c1 = Counter(c for w in cipher_words for c in w)
    syms = sorted(c1.keys(), key=lambda x: (-c1[x], x))
    K = len(syms)
    A = len(alph)
    s2i = {s: i for i, s in enumerate(syms)}
    M = np.zeros((K + 1, K + 1), dtype=np.float64)
    for w in cipher_words:
        if not w:
            continue
        prev = K
        for ch in w:
            idx = s2i[ch]
            M[prev, idx] += 1.0
            prev = idx
        M[prev, K] += 1.0
    total_bg = max(float(M.sum()), 1.0)
    base_pool = list(range(A)) if K <= A else (list(range(A)) + list(range(K - A)))

    def score_mp(mp: list[int]) -> float:
        idx = np.array(mp + [A], dtype=np.int32)
        return float(np.sum(M * log_p[np.ix_(idx, idx)]))

    best_g_sc = -1e18
    best_g_mp: list[int] = []
    for _ in range(n_restarts):
        p = base_pool[:]
        rng.shuffle(p)
        cur = p[:K]
        unused = p[K:]
        cur_sc = score_mp(cur)
        best_r_sc = cur_sc
        best_r_mp = cur[:]
        t0, t1 = 15.0, 0.06
        for step in range(n_steps):
            temp = t0 * ((t1 / t0) ** (step / n_steps))
            if unused and rng.random() < 0.20:
                i = rng.randrange(K)
                u = rng.randrange(len(unused))
                ov, nv = cur[i], unused[u]
                cur[i] = nv
                ns = score_mp(cur)
                d = ns - cur_sc
                if d >= 0 or rng.random() < math.exp(d / temp):
                    cur_sc = ns
                    unused[u] = ov
                    if cur_sc > best_r_sc:
                        best_r_sc = cur_sc
                        best_r_mp = cur[:]
                else:
                    cur[i] = ov
            else:
                i, j = rng.sample(range(K), 2)
                if cur[i] == cur[j]:
                    continue
                cur[i], cur[j] = cur[j], cur[i]
                ns = score_mp(cur)
                d = ns - cur_sc
                if d >= 0 or rng.random() < math.exp(d / temp):
                    cur_sc = ns
                    if cur_sc > best_r_sc:
                        best_r_sc = cur_sc
                        best_r_mp = cur[:]
                else:
                    cur[i], cur[j] = cur[j], cur[i]
        if best_r_sc > best_g_sc:
            best_g_sc = best_r_sc
            best_g_mp = best_r_mp

    cur = best_g_mp[:]
    c_types = sorted(Counter(cipher_words).items(), key=lambda x: (-x[1], x[0]))[:400]

    def eval_comb(mp: list[int]) -> float:
        ll = score_mp(mp) / total_bg
        hits = sum(cnt for cw, cnt in c_types if "".join(alph[mp[s2i[c]]] for c in cw) in lex)
        tot = max(sum(cnt for _, cnt in c_types), 1)
        return ll + 1.4 * (hits / tot)

    best_c = eval_comb(cur)
    for _ in range(2):
        imp = False
        for i in range(K):
            for j in range(i + 1, K):
                if cur[i] == cur[j]:
                    continue
                cur[i], cur[j] = cur[j], cur[i]
                sc = eval_comb(cur)
                if sc > best_c + 1e-6:
                    best_c = sc
                    imp = True
                else:
                    cur[i], cur[j] = cur[j], cur[i]
        if not imp:
            break
    return {syms[i]: alph[cur[i]] for i in range(K)}


def evaluate_abjad(
    cipher_words: list[str],
    mp: dict[str, str],
    lex: set[str],
    true_enc: dict[str, str] | None = None,
) -> dict:
    dec = ["".join(mp.get(c, "a") for c in w) for w in cipher_words]
    hits = [w for w in dec if w in lex]
    dt = set(dec)
    ht = {w for w in dt if w in lex}
    hwc = Counter(hits)
    top10 = sum(c for _, c in sorted(hwc.items(), key=lambda x: (-x[1], x[0]))[:10]) / max(len(hits), 1) if hits else 1.0
    out = {
        "token_hit_rate": round(len(hits) / max(len(dec), 1), 4),
        "type_hit_rate": round(len(ht) / max(len(dt), 1), 4),
        "hit_types_count": len(ht),
        "total_types": len(dt),
        "top10_share": round(top10, 4),
        "sample_decoded": dec[:12],
    }
    if true_enc is not None:
        inv = {v: k for k, v in true_enc.items()}
        corr = sum(1 for w in cipher_words for c in w if mp.get(c) == inv.get(c))
        tot = sum(len(w) for w in cipher_words)
        out["symbol_accuracy"] = round(corr / max(tot, 1), 4)
    return out


# ---------------------------------------------------------------------------
# Two-Stage Development -> Validation Pipeline
# ---------------------------------------------------------------------------
def fit_and_freeze_stage1_v15(
    zl3b_bytes: bytes,
    split_path: Path,
    abjad_models: dict[str, tuple[list[str], np.ndarray, set[str]]],
    seed: int = 20261228,
) -> dict:
    dev_lines, dev_words, dev_audit = load_voynich_lines_split(zl3b_bytes, split_path, "Development")
    assert dev_audit["holdout_access"] == []
    bpe14_merges = learn_bpe(dev_words, n_merges=14)
    bpe6_merges = learn_bpe(dev_words, n_merges=6)
    char_rank = fit_char_rank(dev_words)
    dev_ord_viol = compute_ord_viol(dev_words, char_rank)
    gen_tables = fit_generator_tables(dev_lines)

    dev_raw_fit = dev_words[:4000]
    dev_bpe6_fit = apply_bpe(dev_words, bpe6_merges)[:4000]
    abjad_maps: dict[str, dict[str, str]] = {}
    for idx, lang in enumerate(SEMITIC_LANGS):
        alph, lp, lex = abjad_models[lang]
        abjad_maps[f"RAW:{lang}"] = solve_abjad(dev_raw_fit, alph, lp, lex, seed=seed + 100 + idx)
        abjad_maps[f"BPE6:{lang}"] = solve_abjad(dev_bpe6_fit, alph, lp, lex, seed=seed + 200 + idx)

    frozen_payload = {
        "bpe14_merges": bpe14_merges,
        "bpe6_merges": bpe6_merges,
        "char_rank": char_rank,
        "dev_ord_viol": dev_ord_viol,
        "gen_tables": gen_tables,
        "abjad_maps": abjad_maps,
    }
    frozen_sha = hashlib.sha256(
        json.dumps(frozen_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    return {
        "dev_audit": dev_audit,
        "bpe14_merges": bpe14_merges,
        "bpe6_merges": bpe6_merges,
        "char_rank": char_rank,
        "dev_ord_viol": dev_ord_viol,
        "gen_tables": gen_tables,
        "abjad_maps": abjad_maps,
        "frozen_stage1_sha256": frozen_sha,
    }


def evaluate_stage2_validation_v15(
    zl3b_bytes: bytes,
    split_path: Path,
    frozen_stage1: dict,
    abjad_models: dict[str, tuple[list[str], np.ndarray, set[str]]],
    med_lat_train: list[str],
    n_perm: int = 199,
    seed: int = 20261228,
) -> dict:
    val_lines, val_words, val_audit = load_voynich_lines_split(zl3b_bytes, split_path, "Validation")
    assert val_audit["holdout_access"] == []
    bpe14 = frozen_stage1["bpe14_merges"]
    bpe6 = frozen_stage1["bpe6_merges"]
    cr = frozen_stage1["char_rank"]
    dev_ov = frozen_stage1["dev_ord_viol"]

    # Track 1: Real Validation ZL3b + 5 generators on Validation line-length templates
    val_lens = [len(ln) for ln in val_lines]
    track1: dict[str, dict] = {
        "REAL_ZL3b_Val": evaluate_6axes(val_lines, bpe14, cr, dev_ov, seed=seed + 1000, n_perm=n_perm)
    }
    gens = generate_all_track1(val_lens, frozen_stage1["gen_tables"], med_lat_train, seed=seed)
    for g_idx, gname in enumerate(sorted(gens.keys())):
        track1[gname] = evaluate_6axes(gens[gname], bpe14, cr, dev_ov, seed=seed + 1100 + g_idx, n_perm=n_perm)

    # Track 2: 4 Semitic Abjad cells ({RAW, BPE6} x {heb_abjad, ara_abjad}) + 199 balanced nulls
    val_bpe6 = apply_bpe(val_words, bpe6)
    scale_data = {"RAW": val_words, "BPE6": val_bpe6}
    track2: dict[str, dict] = {}
    cell_keys = ["RAW:heb_abjad", "RAW:ara_abjad", "BPE6:heb_abjad", "BPE6:ara_abjad"]
    pvals: list[float] = []

    for c_idx, ck in enumerate(cell_keys):
        scale, lang = ck.split(":")
        c_words = scale_data[scale]
        alph, _, lex = abjad_models[lang]
        obs = evaluate_abjad(c_words, frozen_stage1["abjad_maps"][ck], lex)

        c_syms = sorted(Counter(c for w in c_words for c in w).keys())
        K = len(c_syms)
        A = len(alph)
        pool = alph[:] if K <= A else (alph[:] + alph[: K - A])
        rng = random.Random(seed + 5000 + c_idx)
        ge = 0
        null_ths: list[float] = []
        for _ in range(n_perm):
            p = pool[:]
            rng.shuffle(p)
            nmp = {c_syms[i]: p[i] for i in range(K)}
            dt = {"".join(nmp[c] for c in w) for w in c_words}
            th = sum(1 for w in dt if w in lex) / max(len(dt), 1)
            null_ths.append(th)
            if th >= obs["type_hit_rate"] - 1e-12:
                ge += 1
        pv = (1 + ge) / (n_perm + 1)
        pvals.append(pv)
        obs["null_type_hit_mean"] = round(sum(null_ths) / len(null_ths), 4)
        obs["p_value"] = round(pv, 6)
        track2[ck] = obs

    qvals = [q for q, _ in bh_adjust(pvals)]
    for c_idx, ck in enumerate(cell_keys):
        track2[ck]["q_value"] = round(qvals[c_idx], 6)

    return {
        "val_audit": val_audit,
        "track1_6axis": track1,
        "track2_semitic": track2,
    }
