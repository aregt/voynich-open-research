# V13.0 (`Exp17`) — Calibrated Scale-Matched Medieval Medical Decipherment & Falsification Test

- **Branch / Seed:** `v13.0-calibrated-medieval-medical` / `seed = 20261224` (`199` balanced-multiset null permutations)
- **Preregistration:** [H13.0-calibrated-medieval-medical.md](../../hypotheses/H13.0-calibrated-medieval-medical.md) (LF SHA-256: `e714e9209c34271b10a5b27bcee2e3c61a9a0b5653ce9f4811b18ab6027449bd`, untouched since Commit 1) + post-hoc audit disclosures in [H13.0-amendment-p1.md](../../hypotheses/H13.0-amendment-p1.md)
- **Stage-1 Frozen Bundle SHA-256:** `0c4c8f078125c50f` (full hash in [summary.json](../../results/v13_0_calibrated_medical/summary.json))
- **Data Lock:** Strictly two-stage byte-level `Development` (`3,332` loci, `stage1_deferred = 926`) -> unseen `Validation` (`926` loci, `stage2_deferred = 3,332`). `Prospective Hold-out` (`1,126` loci) and `f116v` (`1` locus) were never decoded (`holdout_access = []`).
- **Pre-Registered Decision:** **`H0_RETAINED_CALIBRATED_FALSIFICATION`**

---

## 1. Motivation & Public Domain Historical Medical/Herbal Corpora

`V12.2` showed that compressing Voynich `ZL3b` with 14 BPE merges (`BPE-14`, yielding `37–39` distinct symbols in `ZL3b`) restores natural character conditional entropy (`H2 = 3.095` bits on Validation) but shrinks mean word length to `3.20` units/word — far below unabbreviated modern/classical languages (`4.72-6.74` letters/word).

`V13.0` resolves this scale mismatch using **four genuine Public Domain classical and medieval medical/herbal corpora** (pinned with SHA-256 in [data/medieval_corpora/manifest.json](../../data/medieval_corpora/manifest.json)) alongside GREEN `tur` and `fin` controls:

| Corpus | Historical Source (Public Domain) | Raw Tokens | Raw `mean_len` | Cappelli `mean_len` | Cappelli `H2` (bits) |
|---|---|---:|---:|---:|---:|
| `med_lat` | Celsus, *De medicina libri octo* (1st c. CE Classical Latin, ed. 1891) | 22,045 | 5.481 | **3.261** | 3.578 |
| `med_ita` | *Libro della cura delle malattie* (14th c. Florentine, ed. 1863) | 12,329 | 4.676 | **3.009** | 3.421 |
| `med_deu` | Konrad von Megenberg, *Das Buch der Natur: Von den Kräutern* (14th c. MHG, ed. 1861) | 18,308 | 4.213 | **2.763** | 3.594 |
| `med_fra_lat_circa` | Salernitan *Circa Instans* (12th–14th c. Medieval Latin + Old French, ed. 1886) | 24,507 | 4.793 | **3.007** | 3.636 |
| `tur` | GREEN Turkish control | 5,000 | 6.770 | 3.879 | 3.542 |
| `fin` | GREEN Finnish control | 5,000 | 6.148 | 3.544 | 3.495 |

---

## 2. Mandatory Positive-Control Calibration Gate (`4/4` & `3/3` PASS)

Using a **non-collapsing surjective/balanced 33-symbol solver** (all `26` letters covered, max `2` cipher symbols per plaintext letter; degenerate 4-letter collapse is impossible), we first tested held-out 2,500-token slices of the real 1400s medical corpora enciphered into 33 homophonic symbols:

| Track | Language | `symbol_accuracy` | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | `stream_cov_len4` | Gate |
|---|---|---:|---:|---:|---:|---:|---|
| `PC_A_homophonic33` | `med_lat` | **0.7896** | 0.4268 | **0.2329** (296) | 0.3440 | — | **PASS** |
| `PC_A_homophonic33` | `med_ita` | **0.8357** | 0.5292 | **0.2665** (267) | 0.4392 | — | **PASS** |
| `PC_A_homophonic33` | `med_deu` | **0.9240** | 0.6500 | **0.3382** (344) | 0.4086 | — | **PASS** |
| `PC_A_homophonic33` | `med_fra_lat_circa` | **0.9682** | 0.6968 | **0.4315** (491) | 0.3530 | — | **PASS** |
| `PC_B_scriptio_continua33` | `med_lat` | **0.7454** | — | — | — | 0.1130 | **PASS** |
| `PC_B_scriptio_continua33` | `med_ita` | **0.8066** | — | — | — | 0.1898 | **PASS** |
| `PC_B_scriptio_continua33` | `med_deu` | **0.7826** | — | — | — | 0.1427 | **PASS** |

