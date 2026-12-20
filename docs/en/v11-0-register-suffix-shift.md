# V11.0 / Exp12 — Within-Currier-B Cross-Section Stem-Suffix Register Shift & Validation Generalization

- **Preregistration:** [H11.0-register-suffix-shift.md](../../hypotheses/H11.0-register-suffix-shift.md) (sealed at commit `aec48c6`, LF SHA-256 `b9433156665dd358422ce88ef36f45c379cd8191f0574a37d17c01f5ed5bee65`, untouched)
- **Post-hoc amendment:** [H11.0-amendment-p1.md](../../hypotheses/H11.0-amendment-p1.md) — **Notice:** Positive decisions (`PASS_TEST1`, `PASS_TEST2_CLEAN`, `H11_CONFIRMED_PURE_REGISTER_SHIFT`, `H11_PARTIAL_SECTION_GENERALIZES_HAND_CONFOUNDED`) are **unreachable** under this protocol on the locked Validation set (`C(8,4) = 70` -> exact `p_min = 0.014286 > 0.01`, `1,000`-perm `8/8` `p = 18/1001 = 0.017982`; no shared Davis hand across Validation sections or between `Biological-B` and `Pharma-Recipes-B`). Confirmatory power is therefore **limited/exploratory**, while the original preregistered `H0_RETAINED` outcome is preserved unchanged.
- **Fixed seed & permutations:** `20261222` (`1,000` permutations)
- **Decision Question 1 (Test 1 — `Dev -> Val` 4-section classification):** **`REJECT_TEST1`** (`combined_nb` Validation accuracy `25.0%` [`2/8` pages], `macro_f1_present = 0.3667`, `p_acc = 0.5065`, `p_f1 = 0.4436`, vs. Development Leave-One-Group-Out `89.13%` [`41/46`], `Macro-F1 = 0.9106`)
- **Decision Question 2 (Test 2 — Same-stem `-edy <-> -eey` shift & hand control):** **`PARTIAL_HAND_CONFOUNDED`** (out-of-sample same-stem shift passes both `Dev Bio-B vs. Val Pharma-B` [`Delta_MH = +0.1521`, `p = 0.0050`, `p_bonf4 = 0.0200`, `7/8` stems positive, `3` stems `BH q <= 0.05`, exact group rank `1/5`] and pure within-Validation `Val Herbal-B vs. Val Pharma-B` [`Delta_MH = +0.1166`, `p = 0.0340`, `7/8` stems positive], but `Biological-B` [`$H=2`, Quire 13] and `Pharma-Recipes-B` [`$H=3`, Quire 20] share `0` overlapping Davis hands)
- **Decision Question 3 (Test 3 — Natural-language JSD/L1 benchmark):** **`EXCEEDS_MONO_REGISTER_DRIFT`** (out-of-sample Voynich `JSD_10 = 0.0730–0.0833` bits vs. GREEN 4-language consecutive `1,000`-word block mean `0.0246` bits and Voynich within-section group mean `0.0456` bits)
- **Overall Verdict:** **`H0_RETAINED`**
- **Two-stage data isolation & Hold-out integrity:** `0` decoded accesses across all `11` locked Prospective Hold-out groups (`1,126` `ZL3b` loci + `1` lock-absent `f116v` locus skipped undecoded). Stage 1 defers all `926` `Validation` loci undecoded (`frozen_tables_sha256 = d9317c2e057795324d537c8cfd774f22bb343e5dbbddca7c0d9c0f21f0c46d4e`); Stage 2 defers all `3,332` `Development` loci.

## 1. Corpus Scope Under Locked Split (`ZL3b` Currier B)

Filtering strictly to `Currier B` pages (`$L=B`, clean projected tokens without `?` or `@`, `len >= 3`):
- **Development (`53` Currier B pages, `13` physical groups, `14,748` `P_only` tokens; `64` Currier `A` and `13` Currier `U` pages excluded):** `Herbal-B` (`15` pages, `4` groups, `1,651` `P` tokens, Hands `2` & `5`), `Biological-B` (`16` pages, `4` groups, `4,773` `P` tokens, Hand `2`), `Astro-Cosmo-Zodiac-B` (`7` pages, `1` group `85-86-rose`, `1,498` `P` tokens, Hands `2` & `4`), `Pharma-Recipes-B` (`15` pages, `4` groups, `6,826` `P` tokens, Hand `3`).
- **Validation (`8` Currier B pages total — `4` Herbal-B, `4` Pharma-Recipes-B, `0` Biological-B, `0` Astro-Cosmo-Zodiac-B; `2` physical groups, `1,811` `P_only` tokens):** `Herbal-B` (`4` pages in group `26-31`, Quire 4, Hand `2`, `347` `P` tokens) and `Pharma-Recipes-B` (`4` pages in group `105-114`, Quire 20, Hand `3`, `1,464` `P` tokens). Under `split_locked.csv` and `ZL3b` `$L=` tags, `Biological` has `0` Validation groups; `Astronomical` (`71-72`, `8` pages, `219` loci; all Currier `U` excluded: `10` pages, `226` loci) is Currier `U`, and `Pharmaceutical` (`88-89`) plus the other `6` `Herbal` Validation groups (`24` pages; all Currier `A` excluded: `28` pages, `493` loci) are Currier `A` — leaving `0` Biological-B and `0` Astro-Cosmo-B pages in Validation Currier B.

