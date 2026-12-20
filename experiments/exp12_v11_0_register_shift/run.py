"""Exp12 (V11.0): Within-Currier-B Cross-Section Stem-Suffix Register Shift &
Out-of-Sample Validation Generalization Test.

Follows preregistered protocol hypotheses/H11.0-register-suffix-shift.md.
"""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation.holdout import HoldoutGuard
from voynich.morphology.register_shift import (
    CLASSIFIER_MODELS,
    FROZEN_STEMS,
    FROZEN_SUFFIXES,
    GREEN_LANGUAGES,
    N_PERM,
    SECTIONS,
    SEED,
    SUFFIX_CLASSES_11,
    TRACKS,
    aggregate_stem_suffix,
    build_folio_group_table,
    canonical_sha256,
    compare_strata_stem_shift,
    evaluate_classifier,
    evaluate_dev_logo,
    evaluate_hand_confound,
    evaluate_natural_language_benchmark,
    extract_currier_b_pages,
    fit_green_suffix_tables,
    fit_section_classifier,
    load_split_metadata,
)

OUT = ROOT / "results/v11_0_register_shift"
H11 = ROOT / "hypotheses/H11.0-register-suffix-shift.md"
PROTOCOL = "b9433156665dd358422ce88ef36f45c379cd8191f0574a37d17c01f5ed5bee65"
OMNIBUS_BONF_M = 4


def _sha256_bytes(raw):
    return sha256(raw).hexdigest()


def _round_floats(obj, ndigits=12):
    if isinstance(obj, float):
        return round(obj, ndigits)
    if isinstance(obj, dict):
        return {k: _round_floats(v, ndigits) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round_floats(x, ndigits) for x in obj]
    return obj


def _write_csv(path, rows):
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({
                k: ("" if v is None else (round(v, 12) if isinstance(v, float) else v))
                for k, v in row.items()
            })


def fit_and_freeze_development(raw_zl3b, guard, dev_prose):
    """Stage 1: decode ONLY Development bodies, fit all classifiers/tables, and freeze SHA-256.

    Validation (926 loci), Prospective Hold-out (1,126 loci), and f116v (1 locus)
    remain completely undecoded at byte level.
    """
    split_meta, groups_by_split = load_split_metadata()
    dev_pages, dev_tx_counts, dev_excluded = extract_currier_b_pages(
        raw_zl3b, guard, split_meta, allowed_splits=("Development",)
    )
    if (
        dev_tx_counts["deferred_loci"] != 926
        or dev_tx_counts["closed_loci"] != 1126
        or dev_tx_counts["outside_loci"] != 1
    ):
        raise ValueError(f"Stage-1 Development count mismatch: {dev_tx_counts}")

    classifiers = {}
    dev_section_agg = {}
    for trk in TRACKS:
        classifiers[trk] = fit_section_classifier(dev_pages, trk)
        dev_section_agg[trk] = {
            sec: aggregate_stem_suffix(
                [pg for pg in dev_pages if pg["section"] == sec and pg["tracks"][trk]["n_tokens"] >= 1],
                trk,
            )
            for sec in SECTIONS
        }

    frozen_green = fit_green_suffix_tables(dev_prose)

    frozen_bundle = {
        "frozen_stems": list(FROZEN_STEMS),
        "frozen_suffixes": list(FROZEN_SUFFIXES),
        "classifier_P_only_sha256": classifiers["P_only"]["sha256"],
        "classifier_P_plus_L_sha256": classifiers["P_plus_L"]["sha256"],
        "dev_section_agg_P_only_sha256": canonical_sha256(dev_section_agg["P_only"]),
        "dev_section_agg_P_plus_L_sha256": canonical_sha256(dev_section_agg["P_plus_L"]),
        "green_suffix_tables_sha256": frozen_green["sha256"],
    }
    frozen_tables_sha256 = canonical_sha256(frozen_bundle)

    return {
        "split_meta": split_meta,
        "groups_by_split": groups_by_split,
        "dev_pages": dev_pages,
        "dev_tx_counts": dev_tx_counts,
        "dev_excluded": dev_excluded,
        "classifiers": classifiers,
        "dev_section_agg": dev_section_agg,
        "frozen_green": frozen_green,
        "frozen_bundle": frozen_bundle,
        "frozen_tables_sha256": frozen_tables_sha256,
    }


