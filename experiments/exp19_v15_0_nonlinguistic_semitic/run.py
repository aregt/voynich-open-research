"""Exp19 (V15.0): Stateful Non-Linguistic / Naibbe 6-Axis Synthesis & Calibrated Semitic Abjad Runner.

Enforces:
- Strictly disjoint Semitic corpus splits: [0%..60%] train, [60%..75%] unused calibration buffer, [75%..100%] Exp19 test
- Mandatory Disjoint Positive-Control Gate FIRST (PC-H 2/2)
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

from voynich.evaluation.calibrated_medical import load_v13_corpora
from voynich.evaluation.nonlinguistic_semitic import (
    SEMITIC_LANGS,
    build_abjad_model,
    evaluate_abjad,
    evaluate_stage2_validation_v15,
    fit_and_freeze_stage1_v15,
    load_semitic_corpora,
    solve_abjad,
)

SEED = 20261228
N_PERM = 199


def run_exp19(out_dir: Path | None = None, zl3b_path: Path | None = None) -> dict:
    if out_dir is None:
        out_dir = REPO_ROOT / "results" / "v15_0_nonlinguistic_semitic"
    out_dir.mkdir(parents=True, exist_ok=True)
    if zl3b_path is None:
        zl3b_path = REPO_ROOT / "data" / "transcriptions" / "ZL3b-n.txt"
    split_path = REPO_ROOT / "data" / "manifests" / "split_locked.csv"
    h15_path = REPO_ROOT / "hypotheses" / "H15.0-nonlinguistic-and-semitic.md"
    h15_sha = hashlib.sha256(h15_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()

    med_corpora, _ = load_v13_corpora(REPO_ROOT)
    med_lat_train = med_corpora["med_lat"][: int(len(med_corpora["med_lat"]) * 0.60)]

    sem_corpora, sem_hashes = load_semitic_corpora(REPO_ROOT)
    abjad_models = {}
    sem_test = {}
    sem_meta = {}
    for lang in SEMITIC_LANGS:
        w = sem_corpora[lang]
        n = len(w)
        tr_w = w[: int(n * 0.60)]
        # [60%..75%] reserved calibration buffer; Exp19 uses strictly disjoint [75%..100%]
        te_w = w[int(n * 0.75) :][:2000]
        sem_test[lang] = te_w
        abjad_models[lang] = build_abjad_model(tr_w)
        sem_meta[lang] = {
            "sha256": sem_hashes[lang],
            "total_tokens": n,
            "train_tokens": len(tr_w),
            "test_tokens": len(te_w),
            "alphabet_size": len(abjad_models[lang][0]),
        }

    # Track 2 Disjoint Positive Control (PC-H)
    pc_h = {}
    pc_h_pass = 0
    for idx, lang in enumerate(SEMITIC_LANGS):
        alph, lp, lex = abjad_models[lang]
        rng = random.Random(SEED + 3000 + idx)
        perm = alph[:]
        rng.shuffle(perm)
        t_enc = {alph[i]: perm[i] for i in range(len(alph))}
        cw = ["".join(t_enc[c] for c in w) for w in sem_test[lang]]
        mp = solve_abjad(cw, alph, lp, lex, seed=SEED + 4000 + idx)
        ev = evaluate_abjad(cw, mp, lex, true_enc=t_enc)
        passed = (
            ev["symbol_accuracy"] >= 0.85
            and ev["type_hit_rate"] >= 0.25
            and ev["top10_share"] < 0.45
        )
        ev["pass"] = passed
        if passed:
            pc_h_pass += 1
        pc_h[lang] = ev

    cal_h_ok = pc_h_pass == 2

    # Two-stage byte-level Development -> Validation
    zl3b_bytes = zl3b_path.read_bytes()
    stage1 = fit_and_freeze_stage1_v15(zl3b_bytes, split_path, abjad_models, seed=SEED)
    stage2 = evaluate_stage2_validation_v15(
        zl3b_bytes, split_path, stage1, abjad_models, med_lat_train, n_perm=N_PERM, seed=SEED
    )

    # Track 1 Decision
    gen_names = sorted(k for k in stage2["track1_6axis"].keys() if k != "REAL_ZL3b_Val")
    t1_6of6 = [g for g in gen_names if stage2["track1_6axis"][g]["passed_axes"] == 6]
    track1_decision = "TRACK1_6OF6_SIMULTANEOUS_PASS" if t1_6of6 else "TRACK1_NO_6OF6_GENERATOR"

    # Track 2 Decision
    t2_pass = [
        ck for ck, r in stage2["track2_semitic"].items()
        if r["type_hit_rate"] >= 0.20 and r["top10_share"] < 0.45 and r["q_value"] <= 0.05
    ]
    if not cal_h_ok:
        track2_decision = "TRACK2_CALIBRATION_FAILED"
    elif t2_pass:
        track2_decision = "TRACK2_SEMITIC_ABJAD_PASS"
    else:
        track2_decision = "TRACK2_CALIBRATED_FALSIFICATION"

    # Canonical LF metrics.csv
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "track", "split", "model_or_cell", "metric_primary", "metric_secondary",
        "axes_or_types", "top10_or_zipf", "p_value", "p_adjusted", "pass_flag",
    ])
    for name in ["REAL_ZL3b_Val"] + gen_names:
        r = stage2["track1_6axis"][name]
        writer.writerow([
            "Track1_6Axis", "Validation", name, r["delta_I_edge"], r["line_end_mg_pp"],
            f"{r['passed_axes']}/6", r["zipf"], r["p_delta_I_edge"], "", str(r["passed_axes"] == 6),
        ])
    for lang in SEMITIC_LANGS:
        r = pc_h[lang]
        writer.writerow([
            "PC_H_Semitic", "PositiveControl", lang, r["symbol_accuracy"], r["type_hit_rate"],
            r["hit_types_count"], r["top10_share"], "", "", str(r["pass"]),
        ])
    for ck in ["RAW:heb_abjad", "RAW:ara_abjad", "BPE6:heb_abjad", "BPE6:ara_abjad"]:
        r = stage2["track2_semitic"][ck]
        writer.writerow([
            "Track2_Semitic", "Validation", ck, r["token_hit_rate"], r["type_hit_rate"],
            r["hit_types_count"], r["top10_share"], r["p_value"], r["q_value"], str(ck in t2_pass),
        ])
    csv_bytes = buf.getvalue().encode("utf-8")
    (out_dir / "metrics.csv").write_bytes(csv_bytes)

    summary = {
        "experiment": "Exp19_V15_0_nonlinguistic_and_semitic",
        "seed": SEED,
        "n_perm": N_PERM,
        "preregistration_sha256": h15_sha,
        "track1_decision": track1_decision,
        "track2_decision": track2_decision,
        "track1_6of6_winners": t1_6of6,
        "track2_pass_cells": t2_pass,
        "semitic_meta": sem_meta,
        "calibration_pc_h": {
            "passed": pc_h_pass,
            "total": len(SEMITIC_LANGS),
            "ok": cal_h_ok,
            "details": pc_h,
        },
        "stage1_development": {
            "audit": stage1["dev_audit"],
            "dev_ord_viol": stage1["dev_ord_viol"],
            "frozen_stage1_sha256": stage1["frozen_stage1_sha256"],
        },
        "stage2_validation": stage2,
        "metrics_csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
    }
    summary_bytes = (json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
    (out_dir / "summary.json").write_bytes(summary_bytes)
    print(
        f"Exp19 V15.0 DONE | T1={track1_decision} (Real={stage2['track1_6axis']['REAL_ZL3b_Val']['passed_axes']}/6, "
        f"best_gen={max(stage2['track1_6axis'][g]['passed_axes'] for g in gen_names)}/6) | "
        f"T2={track2_decision} (PC-H={pc_h_pass}/2) | frozen={stage1['frozen_stage1_sha256'][:16]}"
    )
    return summary


if __name__ == "__main__":
    run_exp19()
