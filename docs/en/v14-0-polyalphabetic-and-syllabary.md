# V14.0 (`Exp18`) — Calibrated 3-Slot Polyalphabetic & 38–40 Unit Syllabary Decipherment & Falsification Test

- **Branch / Seed:** `v14.0-polyalphabetic-and-syllabary` / `seed = 20261227` (`199` matched-structure null permutations)
- **Preregistration:** [H14.0-polyalphabetic-and-syllabary.md](../../hypotheses/H14.0-polyalphabetic-and-syllabary.md) (LF SHA-256: `7020298166c12dda7048a4159044599801fbce28b46690b27741ed0179471826`, untouched since Commit 1) + post-hoc audit disclosures in [H14.0-amendment-p1.md](../../hypotheses/H14.0-amendment-p1.md)
- **Stage-1 Frozen Bundle SHA-256:** `ffb1bf1534694ecf` (full hash in [summary.json](../../results/v14_0_poly_syllabary/summary.json))
- **Data Lock:** Strictly two-stage byte-level `Development` (`3,332` loci, `stage1_deferred = 926`) -> unseen `Validation` (`926` loci, `stage2_deferred = 3,332`). `Prospective Hold-out` (`1,126` loci) and `f116v` (`1` locus) were never decoded (`holdout_access = []`).
- **Disjoint Corpus Splits:** `[0%..60%]` language-model training, `[60%..75%]` unused calibration buffer (used only in pre-preregistration pilot), `[75%..100%]` unseen `Exp18` positive-control test slice (`<= 2,000` tokens/corpus).
- **Pre-Registered Decision:** **`H0_RETAINED_CALIBRATED_FALSIFICATION`**

---

## 1. Two New Cipher / Script Families Tested

After `V13.0` falsified single-alphabet homophonic Cappelli-abbreviated ciphers (`Model A`), `V14.0` tests the two remaining structurally distinct families across 4 classical/medieval Public Domain medical-herbal corpora (`med_lat` 1st c. CE Celsus *De medicina*, `med_ita` 14th c. Florentine *Libro della cura delle malattie*, `med_deu` 14th c. Middle High German Konrad von Megenberg *Das Buch der Natur*, `med_fra_lat_circa` 12th–14th c. Salernitan *Circa Instans*, ed. Camus 1886 — note: final section includes Italian editorial notes) and GREEN `tur`/`fin` controls:

1. **Model P (`3`-Slot Position-Dependent Polyalphabetic Cipher):** Three independent alphabets (`Start` pos 0, `Mid` 0 < pos < L-1, `End` pos L-1) over raw `ZL3b` glyphs (`<= 25` glyphs/slot), directly testing whether Voynich's slot rigidity reflects a positional polyalphabetic cipher.
2. **Model S (`38–40` Unit Syllabary / Bigram-Unit Script):** 1-to-1 bijection between Voynich `BPE-14`'s `37–39` units (`3.06–3.20` units/word) and each language's `38–40` unit BPE-14 syllable/bigram+letter inventory, expanding Voynich units directly into full unabbreviated words without abbreviation.

---

## 2. Mandatory Disjoint Positive-Control Calibration Gate (`PC-P 3/4` & `PC-S 4/4` PASS)

| Track | Language | Accuracy | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | Gate |
|---|---|---:|---:|---:|---:|---|
| `PC_P_3slot_poly` | `med_lat` | **0.9995** | 0.6910 | **0.4379** (427) | 0.2504 | **PASS** |
| `PC_P_3slot_poly` | `med_ita` | **0.9996** | 0.7540 | **0.4809** (302) | 0.3422 | **PASS** |
| `PC_P_3slot_poly` | `med_deu` | 0.8132 | 0.4765 | 0.1759 (152) | 0.4460 | `False` |
| `PC_P_3slot_poly` | `med_fra_lat_circa` | **0.9996** | 0.6815 | **0.4182** (404) | 0.2722 | **PASS** |
| `PC_S_syllabary` | `med_lat` | **1.0000** | 0.6910 | **0.4379** (427) | 0.2504 | **PASS** |
| `PC_S_syllabary` | `med_ita` | **0.9997** | 0.7540 | **0.4809** (302) | 0.3422 | **PASS** |
| `PC_S_syllabary` | `med_deu` | **1.0000** | 0.6810 | **0.3218** (278) | 0.3517 | **PASS** |
| `PC_S_syllabary` | `med_fra_lat_circa` | **1.0000** | 0.6815 | **0.4182** (404) | 0.2722 | **PASS** |