*Calibration & Scope Notes (see [H13.0-amendment-p1.md](../../hypotheses/H13.0-amendment-p1.md)):* (1) Positive controls used `33` homophonic symbols, while Voynich `ZL3b` `BPE-14` yields `37–39` distinct symbols (both map surjectively onto all `26` letters under `max_per_letter = 2`). (2) In `PC_B`, real 33-symbol space-free ciphers achieved `74.5%–80.7%` symbol accuracy and `11.3%–19.0%` greedy length-`>=4` stream word coverage — meaning the preregistered `0.35` Model B threshold was uncalibrated and all three genuine controls would fail it. Consequently, Model B's `0/6` result on `>= 0.35` is **exploratory** (though Voynich `1.2%–6.1%` still falls `2x–10x` below the empirical `PC_B` band `11.3%–19.0%`), whereas **Model A** provides the primary calibrated falsification. (3) Prior Development-only calibration before Commit 1 scored `0.5734` on `PC_B med_lat`, reused the same 2,500-token held-out corpus slices, and included an exploratory `BPE-6` (`<= 26` symbols) Development probe (`1.3%–6.3%` type hit).

---

## 3. Unseen `Validation` Results (`0/6` Pass in Model A & `0/6` Pass in Model B)

Frozen Stage-1 `BPE-14` merges and mappings were applied without retuning to unseen `Validation` (`926` loci):

### Model A — `BPE-14` vs. Cappelli-Abbreviated 1400s Medical (`PC-A` floor: `type_hit >= 0.233`, `top10 < 0.44`)

| Language | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | `ll_per_char` | Null Mean | `p_value` | `BH q` | Pass? |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `med_lat` | 0.2909 | **0.0595** (108) | 0.5707 | -2.4725 | 0.0209 | 0.005 | 0.005 | `False` |
| `med_ita` | 0.3085 | **0.0467** (79) | 0.6719 | -2.3310 | 0.0170 | 0.005 | 0.005 | `False` |
| `med_deu` | 0.3480 | **0.0853** (150) | 0.5035 | -2.3927 | 0.0279 | 0.005 | 0.005 | `False` |
| `med_fra_lat_circa` | 0.3221 | **0.0854** (150) | 0.5370 | -2.4183 | 0.0288 | 0.005 | 0.005 | `False` |
| `tur` | 0.1775 | **0.0205** (32) | 0.9376 | -2.4958 | 0.0057 | 0.005 | 0.005 | `False` |
| `fin` | 0.1848 | **0.0456** (82) | 0.6098 | -2.3900 | 0.0087 | 0.005 | 0.005 | `False` |

### Model B — Space-Free `Scriptio Continua` (`PC-B` empirical band: `0.113-0.190`; formal gate: `>= 0.35`)

| Language | `stream_cov_len4` | `ll_per_char` | Null Mean | `p_value` | `BH q` | Pass? |
|---|---:|---:|---:|---:|---:|---|
| `med_lat` | **0.0612** | -2.7914 | 0.0039 | 0.005 | 0.0075 | `False` |
| `med_ita` | **0.0165** | -2.9799 | 0.0028 | 0.015 | 0.0150 | `False` |
| `med_deu` | **0.0568** | -2.7520 | 0.0032 | 0.005 | 0.0075 | `False` |
| `med_fra_lat_circa` | **0.0387** | -2.7762 | 0.0046 | 0.010 | 0.0120 | `False` |
| `tur` | **0.0118** | -2.9272 | 0.0009 | 0.005 | 0.0075 | `False` |
| `fin` | **0.0540** | -2.8767 | 0.0018 | 0.005 | 0.0075 | `False` |

---

## 4. Scientific Takeaway

1. **"Beating random null at `p = 0.005`" is NOT decipherment:** Every single one of the 6 unrelated languages (`med_lat`, `med_ita`, `med_deu`, `med_fra_lat_circa`, `tur`, `fin`) beats balanced random mappings at `BH q <= 0.015` simply by aligning Voynich's frequent short tokens onto 1-2 letter function strings (`top10_share = 50.4%-93.8%`).
2. **Calibrated Falsification:** When benchmarked against a solver proven to crack real 33-symbol homophonic Cappelli 1400s medical ciphers at **`79.0%-96.8%` symbol accuracy** (`23.3%-43.2%` distributed word-type recovery) and space-free 1400s medical ciphers at **`74.5%-80.7%` symbol accuracy**, unseen Voynich `Validation` collapses **`3x-5x` lower** (`2.1%-8.5%` type recovery, `1.2%-6.1%` continuous stream coverage) with zero readable text.
3. **Reproduction:** Run `python -B experiments/exp17_v13_0_calibrated_medical/run.py` (requires `data/transcriptions/ZL3b-n.txt` per repository data instructions) and `pytest tests/test_v13_0_calibrated_medical.py`.
