"""Exp15 (V12.1): Contextual Word-Boundary Arbiter — Open Deterministic Reference
Engine (--mode offline) & Live Pure-Deterministic BECDA (--mode live-becda).

Strictly follows preregistered protocol hypotheses/H12.1-becda-boundary-arbiter.md.
Two-stage byte-level isolation: Stage 1 decodes ONLY Development loci (31 groups,
2,646 P-lines) and freezes PMI tables, R1_pmi17 rules, T1/T2 training datasets, and
OpenContextualArbiter models via SHA-256 before Stage 2 decodes Validation loci
(10 groups, 622 P-lines). Prospective Hold-out (1,126 loci) and f116v (1 locus)
remain at 0 decoded accesses.
"""
import argparse
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation import boundary_arbiter as ba
from voynich.evaluation.becda import BecdaHttpV2Engine
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.ledger import RecordingEngine, ReplayEngine, metrics as ledger_metrics
from voynich.mapping import polarity_optimizer as popt
from voynich.transcription import ivtff

OUT = ROOT / "results/v12_1_becda_boundary"
H12_1 = ROOT / "hypotheses/H12.1-becda-boundary-arbiter.md"
PROTOCOL = "07aef97d6d12d6a7767ec81b299d32b0f259ead443e5c9f0a540f3b082c9ff62"
SEED = ba.SEED

PREFERRED_T1_TENANTS = (
    "v12-1-boundary-arbiter-live01",
    "v12-overnight-claude-lab01",
    "v12-2-reading-arbiter-live02",
)
PREFERRED_T2_TENANTS = (
    "v12-1-boundary-arbiter-live02",
    "v12-2-reading-arbiter-live02",
    "v12-overnight-claude-lab01",
)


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


def _write_json_lf(path, obj):
    clean = _round_floats(obj, ndigits=12)
    raw = (json.dumps(clean, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    Path(path).write_bytes(raw)
    return clean, _sha256_bytes(raw)


def _write_csv_lf(path, rows):
    fieldnames = list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 12) if isinstance(v, float) else v for k, v in row.items()})
    raw = buf.getvalue().encode("utf-8")
    Path(path).write_bytes(raw)
    return _sha256_bytes(raw)


def extract_zl3b_p_lines(raw_bytes, guard, *, allowed_splits):
    """Parse ZL3b through HoldoutGuard with zero Hold-out decoding; return P-layer lines."""
    _, loci, counts = ivtff.parse(raw_bytes, guard, allowed_splits=allowed_splits)
    if (
        counts["closed_loci"] != 1126
        or counts["outside_loci"] != 1
        or len(guard.holdout_groups) != 11
        or guard.log
    ):
        raise ValueError(
            f"ZL3b guard/scope mismatch: {dict(counts)}, holdout={len(guard.holdout_groups)}"
        )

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
            "raw_line": r.raw_line,
            "group": guard.groups[r.page],
            "split": guard.status[r.page],
            "currier": r.meta.currier,
            "hand": r.meta.hand,
            "section": r.meta.section,
            "layer": r.layer,
            "is_para_end": ("<$>" in r.body),
            "words": ["".join(tok) for tok in proj],
        })
    return p_lines, counts, all_groups


