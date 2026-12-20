"""Exp13 (V11.1): DR-005 Historical Systems — Milanese VC-Syllabic Cipher (D01),
Cappelli Medical Tachygraphy (D02), Illustrated vs. Unillustrated Internal
Control (D03a), and Adjacent-Word Edge-Glyph Mutual Information I_edge (D03b).

Follows preregistered protocol hypotheses/H11.1-dr005-vc-and-tachygraphy.md.
"""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp07_v8_0_encodings.metrics import measure as v8_measure
from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.encodings.compound import wrap_to_template
from voynich.encodings.dr005_mechanisms import (
    PERM_DRAWS,
    bh_fdr,
    compute_edge_mi,
    encode_d01,
    encode_d02_words,
    evaluate_illustrated_vs_recipes,
    fit_d01_tables,
    fit_d02_tables,
)
from voynich.encodings.generators import (
    calibrate_generators,
    generate_corpus,
)
from voynich.encodings.line_end import (
    apply_line_end_suspension,
    fit_line_end_params,
)
from voynich.evaluation.boundary_battery import (
    evaluate_4_axes,
    extract_zl3b_lines,
    fit_boundary_classes,
    group_consistency,
)
from voynich.evaluation.holdout import HoldoutGuard

OUT = ROOT / "results/v11_1_dr005"
H111 = ROOT / "hypotheses/H11.1-dr005-vc-and-tachygraphy.md"
SPLIT_CSV = ROOT / "data/manifests/split_locked.csv"
PROTOCOL = "7f0d6003abb5a88674c5fafd87c8f14e9ebd29524319052ea31fea25143f270c"
SEED = 20261223
LANGUAGES = ("tr", "la", "it", "fi")
CANDIDATE_MODELS = ("D01", "D02", "S03")
ALL_MODELS = ("D01", "D02", "G02_cardan_grille", "S03")


def _sha256_bytes(raw):
    return sha256(raw).hexdigest()


def _canonical_sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def _round_floats(obj, ndigits=12):
    if isinstance(obj, float):
        return round(obj, ndigits)
    if isinstance(obj, dict):
        return {k: _round_floats(v, ndigits) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round_floats(x, ndigits) for x in obj]
    return obj


def _load_section_by_group():
    section_by_group = {}
    with SPLIT_CSV.open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            section_by_group[row["group"]] = row["section"]
    return section_by_group


def _line_specs(lines):
    return [
        {
            "page": ln["page"],
            "group": ln["group"],
            "split": ln["split"],
            "currier": ln["currier"],
            "layer": ln["layer"],
            "is_para_end": ln["is_para_end"],
            "n_words": len(ln["words"]),
        }
        for ln in lines
    ]


def _write_csv(path, rows):
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 12) if isinstance(v, float) else v for k, v in row.items()})


def _battery_row(family, model, language, split, res, axis4_pass, edge_res, edge_bh_q):
    a1, a2, a3, a4 = res["axis1"], res["axis2"], res["axis3"], res["axis4"]
    m = a4["metrics"]
    passes = int(a1["passed"]) + int(a2["passed"]) + int(a3["passed"]) + int(axis4_pass)
    return {
        "component": "4Axis_and_I_edge",
        "family": family,
        "model": model,
        "language": language,
        "split": split,
        "tokens": m["tokens"],
        "types": m["types"],
        "a1_n_cont": a1["n_cont"],
        "a1_n_para": a1["n_para"],
        "a1_mg_cont_pct": a1["mg_cont_pct"],
        "a1_mg_para_pct": a1["mg_para_pct"],
        "a1_mg_diff_pp": a1["mg_diff_pp"],
        "a1_top2_enriched_diff_pp": a1["top2_enriched_diff_pp"],
        "a1_perm_p": a1["perm_p"],
        "a1_passed": a1["passed"],
        "a2_equiv_diff_pp": a2["equiv_boundary_diff_pp"],
        "a2_perm_p": a2["perm_p"],
        "a2_passed": a2["passed"],
        "a3_OrdViol": a3["OrdViol"],
        "a3_MI_d2_excess": a3["mi"]["d2"]["excess"],
        "a3_MI_d3_excess": a3["mi"]["d3"]["excess"],
        "a3_MI_d4_excess": a3["mi"]["d4"]["excess"],
        "a3_passed": a3["passed"],
        "a4_v8_distance": a4["v8_distance"],
        "a4_v8_all_inside": a4["v8_all_inside"],
        "a4_passed": axis4_pass,
        "axes_passed": passes,
        "i_edge_n_pairs": edge_res["n_pairs"],
        "i_edge_obs_bits": edge_res["I_obs_bits"],
        "i_edge_shuf_mean_bits": edge_res["I_shuf_mean_bits"],
        "i_edge_delta_bits": edge_res["Delta_I_edge_bits"],
        "p_value": edge_res["perm_p"],
        "p_adjusted": "" if edge_bh_q is None else edge_bh_q,
        "notes": f"a4_MeanL={m['MeanL']:.4f};a4_Zipf={m['Zipf']:.4f};a4_H_slot={m['H_slot']:.4f}",
    }