## 2. Test 1 — Out-of-Sample Currier B Section Classification (`Dev -> Val`)

| Track | Model | Dev LOGO (`46` pgs, `12` grps) Acc | Dev LOGO Macro-F1 | Val (`8` pgs, `2` grps) Acc | Val `macro_f1_present` | Val Page-Perm `p_acc` | Val Page-Perm `p_f1` |
|---|---|---:|---:|---:|---:|---:|---:|
| `P_only` (Primary) | `word_nb` | `84.78%` | `0.8666` | `25.00%` (`2/8`) | `0.3667` | `0.5205` | `0.4386` |
| `P_only` (Primary) | `suffix_nb` | `73.91%` | `0.8189` | `25.00%` (`2/8`) | `0.3667` | `0.5105` | `0.4545` |
| **`P_only` (Primary)** | **`combined_nb`** | **`89.13%`** | **`0.9106`** | **`25.00%` (`2/8`)** | **`0.3667`** | **`0.5065`** | **`0.4436`** |
| `P_plus_L` (Secondary) | `combined_nb` | `91.30%` | `0.9319` | `25.00%` (`2/8`) | `0.3667` | `0.4945` | `0.4176` |

**Diagnostic finding:** Inside Development, Leave-One-Group-Out classification reaches `89.13%` (`41/46`), but on unseen Validation pages (`26-31` and `105-114`) 4-class prediction drops to chance (`2/8`, `25.0%`):
1. Unseen `Herbal-B` group `26-31` (`$H=2`, Quire 4) exhibits a sharp local spike in `-edy` (`239.19` per 1,000 vs. `82.87–131.47` in Development `Herbal-B`), pulling `26r` and `31r` into the Hand-2 `Biological-B` profile and `31v` into `Pharma-Recipes` (`26v` predicted `Herbal`).
2. Unseen `Pharma-Recipes-B` group `105-114` (`$H=3`, Quire 20) combines elevated `-dy` (`81.97` per 1,000) with moderate `-eey` (`60.11` per 1,000), pulling `105r`, `105v`, and `114r` into `Astro-Cosmo-Zodiac` (`114v` predicted `Pharma-Recipes`). Thus section-level bag-of-words/suffix profiles do **not** generalize cleanly across unseen bifolios when all 4 Currier B classes compete.

## 3. Test 2 — Same-Stem `-edy <-> -eey` Shift & Scribe/Hand Confound Control

### 3.1 Omnibus Mantel-Haenszel & Per-Stem Results (`P_only`, Non-Overlapping Stem + Suffix)

| Comparison | Pages (`A+B`) | Groups (`C`) | `Delta_MH` (`-edy` vs `-eey`) | Page-Perm `p` (`p_bonf4`) | Group-Perm `GROUP_PASS` | Positive Stems | `BH q <= 0.05` Stems |
|---|---:|---:|---:|---:|:---:|:---:|---|
| **`Dev Bio-B vs. Val Pharma-B`** | `16 + 4` | `4 vs 1` (`5`) | **`+0.1521`** | **`0.0050`** (`0.0200`) | **Yes** (`rank 1/5`) | **`7 / 8`** | **`sh-`, `qo-`, `ok-`** (`3`) |
| **`Val Herbal-B vs. Val Pharma-B`** | `4 + 4` | `1 vs 1` (`2`) | **`+0.1166`** | **`0.0340`** (`0.1359`) | No (`rank 1/2`) | **`7 / 8`** | none (`0`) |
| `Dev Bio-B vs. Dev Pharma-B` | `16 + 15` | `4 vs 4` (`70`) | `+0.2354` | `0.0010` (`0.0040`) | Yes (`1/70 = 0.0143`) | `8 / 8` | all `8` stems |
| `Dev Herbal-B vs. Dev Pharma-B` | `15 + 15` | `4 vs 4` (`70`) | `+0.2238` | `0.0010` (`0.0040`) | Yes (`1/70 = 0.0143`) | `8 / 8` | `7` stems |
| `DevHand2 Bio-B vs. DevHand2 Herbal-B` | `16 + 12` | `4 vs 3` (`35`) | **`-0.0073`** | `0.5375` (`1.0000`) | No | `3 / 8` | `0` (`Delta_MH_edy10 = +0.2840`, `p=0.001`) |
| `DevHand2 Bio-B vs. DevHand2 Astro-B` | `16 + 6` | `4 vs 1` (`5`) | **`+0.2050`** | **`0.0010`** (`0.0040`) | Yes (`rank 1/5`) | `8 / 8` | `6` stems |

