"""V14.0 / Exp18: Calibrated 3-Slot Polyalphabetic (Model P) & 38-40 Unit Syllabary (Model S) Engine.

Enforces:
- Strictly disjoint corpus splits: [0%..60%] train, [60%..75%] unused calibration buffer, [75%..100%] Exp18 test
- Deterministic sorted tie-breaking (byte-identical across PYTHONHASHSEED)
- Two-stage byte-level Development -> Validation isolation via HoldoutGuard
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from collections import Counter
from pathlib import Path

import numpy as np

from voynich.evaluation.calibrated_medical import (
    ALPHA,
    A_IDX,
    LANGS,
    apply_bpe,
    corpus_stats,
    learn_bpe,
    load_voynich_split,
)
from voynich.statistics.corrections import adjust as bh_adjust


# ---------------------------------------------------------------------------
# Model P: 3-Slot Position-Dependent Polyalphabetic Cipher (Start / Mid / End)
# ---------------------------------------------------------------------------
def word_slot_tokens(w: str) -> list[tuple[int, str]]:
    L = len(w)
    if L == 0:
        return []
    if L == 1:
        return [(0, w[0])]
    out = [(0, w[0])]
    for i in range(1, L - 1):
        out.append((1, w[i]))
    out.append((2, w[-1]))
    return out


def build_slot_lang_model(train_words: list[str]) -> tuple[np.ndarray, set[str]]:
    N, B = 79, 78
    counts = np.full((N, N), 0.25, dtype=np.float64)
    for w in train_words:
        if not w:
            continue
        prev = B
        for slot, ch in word_slot_tokens(w):
            idx = A_IDX.get(ch)
            if idx is None:
                continue
            st = slot * 26 + idx
            counts[prev, st] += 1.0
            prev = st
        counts[prev, B] += 1.0
    log_p = np.log(counts / counts.sum(axis=1, keepdims=True))
    wc = Counter(train_words)
    lex = {w for w, c in wc.items() if c >= 2}
    if len(lex) < 300:
        lex = set(wc.keys())
    return log_p, lex


def encipher_3slot_poly(words: list[str], seed: int) -> tuple[list[str], list[dict[str, str]]]:
    rng = random.Random(seed)
    encs = []
    for _ in range(3):
        perm = list(ALPHA)
        rng.shuffle(perm)
        encs.append({ALPHA[i]: perm[i] for i in range(26)})
    out = ["".join(encs[slot][ch] for slot, ch in word_slot_tokens(w)) for w in words]
    return out, encs


def solve_3slot_poly(
    cipher_words: list[str],
    slot_log_p: np.ndarray,
    lex: set[str],
    seed: int,
    n_restarts: int = 12,
    n_steps: int = 2400,
) -> dict[str, str]:
    """Returns JSON-serializable map {'0:a': 'e', '1:a': 't', ...}."""
    rng = random.Random(seed)
    slot_syms: list[list[str]] = []
    state_list: list[tuple[int, str]] = []
    for slot in range(3):
        c_slot = Counter(ch for w in cipher_words for s, ch in word_slot_tokens(w) if s == slot)
        syms = sorted(c_slot.keys(), key=lambda x: (-c_slot[x], x))
        slot_syms.append(syms)
        for s in syms:
            state_list.append((slot, s))

    K = len(state_list)
    st2i = {st: i for i, st in enumerate(state_list)}
    M = np.zeros((K + 1, K + 1), dtype=np.float64)
    for w in cipher_words:
        if not w:
            continue
        prev = K
        for st in word_slot_tokens(w):
            idx = st2i[st]
            M[prev, idx] += 1.0
            prev = idx
        M[prev, K] += 1.0
    total_bg = max(float(M.sum()), 1.0)

    slot_ranges: list[tuple[int, int]] = []
    off = 0
    for slot in range(3):
        n_s = len(slot_syms[slot])
        slot_ranges.append((off, off + n_s))
        off += n_s

    def make_pool(slot: int, n_s: int) -> list[int]:
        base = [slot * 26 + i for i in range(26)]
        if n_s <= 26:
            return base
        sub = slot_log_p[:, slot * 26 : (slot + 1) * 26].mean(axis=0)
        top = sorted(range(26), key=lambda i: (-float(sub[i]), i))
        return base + [slot * 26 + l for l in top[: n_s - 26]]

    base_pools = [make_pool(s, len(slot_syms[s])) for s in range(3)]

    def score_mp(mp: list[int]) -> float:
        idx = np.array(mp + [78], dtype=np.int32)
        return float(np.sum(M * slot_log_p[np.ix_(idx, idx)]))

    best_g_score = -1e18
    best_g_map: list[int] = []
    for _ in range(n_restarts):
        cur: list[int] = []
        unused: list[list[int]] = []
        for s in range(3):
            p = base_pools[s][:]
            rng.shuffle(p)
            n_s = len(slot_syms[s])
            cur.extend(p[:n_s])
            unused.append(p[n_s:])

        cur_sc = score_mp(cur)
        best_r_sc = cur_sc
        best_r_mp = cur[:]
        t0, t1 = 16.0, 0.06
        for step in range(n_steps):
            temp = t0 * ((t1 / t0) ** (step / n_steps))
            slot = rng.randrange(3)
            lo, hi = slot_ranges[slot]
            if hi - lo < 2:
                continue
            if unused[slot] and rng.random() < 0.20:
                i = rng.randrange(lo, hi)
                u = rng.randrange(len(unused[slot]))
                ov, nv = cur[i], unused[slot][u]
                cur[i] = nv
                ns = score_mp(cur)
                d = ns - cur_sc
                if d >= 0 or rng.random() < math.exp(d / temp):
                    cur_sc = ns
                    unused[slot][u] = ov
                    if cur_sc > best_r_sc:
                        best_r_sc = cur_sc
                        best_r_mp = cur[:]
                else:
                    cur[i] = ov
            else:
                i, j = rng.sample(range(lo, hi), 2)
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
        if best_r_sc > best_g_score:
            best_g_score = best_r_sc
            best_g_map = best_r_mp

    cur = best_g_map[:]
    c_types = sorted(Counter(cipher_words).items(), key=lambda x: (-x[1], x[0]))[:400]

    def eval_comb(mp: list[int]) -> float:
        ll = score_mp(mp) / total_bg
        hits = sum(cnt for cw, cnt in c_types if "".join(ALPHA[mp[st2i[st]] % 26] for st in word_slot_tokens(cw)) in lex)
        tot = max(sum(cnt for _, cnt in c_types), 1)
        return ll + 1.4 * (hits / tot)

    best_c = eval_comb(cur)
    for _ in range(2):
        imp = False
        for slot in range(3):
            lo, hi = slot_ranges[slot]
            for i in range(lo, hi):
                for j in range(i + 1, hi):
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

    return {f"{state_list[i][0]}:{state_list[i][1]}": ALPHA[cur[i] % 26] for i in range(K)}


def evaluate_model_p(
    cipher_words: list[str],
    mp: dict[str, str],
    lex: set[str],
    true_encs: list[dict[str, str]] | None = None,
) -> dict:
    dec_words = ["".join(mp.get(f"{s}:{c}", "a") for s, c in word_slot_tokens(w)) for w in cipher_words]
    hits = [w for w in dec_words if w in lex]
    dec_t = set(dec_words)
    hit_t = {w for w in dec_t if w in lex}
    hwc = Counter(hits)
    top10 = sum(c for _, c in sorted(hwc.items(), key=lambda x: (-x[1], x[0]))[:10]) / max(len(hits), 1) if hits else 1.0
    out = {
        "token_hit_rate": round(len(hits) / max(len(dec_words), 1), 4),
        "type_hit_rate": round(len(hit_t) / max(len(dec_t), 1), 4),
        "hit_types_count": len(hit_t),
        "total_types": len(dec_t),
        "top10_share": round(top10, 4),
        "sample_decoded": dec_words[:12],
    }
    if true_encs is not None:
        invs = [{v: k for k, v in e.items()} for e in true_encs]
        corr = sum(1 for w in cipher_words for s, c in word_slot_tokens(w) if mp.get(f"{s}:{c}") == invs[s].get(c))
        tot = sum(len(w) for w in cipher_words)
        out["symbol_accuracy"] = round(corr / max(tot, 1), 4)
    return out


# ---------------------------------------------------------------------------
# Model S: 38-40 Unit Syllabary / Bigram-Unit Script (exact parity with BPE-14)
# ---------------------------------------------------------------------------
def build_syllabary_model(train_words: list[str], n_bpe: int = 14) -> tuple[list[tuple[str, str, str]], dict[str, str], list[str], np.ndarray, set[str]]:
    merges = learn_bpe(train_words, n_merges=n_bpe)
    sym_to_str = {c: c for c in ALPHA}
    for a, b, ns in merges:
        sym_to_str[ns] = sym_to_str[a] + sym_to_str[b]

    enc_train = apply_bpe(train_words, merges)
    uc = Counter(u for w in enc_train for u in w)
    unit_vocab = sorted(uc.keys(), key=lambda u: (-uc[u], u))
    U = len(unit_vocab)
    u2i = {u: i for i, u in enumerate(unit_vocab)}
    counts = np.full((U + 1, U + 1), 0.25, dtype=np.float64)
    for w in enc_train:
        if not w:
            continue
        prev = U
        for ch in w:
            idx = u2i[ch]
            counts[prev, idx] += 1.0
            prev = idx
        counts[prev, U] += 1.0
    log_p = np.log(counts / counts.sum(axis=1, keepdims=True))
    wc = Counter(train_words)
    lex = {w for w, c in wc.items() if c >= 2}
    if len(lex) < 300:
        lex = set(wc.keys())
    return merges, sym_to_str, unit_vocab, log_p, lex


def solve_syllabary(
    cipher_unit_words: list[str],
    unit_vocab: list[str],
    sym_to_str: dict[str, str],
    unit_log_p: np.ndarray,
    lex: set[str],
    seed: int,
    n_restarts: int = 14,
    n_steps: int = 2200,
) -> dict[str, str]:
    rng = random.Random(seed)
    c1 = Counter(u for w in cipher_unit_words for u in w)
    c_syms = sorted(c1.keys(), key=lambda x: (-c1[x], x))
    K = len(c_syms)
    U = len(unit_vocab)
    s2i = {s: i for i, s in enumerate(c_syms)}
    M = np.zeros((K + 1, K + 1), dtype=np.float64)
    for w in cipher_unit_words:
        if not w:
            continue
        prev = K
        for ch in w:
            idx = s2i[ch]
            M[prev, idx] += 1.0
            prev = idx
        M[prev, K] += 1.0
    total_bg = max(float(M.sum()), 1.0)
    base_pool = list(range(U)) if K <= U else (list(range(U)) + list(range(K - U)))

    def score_mp(mp: list[int]) -> float:
        idx = np.array(mp + [U], dtype=np.int32)
        return float(np.sum(M * unit_log_p[np.ix_(idx, idx)]))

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
        t0, t1 = 16.0, 0.06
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
    c_types = sorted(Counter(cipher_unit_words).items(), key=lambda x: (-x[1], x[0]))[:400]

    def eval_comb(mp: list[int]) -> float:
        ll = score_mp(mp) / total_bg
        hits = sum(cnt for cw, cnt in c_types if "".join(sym_to_str[unit_vocab[mp[s2i[c]]]] for c in cw) in lex)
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

    return {c_syms[i]: unit_vocab[cur[i]] for i in range(K)}


def evaluate_model_s(
    cipher_unit_words: list[str],
    mp: dict[str, str],
    sym_to_str: dict[str, str],
    lex: set[str],
    true_enc: dict[str, str] | None = None,
) -> dict:
    dec_words = ["".join(sym_to_str.get(mp.get(c, "a"), "a") for c in w) for w in cipher_unit_words]
    hits = [w for w in dec_words if w in lex]
    dec_t = set(dec_words)
    hit_t = {w for w in dec_t if w in lex}
    hwc = Counter(hits)
    top10 = sum(c for _, c in sorted(hwc.items(), key=lambda x: (-x[1], x[0]))[:10]) / max(len(hits), 1) if hits else 1.0
    out = {
        "mean_decoded_len": round(sum(len(w) for w in dec_words) / max(len(dec_words), 1), 4),
        "token_hit_rate": round(len(hits) / max(len(dec_words), 1), 4),
        "type_hit_rate": round(len(hit_t) / max(len(dec_t), 1), 4),
        "hit_types_count": len(hit_t),
        "total_types": len(dec_t),
        "top10_share": round(top10, 4),
        "sample_decoded": dec_words[:12],
    }
    if true_enc is not None:
        inv = {v: k for k, v in true_enc.items()}
        corr = sum(1 for w in cipher_unit_words for c in w if mp.get(c) == inv.get(c))
        tot = sum(len(w) for w in cipher_unit_words)
        out["unit_accuracy"] = round(corr / max(tot, 1), 4)
    return out


# ---------------------------------------------------------------------------
# Two-Stage Development -> Validation Pipeline
# ---------------------------------------------------------------------------
def fit_and_freeze_stage1_v14(
    zl3b_bytes: bytes,
    split_path: Path,
    slot_models: dict[str, tuple[np.ndarray, set[str]]],
    syl_models: dict[str, tuple[list[tuple[str, str, str]], dict[str, str], list[str], np.ndarray, set[str]]],
    seed: int = 20261227,
) -> dict:
    dev_words, dev_audit = load_voynich_split(zl3b_bytes, split_path, "Development")
    assert dev_audit["holdout_access"] == []
    bpe_merges = learn_bpe(dev_words, n_merges=14)
    dev_bpe = apply_bpe(dev_words, bpe_merges)
    dev_raw_fit = dev_words[:4000]
    dev_bpe_fit = dev_bpe[:4000]

    mappings_p: dict[str, dict[str, str]] = {}
    mappings_s: dict[str, dict[str, str]] = {}
    dev_eval_p: dict[str, dict] = {}
    dev_eval_s: dict[str, dict] = {}

    for idx, lang in enumerate(LANGS):
        slp, lex_p = slot_models[lang]
        mp_p = solve_3slot_poly(dev_raw_fit, slp, lex_p, seed=seed + 100 + idx)
        mappings_p[lang] = mp_p
        dev_eval_p[lang] = evaluate_model_p(dev_words, mp_p, lex_p)

        _, s2s, uvocab, ulp, lex_s = syl_models[lang]
        mp_s = solve_syllabary(dev_bpe_fit, uvocab, s2s, ulp, lex_s, seed=seed + 200 + idx)
        mappings_s[lang] = mp_s
        dev_eval_s[lang] = evaluate_model_s(dev_bpe, mp_s, s2s, lex_s)

    frozen_payload = {
        "bpe_merges": bpe_merges,
        "mappings_p": mappings_p,
        "mappings_s": mappings_s,
    }
    frozen_sha = hashlib.sha256(
        json.dumps(frozen_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    return {
        "dev_audit": dev_audit,
        "dev_raw_stats": corpus_stats(dev_words),
        "dev_bpe14_stats": corpus_stats(dev_bpe),
        "bpe_merges": bpe_merges,
        "mappings_p": mappings_p,
        "mappings_s": mappings_s,
        "dev_eval_p": dev_eval_p,
        "dev_eval_s": dev_eval_s,
        "frozen_stage1_sha256": frozen_sha,
    }


def evaluate_stage2_validation_v14(
    zl3b_bytes: bytes,
    split_path: Path,
    frozen_stage1: dict,
    slot_models: dict[str, tuple[np.ndarray, set[str]]],
    syl_models: dict[str, tuple[list[tuple[str, str, str]], dict[str, str], list[str], np.ndarray, set[str]]],
    n_perm: int = 199,
    seed: int = 20261227,
) -> dict:
    val_words, val_audit = load_voynich_split(zl3b_bytes, split_path, "Validation")
    assert val_audit["holdout_access"] == []
    val_bpe = apply_bpe(val_words, frozen_stage1["bpe_merges"])

    # Precompute Validation slot symbols and BPE symbols for matched-structure null draws
    val_slot_syms = []
    for slot in range(3):
        cs = Counter(ch for w in val_words for s, ch in word_slot_tokens(w) if s == slot)
        val_slot_syms.append(sorted(cs.keys(), key=lambda x: (-cs[x], x)))
    val_bpe_syms = sorted(Counter(u for w in val_bpe for u in w).keys())
    val_slot_toks = [word_slot_tokens(w) for w in val_words]

    val_p: dict[str, dict] = {}
    val_s: dict[str, dict] = {}
    pvals_p: list[float] = []
    pvals_s: list[float] = []

    for idx, lang in enumerate(LANGS):
        _, lex_p = slot_models[lang]
        obs_p = evaluate_model_p(val_words, frozen_stage1["mappings_p"][lang], lex_p)
        rng_p = random.Random(seed + 5000 + idx)
        ge_p = 0
        null_p: list[float] = []
        for _ in range(n_perm):
            nmp = {}
            for slot in range(3):
                perm = list(ALPHA)
                rng_p.shuffle(perm)
                for i, sy in enumerate(val_slot_syms[slot]):
                    nmp[(slot, sy)] = perm[i % 26]
            dec_t = {"".join(nmp[st] for st in w_st) for w_st in val_slot_toks}
            th = sum(1 for w in dec_t if w in lex_p) / max(len(dec_t), 1)
            null_p.append(th)
            if th >= obs_p["type_hit_rate"] - 1e-12:
                ge_p += 1
        p_p = (1 + ge_p) / (n_perm + 1)
        pvals_p.append(p_p)
        obs_p["null_type_hit_mean"] = round(sum(null_p) / len(null_p), 4)
        obs_p["p_value"] = round(p_p, 6)
        val_p[lang] = obs_p

        _, s2s, uvocab, _, lex_s = syl_models[lang]
        obs_s = evaluate_model_s(val_bpe, frozen_stage1["mappings_s"][lang], s2s, lex_s)
        rng_s = random.Random(seed + 6000 + idx)
        ge_s = 0
        null_s: list[float] = []
        U = len(uvocab)
        K_val = len(val_bpe_syms)
        pool_u = uvocab[:] if K_val <= U else (uvocab[:] + uvocab[: K_val - U])
        for _ in range(n_perm):
            p = pool_u[:]
            rng_s.shuffle(p)
            nmp = {val_bpe_syms[i]: s2s[p[i]] for i in range(K_val)}
            dec_t = {"".join(nmp[c] for c in w) for w in val_bpe}
            th = sum(1 for w in dec_t if w in lex_s) / max(len(dec_t), 1)
            null_s.append(th)
            if th >= obs_s["type_hit_rate"] - 1e-12:
                ge_s += 1
        p_s = (1 + ge_s) / (n_perm + 1)
        pvals_s.append(p_s)
        obs_s["null_type_hit_mean"] = round(sum(null_s) / len(null_s), 4)
        obs_s["p_value"] = round(p_s, 6)
        val_s[lang] = obs_s

    qvals_p = [q for q, _ in bh_adjust(pvals_p)]
    qvals_s = [q for q, _ in bh_adjust(pvals_s)]
    for idx, lang in enumerate(LANGS):
        val_p[lang]["q_value"] = round(qvals_p[idx], 6)
        val_s[lang]["q_value"] = round(qvals_s[idx], 6)

    return {
        "val_audit": val_audit,
        "val_raw_stats": corpus_stats(val_words),
        "val_bpe14_stats": corpus_stats(val_bpe),
        "model_p": val_p,
        "model_s": val_s,
    }