def _d03a_row(split, stratum, res):
    return {
        "component": "D03a_Illustrated_vs_Recipes",
        "family": "Real_Internal_Control",
        "model": f"ZL3b_{stratum}",
        "language": "voynich",
        "split": split,
        "tokens": "",
        "types": "",
        "a1_n_cont": res["n_cont"],
        "a1_n_para": res["n_para"],
        "a1_mg_cont_pct": res["mg_cont_pct"],
        "a1_mg_para_pct": res["mg_para_pct"],
        "a1_mg_diff_pp": res["mg_diff_pp"],
        "a1_top2_enriched_diff_pp": "",
        "a1_perm_p": res["perm_p"],
        "a1_passed": res["passed"],
        "a2_equiv_diff_pp": "",
        "a2_perm_p": "",
        "a2_passed": "",
        "a3_OrdViol": "",
        "a3_MI_d2_excess": "",
        "a3_MI_d3_excess": "",
        "a3_MI_d4_excess": "",
        "a3_passed": "",
        "a4_v8_distance": "",
        "a4_v8_all_inside": "",
        "a4_passed": "",
        "axes_passed": "",
        "i_edge_n_pairs": "",
        "i_edge_obs_bits": "",
        "i_edge_shuf_mean_bits": "",
        "i_edge_delta_bits": "",
        "p_value": res["perm_p"],
        "p_adjusted": res["bh_q"],
        "notes": f"p_bonf_2={res['p_bonf_2']:.6f};groups={'|'.join(res['groups'])}",
    }


