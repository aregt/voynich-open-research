"""Exp14 (V12.0): Unsupervised Orthographic Resegmentation & V/C Polarity-Constrained
Cross-Language Alignment on ZL3b Paragraph Text.

Strictly follows preregistered protocol hypotheses/H12.0-resegment-polarity.md.
Two-stage byte-level isolation: Stage 1 decodes ONLY Development loci and freezes
all resegmentation rules and character mappings via SHA-256 before Stage 2 decodes
Validation loci. Prospective Hold-out (1,126 loci) and f116v (1 locus) remain at 0
decoded accesses.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

# Avoid nested BLAS parallelism in independent fit workers.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import numpy as np

from experiments.exp05_v6_2_cross_language.run import PANELS_SHA
from experiments.exp08_v8_1_mapping.run import ALL, LANGS, models
from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.encodings.dr005_mechanisms import bh_fdr
from voynich.evaluation.holdout import HoldoutGuard
from voynich.mapping import optimizer as opt
from voynich.mapping import polarity_optimizer as popt
from voynich.transcription import ivtff

OUT = ROOT / "results/v12_0_resegment_polarity"
H12 = ROOT / "hypotheses/H12.0-resegment-polarity.md"
PROTOCOL = "e7a466f197fbec566f4487450c46f08b609655aa8c674cceef4585219096460b"
SEED = popt.SEED

# Five preregistered model configurations: (model_name, reseg_key, polarity_bool)
MODEL_CONFIGS = (
    ("M0_raw_free", "R0_raw", False),
    ("M1_R1_free", "R1_merge", False),
    ("M1_R2_free", "R2_merge_split_qo", False),
    ("M2_R1_polarity", "R1_merge", True),
    ("M2_R2_polarity", "R2_merge_split_qo", True),
)

HAND2_FOCUS_WORDS = (
    "chdy", "chedy", "shdy", "shedy", "qokedy",
    "qokeedy", "oldy", "daldy", "okar", "olkar",
)
TURKIC_URALIC = frozenset({"tur", "oui", "cum", "hun", "fin"})
ROMANCE_LATIN = frozenset({"lat", "ita"})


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


def _write_csv_lf(path, rows):
    fieldnames = list(rows[0].keys())
    lines = []
    # Build CSV in memory and write canonical LF UTF-8 bytes.
    import io
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 12) if isinstance(v, float) else v for k, v in row.items()})
    Path(path).write_bytes(buf.getvalue().encode("utf-8"))


def extract_zl3b_p_lines(raw_bytes, guard, *, allowed_splits):
    """Parse ZL3b through HoldoutGuard with zero Hold-out decoding; return P-layer lines + counts."""
    pages, loci, counts = ivtff.parse(raw_bytes, guard, allowed_splits=allowed_splits)
    if (
        counts["closed_loci"] != 1126
        or counts["outside_loci"] != 1
        or len(guard.holdout_groups) != 11
        or guard.log
    ):
        raise ValueError(f"ZL3b guard/scope mismatch: {dict(counts)}, holdout={len(guard.holdout_groups)}")

    all_groups = sorted({guard.groups[r.page] for r in loci})
    p_lines = []
    for r in loci:
        if r.layer != "P":
            continue
        proj = ivtff.project(r.body, counts)
        if not proj:
            continue
        p_lines.append({
            "page": r.page,
            "group": guard.groups[r.page],
            "split": guard.status[r.page],
            "currier": r.meta.currier,
            "hand": r.meta.hand,
            "layer": r.layer,
            "is_para_end": ("<$>" in r.body),
            "words": ["".join(tok) for tok in proj],
        })
    return p_lines, counts, all_groups


def build_representations(p_lines, frozen_rules):
    """Build R0_raw, R1_merge, and R2_merge_split_qo from P-layer lines."""
    r0 = p_lines
    r1, n_merges = popt.apply_r1_merge(r0, frozen_rules)
    r2, n_splits = popt.apply_r2_split_qo(r1)
    return {
        "R0_raw": r0,
        "R1_merge": r1,
        "R2_merge_split_qo": r2,
    }, {"merges": n_merges, "qo_splits": n_splits}


# Worker globals contain ONLY data belonging to the active stage.
_W = None


def _init_worker(atomic_by_rep, alphabet, specs, seed, restarts, steps):
    global _W
    mods = {k: opt.Model(alphabet, c, r) for k, (c, r, b) in specs.items()}
    second = {k: opt.Model(alphabet, c, b) for k, (c, r, b) in specs.items() if b is not None}
    _W = (atomic_by_rep, alphabet, mods, second, seed, restarts, steps)


def _fit_job(job):
    model_name, rep_key, polarity, draw = job
    atomic_by_rep, alphabet, mods, second, seed, restarts, steps = _W
    words = atomic_by_rep[rep_key]
    if draw:
        if polarity:
            words = popt.shuffled_polarity(words, model_name, draw, "Development", seed=seed)
        else:
            words = popt.shuffled_free(words, model_name, draw, "Development", seed=seed)
    slot_list = opt.slots(words, "F1")
    prepared = opt.Prepared(words, slot_list)
    result = {}
    for (track, lang), model in sorted(mods.items()):
        key = f"{model_name}|{draw:03d}|{track}|{lang}"
        learned = popt.fit_constrained(
            prepared,
            model,
            model_name,
            draw,
            polarity=polarity,
            seed=seed,
            restarts=restarts,
            steps=steps,
        )
        b = (
            prepared.evaluate(np.array(learned["values"], dtype=np.int32), second[track, lang])
            if (track, lang) in second
            else None
        )
        learned.update(
            model=model_name,
            rep=rep_key,
            draw=draw,
            track=track,
            language=lang,
            B_D=None if b is None else {"x": b["x"], "y": b["y"]},
        )
        result[key] = learned
    return result


def _score_job(item):
    (model_name, rep_key, polarity, draw), fitted_group = item
    atomic_by_rep, alphabet, mods, second, seed, _, _ = _W
    words = atomic_by_rep[rep_key]
    if draw:
        if polarity:
            words = popt.shuffled_polarity(words, model_name, draw, "Validation", seed=seed)
        else:
            words = popt.shuffled_free(words, model_name, draw, "Validation", seed=seed)
    profile = next(iter(fitted_group.values()))
    slots_tuples = [tuple(s) for s in profile["slots"]]
    prepared = opt.Prepared(words, slots_tuples)
    result = {}
    for key, learned in sorted(fitted_group.items()):
        k = (learned["track"], learned["language"])
        v = np.array(learned["values"], dtype=np.int32)
        m = prepared.evaluate(v, mods[k])
        b = prepared.evaluate(v, second[k]) if k in second else None
        result[key] = {
            "V": m,
            "B_V": None if b is None else {"x": b["x"], "y": b["y"]},
        }
    return result


def _run_phase(fn, jobs, init_args, workers, label):
    result = {}
    if workers == 1:
        _init_worker(*init_args)
        for i, job in enumerate(jobs, 1):
            part = fn(job)
            result.update(part)
            if i % 100 == 0 or i == len(jobs):
                print(f"{label}: {i}/{len(jobs)}", flush=True)
    else:
        with ProcessPoolExecutor(
            max_workers=workers, initializer=_init_worker, initargs=init_args
        ) as pool:
            for i, part in enumerate(pool.map(fn, jobs, chunksize=4), 1):
                result.update(part)
                if i % 100 == 0 or i == len(jobs):
                    print(f"{label}: {i}/{len(jobs)}", flush=True)
    return result


def fit_and_freeze_development(
    raw_zl3b,
    guard,
    alphabet,
    specs,
    *,
    n_null=popt.N_NULL,
    restarts=popt.RESTARTS,
    steps=popt.STEPS,
    workers=20,
    seed=SEED,
):
    """Stage 1: decode ONLY Development loci, learn resegmentation rules + all mappings,
    and freeze canonical SHA-256 before any Validation byte is decoded.
    """
    dev_p_lines, dev_tx_counts, dev_groups = extract_zl3b_p_lines(
        raw_zl3b, guard, allowed_splits=("Development",)
    )
    if len(dev_groups) != 31:
        raise ValueError(f"Unexpected Development physical groups: {len(dev_groups)}")

    frozen_rules = popt.fit_reseg_rules(dev_p_lines)
    dev_reps, dev_ops = build_representations(dev_p_lines, frozen_rules)
    dev_atomic = {
        rep_key: [popt.tokenize_atomic(w) for ln in lines for w in ln["words"] if w]
        for rep_key, lines in dev_reps.items()
    }

    jobs = [
        (m_name, rep_key, pol, draw)
        for m_name, rep_key, pol in MODEL_CONFIGS
        for draw in range(n_null + 1)
    ]
    fitted = _run_phase(
        _fit_job,
        jobs,
        (dev_atomic, alphabet, specs, seed, restarts, steps),
        workers,
        "Development",
    )

    expected_evals = restarts * (steps + 1)
    if any(f["evaluations"] != expected_evals for f in fitted.values()):
        raise ValueError("Optimizer evaluation budget drift")

    # Canonical freeze of rules + all learned mappings/values.
    freeze_payload = {
        "reseg_rules_sha256": frozen_rules["sha256"],
        "fits": {
            k: {
                "slots": f["slots"],
                "values": f["values"],
                "mapping": f["mapping"],
                "polarity": f["polarity"],
                "D_utility": round(f["D"]["utility"], 12),
            }
            for k, f in sorted(fitted.items())
        },
    }
    freeze_sha256 = popt.canonical_sha256(freeze_payload)

    return {
        "dev_p_lines": dev_p_lines,
        "dev_tx_counts": dev_tx_counts,
        "dev_groups": dev_groups,
        "frozen_rules": frozen_rules,
        "dev_reps": dev_reps,
        "dev_ops": dev_ops,
        "jobs": jobs,
        "fitted": fitted,
        "freeze_sha256": freeze_sha256,
    }


def run_experiment(
    out_dir=OUT,
    *,
    workers=20,
    n_null=popt.N_NULL,
    restarts=popt.RESTARTS,
    steps=popt.STEPS,
):
    # 1. Verify H12.0 protocol hash before anything else.
    proto_digest = _sha256_bytes(H12.read_bytes().replace(b"\r\n", b"\n"))
    if proto_digest != PROTOCOL:
        raise ValueError(f"H12.0 protocol drift: {proto_digest} != {PROTOCOL}")

    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())
    alphabet, specs = models()

    # 2. Stage 1: Decode ONLY Development bodies, fit rules & all mappings, and FREEZE.
    stage1 = fit_and_freeze_development(
        raw_zl3b,
        guard,
        alphabet,
        specs,
        n_null=n_null,
        restarts=restarts,
        steps=steps,
        workers=workers,
        seed=SEED,
    )
    frozen_rules = stage1["frozen_rules"]
    dev_reps = stage1["dev_reps"]
    dev_tx_counts = stage1["dev_tx_counts"]
    fitted = stage1["fitted"]
    freeze_sha256 = stage1["freeze_sha256"]
    print(f"Stage 1 frozen: {freeze_sha256}", flush=True)

    # 3. Stage 2 (strictly AFTER freezing): Decode ONLY Validation bodies.
    val_p_lines, val_tx_counts, val_groups = extract_zl3b_p_lines(
        raw_zl3b, guard, allowed_splits=("Validation",)
    )
    if len(val_groups) != 10:
        raise ValueError(f"Unexpected Validation physical groups: {len(val_groups)}")
    if (
        dev_tx_counts["closed_loci"] != 1126
        or val_tx_counts["closed_loci"] != 1126
        or dev_tx_counts["outside_loci"] != 1
        or val_tx_counts["outside_loci"] != 1
    ):
        raise ValueError("Two-stage guard count mismatch")

    val_reps, val_ops = build_representations(val_p_lines, frozen_rules)

    # 4. Part 1: Structural Resegmentation Metrics (Dev & Val, 199 permutations).
    part1 = {"Development": {}, "Validation": {}}
    for split_name, reps in (("Development", dev_reps), ("Validation", val_reps)):
        for rep_key in ("R0_raw", "R1_merge", "R2_merge_split_qo"):
            part1[split_name][rep_key] = popt.structural_metrics(
                reps[rep_key],
                f"part1/{split_name}/{rep_key}",
                seed=SEED,
                draws=popt.PERM_DRAWS,
            )
        base_delta = part1[split_name]["R0_raw"]["Delta_I_edge_bits"]
        for rep_key in ("R0_raw", "R1_merge", "R2_merge_split_qo"):
            d_val = part1[split_name][rep_key]["Delta_I_edge_bits"]
            red_pct = (
                100.0 * (base_delta - d_val) / base_delta
                if base_delta > 0.0
                else 0.0
            )
            part1[split_name][rep_key]["delta_i_edge_reduction_pct"] = red_pct

    val_r0_delta = part1["Validation"]["R0_raw"]["Delta_I_edge_bits"]
    val_r1_red = part1["Validation"]["R1_merge"]["delta_i_edge_reduction_pct"]
    val_r2_red = part1["Validation"]["R2_merge_split_qo"]["delta_i_edge_reduction_pct"]
    s1_pass = bool(val_r0_delta > 0.0 and (val_r1_red >= 35.0 or val_r2_red >= 35.0))
    s1_verdict = "S1_PASS" if s1_pass else "S1_FAIL"

    # 5. Part 2: Score frozen Development mappings on Validation.
    val_atomic = {
        rep_key: [popt.tokenize_atomic(w) for ln in lines for w in ln["words"] if w]
        for rep_key, lines in val_reps.items()
    }
    grouped = defaultdict(dict)
    for key, f in fitted.items():
        m_name, rep_key = f["model"], f["rep"]
        pol = f["polarity"]
        grouped[(m_name, rep_key, pol, f["draw"])][key] = f

    score_items = [(job, grouped[job]) for job in stage1["jobs"]]
    scored = _run_phase(
        _score_job,
        score_items,
        (val_atomic, alphabet, specs, SEED, restarts, steps),
        workers,
        "Validation",
    )

    # Assemble Part 2 alignment results + BH-FDR per (model, track) family.
    alignment_cells = []
    baseline_val = {}
    for (track, lang) in sorted(specs.keys()):
        k0 = f"M0_raw_free|000|{track}|{lang}"
        baseline_val[(track, lang)] = scored[k0]["V"]

    for m_name, rep_key, pol in MODEL_CONFIGS:
        for track in ("prose", "dictionary"):
            langs = sorted(LANGS) if track == "prose" else list(ALL)
            family_rows = []
            raw_ps = []
            for lang in langs:
                real_key = f"{m_name}|000|{track}|{lang}"
                real_f = fitted[real_key]
                real_s = scored[real_key]
                null_utils = [
                    scored[f"{m_name}|{d:03d}|{track}|{lang}"]["V"]["utility"]
                    for d in range(1, n_null + 1)
                ]
                null_xs = [
                    scored[f"{m_name}|{d:03d}|{track}|{lang}"]["V"]["x"]
                    for d in range(1, n_null + 1)
                ]
                ge = sum(u >= real_s["V"]["utility"] - 1e-12 for u in null_utils)
                p_mc = (1 + ge) / (n_null + 1)
                raw_ps.append(p_mc)

                base_v = baseline_val[(track, lang)]
                delta_u_vs_m0 = real_s["V"]["utility"] - base_v["utility"]
                delta_x_vs_m0 = real_s["V"]["x"] - base_v["x"]

                family_rows.append({
                    "model": m_name,
                    "rep": rep_key,
                    "polarity": pol,
                    "track": track,
                    "language": lang,
                    "D_x": real_f["D"]["x"],
                    "D_y": real_f["D"]["y"],
                    "D_ce2": real_f["D"]["ce2"],
                    "D_ce3": real_f["D"]["ce3"],
                    "D_utility": real_f["D"]["utility"],
                    "V_x": real_s["V"]["x"],
                    "V_y": real_s["V"]["y"],
                    "V_ce2": real_s["V"]["ce2"],
                    "V_ce3": real_s["V"]["ce3"],
                    "V_utility": real_s["V"]["utility"],
                    "V_tokens": real_s["V"]["tokens"],
                    "V_types": real_s["V"]["types"],
                    "B_D_x": None if real_f["B_D"] is None else real_f["B_D"]["x"],
                    "B_D_y": None if real_f["B_D"] is None else real_f["B_D"]["y"],
                    "B_V_x": None if real_s["B_V"] is None else real_s["B_V"]["x"],
                    "B_V_y": None if real_s["B_V"] is None else real_s["B_V"]["y"],
                    "null_V_utility_mean": sum(null_utils) / len(null_utils),
                    "null_V_x_mean": sum(null_xs) / len(null_xs),
                    "delta_V_utility_vs_null": real_s["V"]["utility"] - (sum(null_utils) / len(null_utils)),
                    "delta_V_utility_vs_M0": delta_u_vs_m0,
                    "delta_V_x_vs_M0": delta_x_vs_m0,
                    "p_mc": p_mc,
                    "p_bonf": min(1.0, p_mc * len(langs)),
                    "real_key": real_key,
                })
            qs = bh_fdr(raw_ps)
            for row, q in zip(family_rows, qs):
                row["bh_q"] = q
                effect_ok = bool(
                    row["V_x"] > 0.05
                    or (row["delta_V_utility_vs_M0"] >= 0.15 and row["delta_V_x_vs_M0"] > 0.0)
                )
                row["effect_ok"] = effect_ok
                row["passed"] = bool(q <= 0.05 and effect_ok)
                alignment_cells.append(row)

    positive_cells = [
        {
            "model": c["model"],
            "track": c["track"],
            "language": c["language"],
            "V_utility": c["V_utility"],
            "V_x": c["V_x"],
            "p_mc": c["p_mc"],
            "bh_q": c["bh_q"],
        }
        for c in alignment_cells
        if c["model"] != "M0_raw_free" and c["passed"]
    ]
    overall_alignment_verdict = (
        "H12_0_POSITIVE_SIGNAL" if positive_cells else "H0_RETAINED"
    )

    # 6. Part 3: Exploratory Hand 2 Minimal Pairs Table (Development Only, Unverified).
    dev_hand2_counts = Counter(
        w
        for ln in stage1["dev_p_lines"]
        if ln["hand"] == "2"
        for w in ln["words"]
    )
    m2_cells = [c for c in alignment_cells if c["polarity"]]
    best_tu = max(
        (c for c in m2_cells if c["language"] in TURKIC_URALIC),
        key=lambda c: (c["V_utility"], c["V_x"], c["model"], c["track"], c["language"]),
    )
    best_rl = max(
        (c for c in m2_cells if c["language"] in ROMANCE_LATIN),
        key=lambda c: (c["V_utility"], c["V_x"], c["model"], c["track"], c["language"]),
    )
    tu_fit = fitted[best_tu["real_key"]]
    rl_fit = fitted[best_rl["real_key"]]

    exploratory_hand2 = {
        "status": "EXPLORATORY_UNVERIFIED",
        "label_en": "EXPLORATORY / UNVERIFIED (Development Hand 2 only; zero confirmatory weight)",
        "label_tr": "KESIFSEL / DOGRULANMAMIS (Yalnizca Development El 2; dogrulayici agirligi sifirdir)",
        "selected_turkic_uralic": {
            "model": best_tu["model"],
            "track": best_tu["track"],
            "language": best_tu["language"],
            "V_utility": best_tu["V_utility"],
            "V_x": best_tu["V_x"],
            "bh_q": best_tu["bh_q"],
            "mapping_dict": tu_fit["mapping_dict"],
        },
        "selected_romance_latin": {
            "model": best_rl["model"],
            "track": best_rl["track"],
            "language": best_rl["language"],
            "V_utility": best_rl["V_utility"],
            "V_x": best_rl["V_x"],
            "bh_q": best_rl["bh_q"],
            "mapping_dict": rl_fit["mapping_dict"],
        },
        "rows": [
            {
                "eva_word": w,
                "atomic_signs": list(popt.tokenize_atomic(w)),
                "dev_hand2_count": int(dev_hand2_counts[w]),
                "turkic_uralic_decoded": popt.decode_word_atomic(w, tu_fit),
                "romance_latin_decoded": popt.decode_word_atomic(w, rl_fit),
            }
            for w in HAND2_FOCUS_WORDS
        ],
    }

    if guard.log:
        raise ValueError(f"Unexpected holdout access: {guard.log}")

    # 7. Assemble clean CSV rows (unadjusted Part 1 rows leave p_adjusted empty!).
    csv_rows = []
    for split_name in ("Development", "Validation"):
        for rep_key in ("R0_raw", "R1_merge", "R2_merge_split_qo"):
            m = part1[split_name][rep_key]
            csv_rows.append({
                "component": "Part1_Resegmentation",
                "model": rep_key,
                "rep": rep_key,
                "polarity": "",
                "track": "structural",
                "language": "voynich",
                "split": split_name,
                "tokens": m["tokens"],
                "types": m["types"],
                "ttr": m["ttr"],
                "mean_len": m["mean_len"],
                "H2_bits": m["H2_bits"],
                "H3_bits": m["H3_bits"],
                "i_edge_obs_bits": m["I_obs_bits"],
                "i_edge_shuf_mean_bits": m["I_shuf_mean_bits"],
                "i_edge_delta_bits": m["Delta_I_edge_bits"],
                "i_edge_reduction_pct": m["delta_i_edge_reduction_pct"],
                "D_x": "",
                "D_y": "",
                "D_utility": "",
                "V_x": "",
                "V_y": "",
                "V_ce2": "",
                "V_ce3": "",
                "V_utility": "",
                "B_V_x": "",
                "B_V_y": "",
                "null_V_utility_mean": "",
                "delta_V_utility_vs_M0": "",
                "p_value": m["perm_p"],
                "p_adjusted": "",
                "passed": s1_pass if (split_name == "Validation" and rep_key != "R0_raw") else "",
            })

    for c in alignment_cells:
        csv_rows.append({
            "component": "Part2_Alignment",
            "model": c["model"],
            "rep": c["rep"],
            "polarity": c["polarity"],
            "track": c["track"],
            "language": c["language"],
            "split": "Validation",
            "tokens": c["V_tokens"],
            "types": c["V_types"],
            "ttr": "",
            "mean_len": "",
            "H2_bits": "",
            "H3_bits": "",
            "i_edge_obs_bits": "",
            "i_edge_shuf_mean_bits": "",
            "i_edge_delta_bits": "",
            "i_edge_reduction_pct": "",
            "D_x": c["D_x"],
            "D_y": c["D_y"],
            "D_utility": c["D_utility"],
            "V_x": c["V_x"],
            "V_y": c["V_y"],
            "V_ce2": c["V_ce2"],
            "V_ce3": c["V_ce3"],
            "V_utility": c["V_utility"],
            "B_V_x": "" if c["B_V_x"] is None else c["B_V_x"],
            "B_V_y": "" if c["B_V_y"] is None else c["B_V_y"],
            "null_V_utility_mean": c["null_V_utility_mean"],
            "delta_V_utility_vs_M0": c["delta_V_utility_vs_M0"],
            "p_value": c["p_mc"],
            "p_adjusted": c["bh_q"],
            "passed": c["passed"],
        })

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "metrics.csv"
    _write_csv_lf(csv_path, csv_rows)
    csv_sha = _sha256_bytes(csv_path.read_bytes())

    # Remove internal real_key from serialized alignment cells.
    clean_alignment = [
        {k: v for k, v in c.items() if k != "real_key"} for c in alignment_cells
    ]

    summary = {
        "experiment": "exp14_v12_0_resegment_polarity",
        "protocol_file": "hypotheses/H12.0-resegment-polarity.md",
        "protocol_sha256": PROTOCOL,
        "seed": SEED,
        "perm_draws": popt.PERM_DRAWS,
        "n_null": n_null,
        "restarts": restarts,
        "steps": steps,
        "evaluations_per_fit": restarts * (steps + 1),
        "total_fits": len(fitted),
        "total_evaluations": sum(f["evaluations"] for f in fitted.values()),
        "sources": {
            "ZL3b": green_tx.PIN,
            "panels": PANELS_SHA,
            "corpora": green_corpora.PIN,
        },
        "target_alphabet": {
            "size": len(alphabet),
            "vowels": sorted(c for c in alphabet if c in popt.TARGET_VOWELS),
            "consonants": sorted(c for c in alphabet if c not in popt.TARGET_VOWELS),
        },
        "holdout_access": list(guard.log),
        "closed_loci_skipped": dev_tx_counts["closed_loci"],
        "outside_loci_skipped": dev_tx_counts["outside_loci"],
        "stage1_deferred_loci": dev_tx_counts["deferred_loci"],
        "stage2_deferred_loci": val_tx_counts["deferred_loci"],
        "dev_groups": len(stage1["dev_groups"]),
        "val_groups": len(val_groups),
        "dev_p_lines": len(stage1["dev_p_lines"]),
        "val_p_lines": len(val_p_lines),
        "freeze_sha256": freeze_sha256,
        "frozen_reseg_rules": frozen_rules,
        "reseg_operations": {
            "Development": stage1["dev_ops"],
            "Validation": val_ops,
        },
        "part1_structural": part1,
        "part2_alignment": clean_alignment,
        "part3_exploratory_hand2": exploratory_hand2,
        "decisions": {
            "s1_structural_verdict": s1_verdict,
            "s1_val_r0_delta_i_edge_bits": val_r0_delta,
            "s1_val_r1_reduction_pct": val_r1_red,
            "s1_val_r2_reduction_pct": val_r2_red,
            "part2_positive_cells": positive_cells,
            "overall_alignment_verdict": overall_alignment_verdict,
        },
        "files": {
            "metrics.csv": csv_sha,
        },
    }

    summary_clean = _round_floats(summary, ndigits=12)
    summary_path = out_dir / "summary.json"
    summary_path.write_bytes(
        (json.dumps(summary_clean, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8")
    )
    print(
        f"Exp14 complete: S1={s1_verdict} (R1={val_r1_red:.2f}%, R2={val_r2_red:.2f}%), "
        f"Alignment={overall_alignment_verdict} (positives={len(positive_cells)})",
        flush=True,
    )
    return summary_clean


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run Exp14 (V12.0 Resegmentation & Polarity Alignment).")
    parser.add_argument("--out", type=Path, default=OUT, help="Output directory")
    parser.add_argument("--workers", type=int, default=20, help="Worker process count (1-24)")
    args = parser.parse_args(argv)
    if not (1 <= args.workers <= 24):
        raise ValueError("Worker count must be 1-24")
    run_experiment(args.out, workers=args.workers)


if __name__ == "__main__":
    main()
