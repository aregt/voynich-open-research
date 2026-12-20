# V8.2 / Exp10 — Compound Two-Stage Encodings & Non-Linguistic Generators vs. Round 7 Boundary + V7.0/V8.0 Battery

- **Preregistration:** [H8.2-compound-and-boundary.md](../../hypotheses/H8.2-compound-and-boundary.md) (sealed at commit `b839457`, Git blob `c62c96c75a913d66645179959d93eef7845cdef0`, LF SHA-256 `2dfb15667683fec15f9e1c18dc38e0e246648d891abc6c5bf1fe90a03e922395`, untouched)
- **Post-hoc audit amendment:** [H8.2-amendment-p1.md](../../hypotheses/H8.2-amendment-p1.md) (closes `VO-Audit-V8.2-Sol`: P1-01 two-stage parsing, P1-02 single-pass `1x` non-repeating placement, P2-01 `207` Validation Currier B lines, P2-02 real `ZL3b` Axis 1 `enriched` permutation `p`, P2-03 winner pool restricted to Families A & B)
- **Fixed seed:** `20261220`
- **Verdict:** **`H0_RETAINED`** (`0` candidates reached `4/4` axes on Validation)
- **Family comparison:** **`ABSTAIN_BELOW_2_AXES`** (best Family A `C02/it` = `1/4` axes; best Family B `G02_cardan_grille` = `1/4` axes)
- **Hold-out integrity:** `0` decoded accesses across all `11` locked Prospective Hold-out groups (`1,126` `ZL3b` loci skipped undecoded; `1` unassigned `f116v` locus skipped undecoded per `H7.0-amendment-f116v.md`). Stage 1 (`fit_and_freeze_development`) also defers all `926` `Validation` loci undecoded until freezing completes; Stage 2 defers all `3,332` `Development` loci.
- **Frozen Development tables SHA-256:** `9968ac27fa1077300fa3c339d3db6d180f662c45d5a09f3393027316ca3cfbb1`

## 1. Objective & Design

Building on `V7.0` (`OrdViol` slot grammar + stratified distant MI) and `V8.0` (7-metric structural distance), `Exp10` incorporates two structural boundary tests inspired by `alxbouchard/voynich-research` Round 7:

1. **Axis 1 (Line-End vs. Paragraph-End):** Currier B `P`-layer continuing lines (`<$>` absent) vs. paragraph-final lines (`<$>` present), measuring both raw `m`/`g` percentage-point difference (compared to the Round 7 `+16.26 pp` reference) and Development-frozen top-2 line-end-enriched sign classes (`>= +5.0 pp`, permutation `p <= 0.05`).
2. **Axis 2 (Word-Boundary Transition):** Within-line consecutive pairs `(w_i, w_{i+1})`, measuring raw `n -> o/qo` vs. `l -> o/qo` (all-layer and Currier B), alphabet-invariant Development-frozen equivalent contrast (`>= +5.0 pp`, permutation `p <= 0.05`), and physical folio-group consistency on real `ZL3b`.
3. **Axis 3 (`V7.0` Slot Grammar & Distant MI):** `OrdViol` inside `[0.12, 0.20]` AND stratified permutation MI (`d = 2, 3, 4`, `199` draws, Bonferroni `x3`) all `excess > 0` and `p_bonf <= 0.05`.
4. **Axis 4 (`V8.0` 7-Metric Distance):** Exact `exp07` 7-group RMS standardized distance against `ZL3b` (`7/7` bands met AND strictly lower Validation distance than single-stage `M03` mean `2.422`).

Two competitor families were evaluated against single-stage `V8.0` baselines (`M03`, `M12`, `M05`; excluded from the `complete_winners_4_of_4` winner pool per `H8.2-amendment-p1.md` P2-03):
- **Family A (Two-Stage Compound Encodings on GREEN `tr`, `la`, `it`, `fi`, single-pass `1x` non-repeating placement):** `C01` (`M03 -> M12`), `C02` (`M03 -> M05`), `C03` (`M12 -> M05`). Each Validation prose corpus (`1,000` words) fills `81` continuing + `23` paragraph-final template lines with zero repetition.
- **Family B (Non-Linguistic Generators calibrated strictly on `ZL3b` Dev):** `G01_timm_schinner` (copy-and-mutate self-citation) and `G02_cardan_grille` (Rugg-style `12 x 12` morpheme-slot table), matching the full `ZL3b` geometry (`6,326` Validation tokens).