def _evaluate_track(dev_pages, val_pages, classifiers, dev_prose, val_prose, frozen_green, trk):
    # --- Test 1: Out-of-sample Dev -> Val classification + Dev LOGO ---
    val_clf = {
        mode: evaluate_classifier(
            val_pages, classifiers[trk], trk, mode, seed=SEED, n_perm=N_PERM
        )
        for mode in CLASSIFIER_MODELS
    }
    dev_logo = evaluate_dev_logo(dev_pages, trk)

    # --- Test 2: Same-stem suffix shift & Scribe/Hand confound control ---
    dev_by_sec = {
        s: [pg for pg in dev_pages if pg["section"] == s and pg["tracks"][trk]["n_tokens"] >= 1]
        for s in SECTIONS
    }
    val_by_sec = {
        s: [pg for pg in val_pages if pg["section"] == s and pg["tracks"][trk]["n_tokens"] >= 1]
        for s in SECTIONS
    }

    shift_comparisons = {}
    if val_by_sec["Herbal"] and val_by_sec["Pharma-Recipes"]:
        shift_comparisons["Val_Herbal_vs_Val_Pharma"] = compare_strata_stem_shift(
            val_by_sec["Herbal"],
            val_by_sec["Pharma-Recipes"],
            trk,
            "Val_Herbal_vs_Val_Pharma",
            seed=SEED,
            n_perm=N_PERM,
        )
    if dev_by_sec["Biological"] and val_by_sec["Pharma-Recipes"]:
        shift_comparisons["Dev_Bio_vs_Val_Pharma"] = compare_strata_stem_shift(
            dev_by_sec["Biological"],
            val_by_sec["Pharma-Recipes"],
            trk,
            "Dev_Bio_vs_Val_Pharma",
            seed=SEED,
            n_perm=N_PERM,
        )
    if dev_by_sec["Biological"] and val_by_sec["Herbal"]:
        shift_comparisons["Dev_Bio_vs_Val_Herbal"] = compare_strata_stem_shift(
            dev_by_sec["Biological"],
            val_by_sec["Herbal"],
            trk,
            "Dev_Bio_vs_Val_Herbal",
            seed=SEED,
            n_perm=N_PERM,
        )
    if dev_by_sec["Biological"] and dev_by_sec["Pharma-Recipes"]:
        shift_comparisons["Dev_Bio_vs_Dev_Pharma"] = compare_strata_stem_shift(
            dev_by_sec["Biological"],
            dev_by_sec["Pharma-Recipes"],
            trk,
            "Dev_Bio_vs_Dev_Pharma",
            seed=SEED,
            n_perm=N_PERM,
        )
    if dev_by_sec["Herbal"] and dev_by_sec["Pharma-Recipes"]:
        shift_comparisons["Dev_Herbal_vs_Dev_Pharma"] = compare_strata_stem_shift(
            dev_by_sec["Herbal"],
            dev_by_sec["Pharma-Recipes"],
            trk,
            "Dev_Herbal_vs_Dev_Pharma",
            seed=SEED,
            n_perm=N_PERM,
        )
    if dev_by_sec["Biological"] and dev_by_sec["Herbal"]:
        shift_comparisons["Dev_Bio_vs_Dev_Herbal"] = compare_strata_stem_shift(
            dev_by_sec["Biological"],
            dev_by_sec["Herbal"],
            trk,
            "Dev_Bio_vs_Dev_Herbal",
            seed=SEED,
            n_perm=N_PERM,
        )

    for cmp_res in shift_comparisons.values():
        cmp_res["page_perm_p_bonf4"] = {
            k: min(1.0, OMNIBUS_BONF_M * p) for k, p in cmp_res["page_perm_p"].items()
        }

    folio_group_table = build_folio_group_table(dev_pages + val_pages, trk)
    hand_confound = evaluate_hand_confound(dev_pages, val_pages, trk, seed=SEED, n_perm=N_PERM)

    # --- Test 3: Natural-language suffix drift benchmark ---
    nl_benchmark = evaluate_natural_language_benchmark(
        dev_prose, val_prose, frozen_green, dev_pages, val_pages, track=trk
    )

    return {
        "test1_classification": {
            "validation": val_clf,
            "development_logo": dev_logo,
        },
        "test2_stem_shift": {
            "comparisons": shift_comparisons,
            "folio_group_table": folio_group_table,
            "hand_confound": hand_confound,
        },
        "test3_natural_language_benchmark": nl_benchmark,
    }


