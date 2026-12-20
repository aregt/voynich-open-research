# V8.3 / Exp11 — Line-Width-Sensitive Medieval Scribal Abbreviation & Boundary Transition Model

- **Preregistration:** [H8.3-line-end-abbreviation.md](../../hypotheses/H8.3-line-end-abbreviation.md) (sealed at commit `04788e1`, LF SHA-256 `ae6e346ffc6ad68de73c7bf9080cfcc06a6ed959e4d54bd8eb616f797a834baf`, untouched)
- **Fixed seed:** `20261221`
- **Primary linguistic base:** `M12` (lowest `V8.0` Validation distance among single-stage baselines in `V8.2 / Exp10`: `2.183`)
- **Verdict:** **`H0_RETAINED`** (`0` candidates reached `4/4` axes on Validation)
- **Family comparison:** **`FamilyN_Control`** (`S03 = G02+LineEnd`: `2/4` axes, Val `V8.0` distance `1.688` vs. best linguistic candidate `S02/la`: `2/4` axes, Val `V8.0` distance `2.089`)
- **Hold-out & Validation Stage-1 integrity:** `0` decoded accesses across all `11` locked Prospective Hold-out groups (`1,126` `ZL3b` loci + `1` unassigned `f116v` locus skipped undecoded). Stage 1 (`fit_and_freeze_development`) defers all `926` `Validation` loci undecoded until freezing completes; Stage 2 defers all `3,332` `Development` loci.
- **Frozen Development tables SHA-256:** `9c0e26102d07805834d6086fc9e563e4417032f60e2a7139a2f8300230705de5`

## 1. Objective & Design

Building on `V8.2 / Exp10`, `Exp11` tests whether adding a deterministic **line-width-sensitive medieval scribal abbreviation (right-margin suspension)** rule — with or without a deterministic **within-line word-boundary assimilation** rule — enables either natural-language encodings (`M12` on GREEN `tr`, `la`, `it`, `fi`) or a non-linguistic Cardan grille (`G02_cardan_grille`) to pass all `4` axes of the unchanged `boundary_battery.py` suite simultaneously:

- **`S01` (`FamilyL_Scribal`):** `M12` (single-pass `1x`, no cyclic repetition) + right-margin line-end suspension calibrated strictly on Development continuing lines (75th-percentile character width `margin_width_q`, `len(last_word) >= 3`, tail replaced by `"m"` on continuing lines only; `0%` on paragraph-final lines).
- **`S02` (`FamilyL_Scribal`):** `S01` + deterministic left-to-right within-line word-boundary assimilation (`trigger_final` -> `assimilated_inits` rewritten to `target_init`, all calibrated strictly on `S01` Development lines).
- **`S03` (`FamilyN_Control`):** `G02_cardan_grille` (seed `20261221`) + the **exact same** right-margin line-end suspension rule (`margin_width_q = 65` on `1,447` Dev continuing lines).
- **Reference baselines (excluded from winner pool and family comparison):** Real `ZL3b`, `M12` (`4` languages), and `G02_cardan_grille`.

## 2. Side-by-Side Validation Comparison (All 4 Axes)

Single-pass (`1x`, non-repeating) evaluation on `ZL3b` Validation (`10` physical groups, **`207`** Currier B `P`-layer lines: `154` continuing + `53` paragraph-final). Means across `4` languages for `M12`, `S01`, and `S02`; single synthetic corpus for `G02_cardan_grille` and `S03`.

