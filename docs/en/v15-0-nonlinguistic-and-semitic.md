# V15.0 (`Exp19`) — Stateful Non-Linguistic / Naibbe 6-Axis Synthesis & Calibrated Semitic Abjad Test

- **Branch / Seed:** `v15.0-nonlinguistic-and-semitic` / `seed = 20261228` (`199` permutations)
- **Preregistration:** [H15.0-nonlinguistic-and-semitic.md](../../hypotheses/H15.0-nonlinguistic-and-semitic.md) (LF SHA-256: `32e2a22782350b1242edbe7efb0e7a2e9f6b8e0eb9c652701a1593ac15976982`, untouched since Commit 1) + post-hoc audit disclosures in [H15.0-amendment-p1.md](../../hypotheses/H15.0-amendment-p1.md)
- **Stage-1 Frozen Bundle SHA-256:** `5419a7307cbf21fe` (full hash in [summary.json](../../results/v15_0_nonlinguistic_semitic/summary.json))
- **Data Lock:** Strictly two-stage byte-level `Development` (`3,332` loci, `stage1_deferred = 926`) -> unseen `Validation` (`926` loci, `619` multi-word `P`-lines, `5,325` words, `stage2_deferred = 3,332`). `Prospective Hold-out` (`1,126` loci) and `f116v` (`1` locus) were never decoded (`holdout_access = []`).
- **Pre-Registered Verdicts:**
  - **Track 1:** **`TRACK1_NO_6OF6_GENERATOR`** (`REAL_ZL3b_Val = 6/6`; best generator `N04_productive_stateful = 5/6`)
  - **Track 2:** **`TRACK2_CALIBRATED_FALSIFICATION`** (`PC-H = 2/2` at `100.0%` consonant decoding accuracy; Voynich Validation `0/4`)

---

## 1. Track 1 (`Model N`) — 6-Axis Simultaneous Structural Battery on Unseen `Validation`

All five generators were fitted strictly on `Development` `ZL3b` (and `med_lat` `[0%..60%]` for Naibbe) and evaluated on the `619` unseen `Validation` multi-word `P`-line templates:

| Model | `raw_len / H2` | `BPE-14 len / H2` | `OrdViol` | `Delta_I_edge` (`p`) | `line_end_mg` (`p`) | `Zipf` | Axes |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`REAL_ZL3b_Val`** | **4.99 / 2.14** | **3.17 / 3.09** | **0.268** | **+0.1446** (`0.005`) | **+14.70 pp** (`0.005`) | **-0.842** | **6/6** |
| `N00_stateless_grille` | 4.56 / 1.51 | 2.45 / 2.16 | 0.207 | +0.0005 (`0.400`) | +0.38 pp (`0.285`) | -1.058 | 2/6 |
| `N01_stateful_grille` | 4.53 / 1.55 | 2.50 / 2.25 | 0.203 | +0.1021 (`0.005`) | +13.33 pp (`0.005`) | -1.042 | 4/6 |
| `N02_naibbe_lat` | 4.82 / 1.95 | 3.06 / 2.71 | 0.242 | +0.0008 (`0.365`) | +12.09 pp (`0.005`) | -0.450 | 2/6 |
| `N03_naibbe_edge_lat` | 4.97 / 2.00 | 3.14 / 2.65 | 0.234 | +0.2084 (`0.005`) | +9.85 pp (`0.005`) | -0.672 | 4/6 |
| `N04_productive_stateful` | 4.63 / **2.81** | 3.37 / 3.57 | 0.227 | +0.1231 (`0.005`) | +13.69 pp (`0.005`) | -0.761 | **5/6** |

*Audit note ([H15.0-amendment-p1.md](../../hypotheses/H15.0-amendment-p1.md)):* `N02` and `N03` also included the 12% right-margin `m/g` rule in code (without it they score `1/6` and `3/6`, strengthening `TRACK1_NO_6OF6_GENERATOR`). Independent 30-seed robustness checks confirmed `0/30` seeds reached `6/6` (`N04` scored `4/6` in half of seeds).

**Key Structural Finding:** Adding edge coupling + line-end rules lifts Cardan grilles from `2/6` to `4/6` (`N01`) and combinatorial slot grilles to `5/6` (`N04`), yet exposes a sharp **entropy-productivity vise**: closed-table grilles (`N01`) have too-low `H2` (`1.55 < 1.95`), free combinatorial prefix–core–suffix grilles (`N04`) have too-high `H2` (`2.81 > 2.35`), and Naibbe-class 6-card Latin ciphers (`N02`/`N03`) flatten Zipf (`-0.450` / `-0.672`) and miss `BPE-14 H2` (`2.65–2.71 < 2.85`).

---

## 2. Track 2 (`Model H`) — Calibrated Semitic Consonantal Abjad (`heb_abjad` & `ara_abjad`)

Two open-licensed consonantal abjad corpora ([data/semitic_corpora/manifest.json](../../data/semitic_corpora/manifest.json)): Biblical Hebrew (`heb_abjad`: Genesis 1–30 WLC, Public Domain, `11,696` tokens, `K = 22` consonants, `mean_len = 3.74`) and Classical Arabic (`ara_abjad`: Surahs 2–5 Tanzil Project `CC BY 3.0`, `16,257` tokens, `K = 28` consonants, `mean_len = 4.30`), using strictly disjoint splits (`[0%..60%]` train, `[60%..75%]` unused calibration buffer, `[75%..100%]` unseen `Exp19` test slice).

### Disjoint Positive Control (`PC-H`: `2/2` PASS)

| Language | `symbol_accuracy` | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | Gate |
|---|---:|---:|---:|---:|---|
| `heb_abjad` (`K = 22`) | **1.0000** | 0.5945 | **0.3322** (294) | 0.2742 | **PASS** |
| `ara_abjad` (`K = 28`) | **1.0000** | 0.6430 | **0.3876** (364) | 0.2823 | **PASS** |

### Unseen Voynich `Validation` (`0/4` PASS)

| Cell (`Scale : Language`) | `token_hit_rate` | `type_hit_rate` (`types`) | `top10_share` | Null Mean | `p_value` | `BH q` | Pass? |
|---|---:|---:|---:|---:|---:|---:|---|
| `RAW:heb_abjad` | 0.0471 | **0.0124** (24) | 0.9124 | 0.0038 | 0.005 | 0.005 | `False` |
| `RAW:ara_abjad` | 0.0761 | **0.0140** (29) | 0.8691 | 0.0014 | 0.005 | 0.005 | `False` |
| `BPE6:heb_abjad` | 0.1446 | **0.0230** (41) | 0.7584 | 0.0090 | 0.005 | 0.005 | `False` |
| `BPE6:ara_abjad` | 0.0642 | **0.0157** (32) | 0.8129 | 0.0039 | 0.005 | 0.005 | `False` |

**Takeaway:** While our balanced abjad solver decoded unseen enciphered Biblical Hebrew and Classical Arabic with **`100.0%` consonant decoding accuracy** (`33.2%–38.8%` distributed word-type recovery), unseen Voynich `Validation` collapsed **`14x–28x` lower** (`1.24%–2.30%` type recovery, `top10 = 75.8%–91.2%`) across both `RAW` and length-matched `BPE-6` scales.

**Reproduction:** Requires `data/transcriptions/ZL3b-n.txt`, then run `python -B experiments/exp19_v15_0_nonlinguistic_semitic/run.py` and `pytest tests/test_v15_0_nonlinguistic_semitic.py`.