def fit_and_freeze_development(raw_zl3b, guard, *, seed=SEED):
    """Stage 1: decode ONLY Development loci, construct T1/T2 training datasets,
    fit OpenContextualArbiter + V12.0 R1_pmi17, and freeze canonical SHA-256.
    """
    dev_p_lines, dev_tx_counts, dev_groups = extract_zl3b_p_lines(
        raw_zl3b, guard, allowed_splits=("Development",)
    )
    if len(dev_groups) != 31 or len(dev_p_lines) != 2646:
        raise ValueError(
            f"Unexpected Development scope: groups={len(dev_groups)}, p_lines={len(dev_p_lines)}"
        )

    frozen_r1_rules = popt.fit_reseg_rules(dev_p_lines)
    dev_pmi = ba.compute_dev_pmi(dev_p_lines)
    t1_train = ba.build_t1_training(dev_p_lines, seed=seed)
    t2_train, t2_counts = ba.build_t2_training(dev_p_lines, dev_pmi)

    t1_train_sha = ba.canonical_sha256([e.as_dict() for e in t1_train])
    t2_train_sha = ba.canonical_sha256([e.as_dict() for e in t2_train])

    open_engine = ba.OpenContextualArbiter()
    open_engine.learn("open-v12-1-t1", t1_train, date=seed)
    open_engine.learn("open-v12-1-t2", t2_train, date=seed)
    t1_model_sha = open_engine.state_sha256("open-v12-1-t1")
    t2_model_sha = open_engine.state_sha256("open-v12-1-t2")

    freeze_payload = {
        "r1_pmi17_sha256": frozen_r1_rules["sha256"],
        "dev_pmi_sha256": dev_pmi["sha256"],
        "t1_train_sha256": t1_train_sha,
        "t2_train_sha256": t2_train_sha,
        "open_t1_model_sha256": t1_model_sha,
        "open_t2_model_sha256": t2_model_sha,
    }
    freeze_sha256 = ba.canonical_sha256(freeze_payload)

    return {
        "dev_p_lines": dev_p_lines,
        "dev_tx_counts": dev_tx_counts,
        "dev_groups": dev_groups,
        "frozen_r1_rules": frozen_r1_rules,
        "dev_pmi": dev_pmi,
        "t1_train": t1_train,
        "t2_train": t2_train,
        "t2_counts": t2_counts,
        "t1_train_sha256": t1_train_sha,
        "t2_train_sha256": t2_train_sha,
        "open_engine": open_engine,
        "open_t1_model_sha256": t1_model_sha,
        "open_t2_model_sha256": t2_model_sha,
        "freeze_sha256": freeze_sha256,
    }


def _verify_protocol():
    proto_digest = _sha256_bytes(H12_1.read_bytes().replace(b"\r\n", b"\n"))
    if proto_digest != PROTOCOL:
        raise ValueError(f"H12.1 protocol drift: {proto_digest} != {PROTOCOL}")
    return proto_digest


def _decode_validation_stage2(raw_zl3b, guard, dev_tx_counts):
    val_p_lines, val_tx_counts, val_groups = extract_zl3b_p_lines(
        raw_zl3b, guard, allowed_splits=("Validation",)
    )
    if len(val_groups) != 10 or len(val_p_lines) != 622:
        raise ValueError(
            f"Unexpected Validation scope: groups={len(val_groups)}, p_lines={len(val_p_lines)}"
        )
    if (
        dev_tx_counts["closed_loci"] != 1126
        or val_tx_counts["closed_loci"] != 1126
        or dev_tx_counts["outside_loci"] != 1
        or val_tx_counts["outside_loci"] != 1
    ):
        raise ValueError("Two-stage guard count mismatch")
    return val_p_lines, val_tx_counts, val_groups


