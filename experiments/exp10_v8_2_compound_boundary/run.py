"""Exp10 (V8.2): Compound Two-Stage Encodings & Non-Linguistic Generators
vs. Round 7 Boundary + V7.0/V8.0 Battery.

Follows preregistered protocol hypotheses/H8.2-compound-and-boundary.md.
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
from voynich.encodings.compound import (
    ALL_MECHANISMS,
    COMPOUND_MECHANISMS,
    SINGLE_BASELINES,
    encode_compound,
    fit_compound_tables,
    wrap_to_template,
)
from voynich.encodings.generators import (
    GENERATORS,
    calibrate_generators,
    generate_corpus,
)
from voynich.evaluation.boundary_battery import (
    evaluate_4_axes,
    extract_zl3b_lines,
    fit_boundary_classes,
    group_consistency,
)
from voynich.evaluation.holdout import HoldoutGuard

OUT = ROOT / "results/v8_2_compound_boundary"
H82 = ROOT / "hypotheses/H8.2-compound-and-boundary.md"
PROTOCOL = "2dfb15667683fec15f9e1c18dc38e0e246648d891abc6c5bf1fe90a03e922395"
SEED = 20261220
ROUND7_MG_REF_PP = 16.26
LANGUAGES = ("tr", "la", "it", "fi")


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


def _flatten_row(family, model, language, split, res, axis4_pass):
    a1, a2, a3, a4 = res["axis1"], res["axis2"], res["axis3"], res["axis4"]
    m = a4["metrics"]
    passes = int(a1["passed"]) + int(a2["passed"]) + int(a3["passed"]) + int(axis4_pass)
    return {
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
        "a1_top2_end_diff_pp": a1["top2_end_diff_pp"],
        "a1_top2_enriched_diff_pp": a1["top2_enriched_diff_pp"],
        "a1_enriched_perm_p": a1["enriched_perm_p"],
        "a1_perm_p": a1["perm_p"],
        "a1_passed": a1["passed"],
        "a2_raw_all_diff_pp": a2["raw_all"]["diff_pp"],
        "a2_raw_b_diff_pp": a2["raw_currier_b"]["diff_pp"],
        "a2_equiv_diff_pp": a2["equiv_boundary_diff_pp"],
        "a2_perm_p": a2["perm_p"],
        "a2_passed": a2["passed"],
        "a3_OrdViol": a3["OrdViol"],
        "a3_OrdViol_exact": "" if a3["OrdViol_exact"] is None else a3["OrdViol_exact"],
        "a3_ordviol_in_band": a3["ordviol_in_band"],
        "a3_MI_d2_excess": a3["mi"]["d2"]["excess"],
        "a3_MI_d2_p_bonf": a3["mi"]["d2"]["p_bonferroni_3"],
        "a3_MI_d3_excess": a3["mi"]["d3"]["excess"],
        "a3_MI_d3_p_bonf": a3["mi"]["d3"]["p_bonferroni_3"],
        "a3_MI_d4_excess": a3["mi"]["d4"]["excess"],
        "a3_MI_d4_p_bonf": a3["mi"]["d4"]["p_bonferroni_3"],
        "a3_mi_all_pass": a3["mi_all_pass"],
        "a3_passed": a3["passed"],
        "a4_v8_distance": a4["v8_distance"],
        "a4_v8_all_inside": a4["v8_all_inside"],
        "a4_passed": axis4_pass,
        "a4_h2_in": m["h2_in"],
        "a4_h2_sp": m["h2_sp"],
        "a4_MeanL": m["MeanL"],
        "a4_SD_L": m["SD_L"],
        "a4_H_slot": m["H_slot"],
        "a4_Zipf": m["Zipf"],
        "a4_top100": m["top100"],
        "a4_local_repeat_3line": m["local_repeat_3line"],
        "a4_MI_d2": m["MI_d2"],
        "a4_MI_d3": m["MI_d3"],
        "a4_MI_d4": m["MI_d4"],
        "axes_passed": passes,
    }


def _write_csv(path, rows):
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 12) if isinstance(v, float) else v for k, v in row.items()})


def fit_and_freeze_development(raw_zl3b, guard, dev_prose):
    """Stage 1: decode ONLY Development lines, fit all tables, and freeze SHA-256.

    Validation, Prospective Hold-out (1,126 loci), and f116v bodies remain undecoded.
    """
    dev_lines, dev_tx_counts = extract_zl3b_lines(
        raw_zl3b, guard, allowed_splits=("Development",)
    )
    dev_groups = sorted({ln["group"] for ln in dev_lines})
    if len(dev_groups) != 31:
        raise ValueError(f"Unexpected Development physical groups: {len(dev_groups)}")

    frozen_compound = fit_compound_tables(dev_prose)
    frozen_generators = calibrate_generators(dev_lines, seed=SEED)
    frozen_zl3b_boundary = fit_boundary_classes(dev_lines)

    dev_specs = _line_specs(dev_lines)
    bp_dev_specs = [s for s in dev_specs if s["currier"] == "B" and s["layer"] == "P"]

    dev_encoded_lines = {}
    frozen_mech_boundaries = {}
    for model in ALL_MECHANISMS:
        for lang in LANGUAGES:
            enc_d = encode_compound(model, lang, dev_prose[lang], frozen_compound)
            lines_d = wrap_to_template(enc_d, bp_dev_specs)
            dev_encoded_lines[(model, lang)] = lines_d
            frozen_mech_boundaries[f"{model}:{lang}"] = fit_boundary_classes(lines_d)["classes"]

    gen_dev_lines = {}
    frozen_gen_boundaries = {}
    for gname in GENERATORS:
        lines_d = generate_corpus(gname, dev_specs, frozen_generators, "Development", seed=SEED)
        gen_dev_lines[gname] = lines_d
        frozen_gen_boundaries[gname] = fit_boundary_classes(lines_d)["classes"]

    frozen_bundle = {
        "compound_tables_sha256": frozen_compound["sha256"],
        "generator_params_sha256": frozen_generators["sha256"],
        "zl3b_boundary_sha256": frozen_zl3b_boundary["sha256"],
        "mechanism_boundaries_sha256": _canonical_sha256(frozen_mech_boundaries),
        "generator_boundaries_sha256": _canonical_sha256(frozen_gen_boundaries),
    }
    frozen_tables_sha256 = _canonical_sha256(frozen_bundle)

    return {
        "dev_lines": dev_lines,
        "dev_tx_counts": dev_tx_counts,
        "dev_groups": dev_groups,
        "dev_specs": dev_specs,
        "bp_dev_specs": bp_dev_specs,
        "frozen_compound": frozen_compound,
        "frozen_generators": frozen_generators,
        "frozen_zl3b_boundary": frozen_zl3b_boundary,
        "dev_encoded_lines": dev_encoded_lines,
        "frozen_mech_boundaries": frozen_mech_boundaries,
        "gen_dev_lines": gen_dev_lines,
        "frozen_gen_boundaries": frozen_gen_boundaries,
        "frozen_bundle": frozen_bundle,
        "frozen_tables_sha256": frozen_tables_sha256,
    }


def run_experiment(out_dir=OUT, *, val_words_override=None):
    # 1. Verify preregistration protocol hash before anything else.
    proto_digest = _sha256_bytes(H82.read_bytes().replace(b"\r\n", b"\n"))
    if proto_digest != PROTOCOL:
        raise ValueError(f"H8.2 protocol drift: {proto_digest} != {PROTOCOL}")

    # 2. Load raw ZL3b bytes and GREEN prose corpora (4000 Dev / 1000 Val per language).
    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())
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
    frozen_compound = stage1["frozen_compound"]
    frozen_generators = stage1["frozen_generators"]
    frozen_zl3b_boundary = stage1["frozen_zl3b_boundary"]
    dev_encoded_lines = stage1["dev_encoded_lines"]
    frozen_mech_boundaries = stage1["frozen_mech_boundaries"]
    gen_dev_lines = stage1["gen_dev_lines"]
    frozen_gen_boundaries = stage1["frozen_gen_boundaries"]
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

    # 5. Compute Real ZL3b Development and Validation targets (4 axes + folio group consistency).
    target_dev_v8 = v8_measure([w for ln in dev_lines for w in ln["words"] if w])
    target_val_v8 = v8_measure([w for ln in val_lines for w in ln["words"] if w])

    print("Evaluating Real ZL3b (Dev/Val)...", flush=True)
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

    rows = [
        _flatten_row("Real", "ZL3b", "voynich", "Development", real_dev, True),
        _flatten_row("Real", "ZL3b", "voynich", "Validation", real_val, True),
    ]

    # 6. Evaluate Single baselines (M03, M12, M05) and Compound encodings (C01, C02, C03).
    eval_cache = {}
    for model in ALL_MECHANISMS:
        fam = "Baseline" if model in SINGLE_BASELINES else "FamilyA_Compound"
        print(f"Evaluating {fam} / {model} (4 languages)...", flush=True)
        for lang in LANGUAGES:
            fb = {"classes": frozen_mech_boundaries[f"{model}:{lang}"]}
            d_res = evaluate_4_axes(
                dev_encoded_lines[(model, lang)], target_dev_v8, fb, f"{model}/{lang}/Dev",
                seed=SEED, voynich_alphabet=False, compute_exact_order=False,
            )
            enc_v = encode_compound(model, lang, val_prose[lang], frozen_compound)
            lines_v = wrap_to_template(enc_v, bp_val_specs)
            v_res = evaluate_4_axes(
                lines_v, target_val_v8, fb, f"{model}/{lang}/Val",
                seed=SEED, voynich_alphabet=False, compute_exact_order=False,
            )
            eval_cache[(fam, model, lang)] = (d_res, v_res)

    # Best single baseline mean Validation V8.0 distance (M03 reference).
    m03_val_dists = [eval_cache[("Baseline", "M03", lang)][1]["axis4"]["v8_distance"] for lang in LANGUAGES]
    m03_mean_val_dist = sum(m03_val_dists) / len(m03_val_dists)

    # Append Baseline and Compound rows with preregistered Axis 4 pass criterion.
    for (fam, model, lang), (d_res, v_res) in eval_cache.items():
        d_a4_pass = bool(d_res["axis4"]["v8_all_inside"])
        v_a4_pass = bool(v_res["axis4"]["v8_all_inside"] and v_res["axis4"]["v8_distance"] < m03_mean_val_dist)
        rows.append(_flatten_row(fam, model, lang, "Development", d_res, d_a4_pass))
        rows.append(_flatten_row(fam, model, lang, "Validation", v_res, v_a4_pass))

    # 7. Evaluate Non-Linguistic Generators (G01_timm_schinner, G02_cardan_grille).
    for gname in GENERATORS:
        print(f"Evaluating FamilyB_Generator / {gname}...", flush=True)
        fb = {"classes": frozen_gen_boundaries[gname]}
        d_res = evaluate_4_axes(
            gen_dev_lines[gname], target_dev_v8, fb, f"{gname}/Dev",
            seed=SEED, voynich_alphabet=True, compute_exact_order=False,
        )
        lines_v = generate_corpus(gname, val_specs, frozen_generators, "Validation", seed=SEED)
        v_res = evaluate_4_axes(
            lines_v, target_val_v8, fb, f"{gname}/Val",
            seed=SEED, voynich_alphabet=True, compute_exact_order=False,
        )
        d_a4_pass = bool(d_res["axis4"]["v8_all_inside"])
        v_a4_pass = bool(v_res["axis4"]["v8_all_inside"] and v_res["axis4"]["v8_distance"] < m03_mean_val_dist)
        rows.append(_flatten_row("FamilyB_Generator", gname, "synthetic", "Development", d_res, d_a4_pass))
        rows.append(_flatten_row("FamilyB_Generator", gname, "synthetic", "Validation", v_res, v_a4_pass))

    # 8. Aggregate model-level summaries & apply H8.2 decision rules.
    val_rows = [r for r in rows if r["split"] == "Validation" and r["family"] != "Real"]
    model_aggregates = {}
    for model in (*SINGLE_BASELINES, *COMPOUND_MECHANISMS, *GENERATORS):
        m_dev = [r for r in rows if r["model"] == model and r["split"] == "Development"]
        m_val = [r for r in rows if r["model"] == model and r["split"] == "Validation"]
        mean_val_dist = sum(r["a4_v8_distance"] for r in m_val) / len(m_val)
        mean_dev_dist = sum(r["a4_v8_distance"] for r in m_dev) / len(m_dev)
        best_val = max(m_val, key=lambda r: (r["axes_passed"], -r["a4_v8_distance"], r["language"]))
        model_aggregates[model] = {
            "family": m_val[0]["family"],
            "n_cells": len(m_val),
            "dev_v8_dist_mean": mean_dev_dist,
            "val_v8_dist_mean": mean_val_dist,
            "val_v8_dist_improved_vs_M03": bool(mean_val_dist < m03_mean_val_dist),
            "best_val_language": best_val["language"],
            "best_val_axes_passed": best_val["axes_passed"],
            "best_val_v8_distance": best_val["a4_v8_distance"],
            "mean_val_ordviol": sum(r["a3_OrdViol"] for r in m_val) / len(m_val),
            "mean_val_a1_mg_diff_pp": sum(r["a1_mg_diff_pp"] for r in m_val) / len(m_val),
            "mean_val_a1_enriched_diff_pp": sum(r["a1_top2_enriched_diff_pp"] for r in m_val) / len(m_val),
            "mean_val_a2_equiv_diff_pp": sum(r["a2_equiv_diff_pp"] for r in m_val) / len(m_val),
            "mean_val_a2_raw_b_diff_pp": sum(r["a2_raw_b_diff_pp"] for r in m_val) / len(m_val),
            "val_a1_pass_count": sum(1 for r in m_val if r["a1_passed"]),
            "val_a2_pass_count": sum(1 for r in m_val if r["a2_passed"]),
            "val_a3_pass_count": sum(1 for r in m_val if r["a3_passed"]),
            "val_a4_pass_count": sum(1 for r in m_val if r["a4_passed"]),
        }

    # Complete reproduction check (4/4 axes on Validation) — candidate families only (exclude baselines).
    candidate_val_rows = [
        r for r in val_rows if r["family"] in ("FamilyA_Compound", "FamilyB_Generator")
    ]
    complete_winners = [r for r in candidate_val_rows if r["axes_passed"] == 4]

    # Family A vs Family B comparison (H8.2 Decision Question 2).
    fam_a_best = max(
        [r for r in val_rows if r["family"] == "FamilyA_Compound"],
        key=lambda r: (r["axes_passed"], -r["a4_v8_distance"], r["model"], r["language"]),
    )
    fam_b_best = max(
        [r for r in val_rows if r["family"] == "FamilyB_Generator"],
        key=lambda r: (r["axes_passed"], -r["a4_v8_distance"], r["model"], r["language"]),
    )
    leader = max(
        [fam_a_best, fam_b_best],
        key=lambda r: (r["axes_passed"], -r["a4_v8_distance"]),
    )
    if fam_a_best["axes_passed"] == fam_b_best["axes_passed"] and abs(
        fam_a_best["a4_v8_distance"] - fam_b_best["a4_v8_distance"]
    ) < 1e-12:
        family_winner = "TIE"
    elif leader["axes_passed"] >= 2:
        family_winner = leader["family"]
    else:
        family_winner = "ABSTAIN_BELOW_2_AXES"

    verdict = "COMPLETE_MATCH_FOUND" if complete_winners else "H0_RETAINED"

    # 9. Write outputs deterministically.
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "metrics.csv"
    _write_csv(csv_path, rows)

    summary = _round_floats({
        "experiment": "Exp10_V8.2_compound_and_boundary",
        "protocol_sha256": PROTOCOL,
        "seed": SEED,
        "sources": {
            "zl3b_sha256": green_tx.PIN,
            "green_corpora_manifest_sha256": green_corpora.PIN,
        },
        "guard": guard.manifest(),
        "holdout_access": guard.log,
        "closed_loci_skipped": val_tx_counts["closed_loci"],
        "outside_loci_skipped": val_tx_counts["outside_loci"],
        "stage1_deferred_loci": dev_tx_counts["deferred_loci"],
        "stage2_deferred_loci": val_tx_counts["deferred_loci"],
        "dev_groups": len(dev_groups),
        "val_groups": len(val_groups),
        "dev_currier_b_lines": sum(1 for ln in dev_lines if ln["currier"] == "B"),
        "val_currier_b_lines": sum(1 for ln in val_lines if ln["currier"] == "B"),
        "frozen_tables": frozen_bundle,
        "frozen_tables_sha256": frozen_tables_sha256,
        "frozen_zl3b_boundary_classes": frozen_zl3b_boundary["classes"],
        "round7_reference": {
            "alxbouchard_mg_diff_pp": ROUND7_MG_REF_PP,
            "zl3b_dev_mg_diff_pp": real_dev["axis1"]["mg_diff_pp"],
            "zl3b_val_mg_diff_pp": real_val["axis1"]["mg_diff_pp"],
            "zl3b_dev_mg_cont_pct": real_dev["axis1"]["mg_cont_pct"],
            "zl3b_dev_mg_para_pct": real_dev["axis1"]["mg_para_pct"],
            "zl3b_val_mg_cont_pct": real_val["axis1"]["mg_cont_pct"],
            "zl3b_val_mg_para_pct": real_val["axis1"]["mg_para_pct"],
            "zl3b_dev_top2_enriched_diff_pp": real_dev["axis1"]["top2_enriched_diff_pp"],
            "zl3b_dev_top2_enriched_perm_p": real_dev["axis1"]["enriched_perm_p"],
            "zl3b_val_top2_enriched_diff_pp": real_val["axis1"]["top2_enriched_diff_pp"],
            "zl3b_val_top2_enriched_perm_p": real_val["axis1"]["enriched_perm_p"],
            "note": (
                "Sign convention cont_pct - para_pct matches H8.2; compare magnitude "
                "and direction directly against alxbouchard Round 7 (+16.26 pp)."
            ),
        },
        "real_zl3b": {
            "Development": real_dev,
            "Validation": real_val,
            "axis2_group_consistency_dev": real_group_dev,
            "axis2_group_consistency_val": real_group_val,
        },
        "m03_mean_val_v8_distance": m03_mean_val_dist,
        "model_aggregates": model_aggregates,
        "family_comparison": {
            "FamilyA_best": {
                "model": fam_a_best["model"],
                "language": fam_a_best["language"],
                "axes_passed": fam_a_best["axes_passed"],
                "val_v8_distance": fam_a_best["a4_v8_distance"],
            },
            "FamilyB_best": {
                "model": fam_b_best["model"],
                "language": fam_b_best["language"],
                "axes_passed": fam_b_best["axes_passed"],
                "val_v8_distance": fam_b_best["a4_v8_distance"],
            },
            "family_winner": family_winner,
        },
        "complete_winners_4_of_4": [
            {
                "family": r["family"],
                "model": r["model"],
                "language": r["language"],
                "val_v8_distance": r["a4_v8_distance"],
            }
            for r in complete_winners
        ],
        "verdict": verdict,
        "files": {"metrics.csv": _sha256_bytes(csv_path.read_bytes())},
    })

    summary_path = out_dir / "summary.json"
    summary_path.write_bytes(
        (json.dumps(summary, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf8")
    )
    print(f"Exp10 complete | verdict={verdict} | family_winner={family_winner} | "
          f"frozen={frozen_tables_sha256[:16]} | summary={_sha256_bytes(summary_path.read_bytes())[:16]}",
          flush=True)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    run_experiment(args.out)


if __name__ == "__main__":
    main()