def fit_and_freeze_development(raw_zl3b, guard, dev_prose):
    """Stage 1: decode ONLY Development lines, fit all DR-005 tables, and freeze SHA-256.

    Validation (926 loci), Prospective Hold-out (1,126 loci), and f116v (1 locus)
    bodies remain undecoded at byte level.
    """
    dev_lines, dev_tx_counts = extract_zl3b_lines(
        raw_zl3b, guard, allowed_splits=("Development",)
    )
    dev_groups = sorted({ln["group"] for ln in dev_lines})
    if len(dev_groups) != 31:
        raise ValueError(f"Unexpected Development physical groups: {len(dev_groups)}")

    frozen_d01 = fit_d01_tables(dev_prose)
    frozen_d02 = fit_d02_tables(dev_prose)
    frozen_generators = calibrate_generators(dev_lines, seed=SEED)
    frozen_zl3b_boundary = fit_boundary_classes(dev_lines)

    dev_specs = _line_specs(dev_lines)
    bp_dev_specs = [s for s in dev_specs if s["currier"] == "B" and s["layer"] == "P"]

    dev_model_lines = {}
    frozen_model_boundaries = {}
    d02_line_end_params = {}

    for lang in LANGUAGES:
        # D01: Milanese VC-syllabic + nomenclator (single-pass 1x).
        enc_d01 = encode_d01(lang, dev_prose[lang], frozen_d01)
        d01_d = wrap_to_template(enc_d01, bp_dev_specs)
        dev_model_lines[("D01", lang)] = d01_d
        frozen_model_boundaries[f"D01:{lang}"] = fit_boundary_classes(d01_d)["classes"]

        # D02: Cappelli tachygraphy + right-margin continuing line-end suspension (single-pass 1x).
        enc_d02_w = encode_d02_words(lang, dev_prose[lang], frozen_d02)
        d02_wrapped = wrap_to_template(enc_d02_w, bp_dev_specs)
        le_params = fit_line_end_params(d02_wrapped)
        d02_line_end_params[lang] = le_params
        d02_d = apply_line_end_suspension(d02_wrapped, le_params)
        dev_model_lines[("D02", lang)] = d02_d
        frozen_model_boundaries[f"D02:{lang}"] = fit_boundary_classes(d02_d)["classes"]

    # Non-linguistic references: G02_cardan_grille and S03 (G02 + identical line-end suspension).
    g02_d = generate_corpus("G02_cardan_grille", dev_specs, frozen_generators, "Development", seed=SEED)
    s03_line_end_params = fit_line_end_params(g02_d)
    s03_d = apply_line_end_suspension(g02_d, s03_line_end_params)

    dev_model_lines[("G02_cardan_grille", "synthetic")] = g02_d
    dev_model_lines[("S03", "synthetic")] = s03_d
    frozen_model_boundaries["G02_cardan_grille:synthetic"] = fit_boundary_classes(g02_d)["classes"]
    frozen_model_boundaries["S03:synthetic"] = fit_boundary_classes(s03_d)["classes"]

    frozen_bundle = {
        "d01_tables_sha256": frozen_d01["sha256"],
        "d02_tables_sha256": frozen_d02["sha256"],
        "d02_line_end_params_sha256": _canonical_sha256(
            {lang: d02_line_end_params[lang]["params"] for lang in LANGUAGES}
        ),
        "generator_params_sha256": frozen_generators["sha256"],
        "s03_line_end_params_sha256": s03_line_end_params["sha256"],
        "zl3b_boundary_sha256": frozen_zl3b_boundary["sha256"],
        "model_boundaries_sha256": _canonical_sha256(frozen_model_boundaries),
    }
    frozen_tables_sha256 = _canonical_sha256(frozen_bundle)

    return {
        "dev_lines": dev_lines,
        "dev_tx_counts": dev_tx_counts,
        "dev_groups": dev_groups,
        "dev_specs": dev_specs,
        "bp_dev_specs": bp_dev_specs,
        "frozen_d01": frozen_d01,
        "frozen_d02": frozen_d02,
        "d02_line_end_params": d02_line_end_params,
        "frozen_generators": frozen_generators,
        "s03_line_end_params": s03_line_end_params,
        "frozen_zl3b_boundary": frozen_zl3b_boundary,
        "dev_model_lines": dev_model_lines,
        "frozen_model_boundaries": frozen_model_boundaries,
        "frozen_bundle": frozen_bundle,
        "frozen_tables_sha256": frozen_tables_sha256,
    }