def _build_csv_rows(r0_val, r1_val, t1_eval, t2_eval):
    rows = [
        {
            "engine": "baseline",
            "task": "baseline",
            "gate": "R0_raw",
            "threshold": "",
            "n_real_pairs": r0_val["n_pairs"],
            "real_merges_proposed": 0,
            "shuf_merges_proposed": 0,
            "applied_merges": 0,
            "real_merge_rate_pct": 0.0,
            "shuf_merge_rate_pct": 0.0,
            "selectivity": "",
            "selectivity_smoothed": "",
            "gate_abstention_rate": 0.0,
            "tokens": r0_val["tokens"],
            "types": r0_val["types"],
            "mean_len": r0_val["mean_len"],
            "I_obs_bits": r0_val["I_obs_bits"],
            "I_shuf_mean_bits": r0_val["I_shuf_mean_bits"],
            "Delta_I_edge_bits": r0_val["Delta_I_edge_bits"],
            "delta_i_edge_reduction_pct": 0.0,
            "matched_random_mean_reduction_pct": 0.0,
            "unit_efficiency": 0.0,
            "edge_mi_perm_p": r0_val["perm_p"],
            "p_value": r0_val["perm_p"],
            "p_adjusted": "",
            "verdict": "",
        },
        {
            "engine": "baseline",
            "task": "baseline",
            "gate": "R1_pmi17",
            "threshold": "",
            "n_real_pairs": r1_val["n_real_pairs"],
            "real_merges_proposed": r1_val["real_merges_proposed"],
            "shuf_merges_proposed": r1_val["shuf_merges_proposed"],
            "applied_merges": r1_val["applied_merges"],
            "real_merge_rate_pct": r1_val["real_merge_rate_pct"],
            "shuf_merge_rate_pct": r1_val["shuf_merge_rate_pct"],
            "selectivity": "" if r1_val["selectivity"] is None else r1_val["selectivity"],
            "selectivity_smoothed": r1_val["selectivity_smoothed"],
            "gate_abstention_rate": 0.0,
            "tokens": r1_val["structural"]["tokens"],
            "types": r1_val["structural"]["types"],
            "mean_len": r1_val["structural"]["mean_len"],
            "I_obs_bits": r1_val["structural"]["I_obs_bits"],
            "I_shuf_mean_bits": r1_val["structural"]["I_shuf_mean_bits"],
            "Delta_I_edge_bits": r1_val["structural"]["Delta_I_edge_bits"],
            "delta_i_edge_reduction_pct": r1_val["delta_i_edge_reduction_pct"],
            "matched_random_mean_reduction_pct": r1_val["matched_random_mean_reduction_pct"],
            "unit_efficiency": r1_val["unit_efficiency"],
            "edge_mi_perm_p": r1_val["structural"]["perm_p"],
            "p_value": r1_val["reduction_perm_p"],
            "p_adjusted": "",
            "verdict": "S1_BASELINE",
        },
    ]

    for ev in (t1_eval, t2_eval):
        verdict = ev["decision"]["verdict"]
        for gate_name, _ in ba.GATES:
            g = ev["gates"][gate_name]
            st = g["structural"]
            rows.append({
                "engine": ev["engine"],
                "task": ev["task"],
                "gate": gate_name,
                "threshold": g["threshold"],
                "n_real_pairs": g["n_real_pairs"],
                "real_merges_proposed": g["real_merges_proposed"],
                "shuf_merges_proposed": g["shuf_merges_proposed"],
                "applied_merges": g["applied_merges"],
                "real_merge_rate_pct": g["real_merge_rate_pct"],
                "shuf_merge_rate_pct": g["shuf_merge_rate_pct"],
                "selectivity": "" if g["selectivity"] is None else g["selectivity"],
                "selectivity_smoothed": g["selectivity_smoothed"],
                "gate_abstention_rate": g["gate_abstention_rate"],
                "tokens": st["tokens"],
                "types": st["types"],
                "mean_len": st["mean_len"],
                "I_obs_bits": st["I_obs_bits"],
                "I_shuf_mean_bits": st["I_shuf_mean_bits"],
                "Delta_I_edge_bits": st["Delta_I_edge_bits"],
                "delta_i_edge_reduction_pct": g["delta_i_edge_reduction_pct"],
                "matched_random_mean_reduction_pct": g["matched_random_mean_reduction_pct"],
                "unit_efficiency": g["unit_efficiency"],
                "edge_mi_perm_p": st["perm_p"],
                "p_value": g["reduction_perm_p"],
                "p_adjusted": "",
                "verdict": verdict,
            })
    return rows