def _apply_h11_decisions(primary_res):
    """Apply exact preregistered H11.0 Section 3 thresholds on P_only."""
    t1_val = primary_res["test1_classification"]["validation"]
    comb = t1_val["combined_nb"]
    suf = t1_val["suffix_nb"]

    # Decision Question 1 (Test 1)
    if comb["n_pages"] < 5 or len(comb["present_sections"]) < 2:
        dq1 = "ABSTAIN_TEST1"
    elif (
        comb["metrics"]["accuracy"] >= 0.70
        and comb["metrics"]["macro_f1_present"] >= 0.60
        and comb["perm_page"]["p_acc"] <= 0.01
        and comb["perm_page"]["p_f1"] <= 0.01
        and suf["perm_page"]["p_f1"] <= 0.05
    ):
        dq1 = "PASS_TEST1"
    else:
        dq1 = "REJECT_TEST1"

    # Decision Question 2 (Test 2)
    cmps = primary_res["test2_stem_shift"]["comparisons"]
    hand_c = primary_res["test2_stem_shift"]["hand_confound"]
    val_hp = cmps.get("Val_Herbal_vs_Val_Pharma")
    bio_vp = cmps.get("Dev_Bio_vs_Val_Pharma")

    if (
        len(comb["present_sections"]) < 2
        or val_hp is None
        or bio_vp is None
        or val_hp["stratum_A"]["n_stem_suffix"] < 30
        or val_hp["stratum_B"]["n_stem_suffix"] < 30
    ):
        dq2 = "ABSTAIN_TEST2"
        dq2_flags = {}
    else:
        bio_vp_core = bool(
            bio_vp["delta_mh"]["edy_vs_eey"] >= 0.10
            and bio_vp["page_perm_p_bonf4"]["edy_vs_eey"] <= 0.05
            and bio_vp["positive_stems_edy_eey"] >= 4
            and len(bio_vp["bh_sig_stems_edy_eey_q05"]) >= 2
        )
        bio_vp_group_pass = bool(
            bio_vp["group_perm"] is not None and bio_vp["group_perm"]["group_pass_edy_eey"]
        )
        cond_i = bool(bio_vp_core and bio_vp_group_pass)
        cond_ii = bool(
            (
                val_hp["delta_mh"]["edy_vs_eey"] > 0.0
                and val_hp["page_perm_p"]["edy_vs_eey"] <= 0.05
            )
            or (
                val_hp["delta_mh"]["eey10_B_minus_A"] >= 0.05
                and val_hp["page_perm_p"]["eey10_B_minus_A"] <= 0.05
            )
        )
        cond_iii = bool(hand_c["condition_iii_val_within_hand_pass"])
        dq2_flags = {
            "bio_vs_val_pharma_core_pass": bio_vp_core,
            "bio_vs_val_pharma_group_pass": bio_vp_group_pass,
            "condition_i_pass": cond_i,
            "condition_ii_val_internal_pass": cond_ii,
            "condition_iii_within_hand_pass": cond_iii,
        }
        if cond_i and cond_ii and cond_iii:
            dq2 = "PASS_TEST2_CLEAN"
        elif bio_vp_core and cond_ii and (not cond_iii or not bio_vp_group_pass):
            dq2 = "PARTIAL_HAND_CONFOUNDED"
        else:
            dq2 = "REJECT_TEST2"

    # Decision Question 3 (Test 3 & Overall Verdict)
    dq3 = primary_res["test3_natural_language_benchmark"]["benchmark_label"]
    if dq1 == "ABSTAIN_TEST1" or dq2 == "ABSTAIN_TEST2":
        verdict = "ABSTAIN_INSUFFICIENT_VAL_SECTIONS"
    elif dq1 == "PASS_TEST1" and dq2 == "PASS_TEST2_CLEAN" and dq3 == "EXCEEDS_MONO_REGISTER_DRIFT":
        verdict = "H11_CONFIRMED_PURE_REGISTER_SHIFT"
    elif dq1 == "PASS_TEST1" and dq2 == "PARTIAL_HAND_CONFOUNDED":
        verdict = "H11_PARTIAL_SECTION_GENERALIZES_HAND_CONFOUNDED"
    else:
        verdict = "H0_RETAINED"

    return {
        "decision_question_1_test1": dq1,
        "decision_question_2_test2": dq2,
        "decision_question_2_flags": dq2_flags,
        "decision_question_3_test3_benchmark": dq3,
        "verdict": verdict,
    }