Per-stem `-edy / (-edy + -eey)` shift on **`Frozen Dev Biological-B` vs. `Unseen Val Pharma-Recipes-B`** (`P_only`):
- `sh-`: `262/286` (`0.9161`) vs. `12/19` (`0.6316`) -> **`+0.2845`** (`p = 0.0020`, `q_BH = 0.0160`, `p_bonf = 0.0160`)
- `qo-`: `127/138` (`0.9203`) vs. `26/34` (`0.7647`) -> **`+0.1556`** (`p = 0.0110`, `q_BH = 0.0346`, `p_bonf = 0.0879`)
- `ok-`: `81/95` (`0.8526`) vs. `13/21` (`0.6190`) -> **`+0.2336`** (`p = 0.0130`, `q_BH = 0.0346`, `p_bonf = 0.1039`)
- `ch-`: `226/259` (`0.8726`) vs. `36/51` (`0.7059`) -> `+0.1667` (`p = 0.0350`, `q_BH = 0.0699`)
- `ol-`: `78/92` (`0.8478`) vs. `12/16` (`0.7500`) -> `+0.0978` (`p = 0.1389`, `q_BH = 0.1931`)
- `ot-`: `68/80` (`0.8500`) vs. `20/29` (`0.6897`) -> `+0.1603` (`p = 0.1449`, `q_BH = 0.1931`)
- `lk-`: `12/14` (`0.8571`) vs. `4/7` (`0.5714`) -> `+0.2857` (`p = 0.2318`, `q_BH = 0.2649`)
- `qok-`: `296/365` (`0.8110`) vs. `24/29` (`0.8276`) -> `-0.0166` (`p = 0.5844`, `q_BH = 0.5844`)

Secondary sensitivity track (`P_plus_L`) yields **`REJECT_TEST2`** because within-Validation `Val_Herbal_vs_Val_Pharma` fails the `p <= 0.05` threshold (`Delta_MH = +0.1166`, `p = 0.0579`).

### 3.2 Physical Folio-Group & Davis Hand (`$H`) Table (`P_only`)

| Split | Quire | Group | Section | Hand (`$H`) | Pages | `P` Tokens | `-edy` (‰) | `-eey` (‰) | `-dy` (‰) | `-ky` (‰) | `-edy / (-edy + -eey)` |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Dev | `5` | `33-40` | `Herbal` | `2` | `4` | `328` | `103.66` | `30.49` | `125.00` | `42.68` | `0.7727` |
| Dev | `5` | `34-39` | `Herbal` | `2` | `4` | `497` | `128.77` | `12.07` | `124.75` | `34.21` | `0.9143` |
| Dev | `7` | `50-55` | `Herbal` | `2` | `4` | `362` | `82.87` | `22.10` | `127.07` | `44.20` | `0.7895` |
| Dev | `8` | `57-66` | `Herbal` | `5` | `3` | `464` | `131.47` | `21.55` | `172.41` | `51.72` | `0.8592` |
| Dev | `13` | `75-84` | `Biological` | `2` | `4` | `1,287` | `313.13` | `38.85` | `50.51` | `26.42` | `0.8896` |
| Dev | `13` | `76-83` | `Biological` | `2` | `4` | `1,438` | `307.37` | `43.81` | `45.20` | `21.56` | `0.8752` |
| Dev | `13` | `77-82` | `Biological` | `2` | `4` | `1,149` | `305.48` | `61.79` | `18.28` | `21.76` | `0.8318` |
| Dev | `13` | `78-81` | `Biological` | `2` | `4` | `899` | `337.04` | `33.37` | `48.94` | `30.03` | `0.9099` |
| Dev | `14` | `85-86-rose` | `Astro-Cosmo-Zodiac` | `2+4` | `7` | `1,498` | `107.48` | `52.07` | `103.47` | `12.68` | `0.6736` |
| Dev | `20` | `103-116` | `Pharma-Recipes` | `3` | `3` | `1,395` | `158.42` | `111.83` | `35.13` | `20.07` | `0.5862` |
| Dev | `20` | `106-113` | `Pharma-Recipes` | `3` | `4` | `1,751` | `123.93` | `55.97` | `71.96` | `17.13` | `0.6889` |
| Dev | `20` | `107-112` | `Pharma-Recipes` | `3` | `4` | `1,611` | `139.04` | `96.21` | `47.80` | `19.86` | `0.5910` |
| Dev | `20` | `108-111` | `Pharma-Recipes` | `3` | `4` | `2,069` | `223.78` | `109.23` | `26.10` | `9.67` | `0.6720` |
| **Val** | **`4`** | **`26-31`** | **`Herbal`** | **`2`** | **`4`** | **`347`** | **`239.19`** | **`57.64`** | **`74.93`** | **`20.17`** | **`0.8058`** |
| **Val** | **`20`** | **`105-114`** | **`Pharma-Recipes`** | **`3`** | **`4`** | **`1,464`** | **`141.39`** | **`60.11`** | **`81.97`** | **`7.51`** | **`0.7017`** |