---

## 3. Unseen `Validation` Results (`0/4` Calibrated Medical Languages + `2` Uncalibrated Controls)

*Scope note (see [H14.0-amendment-p1.md](../../hypotheses/H14.0-amendment-p1.md)):* Only the 4 classical/medieval medical corpora were calibrated in `PC-P`/`PC-S`; `tur` (`37` units) and `fin` (`34` units, where even a perfect decipherment scores `0.1922 < 0.20`) are uncalibrated controls.

### Model P — 3-Slot Position-Dependent Polyalphabetic (`PC-P` passing floor: `41.8%–48.1%` type recovery, `top10 < 0.35`)

| Language | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | Null Mean | `p_value` | `BH q` | Pass? |
|---|---:|---:|---:|---:|---:|---:|---|
| `med_lat` | 0.0770 | **0.0140** (29) | 0.8659 | 0.0035 | 0.005 | 0.005 | `False` |
| `med_ita` | 0.1367 | **0.0174** (36) | 0.8585 | 0.0054 | 0.005 | 0.005 | `False` |
| `med_deu` | 0.1416 | **0.0290** (60) | 0.6233 | 0.0073 | 0.005 | 0.005 | `False` |
| `med_fra_lat_circa` | 0.1606 | **0.0251** (52) | 0.7556 | 0.0077 | 0.005 | 0.005 | `False` |
| `tur` | 0.0885 | **0.0077** (16) | 0.9618 | 0.0018 | 0.005 | 0.005 | `False` |
| `fin` | 0.0496 | **0.0082** (17) | 0.9659 | 0.0004 | 0.005 | 0.005 | `False` |

### Model S — 38–40 Unit Syllabary (`PC-S` passing floor: `32.2%–48.1%` type recovery, `top10 < 0.36`)

| Language | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | Null Mean | `p_value` | `BH q` | Pass? |
|---|---:|---:|---:|---:|---:|---:|---|
| `med_lat` | 0.1536 | **0.0285** (59) | 0.7029 | 0.0082 | 0.005 | 0.006 | `False` |
| `med_ita` | 0.1628 | **0.0223** (46) | 0.7682 | 0.0097 | 0.005 | 0.006 | `False` |
| `med_deu` | 0.2381 | **0.0397** (82) | 0.5710 | 0.0163 | 0.005 | 0.006 | `False` |
| `med_fra_lat_circa` | 0.2116 | **0.0324** (67) | 0.6424 | 0.0140 | 0.005 | 0.006 | `False` |
| `tur` | 0.1168 | **0.0097** (20) | 0.9309 | 0.0043 | 0.005 | 0.006 | `False` |
| `fin` | 0.0469 | **0.0073** (14) | 0.9840 | 0.0032 | 0.010 | 0.010 | `False` |

---

## 4. Scientific Takeaway & Reproduction

1. **Both tested models falsified across the calibrated medical corpora (`0/4` passing, plus `2` uncalibrated controls):** On unseen real ciphers of the tested families, `Model P` achieved `99.95%–99.96%` symbol decoding accuracy (`41.8%–48.1%` type recovery on the `3/4` passing medical corpora; `med_deu` missed `PC-P` at `81.32%` / `17.59%`), and `Model S` achieved `99.97%–100.0%` unit decoding accuracy (`32.2%–48.1%` type recovery on `4/4` medical corpora using language unit segmentation; independent audit probes with ciphertext-learned segmentation and unseen tokens confirmed all 4 medical languages still clear the effect thresholds). On unseen Voynich `Validation`, both specific models collapsed **`8x–30x` lower** (`0.73%–3.97%` type recovery, `top10 = 57.1%–98.4%`) with zero readable prose.
2. **Reproduction:** Requires `data/transcriptions/ZL3b-n.txt` per repository data instructions, then run `python -B experiments/exp18_v14_0_poly_syllabary/run.py` and `pytest tests/test_v14_0_poly_syllabary.py`.
