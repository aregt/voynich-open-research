# V12.2 / Exp16 — Three Structural Contradictions & Natural-Language Separation on Unseen Validation

- **Preregistration:** [H12.2-structural-contradictions.md](../../hypotheses/H12.2-structural-contradictions.md) (Commit `f485aa7`, LF SHA-256 `c5a9eb288d0fcb48e9557c43d13e47334d681498328e5e677792f29d1d137d1a`, untouched in Commit 2)
- **Branch:** `v12.2-structural-contradictions` (from `main` `66f297a`, tag `v12.1.0`)
- **Fixed seed & decision date:** `20261226`
- **Data isolation:** Two-stage byte-level parsing (`HoldoutGuard` + `ivtff.parse`). Stage 1 decoded only `Development` (`31` physical groups, `2,646` `P`-layer lines, `22,496` tokens) and froze the `14`-step BPE merge table (`bpe14_sha256 = ed67076acb9072c4fbd7c24b55e3bb14737d1a72cd348a4eb88cd7a1d38db55c`) and V12.0 `R1_merge` rules (`17` rules, `r1_rules_sha256 = 9ac1c4fe91c7a43659c9ffaae15a5691470e88ea89566ee96a2398a562ff5ad2`, combined `freeze_sha256 = 100b5bf237deec17f4dea2d6464463ccd9664944b81a8f741fcd4ed099231e67`) while leaving `926` `Validation`, `1,126` `Prospective Hold-out`, and `1` `f116v` loci undecoded. Stage 2 decoded only `Validation` (`10` physical groups, `622` `P`-layer lines, `5,327` tokens, `4,705` adjacent pairs; `3,332` `Development`, `1,126` `Prospective Hold-out`, and `1` `f116v` loci skipped undecoded). `holdout_access = []`.
- **Published artifacts:** [summary.json](../../results/v12_2_structural_contradictions/summary.json) and [metrics.csv](../../results/v12_2_structural_contradictions/metrics.csv) (`40` rows, canonical UTF-8 LF, `0` CRLF, SHA-256 `c9744ff0ecc7d362dbc8c26486cc3c3ff743f004c5b243cba805fddd798793c4`).
- **Audit & Provenance Caveat (`VO-Audit-V12.2-Claude`, `PASS WITH NOTES`):**
  - *P1-1 (Prior publication of raw Validation values):* Raw Validation `H2 = 2.1519` bits and `mean_len = 5.0133` were already published in `v12.0.0` (`docs/en/v12-0-resegment-polarity.md`) and `v12.1.0` prior to `H12.2`; therefore, clearing the raw `H2 <= 2.25` / `mean_len <= 5.50` bar is **not** a blind unseen confirmation. Only the **Stage-1 frozen `BPE-14` (`H2 = 3.0946`, `mean_len = 3.1962`)** measurement is newly evaluated on Validation (excluding the raw bar leaves the formal `H12_2A_PARTIAL` verdict unchanged).
  - *P2-2 / P2-3 / P2-4 (Sensitivity & scope):* Under 5-replicate verbose simulations, exact pass counts are seed-sensitive (so simple uniform verbose encoding is *highly unlikely* rather than strictly impossible); under `H12.2-b`, the primary `PASS` holds strictly within **Development Hand 2** (`prefix2` remains robust under 300 independent random partitions, `p = 0.010`, while `suffix2` is borderline under uniform random partitions, `p = 0.51`, and neither exceeded random partitions on Validation Currier B).

---

## Executive Summary

