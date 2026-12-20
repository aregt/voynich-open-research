# Exp13 (V11.1) — DR-005 Historical Systems: Milanese VC-Syllabic Cipher, Cappelli Medical Tachygraphy, Edge-Glyph Coupling (`I_edge`) & Illustrated vs. Unillustrated Internal Control

- **Branch:** `v11.1-dr005-vc-and-tachygraphy` (base `bc47417`, `v11.0.0`)
- **Preregistration:** [hypotheses/H11.1-dr005-vc-and-tachygraphy.md](../../hypotheses/H11.1-dr005-vc-and-tachygraphy.md) (sealed at commit `c35bad2`, LF SHA-256 `7f0d6003abb5a88674c5fafd87c8f14e9ebd29524319052ea31fea25143f270c`, unmodified)
- **Fixed seed:** `20261223` (`199` deterministic permutations per test)
- **Overall Verdict:** **`H0_RETAINED`** (`Q1 = H0_RETAINED_4AXIS`, `Q2 = MIXED_OR_INCONCLUSIVE`, `Q3 = ZL3B_EDGE_COUPLED`)

## 1. Governance, Two-Stage Isolation & Reproducibility

- **Two-stage byte-level parsing:** Stage 1 (`fit_and_freeze_development`) decoded only `Development` (`31` physical groups) and froze all `D01` Milanese codebooks, `D02` Cappelli tachygraphy tables and right-margin thresholds, `G02_cardan_grille` generator tables, `S03` line-end parameters, and `boundary_battery` sign classes via canonical SHA-256 (`frozen_tables_sha256 = 60b3f9ab25192fa09b731a3a1de64327a8e0d86141fe801e273c76cd2137d12d`). All `926` `Validation`, `1,126` `Prospective Hold-out`, and `1` `f116v` loci remained undecoded during Stage 1.
- **Zero Hold-out access:** Stage 2 decoded only `Validation` (`10` physical groups, `207` Currier B `P`-layer lines), leaving `1,126` `Prospective Hold-out` and `1` `f116v` loci skipped undecoded (`holdout_access = []`).
- **Single-pass (`1x`) placement:** GREEN prose (`tr`, `la`, `it`, `fi`) was placed once without wrap-around (`<= 4,000` Dev, `<= 1,000` Val tokens).
- **Determinism & clean CSV:** `PYTHONHASHSEED=11` and `PYTHONHASHSEED=99` produced byte-identical `results/v11_1_dr005/summary.json` and `results/v11_1_dr005/metrics.csv`. In `metrics.csv`, `p_adjusted` contains only genuine multiple-testing adjusted values (`BH-FDR`); unadjusted Real `ZL3b` rows leave `p_adjusted` blank (`""`).

## 2. Four-Axis Unified Battery & `I_edge` Validation Summary

