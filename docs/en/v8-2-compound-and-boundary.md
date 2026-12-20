# V8.2 / Exp10 — Compound Two-Stage Encodings & Non-Linguistic Generators vs. Round 7 Boundary + V7.0/V8.0 Battery

- **Preregistration:** [H8.2-compound-and-boundary.md](../../hypotheses/H8.2-compound-and-boundary.md) (sealed at commit `b839457`, LF SHA-256 `2dfb15667683fec15f9e1c18dc38e0e246648d891abc6c5bf1fe90a03e922395`)
- **Fixed seed:** `20261220`
- **Verdict:** **`H0_RETAINED`** (`0` candidates reached `4/4` axes on Validation)
- **Family comparison:** **`ABSTAIN_BELOW_2_AXES`** (best Family A `C01/tr` = `1/4` axes; best Family B `G02_cardan_grille` = `1/4` axes)
- **Hold-out integrity:** `0` decoded accesses across all `11` locked Prospective Hold-out groups (`1,126` `ZL3b` loci skipped undecoded; `1` unassigned `f116v` locus skipped undecoded per `H7.0-amendment-f116v.md`).
- **Frozen Development tables SHA-256:** `f276df6bb8b09c30e0bde4c58477de4c68b195a8ad97a00b024a50a146ce406d`

## 1. Objective & Design

Building on `V7.0` (`OrdViol` slot grammar + stratified distant MI) and `V8.0` (7-metric structural distance), `Exp10` incorporates two structural boundary tests inspired by `alxbouchard/voynich-research` Round 7:

1. **Axis 1 (Line-End vs. Paragraph-End):** Currier B `P`-layer continuing lines (`<$>` absent) vs. paragraph-final lines (`<$>` present), measuring both raw `m`/`g` percentage-point difference (compared to the Round 7 `+16.26 pp` reference) and Development-frozen top-2 line-end-enriched sign classes (`>= +5.0 pp`, permutation `p <= 0.05`).
2. **Axis 2 (Word-Boundary Transition):** Within-line consecutive pairs `(w_i, w_{i+1})`, measuring raw `n -> o/qo` vs. `l -> o/qo` (all-layer and Currier B), alphabet-invariant Development-frozen equivalent contrast (`>= +5.0 pp`, permutation `p <= 0.05`), and physical folio-group consistency on real `ZL3b`.
3. **Axis 3 (`V7.0` Slot Grammar & Distant MI):** `OrdViol` inside `[0.12, 0.20]` AND stratified permutation MI (`d = 2, 3, 4`, `199` draws, Bonferroni `x3`) all `excess > 0` and `p_bonf <= 0.05`.
4. **Axis 4 (`V8.0` 7-Metric Distance):** Exact `exp07` 7-group RMS standardized distance against `ZL3b` (`7/7` bands met AND strictly lower Validation distance than single-stage `M03` mean `2.420`).

Two competitor families were evaluated against single-stage `V8.0` baselines (`M03`, `M12`, `M05`):
- **Family A (Two-Stage Compound Encodings on GREEN `tr`, `la`, `it`, `fi`):** `C01` (`M03 -> M12`), `C02` (`M03 -> M05`), `C03` (`M12 -> M05`).
- **Family B (Non-Linguistic Generators calibrated strictly on `ZL3b` Dev):** `G01_timm_schinner` (copy-and-mutate self-citation) and `G02_cardan_grille` (Rugg-style `12 x 12` morpheme-slot table).

## 2. Real `ZL3b` Baseline & Round 7 Comparison

| Split | A1 `m`/`g` Cont % | A1 `m`/`g` Para % | A1 `m`/`g` Diff (pp) | A1 Enriched (`m`/`l`) Diff (pp) | A2 `n->o/qo` vs `l->o/qo` All (pp) | A2 Currier B (pp) | A2 Equiv (`y`/`n->o/qo`) (pp) | `OrdViol` (approx / exact) | MI `d2/d3/d4` Excess (bits) | Folio-Group Consistency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Dev** (`31` grp) | `21.01%` | `8.57%` | **`+12.44`** (`p=0.005`) | **`+16.06`** | **`+10.40`** | **`+11.47`** | **`+9.34`** (`p=0.005`) | `0.160` / `0.145` | `+0.774 / +0.442 / +0.229` | `25/31` pos (mean `+8.10 pp`) |
| **Val** (`10` grp) | `22.08%` | `13.21%` | **`+8.87`** (`p=0.155`) | **`+7.82`** | **`+8.84`** | **`+13.96`** | `+3.22` (`p=0.035`) | `0.187` / `0.160` | `+0.727 / +0.409 / +0.213` | `7/10` pos (mean `+5.25 pp`, `p=0.0576`) |

*Reference note:* On `ZL3b` Development Currier B `P`-layer lines (`n_cont = 1,447`, `n_para = 315`), the `m`/`g` continuing-vs-paragraph-end gap (`+12.44 pp`) matches the direction and magnitude of the `alxbouchard` Round 7 reference (`+16.26 pp`), with `m` and `l` emerging automatically as the Development-frozen top-2 enriched signs (`+16.06 pp`). On Validation (`n_cont = 154`, `n_para = 53`), direction persists (`+8.87 pp`) with wider sampling variance. Across physical folio groups, `n -> o/qo` exceeds `l -> o/qo` in `25/31` Development groups and `7/10` Validation groups (exact `2^10` sign-flip `p = 0.0576`).

