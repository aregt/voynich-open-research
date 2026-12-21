"""Exp17 (V13.0): Calibrated Scale-Matched Medieval Medical Decipherment & Falsification Runner.

Enforces:
- Positive-Control Calibration Gate FIRST (PC-A 33-symbol homophonic Cappelli, PC-B 33-symbol space-free)
- Two-stage byte-level Development -> Validation isolation (HoldoutGuard, 0 Hold-out / 0 f116v)
- Canonical LF write_bytes outputs (summary.json + metrics.csv)
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from voynich.evaluation.calibrated_medical import (
    LANGS,
    MED_LANGS,
    build_lang_model,
    cappelli_compress,
    corpus_stats,
    encipher_homophonic_33,
    evaluate_mapping_model_a,
    evaluate_mapping_model_b,
    evaluate_stage2_validation,
    fit_and_freeze_stage1,
    load_v13_corpora,
    solve_balanced_cipher,
)

SEED = 20261224
N_PERM = 199


def sym_acc(pred_map: dict[str, str], true_s2l: dict[str, str], cipher_words: list[str]) -> float:
    correct = sum(1 for w in cipher_words for c in w if pred_map.get(c) == true_s2l.get(c))
    total = sum(len(w) for w in cipher_words)
    return round(correct / max(total, 1), 4)


def run_exp17(out_dir: Path | None = None, zl3b_path: Path | None = None) -> dict:
    if out_dir is None:
        out_dir = REPO_ROOT / "results" / "v13_0_calibrated_medical"
    out_dir.mkdir(parents=True, exist_ok=True)
    if zl3b_path is None:
        zl3b_path = REPO_ROOT / "data" / "transcriptions" / "ZL3b-n.txt"
    split_path = REPO_ROOT / "data" / "manifests" / "split_locked.csv"
    h13_path = REPO_ROOT / "hypotheses" / "H13.0-calibrated-medieval-medical.md"
    h13_sha = hashlib.sha256(h13_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()

    corpora, corpus_hashes = load_v13_corpora(REPO_ROOT)
    models_raw = {}
    models_cap = {}
    test_raw = {}
    test_cap = {}
    corpora_stats = {}

    for lang in LANGS:
        w = corpora[lang]
        sp = int(len(w) * 0.70)
        tr_w, te_w = w[:sp], w[sp : sp + 2500]
        tr_c, te_c = cappelli_compress(tr_w, lang), cappelli_compress(te_w, lang)
        test_raw[lang] = te_w
        test_cap[lang] = te_c
        models_raw[lang] = build_lang_model(tr_w)
        models_cap[lang] = build_lang_model(tr_c)
        corpora_stats[lang] = {
            "sha256": corpus_hashes[lang],
            "raw": corpus_stats(w),
            "cappelli": corpus_stats(tr_c + te_c),
        }

    # 1. Positive Control A (33-symbol Homophonic Cappelli across all 4 medieval medical corpora)
    pc_a = {}
    pc_a_pass = 0
    for idx, lang in enumerate(MED_LANGS):
        cw, s2l = encipher_homophonic_33(test_cap[lang], seed=SEED + 1000 + idx)
        lp_c, lex_c, _, _ = models_cap[lang]
        mp = solve_balanced_cipher(cw, lp_c, lex_c, seed=SEED + 2000 + idx, n_restarts=14, n_steps=1800, space_free=False)
        ev = evaluate_mapping_model_a(cw, mp, lp_c, lex_c)
        ev["symbol_accuracy"] = sym_acc(mp, s2l, cw)
        passed = (
            ev["symbol_accuracy"] >= 0.75
            and ev["type_hit_rate"] >= 0.20
            and ev["top10_share"] < 0.50
        )
        ev["pass"] = passed
        if passed:
            pc_a_pass += 1
        pc_a[lang] = ev

    # 2. Positive Control B (33-symbol Space-Free Scriptio Continua across med_lat, med_ita, med_deu)
    pc_b = {}
    pc_b_pass = 0
    for idx, lang in enumerate(("med_lat", "med_ita", "med_deu")):
        cw, s2l = encipher_homophonic_33(test_raw[lang], seed=SEED + 3000 + idx)
        _, _, cont_lp, long_lex = models_raw[lang]
        mp = solve_balanced_cipher(cw, cont_lp, long_lex, seed=SEED + 4000 + idx, n_restarts=14, n_steps=1800, space_free=True)
        ev = evaluate_mapping_model_b(cw, mp, cont_lp, long_lex)
        ev["symbol_accuracy"] = sym_acc(mp, s2l, cw)
        passed = ev["symbol_accuracy"] >= 0.55
        ev["pass"] = passed
        if passed:
            pc_b_pass += 1
        pc_b[lang] = ev

    cal_a_ok = pc_a_pass >= 3
    cal_b_ok = pc_b_pass >= 2

    # 3. Two-stage Development -> Validation
    zl3b_bytes = zl3b_path.read_bytes()
    stage1 = fit_and_freeze_stage1(zl3b_bytes, split_path, models_cap, models_raw, seed=SEED)
    stage2 = evaluate_stage2_validation(zl3b_bytes, split_path, stage1, models_cap, models_raw, n_perm=N_PERM, seed=SEED)

    # 4. Pre-registered Decision Rules
    a_pass_langs = [
        lang for lang in LANGS
        if (
            stage2["model_a"][lang]["type_hit_rate"] >= 0.20
            and stage2["model_a"][lang]["top10_share"] < 0.45
            and stage2["model_a"][lang]["q_value"] <= 0.05
        )
    ]
    b_pass_langs = [
        lang for lang in LANGS
        if (
            stage2["model_b"][lang]["stream_cov_len4"] >= 0.35
            and stage2["model_b"][lang]["q_value"] <= 0.05
        )
    ]

    if not (cal_a_ok and cal_b_ok):
        decision = "CALIBRATION_FAILED"
    elif a_pass_langs:
        decision = "H13_0_DECIPHERMENT_PASS"
    elif b_pass_langs:
        decision = "H13_0_SCRIPTIO_CONTINUA_PASS"
    else:
        decision = "H0_RETAINED_CALIBRATED_FALSIFICATION"

    # Build metrics.csv (canonical LF)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "track", "split", "language", "symbol_accuracy", "token_hit_rate",
        "type_hit_rate", "hit_types_count", "top10_share", "stream_cov_len4",
        "ll_per_char", "null_mean", "p_value", "p_adjusted", "pass_flag",
    ])
    for lang in MED_LANGS:
        r = pc_a[lang]
        writer.writerow([
            "PC_A_homophonic33", "PositiveControl", lang, r["symbol_accuracy"], r["token_hit_rate"],
            r["type_hit_rate"], r["hit_types_count"], r["top10_share"], "",
            r["ll_per_char"], "", "", "", str(r["pass"]),
        ])
    for lang in ("med_lat", "med_ita", "med_deu"):
        r = pc_b[lang]
        writer.writerow([
            "PC_B_scriptio_continua33", "PositiveControl", lang, r["symbol_accuracy"], "",
            "", "", "", r["stream_cov_len4"],
            r["ll_per_char"], "", "", "", str(r["pass"]),
        ])
    for lang in LANGS:
        r = stage2["model_a"][lang]
        writer.writerow([
            "Model_A_cappelli_BPE14", "Validation", lang, "", r["token_hit_rate"],
            r["type_hit_rate"], r["hit_types_count"], r["top10_share"], "",
            r["ll_per_char"], r["null_type_hit_mean"], r["p_value"], r["q_value"],
            str(lang in a_pass_langs),
        ])
    for lang in LANGS:
        r = stage2["model_b"][lang]
        writer.writerow([
            "Model_B_scriptio_continua_BPE14", "Validation", lang, "", "",
            "", "", "", r["stream_cov_len4"],
            r["ll_per_char"], r["null_stream_cov_mean"], r["p_value"], r["q_value"],
            str(lang in b_pass_langs),
        ])
    csv_bytes = buf.getvalue().encode("utf-8")
    (out_dir / "metrics.csv").write_bytes(csv_bytes)

    summary = {
        "experiment": "Exp17_V13_0_calibrated_medieval_medical",
        "seed": SEED,
        "n_perm": N_PERM,
        "preregistration_sha256": h13_sha,
        "decision": decision,
        "calibration": {
            "pc_a_passed": pc_a_pass,
            "pc_a_total": len(MED_LANGS),
            "pc_a_ok": cal_a_ok,
            "pc_b_passed": pc_b_pass,
            "pc_b_total": 3,
            "pc_b_ok": cal_b_ok,
            "pc_a_details": pc_a,
            "pc_b_details": pc_b,
        },
        "corpora_stats": corpora_stats,
        "stage1_development": {
            "audit": stage1["dev_audit"],
            "bpe14_stats": stage1["dev_bpe14_stats"],
            "frozen_stage1_sha256": stage1["frozen_stage1_sha256"],
            "dev_eval_a": stage1["dev_eval_a"],
            "dev_eval_b": stage1["dev_eval_b"],
        },
        "stage2_validation": {
            "audit": stage2["val_audit"],
            "bpe14_stats": stage2["val_bpe14_stats"],
            "model_a": stage2["model_a"],
            "model_b": stage2["model_b"],
            "a_pass_langs": a_pass_langs,
            "b_pass_langs": b_pass_langs,
        },
        "metrics_csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
    }
    summary_bytes = (json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
    (out_dir / "summary.json").write_bytes(summary_bytes)
    print(f"Exp17 V13.0 DONE | Decision={decision} | PC-A={pc_a_pass}/4 | PC-B={pc_b_pass}/3 | frozen={stage1['frozen_stage1_sha256'][:16]}")
    return summary


if __name__ == "__main__":
    run_exp17()
