"""Exp18 (V14.0): Calibrated 3-Slot Polyalphabetic & 38-40 Unit Syllabary Runner.

Enforces:
- Strictly disjoint corpus splits: [0%..60%] train, [60%..75%] unused calibration buffer, [75%..100%] Exp18 test
- Mandatory Disjoint Positive-Control Gate FIRST (PC-P >= 3/4, PC-S >= 3/4)
- Two-stage byte-level Development -> Validation isolation (HoldoutGuard, 0 Hold-out / 0 f116v)
- Canonical LF write_bytes outputs (summary.json + metrics.csv)
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from voynich.evaluation.calibrated_medical import (
    LANGS,
    MED_LANGS,
    apply_bpe,
    load_v13_corpora,
)
from voynich.evaluation.poly_syllabary import (
    build_slot_lang_model,
    build_syllabary_model,
    encipher_3slot_poly,
    evaluate_model_p,
    evaluate_model_s,
    evaluate_stage2_validation_v14,
    fit_and_freeze_stage1_v14,
    solve_3slot_poly,
    solve_syllabary,
)

SEED = 20261227
N_PERM = 199


def run_exp18(out_dir: Path | None = None, zl3b_path: Path | None = None) -> dict:
    if out_dir is None:
        out_dir = REPO_ROOT / "results" / "v14_0_poly_syllabary"
    out_dir.mkdir(parents=True, exist_ok=True)
    if zl3b_path is None:
        zl3b_path = REPO_ROOT / "data" / "transcriptions" / "ZL3b-n.txt"
    split_path = REPO_ROOT / "data" / "manifests" / "split_locked.csv"
    h14_path = REPO_ROOT / "hypotheses" / "H14.0-polyalphabetic-and-syllabary.md"
    h14_sha = hashlib.sha256(h14_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()

    corpora, corpus_hashes = load_v13_corpora(REPO_ROOT)
    slot_models = {}
    syl_models = {}
    test_slices = {}
    corpus_meta = {}

    for lang in LANGS:
        w = corpora[lang]
        n = len(w)
        tr_w = w[: int(n * 0.60)]
        # [60%..75%] reserved for prior calibration pilot; Exp18 uses strictly disjoint [75%..100%]
        te_w = w[int(n * 0.75) :][:2000]
        test_slices[lang] = te_w
        slot_models[lang] = build_slot_lang_model(tr_w)
        syl_models[lang] = build_syllabary_model(tr_w, n_bpe=14)
        corpus_meta[lang] = {
            "sha256": corpus_hashes[lang],
            "total_tokens": n,
            "train_tokens": len(tr_w),
            "test_tokens": len(te_w),
            "syllabary_units": len(syl_models[lang][2]),
        }

    # 1. Disjoint Positive Control P (3-Slot Polyalphabetic)
    pc_p = {}
    pc_p_pass = 0
    for idx, lang in enumerate(MED_LANGS):
        cw, encs = encipher_3slot_poly(test_slices[lang], seed=SEED + 1000 + idx)
        slp, lex_p = slot_models[lang]
        mp = solve_3slot_poly(cw, slp, lex_p, seed=SEED + 2000 + idx)
        ev = evaluate_model_p(cw, mp, lex_p, true_encs=encs)
        passed = (
            ev["symbol_accuracy"] >= 0.85
            and ev["type_hit_rate"] >= 0.25
            and ev["top10_share"] < 0.45
        )
        ev["pass"] = passed
        if passed:
            pc_p_pass += 1
        pc_p[lang] = ev

    # 2. Disjoint Positive Control S (38-40 Unit Syllabary)
    pc_s = {}
    pc_s_pass = 0
    for idx, lang in enumerate(MED_LANGS):
        merges, s2s, uvocab, ulp, lex_s = syl_models[lang]
        unit_te = apply_bpe(test_slices[lang], merges)
        rng = random.Random(SEED + 3000 + idx)
        pool = uvocab[:]
        rng.shuffle(pool)
        t_enc = {uvocab[i]: pool[i] for i in range(len(uvocab))}
        cw = ["".join(t_enc[u] for u in w) for w in unit_te]
        mp = solve_syllabary(cw, uvocab, s2s, ulp, lex_s, seed=SEED + 4000 + idx)
        ev = evaluate_model_s(cw, mp, s2s, lex_s, true_enc=t_enc)
        ev["unit_inventory_size"] = len(uvocab)
        passed = (
            ev["unit_accuracy"] >= 0.85
            and ev["type_hit_rate"] >= 0.25
            and ev["top10_share"] < 0.45
        )
        ev["pass"] = passed
        if passed:
            pc_s_pass += 1
        pc_s[lang] = ev

    cal_p_ok = pc_p_pass >= 3
    cal_s_ok = pc_s_pass >= 3

    # 3. Two-Stage Byte-Level Development -> Validation
    zl3b_bytes = zl3b_path.read_bytes()
    stage1 = fit_and_freeze_stage1_v14(zl3b_bytes, split_path, slot_models, syl_models, seed=SEED)
    stage2 = evaluate_stage2_validation_v14(zl3b_bytes, split_path, stage1, slot_models, syl_models, n_perm=N_PERM, seed=SEED)

    # 4. Pre-Registered Decision Rules
    p_pass_langs = [
        lang for lang in LANGS
        if (
            stage2["model_p"][lang]["type_hit_rate"] >= 0.20
            and stage2["model_p"][lang]["top10_share"] < 0.45
            and stage2["model_p"][lang]["q_value"] <= 0.05
        )
    ]
    s_pass_langs = [
        lang for lang in LANGS
        if (
            stage2["model_s"][lang]["type_hit_rate"] >= 0.20
            and stage2["model_s"][lang]["top10_share"] < 0.45
            and stage2["model_s"][lang]["q_value"] <= 0.05
        )
    ]

    if not (cal_p_ok and cal_s_ok):
        decision = "CALIBRATION_FAILED"
    elif p_pass_langs:
        decision = "H14_0_POLYALPHABETIC_PASS"
    elif s_pass_langs:
        decision = "H14_0_SYLLABARY_PASS"
    else:
        decision = "H0_RETAINED_CALIBRATED_FALSIFICATION"

    # Write canonical LF metrics.csv
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "track", "split", "language", "accuracy", "token_hit_rate",
        "type_hit_rate", "hit_types_count", "top10_share", "null_mean",
        "p_value", "p_adjusted", "pass_flag",
    ])
    for lang in MED_LANGS:
        r = pc_p[lang]
        writer.writerow([
            "PC_P_3slot_poly", "PositiveControl", lang, r["symbol_accuracy"], r["token_hit_rate"],
            r["type_hit_rate"], r["hit_types_count"], r["top10_share"], "", "", "", str(r["pass"]),
        ])
    for lang in MED_LANGS:
        r = pc_s[lang]
        writer.writerow([
            "PC_S_syllabary", "PositiveControl", lang, r["unit_accuracy"], r["token_hit_rate"],
            r["type_hit_rate"], r["hit_types_count"], r["top10_share"], "", "", "", str(r["pass"]),
        ])
    for lang in LANGS:
        r = stage2["model_p"][lang]
        writer.writerow([
            "Model_P_3slot_poly", "Validation", lang, "", r["token_hit_rate"],
            r["type_hit_rate"], r["hit_types_count"], r["top10_share"], r["null_type_hit_mean"],
            r["p_value"], r["q_value"], str(lang in p_pass_langs),
        ])
    for lang in LANGS:
        r = stage2["model_s"][lang]
        writer.writerow([
            "Model_S_syllabary", "Validation", lang, "", r["token_hit_rate"],
            r["type_hit_rate"], r["hit_types_count"], r["top10_share"], r["null_type_hit_mean"],
            r["p_value"], r["q_value"], str(lang in s_pass_langs),
        ])
    csv_bytes = buf.getvalue().encode("utf-8")
    (out_dir / "metrics.csv").write_bytes(csv_bytes)

    summary = {
        "experiment": "Exp18_V14_0_polyalphabetic_and_syllabary",
        "seed": SEED,
        "n_perm": N_PERM,
        "preregistration_sha256": h14_sha,
        "decision": decision,
        "calibration": {
            "pc_p_passed": pc_p_pass,
            "pc_p_total": len(MED_LANGS),
            "pc_p_ok": cal_p_ok,
            "pc_s_passed": pc_s_pass,
            "pc_s_total": len(MED_LANGS),
            "pc_s_ok": cal_s_ok,
            "pc_p_details": pc_p,
            "pc_s_details": pc_s,
        },
        "corpora_meta": corpus_meta,
        "stage1_development": {
            "audit": stage1["dev_audit"],
            "raw_stats": stage1["dev_raw_stats"],
            "bpe14_stats": stage1["dev_bpe14_stats"],
            "frozen_stage1_sha256": stage1["frozen_stage1_sha256"],
            "dev_eval_p": stage1["dev_eval_p"],
            "dev_eval_s": stage1["dev_eval_s"],
        },
        "stage2_validation": {
            "audit": stage2["val_audit"],
            "raw_stats": stage2["val_raw_stats"],
            "bpe14_stats": stage2["val_bpe14_stats"],
            "model_p": stage2["model_p"],
            "model_s": stage2["model_s"],
            "p_pass_langs": p_pass_langs,
            "s_pass_langs": s_pass_langs,
        },
        "metrics_csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
    }
    summary_bytes = (json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
    (out_dir / "summary.json").write_bytes(summary_bytes)
    print(f"Exp18 V14.0 DONE | Decision={decision} | PC-P={pc_p_pass}/4 | PC-S={pc_s_pass}/4 | frozen={stage1['frozen_stage1_sha256'][:16]}")
    return summary


if __name__ == "__main__":
    run_exp18()
