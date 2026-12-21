"""Exp16 (V12.2): Three Structural Contradictions & Natural-Language Separation
on Unseen Validation (ZL3b P-layer, 10 groups, 622 lines).

Strictly follows preregistered protocol hypotheses/H12.2-structural-contradictions.md.
Two-stage byte-level isolation: Stage 1 decodes ONLY Development loci (31 groups,
2,646 P-lines) and freezes the 14-step BPE merge table + V12.0 R1_merge rules via
SHA-256 before Stage 2 decodes Validation loci (10 groups, 622 P-lines). Prospective
Hold-out (1,126 loci) and f116v (1 locus) remain at 0 decoded accesses.
"""
import argparse
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from scripts import fetch_green_corpora as green_corpora
from scripts import fetch_green_transcriptions as green_tx
from voynich.evaluation import structural_contradictions as sc
from voynich.evaluation.holdout import HoldoutGuard
from voynich.mapping import polarity_optimizer as popt
from voynich.transcription import ivtff

OUT = ROOT / "results/v12_2_structural_contradictions"
H12_2 = ROOT / "hypotheses/H12.2-structural-contradictions.md"
SPLIT_MANIFEST = ROOT / "data/manifests/split_locked.csv"
PROTOCOL = "c5a9eb288d0fcb48e9557c43d13e47334d681498328e5e677792f29d1d137d1a"
SEED = sc.SEED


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
    raw = (
        json.dumps(clean, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"
    ).encode("utf-8")
    Path(path).write_bytes(raw)
    return clean, _sha256_bytes(raw)


def _write_csv_lf(path, rows):
    fieldnames = list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({
            k: ("" if v is None else (round(v, 12) if isinstance(v, float) else v))
            for k, v in row.items()
        })
    raw = buf.getvalue().encode("utf-8")
    Path(path).write_bytes(raw)
    return _sha256_bytes(raw)


def _verify_protocol():
    proto_digest = _sha256_bytes(H12_2.read_bytes().replace(b"\r\n", b"\n"))
    if proto_digest != PROTOCOL:
        raise ValueError(f"H12.2 protocol drift: {proto_digest} != {PROTOCOL}")
    return proto_digest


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
    """Stage 1: decode ONLY Development loci (31 groups, 2,646 P-lines),
    learn & freeze BPE-14 + V12.0 R1_merge rules, and compute primary Dev Hand-2 H12.2-b.
    """
    dev_p_lines, dev_tx_counts, dev_groups = extract_zl3b_p_lines(
        raw_zl3b, guard, allowed_splits=("Development",)
    )
    if len(dev_groups) != 31 or len(dev_p_lines) != 2646:
        raise ValueError(
            f"Unexpected Development scope: groups={len(dev_groups)}, p_lines={len(dev_p_lines)}"
        )
    if dev_tx_counts["deferred_loci"] != 926:
        raise ValueError(f"Expected 926 deferred Validation loci, got {dev_tx_counts['deferred_loci']}")

    dev_r0_words = [w for ln in dev_p_lines for w in ln["words"] if w]
    frozen_bpe14 = sc.fit_bpe_merges(dev_r0_words, k=sc.K_BPE)
    frozen_r1_rules = popt.fit_reseg_rules(dev_p_lines)
    dev_r1_lines, dev_r1_merges = popt.apply_r1_merge(dev_p_lines, frozen_r1_rules)

    # Primary controlled H12.2-b comparison lives strictly on Development Hand 2.
    h12_2b_primary = sc.evaluate_h12_2b_dev_hand2(dev_p_lines, seed=seed)

    freeze_payload = {
        "bpe14_sha256": frozen_bpe14["sha256"],
        "r1_rules_sha256": frozen_r1_rules["sha256"],
    }
    freeze_sha256 = sc.canonical_sha256(freeze_payload)

    return {
        "dev_p_lines": dev_p_lines,
        "dev_r0_words": dev_r0_words,
        "dev_r1_lines": dev_r1_lines,
        "dev_r1_merges": dev_r1_merges,
        "dev_tx_counts": dev_tx_counts,
        "dev_groups": dev_groups,
        "frozen_bpe14": frozen_bpe14,
        "frozen_r1_rules": frozen_r1_rules,
        "h12_2b_primary": h12_2b_primary,
        "freeze_sha256": freeze_sha256,
    }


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
        or val_tx_counts["deferred_loci"] != 3332
    ):
        raise ValueError("Two-stage guard count mismatch")
    return val_p_lines, val_tx_counts, val_groups