def run_experiment(out_dir=OUT, *, val_words_override=None):
    # 1. Verify preregistration protocol hash before anything else.
    proto_digest = _sha256_bytes(H111.read_bytes().replace(b"\r\n", b"\n"))
    if proto_digest != PROTOCOL:
        raise ValueError(f"H11.1 protocol drift: {proto_digest} != {PROTOCOL}")

    # 2. Load raw ZL3b bytes, split metadata, and GREEN prose corpora (4000 Dev / 1000 Val).
    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())
    section_by_group = _load_section_by_group()
    corpora = green_corpora.load()
    dev_prose = {lang: corpora[lang][:4000] for lang in LANGUAGES}
    val_prose = {lang: corpora[lang][4000:] for lang in LANGUAGES}
    if val_words_override is not None:
        val_prose = val_words_override

    # 3. Stage 1: Decode ONLY Development bodies, fit all tables, and FREEZE SHA-256.
    stage1 = fit_and_freeze_development(raw_zl3b, guard, dev_prose)
    dev_lines = stage1["dev_lines"]
    dev_tx_counts = stage1["dev_tx_counts"]
    dev_groups = stage1["dev_groups"]
    frozen_d01 = stage1["frozen_d01"]
    frozen_d02 = stage1["frozen_d02"]
    d02_line_end_params = stage1["d02_line_end_params"]
    frozen_generators = stage1["frozen_generators"]
    s03_line_end_params = stage1["s03_line_end_params"]
    frozen_zl3b_boundary = stage1["frozen_zl3b_boundary"]
    dev_model_lines = stage1["dev_model_lines"]
    frozen_model_boundaries = stage1["frozen_model_boundaries"]
    frozen_bundle = stage1["frozen_bundle"]
    frozen_tables_sha256 = stage1["frozen_tables_sha256"]

    # 4. Stage 2 (strictly AFTER freezing): decode ONLY Validation bodies.
    val_lines, val_tx_counts = extract_zl3b_lines(
        raw_zl3b, guard, allowed_splits=("Validation",)
    )
    val_groups = sorted({ln["group"] for ln in val_lines})
    if len(val_groups) != 10:
        raise ValueError(f"Unexpected Validation physical groups: {len(val_groups)}")
    if (
        dev_tx_counts["closed_loci"] != val_tx_counts["closed_loci"]
        or dev_tx_counts["closed_loci"] != 1126
        or dev_tx_counts["outside_loci"] != val_tx_counts["outside_loci"]
        or dev_tx_counts["outside_loci"] != 1
    ):
        raise ValueError(
            f"Two-stage guard count mismatch: dev={dict(dev_tx_counts)}, val={dict(val_tx_counts)}"
        )

    val_specs = _line_specs(val_lines)
    bp_val_specs = [s for s in val_specs if s["currier"] == "B" and s["layer"] == "P"]
    val_currier_b_lines = sum(1 for ln in val_lines if ln["currier"] == "B")
    if val_currier_b_lines != 207:
        raise ValueError(f"Unexpected Validation Currier B line count: {val_currier_b_lines}")

    # 5. Evaluate Real ZL3b (4-axis + I_edge + D03a Illustrated vs. Recipes).
    target_dev_v8 = v8_measure([w for ln in dev_lines for w in ln["words"] if w])
    target_val_v8 = v8_measure([w for ln in val_lines for w in ln["words"] if w])

    print("Evaluating Real ZL3b (4-axis, D03a Illustrated vs. Recipes, D03b I_edge)...", flush=True)
    real_dev = evaluate_4_axes(
        dev_lines, None, frozen_zl3b_boundary, "real/ZL3b/Dev",
        seed=SEED, voynich_alphabet=True, compute_exact_order=True,
    )
    real_val = evaluate_4_axes(
        val_lines, None, frozen_zl3b_boundary, "real/ZL3b/Val",
        seed=SEED, voynich_alphabet=True, compute_exact_order=True,
    )
    real_group_dev = group_consistency(dev_lines, use_raw_oqo=True)
    real_group_val = group_consistency(val_lines, use_raw_oqo=True)

    edge_real_dev = compute_edge_mi(dev_lines, "real/ZL3b/Dev", seed=SEED, draws=PERM_DRAWS)
    edge_real_val = compute_edge_mi(val_lines, "real/ZL3b/Val", seed=SEED, draws=PERM_DRAWS)

    d03a_dev = evaluate_illustrated_vs_recipes(
        dev_lines, section_by_group, "Development", seed=SEED, draws=PERM_DRAWS
    )
    d03a_val = evaluate_illustrated_vs_recipes(
        val_lines, section_by_group, "Validation", seed=SEED, draws=PERM_DRAWS
    )

    # 6. Evaluate D01, D02, G02_cardan_grille, S03 on Dev and Val.
    model_cells = []
    for lang in LANGUAGES:
        print(f"Evaluating D01 (Milanese VC) and D02 (Cappelli) for {lang}...", flush=True)
        d01_v = wrap_to_template(encode_d01(lang, val_prose[lang], frozen_d01), bp_val_specs)
        d02_v_wrapped = wrap_to_template(encode_d02_words(lang, val_prose[lang], frozen_d02), bp_val_specs)
        d02_v = apply_line_end_suspension(d02_v_wrapped, d02_line_end_params[lang])
        model_cells.append(("DR005_Milan_VC", "D01", lang, False, dev_model_lines[("D01", lang)], d01_v))
        model_cells.append(("DR005_Cappelli_Steno", "D02", lang, False, dev_model_lines[("D02", lang)], d02_v))

    print("Evaluating G02_cardan_grille and S03 (G02+LineEnd)...", flush=True)
    g02_v = generate_corpus("G02_cardan_grille", val_specs, frozen_generators, "Validation", seed=SEED)
    s03_v = apply_line_end_suspension(g02_v, s03_line_end_params)
    model_cells.append(("Reference_Baseline", "G02_cardan_grille", "synthetic", True, dev_model_lines[("G02_cardan_grille", "synthetic")], g02_v))
    model_cells.append(("Reference_Control", "S03", "synthetic", True, dev_model_lines[("S03", "synthetic")], s03_v))

    eval_records = []
    for fam, model, lang, is_voy, d_lines, v_lines in model_cells:
        fb = {"classes": frozen_model_boundaries[f"{model}:{lang}"]}
        d_res = evaluate_4_axes(
            d_lines, target_dev_v8, fb, f"{model}/{lang}/Dev",
            seed=SEED, voynich_alphabet=is_voy, compute_exact_order=False,
        )
        v_res = evaluate_4_axes(
            v_lines, target_val_v8, fb, f"{model}/{lang}/Val",
            seed=SEED, voynich_alphabet=is_voy, compute_exact_order=False,
        )
        d_edge = compute_edge_mi(d_lines, f"{model}/{lang}/Dev", seed=SEED, draws=PERM_DRAWS)
        v_edge = compute_edge_mi(v_lines, f"{model}/{lang}/Val", seed=SEED, draws=PERM_DRAWS)
        eval_records.append({
            "family": fam,
            "model": model,
            "language": lang,
            "d_res": d_res,
            "v_res": v_res,
            "d_edge": d_edge,
            "v_edge": v_edge,
        })

    # BH-FDR across the 10 model cells per split for I_edge perm_p.
    dev_edge_bh = bh_fdr([rec["d_edge"]["perm_p"] for rec in eval_records])
    val_edge_bh = bh_fdr([rec["v_edge"]["perm_p"] for rec in eval_records])
    for rec, qd, qv in zip(eval_records, dev_edge_bh, val_edge_bh):
        rec["d_edge"]["bh_q"] = qd
        rec["v_edge"]["bh_q"] = qv

    # Assemble CSV rows (unadjusted Real ZL3b rows have p_adjusted="").
    rows = [
        _battery_row("Real", "ZL3b", "voynich", "Development", real_dev, True, edge_real_dev, None),
        _battery_row("Real", "ZL3b", "voynich", "Validation", real_val, True, edge_real_val, None),
    ]
    for rec in eval_records:
        d_a4_pass = bool(rec["d_res"]["axis4"]["v8_all_inside"])
        v_a4_pass = bool(rec["v_res"]["axis4"]["v8_all_inside"])
        rows.append(_battery_row(rec["family"], rec["model"], rec["language"], "Development", rec["d_res"], d_a4_pass, rec["d_edge"], rec["d_edge"]["bh_q"]))
        rows.append(_battery_row(rec["family"], rec["model"], rec["language"], "Validation", rec["v_res"], v_a4_pass, rec["v_edge"], rec["v_edge"]["bh_q"]))

    for stratum in ("Illustrated", "Recipes"):
        rows.append(_d03a_row("Development", stratum, d03a_dev[stratum]))
        rows.append(_d03a_row("Validation", stratum, d03a_val[stratum]))

    # 7. Decision Questions (strictly following H11.1 Section 3).
    val_model_rows = [
        r for r in rows
        if r["component"] == "4Axis_and_I_edge" and r["split"] == "Validation" and r["family"] != "Real"
    ]
    model_aggregates = {}
    for model in ALL_MODELS:
        m_dev = [r for r in rows if r["model"] == model and r["split"] == "Development" and r["component"] == "4Axis_and_I_edge"]
        m_val = [r for r in val_model_rows if r["model"] == model]
        best_val = max(m_val, key=lambda r: (r["axes_passed"], -r["a4_v8_distance"], r["language"]))
        model_aggregates[model] = {
            "family": m_val[0]["family"],
            "n_cells": len(m_val),
            "dev_v8_dist_mean": sum(r["a4_v8_distance"] for r in m_dev) / len(m_dev),
            "val_v8_dist_mean": sum(r["a4_v8_distance"] for r in m_val) / len(m_val),
            "best_val_language": best_val["language"],
            "best_val_axes_passed": best_val["axes_passed"],
            "best_val_v8_distance": best_val["a4_v8_distance"],
            "mean_val_ordviol": sum(r["a3_OrdViol"] for r in m_val) / len(m_val),
            "mean_val_a1_enriched_diff_pp": sum(r["a1_top2_enriched_diff_pp"] for r in m_val) / len(m_val),
            "mean_val_a1_mg_diff_pp": sum(r["a1_mg_diff_pp"] for r in m_val) / len(m_val),
            "mean_val_a2_equiv_diff_pp": sum(r["a2_equiv_diff_pp"] for r in m_val) / len(m_val),
            "mean_val_i_edge_obs_bits": sum(r["i_edge_obs_bits"] for r in m_val) / len(m_val),
            "mean_val_i_edge_delta_bits": sum(r["i_edge_delta_bits"] for r in m_val) / len(m_val),
            "val_a1_pass_count": sum(1 for r in m_val if r["a1_passed"]),
            "val_a2_pass_count": sum(1 for r in m_val if r["a2_passed"]),
            "val_a3_pass_count": sum(1 for r in m_val if r["a3_passed"]),
            "val_a4_pass_count": sum(1 for r in m_val if r["a4_passed"]),
        }

    candidate_val_rows = [r for r in val_model_rows if r["model"] in CANDIDATE_MODELS]
    complete_winners = [
        {"model": r["model"], "language": r["language"], "v8_distance": r["a4_v8_distance"]}
        for r in candidate_val_rows
        if r["axes_passed"] == 4
    ]
    q1_verdict = "COMPLETE_MATCH_4_OF_4" if complete_winners else "H0_RETAINED_4AXIS"

    best_cand = max(candidate_val_rows, key=lambda r: (r["axes_passed"], -r["a4_v8_distance"], r["model"], r["language"]))
    if best_cand["axes_passed"] < 2:
        q1_family_leader = "ABSTAIN_BELOW_2_AXES"
    else:
        q1_family_leader = f"{best_cand['model']}:{best_cand['language']}"

    # Q2: D03a Illustrated vs. Recipes internal control.
    v_ill = d03a_val["Illustrated"]
    v_rec = d03a_val["Recipes"]
    d_ill = d03a_dev["Illustrated"]
    d_rec = d03a_dev["Recipes"]
    if v_ill["n_cont"] < 15 or v_ill["n_para"] < 5 or v_rec["n_cont"] < 15 or v_rec["n_para"] < 5:
        q2_verdict = "ABSTAIN_D03A"
    elif d_rec["passed"] and v_rec["passed"]:
        q2_verdict = "LINE_END_PERSISTS_WITHOUT_ILLUSTRATIONS"
    elif d_ill["passed"] and v_ill["passed"] and not v_rec["passed"]:
        q2_verdict = "ILLUSTRATION_DRIVEN_LINE_END"
    else:
        q2_verdict = "MIXED_OR_INCONCLUSIVE"

    # Q3: D03b Edge-Glyph MI (I_edge) & Overall Verdict.
    zl3b_edge_coupled = bool(
        edge_real_dev["Delta_I_edge_bits"] >= 0.02
        and edge_real_dev["perm_p"] <= 0.05
        and edge_real_val["Delta_I_edge_bits"] >= 0.02
        and edge_real_val["perm_p"] <= 0.05
    )
    q3_zl3b_status = "ZL3B_EDGE_COUPLED" if zl3b_edge_coupled else "ZL3B_NO_EDGE_COUPLING"
    edge_threshold = max(0.02, 0.5 * edge_real_val["Delta_I_edge_bits"])
    edge_matches = []
    for r in val_model_rows:
        if (
            zl3b_edge_coupled
            and r["i_edge_delta_bits"] >= edge_threshold
            and r["p_value"] <= 0.05
            and r["p_adjusted"] != ""
            and float(r["p_adjusted"]) <= 0.05
        ):
            edge_matches.append({
                "model": r["model"],
                "language": r["language"],
                "Delta_I_edge_bits": r["i_edge_delta_bits"],
                "perm_p": r["p_value"],
                "bh_q": r["p_adjusted"],
            })

    edge_match_keys = {(m["model"], m["language"]) for m in edge_matches}
    dr005_confirmed = any(
        w["model"] in ("D01", "D02") and (w["model"], w["language"]) in edge_match_keys
        for w in complete_winners
    )
    overall_verdict = "H11_1_DR005_CONFIRMED" if dr005_confirmed else "H0_RETAINED"

    # 8. Write outputs deterministically.
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "metrics.csv"
    _write_csv(csv_path, rows)
    csv_sha = _sha256_bytes(csv_path.read_bytes())

    summary = {
        "experiment": "exp13_v11_1_dr005",
        "protocol_file": "hypotheses/H11.1-dr005-vc-and-tachygraphy.md",
        "protocol_sha256": PROTOCOL,
        "seed": SEED,
        "perm_draws": PERM_DRAWS,
        "holdout_access": list(guard.log),
        "closed_loci_skipped": dev_tx_counts["closed_loci"],
        "outside_loci_skipped": dev_tx_counts["outside_loci"],
        "stage1_deferred_loci": dev_tx_counts["deferred_loci"],
        "stage2_deferred_loci": val_tx_counts["deferred_loci"],
        "dev_groups": len(dev_groups),
        "val_groups": len(val_groups),
        "val_currier_b_lines": val_currier_b_lines,
        "frozen_tables_sha256": frozen_tables_sha256,
        "frozen_tables": frozen_bundle,
        "d01_codebook_summary": {
            lang: {
                "n_nomenclator": len(frozen_d01["tables"][lang]["nomenclator"]),
                "n_vc_bigrams": len(frozen_d01["tables"][lang]["vc_table"]),
                "top5_vc": list(frozen_d01["tables"][lang]["vc_table"].keys())[:5],
                "top5_nomenclator": list(frozen_d01["tables"][lang]["nomenclator"].keys())[:5],
            }
            for lang in LANGUAGES
        },
        "d02_codebook_summary": {
            lang: {
                "n_func_words": len(frozen_d02["tables"][lang]["func_words"]),
                "n_prefixes": len(frozen_d02["tables"][lang]["prefix_map"]),
                "n_suffixes": len(frozen_d02["tables"][lang]["suffix_map"]),
                "margin_width_q": d02_line_end_params[lang]["params"]["margin_width_q"],
            }
            for lang in LANGUAGES
        },
        "s03_margin_width_q": s03_line_end_params["params"]["margin_width_q"],
        "real_zl3b": {
            "Development": real_dev,
            "Validation": real_val,
            "group_consistency_dev": real_group_dev,
            "group_consistency_val": real_group_val,
            "i_edge_dev": edge_real_dev,
            "i_edge_val": edge_real_val,
        },
        "d03a_illustrated_vs_recipes": {
            "Development": d03a_dev,
            "Validation": d03a_val,
        },
        "model_aggregates": model_aggregates,
        "decisions": {
            "q1_4axis_verdict": q1_verdict,
            "q1_family_leader": q1_family_leader,
            "q1_complete_winners_4_of_4": complete_winners,
            "q2_d03a_verdict": q2_verdict,
            "q3_zl3b_edge_status": q3_zl3b_status,
            "q3_edge_match_threshold_bits": edge_threshold,
            "q3_edge_matches": edge_matches,
            "overall_verdict": overall_verdict,
        },
        "files": {
            "metrics.csv": csv_sha,
        },
    }

    summary_clean = _round_floats(summary, ndigits=12)
    summary_path = out_dir / "summary.json"
    summary_path.write_text(
        json.dumps(summary_clean, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf8",
    )
    print(
        f"Exp13 complete: overall={overall_verdict}, Q1={q1_verdict} (leader={q1_family_leader}), "
        f"Q2={q2_verdict}, Q3={q3_zl3b_status} (matches={len(edge_matches)})",
        flush=True,
    )
    return summary_clean


def main():
    parser = argparse.ArgumentParser(description="Run Exp13 (V11.1 DR-005).")
    parser.add_argument("--out", type=Path, default=OUT, help="Output directory")
    args = parser.parse_args()
    run_experiment(args.out)


if __name__ == "__main__":
    main()