def run_offline(out_dir=OUT, *, seed=SEED):
    """Run deterministic offline mode (OpenContextualArbiter + R0_raw + R1_pmi17)."""
    _verify_protocol()
    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())

    # Stage 1: Development ONLY -> freeze.
    stage1 = fit_and_freeze_development(raw_zl3b, guard, seed=seed)
    print(f"Stage 1 frozen: {stage1['freeze_sha256']}", flush=True)

    # Stage 2: Validation ONLY -> evaluate.
    val_p_lines, val_tx_counts, val_groups = _decode_validation_stage2(
        raw_zl3b, guard, stage1["dev_tx_counts"]
    )
    val_bundle = ba.build_validation_eval_pairs(val_p_lines, seed=seed)

    r0_val = popt.structural_metrics(val_p_lines, "val/R0_raw", seed=seed, draws=ba.PERM_DRAWS)
    r1_val = ba.evaluate_r1_baseline(
        val_p_lines, stage1["frozen_r1_rules"], r0_val, val_bundle, seed=seed, draws=ba.PERM_DRAWS
    )

    eng = stage1["open_engine"]
    t1_preds = eng.predict("open-v12-1-t1", val_bundle["combined_examples"])
    t2_preds = eng.predict("open-v12-1-t2", val_bundle["combined_examples"])

    t1_eval = ba.evaluate_arbiter_task(
        "T1_internal_split",
        eng.name,
        val_p_lines,
        r0_val,
        r1_val,
        val_bundle,
        {d.record_id: d for d in t1_preds},
        seed=seed,
        draws=ba.PERM_DRAWS,
    )
    t2_eval = ba.evaluate_arbiter_task(
        "T2_contextual_bond",
        eng.name,
        val_p_lines,
        r0_val,
        r1_val,
        val_bundle,
        {d.record_id: d for d in t2_preds},
        seed=seed,
        draws=ba.PERM_DRAWS,
    )

    if guard.log:
        raise ValueError(f"Unexpected holdout access: {guard.log}")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_rows = _build_csv_rows(r0_val, r1_val, t1_eval, t2_eval)
    csv_sha = _write_csv_lf(out_dir / "metrics.csv", csv_rows)

    summary = {
        "experiment": "exp15_v12_1_becda_boundary",
        "mode": "offline",
        "protocol_file": "hypotheses/H12.1-becda-boundary-arbiter.md",
        "protocol_sha256": PROTOCOL,
        "seed": seed,
        "perm_draws": ba.PERM_DRAWS,
        "sources": {"ZL3b": green_tx.PIN},
        "engine_manifest": eng.manifest(),
        "holdout_access": list(guard.log),
        "closed_loci_skipped": stage1["dev_tx_counts"]["closed_loci"],
        "outside_loci_skipped": stage1["dev_tx_counts"]["outside_loci"],
        "stage1_deferred_loci": stage1["dev_tx_counts"]["deferred_loci"],
        "stage2_deferred_loci": val_tx_counts["deferred_loci"],
        "dev_groups": len(stage1["dev_groups"]),
        "val_groups": len(val_groups),
        "dev_p_lines": len(stage1["dev_p_lines"]),
        "val_p_lines": len(val_p_lines),
        "freeze_sha256": stage1["freeze_sha256"],
        "frozen_r1_rules_sha256": stage1["frozen_r1_rules"]["sha256"],
        "frozen_r1_rule_counts": {
            "rules_1": len(stage1["frozen_r1_rules"]["rules_1"]),
            "rules_2": len(stage1["frozen_r1_rules"]["rules_2"]),
        },
        "training_sets": {
            "T1_internal_split": {
                "records": len(stage1["t1_train"]),
                "n_pos": sum(1 for e in stage1["t1_train"] if e.code == "MERGE"),
                "n_neg": sum(1 for e in stage1["t1_train"] if e.code == "SEPARATE"),
                "sha256": stage1["t1_train_sha256"],
                "open_model_sha256": stage1["open_t1_model_sha256"],
            },
            "T2_contextual_bond": {
                "records": len(stage1["t2_train"]),
                **stage1["t2_counts"],
                "sha256": stage1["t2_train_sha256"],
                "open_model_sha256": stage1["open_t2_model_sha256"],
            },
        },
        "baselines": {
            "R0_raw": r0_val,
            "R1_pmi17": r1_val,
        },
        "tasks": {
            "T1_internal_split": t1_eval,
            "T2_contextual_bond": t2_eval,
        },
        "decisions": {
            "T1_verdict": t1_eval["decision"]["verdict"],
            "T2_verdict": t2_eval["decision"]["verdict"],
            "T2_detail": t2_eval["decision"],
        },
        "files": {
            "metrics.csv": csv_sha,
        },
    }
    clean, _ = _write_json_lf(out_dir / "summary.json", summary)
    print(
        f"Exp15 offline complete: T1={t1_eval['decision']['verdict']}, "
        f"T2={t2_eval['decision']['verdict']}, "
        f"R1_red={r1_val['delta_i_edge_reduction_pct']:.2f}%",
        flush=True,
    )
    return clean


def _select_clean_tenants(becda_url, key_map, semantic_env, req_t1=None, req_t2=None):
    """Inspect /v2/tenants/{id}/status without exposing keys and choose two clean (obs==0) tenants."""
    def _is_clean(tid):
        if tid not in key_map:
            return False, None
        eng = BecdaHttpV2Engine(
            becda_url,
            api_key=key_map[tid],
            client="voynich-research/12.1",
            allow_semantic=False,
            semantic_env=semantic_env,
        )
        st = eng.status(tid)
        return st.get("observations", -1) == 0, st

    if req_t1:
        ok, st = _is_clean(req_t1)
        if not ok:
            raise ValueError(f"Requested T1 tenant {req_t1!r} is not clean (status={st})")
        t1 = req_t1
    else:
        t1 = None
        for cand in PREFERRED_T1_TENANTS:
            ok, _ = _is_clean(cand)
            if ok:
                t1 = cand
                break
        if t1 is None:
            raise ValueError("No clean (observations==0) T1 tenant available in key map")

    if req_t2:
        if req_t2 == t1:
            raise ValueError("T1 and T2 must use distinct tenants")
        ok, st = _is_clean(req_t2)
        if not ok:
            raise ValueError(f"Requested T2 tenant {req_t2!r} is not clean (status={st})")
        t2 = req_t2
    else:
        t2 = None
        for cand in PREFERRED_T2_TENANTS:
            if cand == t1:
                continue
            ok, _ = _is_clean(cand)
            if ok:
                t2 = cand
                break
        if t2 is None:
            raise ValueError("No clean (observations==0) T2 tenant available in key map")

    return t1, t2