def _build_csv_rows(h12_2a, h12_2b_primary, h12_2b_secondary, h12_2c):
    """Build flat canonical metrics.csv with empty p_adjusted on all unadjusted rows."""
    rows = []

    def _row(**kw):
        base = {
            "hypothesis": "",
            "stratum": "",
            "corpus": "",
            "variant": "",
            "n_items": "",
            "vocab_size": "",
            "mean_len": "",
            "H1_bits": "",
            "H2_bits": "",
            "jsd_obs_bits": "",
            "jsd_null_mean_bits": "",
            "ratio_to_null": "",
            "matched_rand_ratio": "",
            "rep_obs": "",
            "rep_exp": "",
            "suppression_ratio": "",
            "p_value": "",
            "p_adjusted": "",
            "verdict": "",
        }
        base.update(kw)
        rows.append(base)

    # H12.2-a rows
    va = h12_2a["decision"]["verdict"]
    for split_name, block in (("Development", h12_2a["development"]), ("Validation", h12_2a["validation"])):
        for var in ("raw", "bpe14"):
            m = block[var]
            _row(
                hypothesis="H12.2-a",
                stratum=split_name,
                corpus="voynich_ZL3b_P",
                variant=var,
                n_items=m["n_words"],
                vocab_size=m["vocab_size"],
                mean_len=m["mean_len"],
                H1_bits=m["H1_bits"],
                H2_bits=m["H2_bits"],
                verdict=va if split_name == "Validation" else "",
            )
    for lang in sc.GREEN_LANGS:
        g = h12_2a["green_controls"]["languages"][lang]
        pm = g["plain"]
        _row(
            hypothesis="H12.2-a",
            stratum="GREEN_control",
            corpus=f"green_{lang}",
            variant="plain",
            n_items=pm["n_words"],
            vocab_size=pm["vocab_size"],
            mean_len=pm["mean_len"],
            H1_bits=pm["H1_bits"],
            H2_bits=pm["H2_bits"],
            verdict=va,
        )
        for ratio in sc.VERBOSE_RATIOS:
            rk = f"{ratio:.1f}"
            vm = g["verbose"][rk]
            _row(
                hypothesis="H12.2-a",
                stratum="GREEN_control",
                corpus=f"green_{lang}",
                variant=f"verbose_x{rk}",
                n_items=g["word_count"],
                vocab_size=sc.VERBOSE_ALPHABET_SIZE,
                mean_len=vm["mean_len"],
                H1_bits=vm["H1_bits"],
                H2_bits=vm["H2_bits"],
                verdict=va,
            )

    # H12.2-b rows (primary Dev Hand 2 + secondary Val Currier B)
    vb = h12_2b_primary["decision"]["verdict"]
    for strat_label, block, is_primary in (
        ("Dev_Hand2_Bio_vs_Herbal", h12_2b_primary, True),
        ("Val_CurrierB_Herbal_vs_PharmaRecipes", h12_2b_secondary, False),
    ):
        for vname in sc.AFFIX_VIEWS:
            vm = block["views"][vname]
            mr = block["matched_word_rand"].get(vname)
            _row(
                hypothesis="H12.2-b",
                stratum=strat_label,
                corpus="voynich_ZL3b_P",
                variant=vname,
                n_items=block["tokens_a"] + block["tokens_b"],
                vocab_size=vm["vocab_size"],
                jsd_obs_bits=vm["jsd_obs_bits"],
                jsd_null_mean_bits=vm["jsd_null_mean_bits"],
                ratio_to_null=vm["ratio"],
                matched_rand_ratio="" if mr is None else mr["mean_ratio"],
                p_value=vm["p_perm"],
                p_adjusted="",
                verdict=vb if is_primary else "SECONDARY_CONFOUNDED",
            )

    # H12.2-c rows
    vc = h12_2c["decision"]["verdict"]
    for split_name, block in (("Development", h12_2c["development"]), ("Validation", h12_2c["validation"])):
        for rep_key in ("R0_raw", "R1_merge"):
            m = block[rep_key]
            _row(
                hypothesis="H12.2-c",
                stratum=split_name,
                corpus="voynich_ZL3b_P",
                variant=rep_key,
                n_items=m["n_pairs"],
                rep_obs=m["rep_obs"],
                rep_exp=m["rep_exp"],
                suppression_ratio=m["suppression_ratio"],
                p_value=m["p_suppress"],
                p_adjusted="",
                verdict=vc if split_name == "Validation" else "",
            )
    for framing in ("fixed_8", "val_template"):
        for lang in sc.GREEN_LANGS:
            m = h12_2c["green_controls"][framing][lang]
            _row(
                hypothesis="H12.2-c",
                stratum=f"GREEN_{framing}",
                corpus=f"green_{lang}",
                variant=framing,
                n_items=m["n_pairs"],
                rep_obs=m["rep_obs"],
                rep_exp=m["rep_exp"],
                suppression_ratio=m["suppression_ratio"],
                p_value=m["p_suppress"],
                p_adjusted="",
                verdict=vc if framing == "fixed_8" else "SECONDARY_TEMPLATE",
            )

    return rows