## 2. Real `ZL3b` Baseline & Round 7 Comparison

| Split | Currier B Lines (`P`-layer) | A1 `m`/`g` Cont % | A1 `m`/`g` Para % | A1 `m`/`g` Diff (pp) | A1 Enriched (`m`/`l`) Diff (pp) | A2 `n->o/qo` vs `l->o/qo` All (pp) | A2 Currier B (pp) | A2 Equiv (`y`/`n->o/qo`) (pp) | `OrdViol` (approx / exact) | MI `d2/d3/d4` Excess (bits) | Folio-Group Consistency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Dev** (`31` grp) | `2,082` (`1,762`) | `21.01%` | `8.57%` | **`+12.44`** (`p=0.005`) | **`+16.06`** (`p=0.005`) | **`+10.40`** | **`+11.47`** | **`+9.34`** (`p=0.005`) | `0.160` / `0.145` | `+0.774 / +0.442 / +0.229` | `25/31` pos (mean `+8.10 pp`) |
| **Val** (`10` grp) | **`207`** (`207`) | `22.08%` | `13.21%` | **`+8.87`** (`p=0.155`) | **`+7.82`** (`p=0.165`) | **`+8.84`** | **`+13.96`** | `+3.22` (`p=0.035`) | `0.187` / `0.160` | `+0.727 / +0.409 / +0.213` | `7/10` pos (mean `+5.25 pp`, `p=0.0576`) |

*Reference note:* On `ZL3b` Development Currier B `P`-layer lines (`n_cont = 1,447`, `n_para = 315`), the `m`/`g` continuing-vs-paragraph-end gap (`+12.44 pp`, `p = 0.005`) matches the direction and magnitude of the `alxbouchard` Round 7 reference (`+16.26 pp`), with `m` and `l` emerging automatically as the Development-frozen top-2 enriched signs (`+16.06 pp`, `p = 0.005`). On Validation (`207` Currier B lines, all `P`-layer: `n_cont = 154`, `n_para = 53`; correcting the `>300` estimate in original `H8.2` Section 4.3 per P2-01), direction persists (`+8.87 pp`, `p = 0.155`; enriched `+7.82 pp`, `p = 0.165`) with wider sampling variance. Across physical folio groups, `n -> o/qo` exceeds `l -> o/qo` in `25/31` Development groups and `7/10` Validation groups (exact `2^10` sign-flip `p = 0.0576`).

## 3. Side-by-Side Validation Comparison (All 4 Axes)

Single-pass (`1x`, non-repeating) evaluation. Mean across 4 languages for `Baseline` and `Family A`; single synthetic corpus for `Family B`.