def _assert_outside_repo(path):
    resolved = Path(path).resolve()
    repo_root = ROOT.resolve()
    try:
        resolved.relative_to(repo_root)
    except ValueError:
        return
    raise ValueError("Ledger directory must be strictly outside the public repository root")


def run_live_becda(
    out_dir=OUT,
    *,
    becda_url="http://127.0.0.1:8085",
    keys_file=None,
    ledger_dir=None,
    semantic_env=None,
    tenant_t1=None,
    tenant_t2=None,
    replay_t1=None,
    replay_t2=None,
    seed=SEED,
):
    """Run live pure-deterministic BECDA mode (or replay recorded external ledgers)."""
    _verify_protocol()

    if replay_t1 is not None or replay_t2 is not None:
        if replay_t1 is None or replay_t2 is None:
            raise ValueError("Provide both --replay-ledger-t1 and --replay-ledger-t2")
        guard = HoldoutGuard()
        raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())
        stage1 = fit_and_freeze_development(raw_zl3b, guard, seed=seed)
        val_p_lines, val_tx_counts, val_groups = _decode_validation_stage2(
            raw_zl3b, guard, stage1["dev_tx_counts"]
        )
        val_bundle = ba.build_validation_eval_pairs(val_p_lines, seed=seed)
        r0_val = popt.structural_metrics(val_p_lines, "val/R0_raw", seed=seed, draws=ba.PERM_DRAWS)
        r1_val = ba.evaluate_r1_baseline(
            val_p_lines, stage1["frozen_r1_rules"], r0_val, val_bundle, seed=seed, draws=ba.PERM_DRAWS
        )
        live_evals = {}
        ledger_records = {}
        for task_name, lpath, train_examples in (
            ("T1_internal_split", Path(replay_t1), stage1["t1_train"]),
            ("T2_contextual_bond", Path(replay_t2), stage1["t2_train"]),
        ):
            _assert_outside_repo(lpath)
            mpath = lpath.with_name(lpath.name + ".manifest.json")
            replay = ReplayEngine(lpath)
            tid = replay.doc["run"]["tenant"]
            if replay.doc["run"].get("freeze_sha256") != stage1["freeze_sha256"]:
                raise ValueError(f"Ledger freeze_sha256 mismatch on {task_name}")
            if replay.doc["run"].get("protocol_sha256") != PROTOCOL:
                raise ValueError(f"Ledger protocol_sha256 mismatch on {task_name}")
            replay.health()
            st_before = replay.status(tid)
            if st_before.get("observations", -1) != 0:
                raise ValueError(f"Replayed tenant {tid} not empty before learn")
            learn_res = replay.learn(tid, train_examples, family=task_name)
            replay_preds = replay.predict(tid, val_bundle["combined_examples"], family=task_name)
            st_after = replay.status(tid)
            if replay.pos != len(replay.entries):
                raise ValueError(f"Unconsumed ledger entries on {task_name}")
            lstats = ledger_metrics(replay.entries)
            t_stats = lstats["tenants"][tid]
            if t_stats["errors"] != 0:
                raise ValueError(f"Non-zero BECDA errors on {task_name}: {t_stats['errors']}")
            eng_manifest = replay.doc["run"]["engine"]
            if eng_manifest.get("neural_allowed") or not eng_manifest.get("semantic_flag_checked"):
                raise ValueError(f"Ledger engine manifest failed pure-deterministic check on {task_name}")
            ev = ba.evaluate_arbiter_task(
                task_name,
                eng_manifest.get("engine", "becda-http-v2"),
                val_p_lines,
                r0_val,
                r1_val,
                val_bundle,
                {d.record_id: d for d in replay_preds},
                seed=seed,
                draws=ba.PERM_DRAWS,
            )
            live_evals[task_name] = ev
            ledger_records[task_name] = {
                "tenant": tid,
                "ledger_filename": lpath.name,
                "ledger_sha256": replay.doc["sha256"],
                "ledger_head": replay.doc["head"],
                "ledger_entries": replay.doc["entries"],
                "manifest_sha256": _sha256_bytes(mpath.read_bytes()),
                "ledger_protocol_sha256": replay.doc["run"].get("protocol_sha256"),
                "replay_verified": True,
                "status_before": {
                    "observations": st_before.get("observations"),
                    "cold_start": st_before.get("cold_start"),
                },
                "learn_summary": {
                    "batches": learn_res.get("batches"),
                    "processed": learn_res.get("processed"),
                    "succeeded": learn_res.get("succeeded"),
                    "errors": len(learn_res.get("errors", [])),
                },
                "status_after": {
                    "observations": st_after.get("observations"),
                    "cold_start": st_after.get("cold_start"),
                    "alarm": st_after.get("alarm"),
                },
                "ledger_metrics_sha256": lstats["sha256"],
                "ledger_tenant_metrics": t_stats,
                "engine_manifest": {k: v for k, v in eng_manifest.items() if k != "blind_prediction"},
            }
        if guard.log:
            raise ValueError(f"Unexpected holdout access: {guard.log}")
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        live_summary = {
            "experiment": "exp15_v12_1_becda_boundary",
            "mode": "live-becda",
            "protocol_file": "hypotheses/H12.1-becda-boundary-arbiter.md",
            "protocol_sha256": PROTOCOL,
            "seed": seed,
            "perm_draws": ba.PERM_DRAWS,
            "sources": {"ZL3b": green_tx.PIN},
            "semantic_mode": {
                "allow_semantic": False,
                "semantic_env_checked": True,
                "semantic_expected": "0",
            },
            "holdout_access": list(guard.log),
            "closed_loci_skipped": stage1["dev_tx_counts"]["closed_loci"],
            "outside_loci_skipped": stage1["dev_tx_counts"]["outside_loci"],
            "stage1_deferred_loci": stage1["dev_tx_counts"]["deferred_loci"],
            "stage2_deferred_loci": val_tx_counts["deferred_loci"],
            "dev_groups": len(stage1["dev_groups"]),
            "val_groups": len(val_groups),
            "dev_p_lines": len(stage1["dev_p_lines"]),
            "val_p_lines": len(val_p_lines),
            "freeze_sha256": stage1["freeze_sha256"],
            "baselines": {
                "R0_raw": r0_val,
                "R1_pmi17": r1_val,
            },
            "ledgers": ledger_records,
            "tasks": live_evals,
            "decisions": {
                "T1_verdict": live_evals["T1_internal_split"]["decision"]["verdict"],
                "T2_verdict": live_evals["T2_contextual_bond"]["decision"]["verdict"],
                "T2_detail": live_evals["T2_contextual_bond"]["decision"],
            },
        }
        clean, _ = _write_json_lf(out_dir / "live_becda_summary.json", live_summary)
        print(
            f"Exp15 live-becda replay complete: T1={live_evals['T1_internal_split']['decision']['verdict']}, "
            f"T2={live_evals['T2_contextual_bond']['decision']['verdict']}, "
            f"replay_verified=True",
            flush=True,
        )
        return clean

    if not semantic_env:
        semantic_env = os.environ.get("VOYNICH_SEMANTIC_ENV")
    if not semantic_env:
        raise ValueError("Provide --semantic-env (or VOYNICH_SEMANTIC_ENV) for live-becda mode")
    if keys_file is None:
        env_k = os.environ.get("VOYNICH_BECDA_KEYS_FILE")
        if not env_k:
            raise ValueError("Provide --keys-file or set VOYNICH_BECDA_KEYS_FILE for live-becda mode")
        keys_file = Path(env_k)
    if ledger_dir is None:
        env_l = os.environ.get("VOYNICH_BECDA_LEDGER_DIR")
        if not env_l:
            raise ValueError("Provide --ledger-dir or set VOYNICH_BECDA_LEDGER_DIR for live-becda mode")
        ledger_dir = Path(env_l)

    ledger_dir = Path(ledger_dir)
    _assert_outside_repo(ledger_dir)
    ledger_dir.mkdir(parents=True, exist_ok=True)

    # Load API keys in memory ONLY; never log, print, or write them.
    key_map = json.loads(Path(keys_file).read_text(encoding="utf-8"))
    if not isinstance(key_map, dict):
        raise ValueError("Keys file must map tenant_id -> api_key")

    t1_tid, t2_tid = _select_clean_tenants(
        becda_url, key_map, semantic_env, req_t1=tenant_t1, req_t2=tenant_t2
    )
    print(f"Selected clean BECDA tenants: T1={t1_tid}, T2={t2_tid}", flush=True)

    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())

    # Stage 1: Development ONLY -> freeze.
    stage1 = fit_and_freeze_development(raw_zl3b, guard, seed=seed)
    print(f"Stage 1 frozen: {stage1['freeze_sha256']}", flush=True)

    # Stage 2: Validation ONLY.
    val_p_lines, val_tx_counts, val_groups = _decode_validation_stage2(
        raw_zl3b, guard, stage1["dev_tx_counts"]
    )
    val_bundle = ba.build_validation_eval_pairs(val_p_lines, seed=seed)
    r0_val = popt.structural_metrics(val_p_lines, "val/R0_raw", seed=seed, draws=ba.PERM_DRAWS)
    r1_val = ba.evaluate_r1_baseline(
        val_p_lines, stage1["frozen_r1_rules"], r0_val, val_bundle, seed=seed, draws=ba.PERM_DRAWS
    )

    task_specs = (
        ("T1_internal_split", t1_tid, stage1["t1_train"]),
        ("T2_contextual_bond", t2_tid, stage1["t2_train"]),
    )

    live_evals = {}
    ledger_records = {}
    for task_name, tid, train_examples in task_specs:
        lpath = ledger_dir / f"v12_1_{task_name}_{tid}.jsonl"
        mpath = lpath.with_name(lpath.name + ".manifest.json")
        if lpath.exists() or mpath.exists():
            raise FileExistsError(
                f"Refusing to overwrite existing evidence ledger: {lpath.name}"
            )

        becda = BecdaHttpV2Engine(
            becda_url,
            api_key=key_map[tid],
            client="voynich-research/12.1",
            allow_semantic=False,
            semantic_env=semantic_env,
        )
        blind = ba.BlindPrediction(becda, seed=seed, tag=task_name)
        run_meta = {
            "experiment": "exp15_v12_1_becda_boundary",
            "protocol_sha256": PROTOCOL,
            "freeze_sha256": stage1["freeze_sha256"],
            "task": task_name,
            "tenant": tid,
        }

        with RecordingEngine(blind, lpath, guard, run_meta, date=seed) as rec:
            rec.health()
            st_before = rec.status(tid)
            if st_before.get("observations", -1) != 0:
                raise ValueError(f"Tenant {tid} not empty before learn: {st_before}")
            learn_res = rec.learn(tid, train_examples, family=task_name)
            live_preds = rec.predict(tid, val_bundle["combined_examples"], family=task_name)
            st_after = rec.status(tid)

        # Strict Record-Replay verification from hash-chained JSONL ledger.
        replay = ReplayEngine(lpath)
        replay.health()
        replay.status(tid)
        replay.learn(tid, train_examples, family=task_name)
        replay_preds = replay.predict(tid, val_bundle["combined_examples"], family=task_name)
        replay.status(tid)

        if [d.as_dict() for d in replay_preds] != [d.as_dict() for d in live_preds]:
            raise ValueError(f"Record-Replay mismatch on {task_name}")
        if replay.pos != len(replay.entries):
            raise ValueError(f"Unconsumed ledger entries on {task_name}")

        lstats = ledger_metrics(replay.entries)
        t_stats = lstats["tenants"][tid]
        if t_stats["errors"] != 0:
            raise ValueError(f"Non-zero BECDA errors on {task_name}: {t_stats['errors']}")

        ev = ba.evaluate_arbiter_task(
            task_name,
            becda.name,
            val_p_lines,
            r0_val,
            r1_val,
            val_bundle,
            {d.record_id: d for d in replay_preds},
            seed=seed,
            draws=ba.PERM_DRAWS,
        )
        live_evals[task_name] = ev
        ledger_records[task_name] = {
            "tenant": tid,
            "ledger_filename": lpath.name,
            "ledger_sha256": replay.doc["sha256"],
            "ledger_head": replay.doc["head"],
            "ledger_entries": replay.doc["entries"],
            "manifest_sha256": _sha256_bytes(mpath.read_bytes()),
            "ledger_protocol_sha256": replay.doc["run"].get("protocol_sha256"),
            "replay_verified": True,
            "status_before": {
                "observations": st_before.get("observations"),
                "cold_start": st_before.get("cold_start"),
            },
            "learn_summary": {
                "batches": learn_res.get("batches"),
                "processed": learn_res.get("processed"),
                "succeeded": learn_res.get("succeeded"),
                "errors": len(learn_res.get("errors", [])),
            },
            "status_after": {
                "observations": st_after.get("observations"),
                "cold_start": st_after.get("cold_start"),
                "alarm": st_after.get("alarm"),
            },
            "ledger_metrics_sha256": lstats["sha256"],
            "ledger_tenant_metrics": t_stats,
            "engine_manifest": becda.manifest(),
        }

    if guard.log:
        raise ValueError(f"Unexpected holdout access: {guard.log}")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    live_summary = {
        "experiment": "exp15_v12_1_becda_boundary",
        "mode": "live-becda",
        "protocol_file": "hypotheses/H12.1-becda-boundary-arbiter.md",
        "protocol_sha256": PROTOCOL,
        "seed": seed,
        "perm_draws": ba.PERM_DRAWS,
        "sources": {"ZL3b": green_tx.PIN},
        "semantic_mode": {
            "allow_semantic": False,
            "semantic_env_checked": True,
            "semantic_expected": "0",
        },
        "holdout_access": list(guard.log),
        "closed_loci_skipped": stage1["dev_tx_counts"]["closed_loci"],
        "outside_loci_skipped": stage1["dev_tx_counts"]["outside_loci"],
        "stage1_deferred_loci": stage1["dev_tx_counts"]["deferred_loci"],
        "stage2_deferred_loci": val_tx_counts["deferred_loci"],
        "dev_groups": len(stage1["dev_groups"]),
        "val_groups": len(val_groups),
        "dev_p_lines": len(stage1["dev_p_lines"]),
        "val_p_lines": len(val_p_lines),
        "freeze_sha256": stage1["freeze_sha256"],
        "baselines": {
            "R0_raw": r0_val,
            "R1_pmi17": r1_val,
        },
        "ledgers": ledger_records,
        "tasks": live_evals,
        "decisions": {
            "T1_verdict": live_evals["T1_internal_split"]["decision"]["verdict"],
            "T2_verdict": live_evals["T2_contextual_bond"]["decision"]["verdict"],
            "T2_detail": live_evals["T2_contextual_bond"]["decision"],
        },
    }
    clean, _ = _write_json_lf(out_dir / "live_becda_summary.json", live_summary)
    print(
        f"Exp15 live-becda complete: T1={live_evals['T1_internal_split']['decision']['verdict']}, "
        f"T2={live_evals['T2_contextual_bond']['decision']['verdict']}, "
        f"replay_verified=True",
        flush=True,
    )
    return clean


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run Exp15 (V12.1 Contextual Word-Boundary Arbiter)."
    )
    parser.add_argument(
        "--mode",
        choices=("offline", "live-becda"),
        default="offline",
        help="Execution mode (default: offline open deterministic reference engine).",
    )
    parser.add_argument("--out", type=Path, default=OUT, help="Output directory")
    parser.add_argument(
        "--becda-url",
        default="http://127.0.0.1:8085",
        help="Live BECDA HTTP /v2 base URL (live-becda mode only)",
    )
    parser.add_argument(
        "--keys-file",
        type=Path,
        default=None,
        help="JSON mapping tenant_id -> API key (or set VOYNICH_BECDA_KEYS_FILE)",
    )
    parser.add_argument(
        "--ledger-dir",
        type=Path,
        default=None,
        help="External directory for local JSONL ledgers (must be outside repo)",
    )
    parser.add_argument(
        "--semantic-env",
        default=None,
        help="Operator environment variable name checked to equal '0' for pure deterministic BECDA",
    )
    parser.add_argument("--tenant-t1", default=None, help="Optional explicit clean T1 tenant ID")
    parser.add_argument("--tenant-t2", default=None, help="Optional explicit clean T2 tenant ID")
    parser.add_argument("--replay-ledger-t1", type=Path, default=None, help="Replay recorded external T1 JSONL ledger")
    parser.add_argument("--replay-ledger-t2", type=Path, default=None, help="Replay recorded external T2 JSONL ledger")
    args = parser.parse_args(argv)

    if args.mode == "offline":
        run_offline(args.out)
    else:
        run_live_becda(
            args.out,
            becda_url=args.becda_url,
            keys_file=args.keys_file,
            ledger_dir=args.ledger_dir,
            semantic_env=args.semantic_env,
            tenant_t1=args.tenant_t1,
            tenant_t2=args.tenant_t2,
            replay_t1=args.replay_ledger_t1,
            replay_t2=args.replay_ledger_t2,
        )


if __name__ == "__main__":
    main()