## 3. Side-by-Side Validation Comparison (All 4 Axes)

Mean across 4 languages for `Baseline` and `Family A`; single synthetic corpus for `Family B`.

| Family | Model | Dev `V8.0` Dist | Val `V8.0` Dist | Improved vs `M03` | A1 `m`/`g` (pp) | A1 Enriched (pp) | A2 Equiv (pp) | A2 Raw B (pp) | `OrdViol` (Val) | Pass Counts `[A1, A2, A3, A4]` | Best Cell |
|---|---|---:|---:|:---:|---:|---:|---:|---:|---:|:---:|---|
| Real | **`ZL3b`** | `0.000` | `0.000` | — | **`+8.87`** | **`+7.82`** | `+3.22` | **`+13.96`** | **`0.187`** | — | Dev `4/4`, Val `2/4` |
| Baseline | `M03` | `2.472` | `2.420` | ref | `+0.11` | `+0.97` | `-1.29` | `-1.17` | `0.265` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Baseline | `M12` | `2.505` | `2.179` | Yes | `+0.18` | `+0.15` | `+1.49` | `+8.14` | `0.319` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Baseline | `M05` | `2.640` | `2.362` | Yes | `0.00` | `-5.13` | `+2.33` | `0.00` | `0.305` | `[0, 1, 0, 0]` | `1/4` (`fi`) |
| Family A | **`C01`** (`M03->M12`) | `2.693` | `2.655` | No | `-0.14` | `+1.98` | `+4.36` | `-0.07` | `0.246` | `[0, 1, 0, 0]` | `1/4` (`tr`) |
| Family A | **`C02`** (`M03->M05`) | `2.612` | `2.728` | No | `0.00` | `+4.24` | `+3.70` | `0.00` | `0.268` | `[1, 1, 0, 0]` | `1/4` (`la`) |
| Family A | **`C03`** (`M12->M05`) | `2.622` | `2.342` | Yes | `0.00` | `+0.15` | `-1.45` | `0.00` | `0.292` | `[0, 1, 0, 0]` | `1/4` (`fi`) |
| Family B | **`G01_timm_schinner`** | `4.505` | `4.039` | No | `-1.24` | `-8.42` | `+1.52` | `-5.05` | `0.447` | `[0, 0, 0, 0]` | `0/4` |
| Family B | **`G02_cardan_grille`** | `2.471` | **`1.714`** | **Yes** | `-3.65` | `-4.93` | `-1.73` | `-2.31` | **`0.176`** | `[0, 0, 1, 0]` | `1/4` |

## 4. Key Scientific Findings

1. **Two-stage compounding does NOT close the gap to Voynich.** Although `C01` (`M03 -> M12`) trims `OrdViol` slightly relative to single-stage baselines (`0.246` vs. `0.265`–`0.319`), it remains well above the `[0.12, 0.20]` target band and worsens `V8.0` distance (`2.655` vs. `2.179` for `M12` alone). Adding `M05` front/back splitting (`C02`, `C03`) inflates `MI_d2/d3/d4` to `~0.8–1.8` bits — overshooting Voynich's `0.89 / 0.54 / 0.32` bits.
2. **Naive Timm–Schinner copy-and-mutate (`G01`) fails catastrophically (`0/4` axes).** Copying and mutating 1–2 slots destroys slot rigidity (`OrdViol = 0.447`), collapses the Zipf slope (`-0.470` vs. `-0.713`) and `top100` mass (`0.125` vs. `0.399`), yields the worst `V8.0` distance (`4.039`), and produces no boundary asymmetry.
3. **A Cardan grille (`G02`) captures slot rigidity but misses everything else.** `G02_cardan_grille` achieves the lowest `V8.0` Validation distance (`1.714`) and is the **only** model to pass Axis 3 (`OrdViol = 0.176`, MI `d2/d3/d4` all `p_bonf = 0.015`). However, it produces **zero** line-end/paragraph-end asymmetry (`-3.65 pp`), **zero** word-boundary transition (`-2.31 pp`), severely compressed word-length spread (`SD_L = 0.894` vs. `1.884`), flat Zipf (`-0.396` vs. `-0.713`), and virtually no 3-line repetition (`0.0035` vs. `0.1255`).
4. **Conclusion:** Real Voynich occupies a joint intersection of **slot rigidity** (which natural-language encodings miss), **Zipf/length/3-line-repetition structure** (which a fixed Cardan grille misses), and **line-end/word-boundary asymmetries** (which neither family generates). Under `H8.2`, **`H0` is retained** and family comparison **abstains** (`ABSTAIN_BELOW_2_AXES`).

## 5. Reproduction & Outputs

- `results/v8_2_compound_boundary/summary.json`
- `results/v8_2_compound_boundary/metrics.csv` (`54` rows, SHA-256 `a2e17de40e786c953a35f6925f120242d7b62a3f28b9b77571effca85bd0700f`)
- Byte-identical across `PYTHONHASHSEED=11` and `PYTHONHASHSEED=99`.