def run_experiment(out_dir=OUT, *, seed=SEED):
    _verify_protocol()
    guard = HoldoutGuard()
    raw_zl3b = green_tx.checked(green_tx.FILE.read_bytes())
    corpora = green_corpora.load(fetch=False)
    group_sections = sc.load_split_group_sections(SPLIT_MANIFEST)

    # Stage 1: Development ONLY -> freeze BPE-14 + R1_merge.
    stage1 = fit_and_freeze_development(raw_zl3b, guard, seed=seed)
    print(f"Stage 1 frozen: {stage1['freeze_sha256']}", flush=True)

    # Stage 2: Validation ONLY -> evaluate H12.2-a, H12.2-b (secondary), H12.2-c.
    val_p_lines, val_tx_counts, val_groups = _decode_validation_stage2(
        raw_zl3b, guard, stage1["dev_tx_counts"]
    )
    val_r0_words = [w for ln in val_p_lines for w in ln["words"] if w]
    val_r1_lines, val_r1_merges = popt.apply_r1_merge(val_p_lines, stage1["frozen_r1_rules"])

    h12_2a = sc.evaluate_h12_2a(
        stage1["dev_r0_words"], val_r0_words, stage1["frozen_bpe14"], corpora, seed=seed
    )
    h12_2b_primary = stage1["h12_2b_primary"]
    h12_2b_secondary = sc.evaluate_h12_2b_val_currier_b(val_p_lines, group_sections, seed=seed)
    h12_2c = sc.evaluate_h12_2c(
        stage1["dev_p_lines"],
        stage1["dev_r1_lines"],
        val_p_lines,
        val_r1_lines,
        corpora,
        seed=seed,
    )

    if guard.log:
        raise ValueError(f"Unexpected holdout access: {guard.log}")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_rows = _build_csv_rows(h12_2a, h12_2b_primary, h12_2b_secondary, h12_2c)
    csv_sha = _write_csv_lf(out_dir / "metrics.csv", csv_rows)

    summary = {
        "experiment": "exp16_v12_2_structural_contradictions",
        "protocol_file": "hypotheses/H12.2-structural-contradictions.md",
        "protocol_sha256": PROTOCOL,
        "seed": seed,
        "sources": {
            "ZL3b": green_tx.PIN,
            "green_corpora": green_corpora.PIN,
            "split_locked": _sha256_bytes(SPLIT_MANIFEST.read_bytes()),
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
        "frozen_bpe14": {
            "k": stage1["frozen_bpe14"]["k"],
            "sha256": stage1["frozen_bpe14"]["sha256"],
            "merges": stage1["frozen_bpe14"]["merges"],
        },
        "frozen_r1_rules": {
            "sha256": stage1["frozen_r1_rules"]["sha256"],
            "rules_1_count": len(stage1["frozen_r1_rules"]["rules_1"]),
            "rules_2_count": len(stage1["frozen_r1_rules"]["rules_2"]),
            "dev_applied_merges": stage1["dev_r1_merges"],
            "val_applied_merges": val_r1_merges,
        },
        "h12_2a": h12_2a,
        "h12_2b": {
            "primary_dev_hand2": h12_2b_primary,
            "secondary_val_currier_b": h12_2b_secondary,
        },
        "h12_2c": h12_2c,
        "decisions": {
            "H12_2a": h12_2a["decision"]["verdict"],
            "H12_2b": h12_2b_primary["decision"]["verdict"],
            "H12_2c": h12_2c["decision"]["verdict"],
        },
        "files": {
            "metrics.csv": csv_sha,
        },
    }
    clean, _ = _write_json_lf(out_dir / "summary.json", summary)
    print(
        f"Exp16 complete: H12.2-a={summary['decisions']['H12_2a']}, "
        f"H12.2-b={summary['decisions']['H12_2b']}, "
        f"H12.2-c={summary['decisions']['H12_2c']}",
        flush=True,
    )
    return clean


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run Exp16 (V12.2 Three Structural Contradictions & Natural-Language Separation)."
    )
    parser.add_argument("--out", type=Path, default=OUT, help="Output directory")
    args = parser.parse_args(argv)
    run_experiment(args.out)


if __name__ == "__main__":
    main()