| Hypothesis | Confirmatory Scope | Preregistered Verdict | Core Numerical Finding |
|---|---|---|---|
| **H12.2-a** (Length–Entropy Contradiction) | Unseen Validation (`622` P-lines) + 4 GREEN prose controls (`4,000` words each) | **`H12_2A_PARTIAL`** | **Validation Voynich passed both thresholds decisively:** Raw `H2 = 2.1519` bits (`<= 2.25`), `mean_len = 5.0133` (`<= 5.50`); frozen BPE-14 `H2 = 3.0946` bits (`>= 2.90`), `mean_len = 3.1962` (`<= 3.40`). On GREEN controls, `4/4` passed plain text (`4.72–6.74` chars, `3.05–3.23` bits) and `3/4` (`la`, `it`, `fi`) reached `H2 <= 2.25` only at `9.43–15.99` glyphs/word (`>= 8.50`). Formal verdict is `H12_2A_PARTIAL` solely because Turkish (`tr`, `33`-letter alphabet) stayed at `H2 = 2.3041 > 2.25` even at `x2.5` expansion (`17.3862` glyphs/word) — reinforcing rather than weakening the verbose-cipher impossibility. |
| **H12.2-b** (Affix-Borne Topic Signal, Matched-K Controlled) | Primary: Dev Hand 2 `Bio-B` (`15` pgs) vs. `Herbal-B` (`12` pgs), `999` perms. Secondary: Val Currier B (`4` vs. `4` pgs, exact `C(8,4)=70`) | **`H12_2B_PASS`** | On primary Dev Hand 2 (`p = 0.001` on all views), **both** `prefix2` (`5.3611x` vs. matched-K random `4.5128x`, `z = +2.03`, beats `25/25` partitions) and `suffix2` (`4.7553x` vs. matched-K random `4.5843x`, `z = +0.40`, beats `18/25`) beat their matched-K controls (`H12_2B_PASS`), though ~94% of the raw `1.83x -> 4.76x` suffix jump reflects vocabulary-size compression (`1,510 -> 113`). On secondary hand-confounded Validation Currier B (`$H=2` vs. `$H=3`, `p_exact = 0.0286`), **both** `suffix2` (`1.8965x` vs. `2.2150x`) and `prefix2` (`1.9090x` vs. `2.2218x`) fell *below* matched-K random partitions (`1/25` beaten). |
| **H12.2-c** (Absence of Adjacent Repetition Suppression) | Unseen Validation (`R0_raw`, `R1_merge`, `622` P-lines) + 4 GREEN prose controls (`fixed_8` + `val_template`, `199` perms) | **`H12_2C_FAIL`** | Validation Voynich dropped from Development's `1.0053` (`R0`) / `1.0249` (`R1`) to **`0.8001`** (`R0`, `26/4,705`, `p = 0.125`) and **`0.8149`** (`R1`, `24/4,429`, `p = 0.140`) — still showing no statistically significant suppression (`p > 0.12`) and remaining above all `4/4` GREEN languages (`0.0000–0.7666`, mean `0.2180`), yet falling below the preregistered `>= 0.85` cutoff; additionally, Finnish dialogue prose (`fi`, `0.7666`) exceeded `<= 0.70` (`3/4` GREEN pass). |

---

## 1. H12.2-a — Length–Entropy Contradiction (Verbose Cipher Falsification)

### 1.1 Stage-1 Frozen BPE-14 Merge Table (`Development` `R0_raw`, `2,646` `P`-Lines, `22,496` Tokens)

Ordered 14 deterministic merges (`bpe14_sha256 = ed67076acb9072c4fbd7c24b55e3bb14737d1a72cd348a4eb88cd7a1d38db55c`):
`ch` (`6,399`), `dy` (`4,378`), `ai` (`4,032`), `ok` (`3,785`), `ol` (`3,212`), `ee` (`3,119`), `sh` (`2,915`), `in` (`2,573`), `che` (`2,537`), `aiin` (`2,338`), `qok` (`2,148`), `ot` (`2,020`), `ar` (`1,914`), `al` (`1,686`).

### 1.2 Voynich Development & Unseen Validation (`622` `P`-Lines, `5,327` Tokens)

| Split | Representation | Words | Vocab | `mean_len` | `H1` (bits) | `H2` (bits) | Preregistered Threshold | Status |
|---|---|---:|---:|---:|---:|---:|---|---|
| Development | `raw` | 22,496 | 39 | 4.9880 | 3.9073 | 2.0413 | Descriptive | — |
| Development | `bpe14` (learned) | 22,496 | 53 | 3.0844 | 4.7859 | 3.0499 | Descriptive | — |
| **Validation** | **`raw`** | **5,327** | **38** | **5.0133** | **3.9172** | **2.1519** | `H2 <= 2.25` & `len <= 5.50` | **PASS** |
| **Validation** | **`bpe14` (frozen)** | **5,327** | **52** | **3.1962** | **4.7381** | **3.0946** | `H2 >= 2.90` & `len <= 3.40` | **PASS** |

### 1.3 GREEN Natural-Language Plain & Verbose Controls (`4,000` Words Each, `5`-Replicate Mean)

| Language | Plain `len` / `H2` | Verbose `x1.5` `len` / `H2` | Verbose `x2.0` `len` / `H2` | Verbose `x2.5` `len` / `H2` | Ratios `H2 <= 2.25` | Min `len` at `H2 <= 2.25` | Contradiction Check |
|---|---:|---:|---:|---:|---|---:|---|
| `la` (Latin) | `5.8813` / `3.1383` | `8.6063` / `2.2771` | `12.2238` / `2.0380` | `14.5845` / `2.1207` | `2.0`, `2.5` | `12.2238` (`>= 8.50`) | **PASS** |
| `it` (Italian) | `4.7178` / `3.0547` | `6.7944` / `2.3268` | `9.4349` / `2.0787` | `11.8771` / `2.1321` | `2.0`, `2.5` | `9.4349` (`>= 8.50`) | **PASS** |
| `fi` (Finnish) | `6.2455` / `3.2319` | `9.6406` / `2.2793` | `12.1714` / `2.1871` | `15.9910` / `2.1156` | `2.0`, `2.5` | `12.1714` (`>= 8.50`) | **PASS** |
| `tr` (Turkish) | `6.7400` / `3.1479` | `10.7570` / `2.3524` | `12.1392` / `2.3822` | `17.3862` / `2.3041` | *none* | *none* (`H2 > 2.25` even at `17.39`) | **FORMAL FAIL**\* |