**Scribe/Hand Interpretation:** Every Hand-2 (`$H=2`) Herbal and Biological group (`0.773–0.914`, including Val `26-31` at `0.806`) and Hand-5 Herbal (`0.859`) sits above every Hand-3 (`$H=3`, Quire 20) Pharma-Recipes group (`0.586–0.702`, including Val `105-114` at `0.702`). Meanwhile, holding `$H=2` constant between `Biological-B` and `Herbal-B`, **no statistically significant difference was detected (`p = 0.5375`)** for `-edy <-> -eey` (`Delta_MH = -0.0073`), although `$H=2` **does** shift strongly between `-edy` (`314.1‰` vs `107.8‰`) and `-dy/-ky` (`65.4‰` vs `165.1‰`, `p = 0.0010`) and against `$H=2` `Astro-Cosmo-B` (`+0.2050`, `p = 0.0010`). Thus the `Bio-B <-> Pharma-B` `-edy <-> -eey` shift is real out-of-sample, but **cannot be disentangled from the Hand 2 (Quire 13) vs. Hand 3 (Quire 20) scribal/orthographic split**.

## 4. Test 3 — Natural-Language Consecutive-Block Suffix Drift Benchmark

| Corpus / Pair | Scope | `JSD_10` (bits) | `L1_10` | Reference Comparison |
|---|---|---:|---:|---|
| GREEN `tr` | `5 x 1,000w` consecutive mean (`300w` mean) | `0.0206` (`0.0671`) | `0.2776` | mono-register legal prose |
| GREEN `la` | `5 x 1,000w` consecutive mean (`300w` mean) | `0.0256` (`0.0493`) | `0.2645` | mono-register historical prose |
| GREEN `it` | `5 x 1,000w` consecutive mean (`300w` mean) | `0.0177` (`0.0526`) | `0.2448` | mono-register literary prose |
| GREEN `fi` | `5 x 1,000w` consecutive mean (`300w` mean) | `0.0345` (`0.0568`) | `0.2723` | mono-register literary prose |
| **GREEN 4-language mean** | **`1,000w` mean (`1.5x` floor = `0.0369`)** | **`0.0246`** | **`0.2648`** | baseline mono-register drift |
| Voynich Currier B within-section | Mean across physical-group pairs | `0.0456` | `0.3796` | same-section bifolio drift |
| **Voynich `Val Herbal-B <-> Val Pharma-B`** | **Unseen Validation (`1,811` tokens)** | **`0.0730`** | **`0.4689`** | **`2.97x` GREEN `1,000w` mean** |
| **Voynich `Dev Bio-B <-> Val Pharma-B`** | **Cross-split (`6,237` tokens)** | **`0.0833`** | **`0.6168`** | **`3.38x` GREEN `1,000w` mean** |
| Voynich `Dev Bio-B <-> Dev Pharma-B` | Development only (`11,599` tokens) | `0.041215` | `0.4318` | `< 0.0456` floor (`development_exceeds_floor = false`) |
| Voynich `Dev Hand2 Herbal-B <-> Hand2 Bio-B` | Same scribe (`$H=2`, `5,960` tokens) | `0.1201` | `0.7605` | `4.88x` GREEN `1,000w` mean |

> **Note:** The Test 3 benchmark label (`EXCEEDS_MONO_REGISTER_DRIFT`) is determined solely by the out-of-sample pairs (`Val Herbal-B <-> Val Pharma-B` and `Dev Bio-B <-> Val Pharma-B`); the in-sample `Dev Bio-B <-> Dev Pharma-B` pair (`0.041215`) falls below the `0.0456` within-section floor (`development_exceeds_floor = false`).

## 5. Reproduction & Outputs

- `results/v11_0_register_shift/summary.json` (SHA-256 `6783ee4e92770d52403840187f5ef30cbfcb3193f4617a317dfa35f33c39a9a7`)
- `results/v11_0_register_shift/metrics.csv` (`68` rows, SHA-256 `7bf6f0033a803f68886b3ff2b9b1ddf4ffe1fee9ff9d2fd76f558ce819978aa6`)
- Byte-identical across `PYTHONHASHSEED=11` and `PYTHONHASHSEED=99`.
