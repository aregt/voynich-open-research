# V9.0 · Blind LLaDA2.1-mini Syntax Coherence & BECDA Separation (Exp09)

**`H0` is retained.** Under ADR-003, local `LLaDA2.1-mini` weights were unlocked strictly for non-generative, blind bidirectional masked pseudo-log-likelihood (PLL) scoring. None of the four frozen V8.1 target-language mappings passed both the within-line word-order shuffle test and the null-mapping control (`F2_null_ctrl`).

[H9.0 preregistration](../../hypotheses/H9.0-llada-blind-syntax.md) (`a9e33f9`) · [ADR-003](../adr/ADR-003-llada-and-becda-separation.md) · base `v8.1.0` (`47e3a67`) · [Türkçe](../tr/v9-0-llada-blind-syntax.md)

## 1. Positive Natural-Language Calibration (Sanity Check)

Ten consecutive 7-word lines each from the `GREEN` Validation tails of Turkish (`tr`), Latin (`la`), and Italian (`it`) (`30` line pairs) were scored with the exact same `LLaDA2.1-mini` PLL pipeline:

| Language | Lines | `PLL_real` | `PLL_shuf` | Mean `Δ_order` | Positive Lines | Calibration |
|---|---:|---:|---:|---:|---:|---|
| `tr` (Turkish) | 10 | -7.4938 | -7.6895 | **+0.1956** | 7/10 | PASS |
| `la` (Latin) | 10 | -8.1880 | -8.3884 | **+0.2004** | 7/10 | PASS |
| `it` (Italian) | 10 | -7.8878 | -7.9314 | **+0.0436** | 5/10 | PASS |

All three natural languages scored higher in true word order than in shuffled word order (`3/3` sanity passed).

## 2. Voynich `ZL3b` Validation Results (40 Lines × 5 Frozen Mappings)

All 11 Prospective Hold-out groups (`1,126` `ZL3b` loci) and `f116v` were excluded before body decoding (`holdout_access = []`).

| Candidate Mapping (frozen V8.1) | `PLL_real` | `PLL_shuf` | Mean `Δ_order` | Positive Lines | `order` p / BH q | `vs_null` Mean / p | Pass |
|---|---:|---:|---:|---:|---:|---:|---|
| `F2_tur_dict` (V8.1 exploratory lead) | -6.4533 | -6.4939 | +0.0406 | 26/40 | 0.0968 / 0.7743 | -0.0885 / 0.9867 | No |
| `F1_tur_prose` | -6.5320 | -6.5756 | +0.0436 | 21/40 | 0.1996 / 0.7983 | -0.0854 / 0.9314 | No |
| `F2_hun_dict` | -6.6982 | -6.6846 | -0.0136 | 17/40 | 0.6815 / 0.9999 | -0.1426 / 0.9999 | No |
| `F2_ita_dict` | -6.6162 | -6.6100 | -0.0062 | 22/40 | 0.5784 / 0.9999 | -0.1352 / 0.9997 | No |
| `F2_null_ctrl` (shuffled-Voynich null) | -6.1334 | -6.2625 | **+0.1290** | **31/40** | *(control)* | *(control)* | — |

**Key methodological finding:** Although `F2_tur_dict` (`+0.0406`, `26/40`, `p = 0.0968`) and `F1_tur_prose` (`+0.0436`, `21/40`, `p = 0.1996`) showed small raw order deltas, the null-control mapping learned on shuffled Voynich (`F2_null_ctrl`) scored **`+0.1290` (`31/40`)**, outperforming all four real target-language mappings. This demonstrates that local Voynich line-level repetitions can induce spurious positive LLM order deltas unless controlled by a matched null mapping.

## 3. BECDA Deterministic Arbiter Layer (ADR-003 Layer 3)

Four isolated tenants ran `NullReferenceEngine` on structural line features plus train-only PLL quartiles (`no raw text`, deterministically randomized `1`/`2` ordinals, `BlindPrediction` enforced, exact 5+5 Validation group split), with `0` errors and `4/4 replay_identical = True`:
- `F2_tur_dict`, `F2_hun_dict`: `40/40` abstained (`0%` coverage).
- `F1_tur_prose`, `F2_ita_dict`: `1/40` scored (`1` correct, `2.5%` coverage, `39/40` abstained).

Near-total abstention confirms the absence of a reliable structural separation boundary and shows the deterministic arbiter refuses to fabricate confidence.

## 4. Reproduction

```sh
python -B experiments/exp09_v9_0_llada_syntax/run.py --replay-scores results/v9_0_llada_syntax/line_scores.csv
python -B -m unittest discover -s tests -p "test_v9_0_*.py"
```

Raw 230 line-pair scores are in [line_scores.csv](../../results/v9_0_llada_syntax/line_scores.csv); aggregate summary is in [summary.json](../../results/v9_0_llada_syntax/summary.json).