| Family | Model | Dev `V8.0` Dist | Val `V8.0` Dist | Improved vs `M03` | A1 `m`/`g` (pp) | A1 Enriched (pp) | A2 Equiv (pp) | A2 Raw B (pp) | `OrdViol` (Val) | Pass Counts `[A1, A2, A3, A4]` | Best Cell |
|---|---|---:|---:|:---:|---:|---:|---:|---:|---:|:---:|---|
| Real | **`ZL3b`** | `0.000` | `0.000` | — | **`+8.87`** | **`+7.82`** | `+3.22` | **`+13.96`** | **`0.187`** | — | Dev `4/4`, Val `2/4` |
| Baseline | `M03` | `2.472` | `2.422` | ref | `-0.98` | `-0.59` | `-1.14` | `-1.59` | `0.266` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Baseline | `M12` | `2.509` | `2.183` | Yes | `+0.62` | `+3.81` | `+1.04` | `+7.74` | `0.320` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Baseline | `M05` | `2.643` | `2.364` | Yes | `0.00` | `-0.89` | `+3.16` | `0.00` | `0.305` | `[0, 2, 0, 0]` | `1/4` (`it`) |
| Family A | **`C01`** (`M03->M12`) | `2.693` | `2.656` | No | `-0.81` | `+8.47` | `+3.88` | `-0.37` | `0.246` | `[0, 0, 0, 0]` | `0/4` (`tr`) |
| Family A | **`C02`** (`M03->M05`) | `2.619` | `2.728` | No | `0.00` | `-1.33` | `+4.45` | `0.00` | `0.268` | `[0, 1, 0, 0]` | `1/4` (`it`) |
| Family A | **`C03`** (`M12->M05`) | `2.623` | `2.343` | Yes | `0.00` | `+1.33` | `-1.03` | `0.00` | `0.292` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Family B | **`G01_timm_schinner`** | `4.505` | `4.039` | No | `-1.24` | `-8.42` | `+1.52` | `-5.05` | `0.447` | `[0, 0, 0, 0]` | `0/4` |
| Family B | **`G02_cardan_grille`** | `2.471` | **`1.714`** | **Yes** | `-3.65` | `-4.93` | `-1.73` | `-2.31` | **`0.176`** | `[0, 0, 1, 0]` | `1/4` |

## 4. Key Scientific Findings

1. **Two-stage compounding still does NOT close the gap to Voynich after removing cyclic repetition.** Single-pass `C01` (`M03 -> M12`) keeps `OrdViol` at `0.246` (above `[0.12, 0.20]`) and worsens `V8.0` distance (`2.656` vs. `2.183` for `M12` alone). Although `C01` shows a positive mean Axis 1 enriched difference (`+8.47 pp`), none of its 4 languages reaches `p <= 0.05` (`0/4` Axis 1 passes; best `C01/tr` has `p = 0.065`). Adding `M05` front/back splitting (`C02`, `C03`) inflates `MI_d2/d3/d4` (`1.271–1.784` bits for `C02`, `0.682–1.330` bits for `C03`) — overshooting Voynich's `0.890 / 0.543 / 0.320` bits. Only `C02/it` clears a single axis (`1/4`, Axis 2 `+7.35 pp`, `p = 0.050`).
2. **Naive Timm–Schinner copy-and-mutate (`G01`) fails catastrophically (`0/4` axes).** Copying and mutating 1–2 slots destroys slot rigidity (`OrdViol = 0.447`), collapses the Zipf slope (`-0.470` vs. `-0.713`) and `top100` mass (`0.125` vs. `0.399`), yields the worst `V8.0` distance (`4.039`), and produces no boundary asymmetry.
3. **A Cardan grille (`G02`) captures slot rigidity but misses everything else.** `G02_cardan_grille` achieves the lowest `V8.0` Validation distance (`1.714`) and is the **only** model to pass Axis 3 (`OrdViol = 0.176`, MI `d2/d3/d4` all `p_bonf = 0.015`). However, it produces **zero** line-end/paragraph-end asymmetry (`-3.65 pp`), **zero** word-boundary transition (`-2.31 pp`), severely compressed word-length spread (`SD_L = 0.894` vs. `1.884`), flat Zipf (`-0.396` vs. `-0.713`), and virtually no 3-line repetition (`0.0035` vs. `0.1255`).
4. **Conclusion:** Removing cyclic word wrap-around and isolating Development/Validation into two byte-level stages preserves the qualitative conclusion unchanged. Under `H8.2` and `H8.2-amendment-p1.md`, **`H0` is retained** (`0` candidates at `4/4`) and family comparison **abstains** (`ABSTAIN_BELOW_2_AXES`).

## 5. Reproduction & Outputs

- `results/v8_2_compound_boundary/summary.json`
- `results/v8_2_compound_boundary/metrics.csv` (`54` rows, SHA-256 `f41163f0ad7a0ddfded4390cb9fb2969f2c2bd9e2508b428a0a8ab7c82b09239`)
- Byte-identical across `PYTHONHASHSEED=11` and `PYTHONHASHSEED=99`.