def _build_metrics_rows(results_by_track):
    rows = []
    for trk in TRACKS:
        res = results_by_track[trk]
        # Test 1 rows
        for mode in CLASSIFIER_MODELS:
            v = res["test1_classification"]["validation"][mode]
            m = v["metrics"]
            rows.append({
                "test": "Test1_Classification",
                "track": trk,
                "scope": "Validation_DevToVal",
                "item": mode,
                "n_units": v["n_pages"],
                "stat_name": "accuracy",
                "stat_value": m["accuracy"],
                "secondary_name": "macro_f1_present",
                "secondary_value": m["macro_f1_present"],
                "p_value": v["perm_page"]["p_f1"] if v["perm_page"] else None,
                "p_adjusted": None,
                "notes": (
                    f"groups={v['n_groups']};active_f1={round(m['macro_f1_active'], 6)}"
                    + (f";p_acc={round(v['perm_page']['p_acc'], 6)}" if v["perm_page"] else "")
                ),
            })
            d = res["test1_classification"]["development_logo"][mode]["4class_supported_12_groups"]
            rows.append({
                "test": "Test1_Classification",
                "track": trk,
                "scope": "Development_LOGO_12grp",
                "item": mode,
                "n_units": d["n_pages"],
                "stat_name": "accuracy",
                "stat_value": d["accuracy"],
                "secondary_name": "macro_f1_present",
                "secondary_value": d["macro_f1_present"],
                "p_value": None,
                "p_adjusted": None,
                "notes": "leave_one_group_out",
            })

        # Test 2 omnibus rows & per-stem rows (primary comparisons)
        for cmp_key, cmp_res in res["test2_stem_shift"]["comparisons"].items():
            gp = cmp_res["group_perm"]
            gp_note = (
                f"comb={gp['n_combinations']};group_pass={gp['group_pass_edy_eey']}"
                if gp is not None
                else "same_group_or_na"
            )
            rows.append({
                "test": "Test2_StemShift_Omnibus",
                "track": trk,
                "scope": cmp_key,
                "item": "Delta_MH_edy_vs_eey",
                "n_units": cmp_res["stratum_A"]["n_pages"] + cmp_res["stratum_B"]["n_pages"],
                "stat_name": "delta_mh_edy_eey",
                "stat_value": cmp_res["delta_mh"]["edy_vs_eey"],
                "secondary_name": "delta_mh_eey10_B_minus_A",
                "secondary_value": cmp_res["delta_mh"]["eey10_B_minus_A"],
                "p_value": cmp_res["page_perm_p"]["edy_vs_eey"],
                "p_adjusted": cmp_res["page_perm_p_bonf4"]["edy_vs_eey"],
                "notes": f"pos_stems={cmp_res['positive_stems_edy_eey']};bh_sig={len(cmp_res['bh_sig_stems_edy_eey_q05'])};{gp_note}",
            })
            if trk == "P_only" and cmp_key in ("Dev_Bio_vs_Val_Pharma", "Val_Herbal_vs_Val_Pharma"):
                for st in FROZEN_STEMS:
                    ps = cmp_res["per_stem"][st]
                    rows.append({
                        "test": "Test2_PerStem",
                        "track": trk,
                        "scope": cmp_key,
                        "item": f"{st}-",
                        "n_units": ps["A_n_edy_eey"] + ps["B_n_edy_eey"],
                        "stat_name": "diff_edy_vs_eey",
                        "stat_value": ps["diff_edy_vs_eey"],
                        "secondary_name": "diff_eey10_B_minus_A",
                        "secondary_value": ps["diff_eey10_B_minus_A"],
                        "p_value": ps["p_page_edy_eey"],
                        "p_adjusted": ps["q_bh_edy_eey"],
                        "notes": f"A={ps['A_edy']}/{ps['A_n_edy_eey']};B={ps['B_edy']}/{ps['B_n_edy_eey']};elig={ps['eligible_edy_eey_ge5']}",
                    })

        # Test 2.3 within-hand rows & folio-group rows (on P_only)
        if trk == "P_only":
            for wh in (
                res["test2_stem_shift"]["hand_confound"]["within_hand_comparisons_dev"]
                + res["test2_stem_shift"]["hand_confound"]["within_hand_comparisons_val"]
            ):
                rows.append({
                    "test": "Test2_WithinHand",
                    "track": trk,
                    "scope": wh["scope"],
                    "item": f"H={wh['hand']}:{wh['section_A']}_vs_{wh['section_B']}",
                    "n_units": wh["stratum_A"]["n_pages"] + wh["stratum_B"]["n_pages"],
                    "stat_name": "delta_mh_edy_eey",
                    "stat_value": wh["delta_mh"]["edy_vs_eey"],
                    "secondary_name": "delta_mh_edy10_A_minus_B",
                    "secondary_value": wh["delta_mh"]["edy10_A_minus_B"],
                    "p_value": wh["page_perm_p"]["edy_vs_eey"],
                    "p_adjusted": None,
                    "notes": f"jsd10={round(wh['jsd_10_bits'], 6)};p_edy10={round(wh['page_perm_p']['edy10_A_minus_B'], 6)}",
                })
            for fg in res["test2_stem_shift"]["folio_group_table"]:
                rows.append({
                    "test": "Test2_FolioGroup",
                    "track": trk,
                    "scope": fg["split"],
                    "item": f"Q{fg['quire']}:{fg['group']}:{fg['section']}:H{fg['hands']}",
                    "n_units": fg["n_tokens"],
                    "stat_name": "p_edy_vs_eey_raw",
                    "stat_value": fg["p_edy_vs_eey_raw"],
                    "secondary_name": "eey_per_1k",
                    "secondary_value": fg["eey_per_1k"],
                    "p_value": None,
                    "p_adjusted": None,
                    "notes": f"edy_1k={round(fg['edy_per_1k'], 2)};dy_1k={round(fg['dy_per_1k'], 2)};ky_1k={round(fg['ky_per_1k'], 2)}",
                })

        # Test 3 rows (on P_only)
        if trk == "P_only":
            nl = res["test3_natural_language_benchmark"]
            for lang in GREEN_LANGUAGES:
                ld = nl["green_languages"][lang]
                rows.append({
                    "test": "Test3_NaturalLanguage_JSD",
                    "track": trk,
                    "scope": "GREEN_1000w_Consecutive",
                    "item": lang,
                    "n_units": 5000,
                    "stat_name": "jsd10_bits_mean",
                    "stat_value": ld["consec_1000w_mean_jsd10_bits"],
                    "secondary_name": "l1_10_mean",
                    "secondary_value": ld["consec_1000w_mean_l1_10"],
                    "p_value": None,
                    "p_adjusted": None,
                    "notes": f"max_jsd10={round(ld['consec_1000w_max_jsd10_bits'], 6)};300w_jsd10={round(ld['consec_300w_mean_jsd10_bits'], 6)}",
                })
            for pk, pv in sorted(nl["voynich_between_section_pairs"].items()):
                if pv is None:
                    continue
                rows.append({
                    "test": "Test3_Voynich_JSD",
                    "track": trk,
                    "scope": "Voynich_CurrierB",
                    "item": pk,
                    "n_units": pv["n_tokens_A"] + pv["n_tokens_B"],
                    "stat_name": "jsd10_bits",
                    "stat_value": pv["jsd10_bits"],
                    "secondary_name": "l1_10",
                    "secondary_value": pv["l1_10"],
                    "p_value": None,
                    "p_adjusted": None,
                    "notes": f"jsd11={round(pv['jsd11_bits'], 6)};l1_11={round(pv['l1_11'], 6)}",
                })
    return rows