| Family | Model | Dev `V8.0` Dist | Val `V8.0` Dist | Improved vs `M12` | A1 `m`/`g` (pp) | A1 Enr (pp) | A2 Equiv (pp) | A2 Raw B (pp) | `OrdViol` | `Zipf` | `SD_L` | `rep3` | Pass `[A1,A2,A3,A4]` | Best Cell |
|---|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|---|
| Real | **`ZL3b`** | `0.000` | `0.000` | — | **`+8.87`** (`p=0.090`) | `+7.82` (`p=0.175`) | `+3.22` (`p=0.025`) | **`+13.96`** | **`0.187`** | **`-0.713`** | **`1.884`** | **`0.1255`** | — | Dev `4/4`, Val `2/4` |
| Baseline | `M12` | `2.509` | `2.183` | ref | `+0.62` | `+3.81` | `+1.04` | `+7.74` | `0.320` | `-0.560` | `2.752` | `0.1812` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Baseline | `G02_cardan_grille` | `2.564` | `1.716` | Yes | `-4.24` | `+8.67` | `-0.63` | `+1.46` | **`0.174`** | `-0.400` | `0.886` | `0.0022` | `[0, 0, 1, 0]` | `1/4` |
| `FamilyL_Scribal` | **`S01`** (`M12+LineEnd`) | `2.546` | `2.199` | No | `+32.41` | `+33.00` | `+1.04` | `+7.74` | `0.322` | `-0.547` | `2.746` | `0.1765` | `[4, 0, 0, 0]` | `1/4` (`la`) |
| `FamilyL_Scribal` | **`S02`** (`S01+Boundary`) | `2.568` | `2.205` | No | `+32.41` | `+33.00` | `+18.33` | `+7.74` | `0.326` | `-0.540` | `2.746` | `0.1670` | `[4, 4, 0, 0]` | `2/4` (`la`) |
| `FamilyN_Control` | **`S03`** (`G02+LineEnd`) | `2.379` | **`1.688`** | **Yes** | `+31.48` | `+29.96` | `-0.63` | `+1.46` | **`0.174`** | `-0.467` | `0.889` | `0.0027` | `[1, 0, 1, 0]` | **`2/4`** (`1.688`) |

## 3. Key Scientific Findings

1. **Line-end suspension triggers Axis 1 universally — on both natural language and non-linguistic grilles.** Applying the 75th-percentile right-margin rule lifts Axis 1 from `0/4` to `4/4` passes for `S01` (`+32.41 pp` raw `m`/`g`, `+33.00 pp` enriched; `0.0%` on paragraph-final lines) and lifts `S03` (`G02+LineEnd`) to `+31.48 pp` raw `m`/`g` (`p = 0.005`, up from `-4.24 pp` on `G02`). Because the effect is purely geometric, **it slightly over-shoots real `ZL3b`** (`+8.87 pp` Val / `+12.44 pp` Dev) and does not discriminate linguistic from non-linguistic generation.
2. **Word-boundary assimilation (`S02`) satisfies Axis 2 but cannot fix slot grammar or global geometry.** `S02` passes both Axis 1 (`4/4`) and Axis 2 (`4/4`, mean `+18.33 pp` equiv contrast, all `p <= 0.020`), reaching `2/4` axes on every language (`tr/la/it/fi`). However, neither suspension nor boundary assimilation touches `OrdViol` (`0.322–0.326` vs. `[0.12, 0.20]`) or the `V8.0` 7-metric distance (`2.199–2.205`, slightly *worse* than `M12` alone `2.183`).
3. **Non-linguistic `S03` (`G02+LineEnd`) wins the preregistered tie-break — yet still fails cleanly on Axes 2 and 4.** Adding line-end suspension to `G02` drops its Validation `V8.0` distance from `1.716` to `1.688` (Zipf moves from `-0.400` to `-0.467`) and passes `2/4` axes (Axes 1 and 3), beating `S02/la` (`2/4`, `2.089`) under `H8.3` Decision Question 2. Even so, `S03` completely misses Axis 2 (`-0.63 pp` equiv, `+1.46 pp` raw B vs. `ZL3b` `+13.96 pp`), word-length spread (`SD_L = 0.889` vs. `1.884`), Zipf slope (`-0.467` vs. `-0.713`), and 3-line repetition (`0.0027` vs. `0.1255`).
4. **Conclusion:** Right-margin scribal suspension and local boundary assimilation explain the *existence* of Axes 1 and 2 mechanically, but **neither linguistic `M12`-based scribal models (`S01`/`S02`) nor a suspension-equipped Cardan grille (`S03`) reproduce all 4 axes together**. Under `H8.3`, **`H0` is retained** (`0` models at `4/4`).

## 4. Reproduction & Outputs

- `results/v8_3_line_end/summary.json`
- `results/v8_3_line_end/metrics.csv` (`30` rows, SHA-256 `1de3e002287c58a015e38b9a65e2bb3ea4e0f74660a4af3a030e54e981f48ac6`)
- Byte-identical across `PYTHONHASHSEED=11` and `PYTHONHASHSEED=99`.