| Model / Family | Lang | Val Axes | A1 (`pp`, `p`) | A2 (`pp`, `p`) | A3 (`OrdViol`) | A4 (`V8.0` dist) | `I_obs` (bits) | `I_shuf` (bits) | `Delta_I_edge` (bits) | `I_edge p` (`BH q`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Real `ZL3b` (Dev)** | voynich | `4/4` | `+12.44` (`0.005`) | `+9.34` (`0.005`) | `0.160` (PASS) | `0.000` | `0.2169` | `0.0283` | **`+0.1887`** | `0.005` (`—`) |
| **Real `ZL3b` (Val)** | voynich | `2/4` | `+8.87` (`0.125`) | `+3.22` (`0.060`) | `0.187` (PASS) | `0.000` | `0.1898` | `0.0387` | **`+0.1511`** | `0.005` (`—`) |
| **`D01` Milan VC** | `tr` | `0/4` | `+3.65` (`0.505`) | `-2.01` (`0.660`) | `0.265` (FAIL) | `2.665` | `2.1408` | `1.8227` | `+0.3182` | `0.005` (`0.010`) |
| **`D01` Milan VC** | `la` | `0/4` | `+3.70` (`0.395`) | `+1.18` (`0.380`) | `0.284` (FAIL) | `2.649` | `2.0036` | `1.9093` | `+0.0942` | `0.010` (`0.014`) |
| **`D01` Milan VC** | `it` | `0/4` | `+9.13` (`0.320`) | `-3.28` (`0.860`) | `0.236` (FAIL) | `2.447` | `1.4726` | `1.3601` | `+0.1125` | `0.005` (`0.010`) |
| **`D01` Milan VC** | `fi` | `0/4` | `+9.23` (`0.200`) | `-1.75` (`0.590`) | `0.308` (FAIL) | `2.668` | `1.5322` | `1.4341` | `+0.0981` | `0.005` (`0.010`) |
| **`D02` Cappelli** | `tr` | `1/4` | `+32.64` (`0.005`) | `+0.78` (`0.445`) | `0.270` (FAIL) | `2.234` | `1.2847` | `0.9962` | `+0.2886` | `0.005` (`0.010`) |
| **`D02` Cappelli** | `la` | `1/4` | `+30.22` (`0.020`) | `-8.56` (`0.975`) | `0.247` (FAIL) | `2.194` | `1.0924` | `1.0307` | `+0.0617` | `0.010` (`0.014`) |
| **`D02` Cappelli** | `it` | `1/4` | `+30.22` (`0.005`) | `+4.74` (`0.145`) | `0.248` (FAIL) | `2.460` | `1.1555` | `1.0733` | `+0.0822` | `0.005` (`0.010`) |
| **`D02` Cappelli** | `fi` | `1/4` | `+21.58` (`0.020`) | `-1.01` (`0.605`) | `0.235` (FAIL) | `2.376` | `0.8478` | `0.8346` | `+0.0131` | `0.305` (`0.381`) |
| **`G02` Cardan** | synth | `1/4` | `-0.34` (`0.655`) | `+0.92` (`0.270`) | `0.170` (PASS) | `1.754` | `0.0029` | `0.0067` | `-0.0038` | `0.995` (`1.000`) |
| **`S03` `G02+LE`** | synth | `2/4` | `+31.48` (`0.005`) | `+0.92` (`0.300`) | `0.170` (PASS) | `1.728` | `0.0029` | `0.0066` | `-0.0037` | `1.000` (`1.000`) |

## 3. Component-by-Component Findings

### Component 1 (`D01`) — 1446–1447 Milanese Visconti–Sforza `VC` + Nomenclator Cipher
- **4-Axis Battery:** Failed all `4/4` axes on Validation across all four languages (`0/4`, mean `V8.0` distance `2.607`, best `it` at `2.447`). Adding `80` nomenclator signs and `32` `VC` bigram signs inflates sign-slot entropy (`H_slot = 0.826–0.912` vs. `ZL3b` `0.684`) and fails `OrdViol` (`0.236–0.308` vs. `[0.12, 0.20]`), Axis 1, and Axis 2.

### Component 2 (`D02`) — Cappelli / *Notae Tironianae* Medical Tachygraphy + Line-End Suspension
- **4-Axis Battery:** Passed **Axis 1** on `4/4` languages (`+21.58` to `+32.64 pp`, `p = 0.005–0.020`), improving `OrdViol` (`0.235–0.270`, mean `0.250`) and `V8.0` distance (`2.194–2.460`, mean `2.316`, best `la = 2.194`) relative to `D01` (`2.607`) and prior `M12`/`S01` (`OrdViol = 0.322–0.326`), yet remained outside `[0.12, 0.20]` on Axis 3 and failed Axis 2 (`-1.01 pp` mean) and Axis 4 (`1/4` overall).
- **Q1 Family Leader:** `S03:synthetic` (`G02+LineEnd`, `2/4` axes, `V8.0 = 1.728`), while no candidate reached `4/4` (`Q1 = H0_RETAINED_4AXIS`).

### Component 3 (`D03a`) — Real `ZL3b` Illustrated vs. Unillustrated `Recipes` Internal Control

| Split | Stratum (Groups) | `n_cont` / `n_para` | `m`/`g` Cont % | `m`/`g` Para % | `mg_diff_pp` | `perm_p` (`BH q`, `Bonf x2`) | Pass (`>=+5 pp`, `p<=0.05`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Development** | Illustrated (`Bio + Herbal-B`, 8 grp) | `731` / `94` | `12.18%` | `4.26%` | **`+7.92 pp`** | `0.005` (`0.005`, `0.010`) | PASS |
| **Development** | Unillustrated `Recipes` (Quire 20, 4 grp) | `556` / `188` | `29.68%` | `8.51%` | **`+21.17 pp`** | `0.005` (`0.005`, `0.010`) | PASS |
| **Validation** | Illustrated (`Herbal-B` `26-31`, 1 grp) | `38` / `8` | `7.89%` | `12.50%` | **`-4.61 pp`** | `0.790` (`0.790`, `1.000`) | FAIL |
| **Validation** | Unillustrated `Recipes` (`105-114`, 1 grp) | `116` / `45` | `26.72%` | `13.33%` | **`+13.39 pp`** | `0.065` (`0.130`, `0.130`) | FAIL (`p=0.065`) |

- Because Validation `Recipes` (`105-114`) reached `+13.39 pp` with `p = 0.065` (just above the preregistered `0.05` threshold), the formal `Q2` verdict is **`MIXED_OR_INCONCLUSIVE`**.
- Crucially, the **pure illustration-crowding hypothesis (`ILLUSTRATION_DRIVEN_LINE_END`) is falsified**: in both splits, continuing-line-end `m`/`g` enrichment is **far stronger on unillustrated Quire 20 `Recipes` pages** (`+21.17 pp` Dev, `+13.39 pp` Val) than on illustrated `Biological + Herbal-B` pages (`+7.92 pp` Dev, `-4.61 pp` Val; gap `-13.25 pp` Dev, `-18.00 pp` Val).

### Component 3 (`D03b`) — Adjacent-Word Edge-Glyph Mutual Information (`I_edge`)
- **Real `ZL3b`** exhibits strong, compact edge-glyph coupling on both splits (`Q3 = ZL3B_EDGE_COUPLED`):
  - `Development` (`21,256` pairs): `I_obs = 0.2169` bits, `I_shuf_mean = 0.0283` bits, **`Delta_I_edge = +0.1887` bits (`p = 0.005`)**.
  - `Validation` (`5,400` pairs): `I_obs = 0.1898` bits, `I_shuf_mean = 0.0387` bits, **`Delta_I_edge = +0.1511` bits (`p = 0.005`)**.
- **Non-linguistic `G02` & `S03` completely fail `I_edge`:** Both produce `I_obs = 0.0029` bits and `Delta_I_edge = -0.0038 / -0.0037` bits on Validation (`p = 0.995–1.000`, `BH q = 1.000`), confirming that independent word generation with line-end suspension cannot explain Voynich's cross-word edge coupling.
- **Methodological nuance on `D01` / `D02` `I_edge`:** Six natural-language cells (`D01` `tr/la/it/fi`, `D02` `tr/it`) cleared the preregistered `Delta_I_edge >= 0.0756` bits and `BH q <= 0.05` threshold (`+0.082` to `+0.318` bits). However, their raw `I_obs` (`1.16–2.14` bits) and shuffle baselines (`0.99–1.91` bits) are `25–50x` higher than `ZL3b` (`0.039` bits) because single-sign nomenclators and brevigraphs create large edge-sign inventories (`>100` symbols on `896` Validation pairs), causing word-level syntactic collocations to project directly onto edge-glyph pairs. Thus, while natural-language word order naturally produces positive `Delta_I_edge` (unlike `G02`/`S03`), Voynich's combination of **compact alphabet (`I_shuf = 0.028–0.039` bits)** and **large excess `Delta_I_edge = +0.151–0.189` bits** remains unmatched by any tested model.