def run_experiment(out_dir=OUT, *, val_words_override=None):
    # 1. Verify preregistered H11.0 protocol hash before anything else.
    proto_digest = _sha256_bytes(H11.read_bytes().replace(b"\r\n", b"\n"))
    if proto_digest != PROTOCOL:
        raise ValueError(f"H11.0 protocol drift: {proto_digest} != {PROTOCOL}")

    # 2. Load raw ZL3b bytes and GREEN prose corpora (4,000 Dev / 1,000 Val per language).
    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())
    corpora = green_corpora.load()
    dev_prose = {lang: corpora[lang][:4000] for lang in GREEN_LANGUAGES}
    val_prose = {lang: corpora[lang][4000:] for lang in GREEN_LANGUAGES}
    if val_words_override is not None:
        val_prose = val_words_override

    # 3. Stage 1: Decode ONLY Development bodies, fit all classifiers/tables, and FREEZE SHA-256.
    stage1 = fit_and_freeze_development(raw_zl3b, guard, dev_prose)
    split_meta = stage1["split_meta"]
    dev_pages = stage1["dev_pages"]
    dev_tx_counts = stage1["dev_tx_counts"]
    dev_excluded = stage1["dev_excluded"]
    classifiers = stage1["classifiers"]
    dev_section_agg = stage1["dev_section_agg"]
    frozen_green = stage1["frozen_green"]
    frozen_bundle = stage1["frozen_bundle"]
    frozen_tables_sha256 = stage1["frozen_tables_sha256"]

    # 4. Stage 2 (strictly AFTER Stage-1 freezing): decode ONLY Validation bodies.
    val_pages, val_tx_counts, val_excluded = extract_currier_b_pages(
        raw_zl3b, guard, split_meta, allowed_splits=("Validation",)
    )
    if (
        val_tx_counts["deferred_loci"] != 3332
        or val_tx_counts["closed_loci"] != 1126
        or val_tx_counts["outside_loci"] != 1
        or guard.log
    ):
        raise ValueError(f"Stage-2 Validation guard mismatch: {val_tx_counts}")

    # 5. Evaluate all 3 tests on primary P_only and secondary P_plus_L tracks.
    results_by_track = {}
    for trk in TRACKS:
        results_by_track[trk] = _evaluate_track(
            dev_pages, val_pages, classifiers, dev_prose, val_prose, frozen_green, trk
        )

    decisions = _apply_h11_decisions(results_by_track["P_only"])
    decisions_p_plus_l = _apply_h11_decisions(results_by_track["P_plus_L"])

    # 6. Write CSV and summary JSON deterministically.
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "metrics.csv"
    rows = _build_metrics_rows(results_by_track)
    _write_csv(csv_path, rows)

    val_section_agg = {
        trk: {
            sec: aggregate_stem_suffix(
                [pg for pg in val_pages if pg["section"] == sec and pg["tracks"][trk]["n_tokens"] >= 1],
                trk,
            )
            for sec in SECTIONS
        }
        for trk in TRACKS
    }

    summary = _round_floats({
        "experiment": "Exp12_V11.0_register_suffix_shift",
        "protocol_sha256": PROTOCOL,
        "seed": SEED,
        "n_permutations": N_PERM,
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
        "currier_b_corpus_overview": {
            "development_b_pages": len(dev_pages),
            "validation_b_pages": len(val_pages),
            "development_excluded_non_b": dev_excluded,
            "validation_excluded_non_b": val_excluded,
            "development_by_section_P_only": dev_section_agg["P_only"],
            "validation_by_section_P_only": val_section_agg["P_only"],
        },
        "frozen_inventories": {
            "stems": list(FROZEN_STEMS),
            "suffixes_10": list(FROZEN_SUFFIXES),
            "suffix_classes_11": list(SUFFIX_CLASSES_11),
            "vocab_size_P_only": classifiers["P_only"]["vocab_size"],
            "vocab_size_P_plus_L": classifiers["P_plus_L"]["vocab_size"],
            "green_top10_2char": frozen_green["raw_top10_2char"],
        },
        "frozen_tables": frozen_bundle,
        "frozen_tables_sha256": frozen_tables_sha256,
        "primary_P_only": results_by_track["P_only"],
        "secondary_P_plus_L": results_by_track["P_plus_L"],
        "decisions": decisions,
        "decisions_secondary_P_plus_L": decisions_p_plus_l,
        "verdict": decisions["verdict"],
        "files": {"metrics.csv": _sha256_bytes(csv_path.read_bytes())},
    })

    summary_path = out_dir / "summary.json"
    summary_path.write_bytes(
        (json.dumps(summary, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf8")
    )
    print(
        f"Exp12 complete | verdict={decisions['verdict']} | "
        f"DQ1={decisions['decision_question_1_test1']} | "
        f"DQ2={decisions['decision_question_2_test2']} | "
        f"DQ3={decisions['decision_question_3_test3_benchmark']} | "
        f"frozen={frozen_tables_sha256[:16]} | "
        f"summary={_sha256_bytes(summary_path.read_bytes())[:16]}",
        flush=True,
    )
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    run_experiment(args.out)


if __name__ == "__main__":
    main()