\* *Formal verdict is **`H12_2A_PARTIAL`** (`3/4` GREEN pass) under the preregistered rule requiring at least one ratio in `{1.5, 2.0, 2.5}` to hit `mean_H2 <= 2.25`. Scientifically, Turkish reinforces the contradiction even more strongly: its `33`-letter alphabet cannot reach `H2 <= 2.25` even when expanded to `17.39` glyphs/word (`3.47x` Validation Voynich's `5.01` glyphs/word).*

---

## 2. H12.2-b — Affix-Borne Topic Signal (Matched-Vocabulary-Size Control)

### 2.1 Primary Controlled Comparison: Development Hand 2 (`$H=2`, `Bio-B` 15 Pages / `4,709` Tokens vs. `Herbal-B` 12 Pages / `1,387` Tokens; `999` Permutations, `p_min = 0.001`)

| View | `K` (Vocab) | `JSD_obs` (bits) | `JSD_null` Mean | `ratio` (`obs / null`) | `p_perm` | Matched-K Rand Mean `ratio` (`SD`, `[min, max]`) | `delta` (`affix - rand`) | `z` vs. 25 Partitions | Partitions Beaten |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `word` | 1,510 | 0.4679 | 0.2561 | 1.8269x | 0.0010 | — | — | — | — |
| `stem` | 903 | 0.3188 | 0.1550 | 2.0572x | 0.0010 | — | — | — | — |
| **`suffix2`** | **113** | **0.1021** | **0.0215** | **4.7553x** | **0.0010** | **`4.5843x`** (`0.4315`, `[3.6014, 5.7182]`) | **+0.1710** | +0.40 | 18 / 25 |
| **`prefix2`** | **132** | **0.1450** | **0.0270** | **5.3611x** | **0.0010** | **`4.5128x`** (`0.4170`, `[3.8983, 5.3343]`) | **+0.8482** | **+2.03** | **25 / 25** |

- **Primary Confirmatory Verdict:** **`H12_2B_PASS`** (`p = 0.001 <= 0.01` and `ratio_affix > ratio_matched_word_rand` for both `suffix2` and `prefix2`).
- **Critical methodological finding:** Randomly collapsing `1,510` whole words into `113` or `132` arbitrary classes automatically inflates the JSD signal-to-null ratio from `1.83x` to `4.51x–4.58x`. Thus ~94% of the apparent `suffix2` ratio jump (`1.83x -> 4.76x`) is a finite-vocabulary-size compression effect (`+0.17x` residual, `z = +0.40`, `18/25` partitions), whereas **`prefix2` genuinely concentrates Hand-2 topic contrast above random word compression** (`+0.85x`, `z = +2.03`, beating `25/25` matched random partitions).

### 2.2 Secondary Out-of-Sample Control: Validation Currier B (`Herbal-B` 4 Pages / `396` Tokens, `$H=2` vs. `Pharma-Recipes-B` 4 Pages / `1,614` Tokens, `$H=3`; Exact `C(8,4) = 70`)

| View | `K` (Vocab) | `JSD_obs` (bits) | `JSD_null` Mean | `ratio` (`obs / null`) | Exact `p` (`n_ge / 70`) | Matched-K Rand Mean `ratio` (`[min, max]`) | `delta` (`affix - rand`) | `z` vs. 25 Partitions | Partitions Beaten |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `word` | 1,009 | 0.6341 | 0.5215 | 1.2159x | 0.0286 (`2/70`) | — | — | — | — |
| `stem` | 627 | 0.4277 | 0.3355 | 1.2748x | 0.0286 (`2/70`) | — | — | — | — |
| `suffix2` | 87 | 0.1086 | 0.0573 | 1.8965x | 0.0286 (`2/70`) | `2.2150x` (`[1.7099, 2.5824]`) | -0.3185 | -1.48 | 1 / 25 |
| `prefix2` | 110 | 0.1295 | 0.0679 | 1.9090x | 0.0286 (`2/70`) | `2.2218x` (`[1.8922, 2.6189]`) | -0.3128 | -1.58 | 1 / 25 |

- **Caveats (preregistered):** (i) Under exact `C(8,4)=70` enumeration, `p <= 0.01` is unreachable (`p_min_combinatorial = 1/70 = 0.0143`, and symmetric `JSD(A, B) == JSD(B, A)` gives `p_min_sym = 2/70 = 0.0286`, which every view attains at rank `1/35` unordered splits); (ii) `Herbal-B` (`$H=2`) vs. `Pharma-Recipes-B` (`$H=3`) is completely confounded with scribe hand (`0` overlapping hands). Crucially, once matched-K vocabulary size is controlled, **neither** `suffix2` nor `prefix2` exceeds random word-class compression on Validation Currier B (both beat only `1/25` partitions).

---

## 3. H12.2-c — Absence of Adjacent Identical-Word Repetition Suppression (`199` Within-Line Permutations)

| Corpus | Stratum / Framing | Lines | Adj. Pairs | Obs. Hits | `rep_obs` | `rep_exp` | `suppression_ratio` | `p_suppress` | Threshold Check |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Voynich `ZL3b` `P` | Development `R0_raw` | 2,646 | 19,850 | 204 | 0.010277 | 0.010223 | 1.0053 | 0.5500 | Descriptive |
| Voynich `ZL3b` `P` | Development `R1_merge` | 2,646 | 18,763 | 191 | 0.010180 | 0.009933 | 1.0249 | 0.6450 | Descriptive |
| **Voynich `ZL3b` `P`** | **Validation `R0_raw`** | **622** | **4,705** | **26** | **0.005526** | **0.006907** | **0.8001** | **0.1250** | `< 0.85` (**FAIL**) |
| **Voynich `ZL3b` `P`** | **Validation `R1_merge`** | **622** | **4,429** | **24** | **0.005419** | **0.006650** | **0.8149** | **0.1400** | `< 0.85` (**FAIL**) |
| GREEN `la` | `fixed_8` (`val_template`) | 500 (490) | 3,500 (3,510) | 0 (0) | 0.000000 (0.000000) | 0.003232 (0.002737) | **0.0000** (`0.0000`) | 0.0050 (0.0050) | `<= 0.70` (**PASS**) |
| GREEN `it` | `fixed_8` (`val_template`) | 500 (490) | 3,500 (3,510) | 3 (3) | 0.000857 (0.000855) | 0.008118 (0.007611) | **0.1056** (`0.1123`) | 0.0050 (0.0050) | `<= 0.70` (**PASS**) |
| GREEN `fi` | `fixed_8` (`val_template`) | 500 (490) | 3,500 (3,510) | 15 (16) | 0.004286 (0.004558) | 0.005591 (0.006359) | **0.7666** (`0.7168`) | 0.1150 (0.0400) | `> 0.70` (**FAIL**) |
| GREEN `tr` | `fixed_8` (`val_template`) | 500 (490) | 3,500 (3,510) | 0 (0) | 0.000000 (0.000000) | 0.007350 (0.007526) | **0.0000** (`0.0000`) | 0.0050 (0.0050) | `<= 0.70` (**PASS**) |
| GREEN 4-lang mean | `fixed_8` (`val_template`) | — | — | — | — | — | **0.2180** (`0.2073`) | — | `3/4` pass |

- **Formal Verdict:** **`H12_2C_FAIL`**.
- **Interpretation:** On unseen Validation (`5/10` physical groups are purely Currier A Herbal, `58-65` is mixed, `26-31` is Currier B Herbal, and the `622` `P`-layer lines come from `9` groups because `71-72` contains no `P`-lines; baseline repetition rate `0.0055` vs. Development's `0.0103`), Voynich's observed-to-expected adjacent repetition ratio was `0.8001` (`R0_raw`) and `0.8149` (`R1_merge`). Neither shows statistically significant suppression (`p = 0.125–0.140`), and both remain above all `4/4` GREEN controls (including Finnish dialogue prose at `0.7666` / `0.7168`, where punctuation removal merges dialogue speaker turns and emphatic reduplications like *niin niin*). Nevertheless, falling `0.035–0.050` below the preregistered `>= 0.85` boundary (together with Finnish `0.7666 > 0.70`) falsifies the strict uniform `>= 0.85 vs <= 0.70` separation claim on unseen Validation.

---

## 4. Reproduction & Verification

```bash
# 1. Fetch pinned GREEN inputs on a fresh clone (ZL3b + 4 prose corpora)
python -B scripts/fetch_green_transcriptions.py
python -B scripts/fetch_green_corpora.py

# 2. Clean-clone deterministic reproduction (byte-identical across PYTHONHASHSEED 11 and 99)
python -B experiments/exp16_v12_2_structural_contradictions/run.py

# 3. Verification suite
python -B -m pytest tests/test_v12_2_structural_contradictions.py tests/test_v6_0_core.py -v
```
