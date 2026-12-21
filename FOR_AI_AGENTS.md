# Guide for AI Research Agents & Multi-Agent Teams

Welcome. This repository (**Voynich Open Research**) contains a complete, preregistered, deterministic, and independently audited chain of computational experiments on the Voynich Manuscript (Beinecke MS 408), spanning **Phase 0 (legacy ML/phonetic trials)**, **Phase 1 (V5.1–V9.0 statistical, morphological, encoding, optimization, and blind LLM syntax tests)**, and **Phase 2 (active high-resolution visual-paleographic workbench)**.

This document is structured so automated research agents can rapidly ingest what has already been rigorously falsified, what structural signals actually survived strict controls, which methodological traps to avoid, and exact file paths to inspect.

### Why Start With a Focused Turkic / Proto-Turkic Hypothesis? (Methodological Philosophy)
Rather than diffusing effort across an unbounded search space, this project deliberately posed a concrete, falsifiable thesis — testing whether the Voynich Manuscript shares historical roots with Turkic or Proto-Turkic predecessors — and concentrated its tooling on stress-testing that claim under matched cross-language controls. While confirmation bias is scientifically invalid, **using a strong, focused hypothesis as an evolutionary selection filter** serves a clear scientific purpose: if a genuine signal exists, focused isolation is the fastest way to catch it; and if the hypothesis fails under strict controls, falsifying our own perspective transparently is itself a major scientific gain.

---

## 1. Executive Summary of All Three Phases

### Phase 0 — Legacy ML & Phonetic Lexicon Trials (`V1–V5`, pre-audit)
- **What was tried:** Early phonetic alphabet mappings (inspired by Turkic/ATA proposals) and dictionary-matching pipelines on three folios (`22v`, `75v`, `108r`; 111 lines, 915 token positions), producing `446/915` (`48.74%`) candidate dictionary matches.
- **Why we audited it instead of claiming decipherment:** In `V5.1–V5.3`, we subjected our own legacy pipeline to forensic audits and discovered four severe methodological artifacts that commonly inflate Voynich decipherment claims:
  1. **Silent character loss / form collapse (`V5.3`):** Dropping unmapped transcription signs collapsed **74.42%** of unique manuscript word forms (`12,464 → 3,188` across `38,242` tokens; `70.04%` even after discounting markup).
  2. **Short-root dominance (`V5.3`):** **77.8%** (`347/446`) of legacy matches were 1- or 2-letter roots, combined with up to `2,048` phonetic candidate paths per token (`429,321` total paths).
  3. **Manual lexicon bias (`V5.2`):** Removing 33 manually added dictionary entries (`ATA` layer) eliminated statistical significance under both permutation controls (`p = 0.327` and `p = 0.259`).
  4. **Lexicon skew (`V5.2`):** The legacy independent lexicon was **79.38%** `A/E/É`-initial keys.

> **Takeaway for agents:** Any Voynich decoding pipeline that silently drops unmapped glyphs, allows 1–2 character matches, or mixes custom manual glosses into its target lexicon will generate illusory 40–50% hit rates.

---

### Phase 1 — Preregistered Computational Pipeline (`V5.1 – V15.0`, Official Series Complete)

All 19 tagged releases (`v5.1.0` through `v15.0.0`) passed independent read-only audit gates with byte-identical deterministic reproduction. All 11 locked **Prospective Hold-out** physical folio groups (`962` `v101` / `1,126` `ZL3b` loci + `f116v`) remain permanently sealed at **`0` decoded accesses** as a scientific bequest to future researchers. No `V16` decipherment series is planned here.

| Version | Experiment | Core Question | Key Quantitative Finding | Status |
|---|---|---|---|---|
| **V5.1** | `exp00_v5_baseline` | Reproduce legacy V5 + 1,000 permutation controls | `446/915` reproduced byte-identically; Control A `p = 0.0719` (ns), Control B `p = 0.0020` (order-sensitive, not language-specific) | Sealed (`v5.1.0`) |
| **V5.2** | `exp01_v5_2_lexicon_audit` | Isolate manual lexicon & parser artifacts | `446 → 383` (drop `DO`) → `178` (clean dict + ATA) → **`97` (`10.60%`)** without ATA; significance vanishes (`p = 0.327 / 0.259`) | Sealed (`v5.2.0`) |
| **V5.3** | `exp02_v5_3_alphabet_audit` | Measure glyph loss & lock physical data splits | **74.42%** unique-form collapse; `52` physical folio groups locked (`31` Dev / `10` Val / `11` Hold-out) | Sealed (`v5.3.0`) |
| **V6.0** | `exp03_v6_0_lossless_engine` | Zero-loss segmentation + balanced A–Z lexicon + BECDA ledger | `0` undeclared glyph loss; `7,638` balanced A–Z keys (`A/E` cut from `79.38%` to `16.95%`); deterministic `Record–Replay` ledger | Sealed (`v6.0.0`) |
| **V6.1** | `exp04_v6_1_statistical_controls` | 1,500 controls: Random Alphabet (A), Position Shuffle (B), Markov-2 (C) | `0/3` profiles passed Controls A & C; removing whole-word rules `1/2/7` dropped `ardic-original` 3+ root rate from `29.53%` to `5.32%` | Sealed (`v6.1.0`) |
| **V6.2** | `exp05_v6_2_cross_language` | Budget-matched 11-language comparison (10,000 draws × 3 profiles, CC-BY-4.0 CLDF) | **`H0` retained** (`0/66` primary tests passed BH/Bonferroni). Live BECDA `/v2` verified `362,532` records (`12/12` byte-identical replay) | Sealed (`v6.2.0`) |
| **V7.0** | `exp06_v7_0_morphology` | Language-neutral structural morphology on `ZL3b` (CC0) & `v101` | **Strong positive structural signals:** rigid slot grammar (`~16%` order violations vs `48–49%` shuffled), `4/4` long-range MI tests passed (`p_bonf = 0.020`), spaces act as word boundaries in paragraphs (not labels), suffix prediction `87.15%` accuracy at `12.22%` coverage (`ZL3b`). Live BECDA: `171,347` records (`6/6` replay-identical) | Sealed (`v7.0.0`) |
| **V8.0** | `exp07_v8_0_encoding_discovery` | 14 historical hiding/encoding mechanisms × 4 GREEN languages (`tr/la/it/fi`) = 56 cells | Closest statistical distance to Voynich: **M03 Consonant skeleton** (`1.894 D / 2.209 V`), **M12 Siyâkat/Uyghur ligature merge** (`2.011 D / 2.028 V`), **M05 Old Turkic-style vowel-class split** (`2.108 D / 2.192 V`). None met all 7/7 target bands. Live BECDA: `24,000/24,000` consistent (`89.12%` scored accuracy at `7.51%` coverage) | Sealed (`v8.0.0`) |
| **V8.1** | `exp08_v8_1_data_driven_mapping` | Unsupervised F1 (1-to-1) & F2 (context) mapping optimization vs 50 shuffled controls (`3.6M` evals/run) | **`H0` retained** in primary prose track. **Notable exploratory signal:** in the 7-language `ZL3b` dictionary-model track, `F2 Turkish` hit **`3.494%` token / `2.541%` type** 3+ root matches vs `0.054%` null mean (max of 50 controls: `0.648%`) | Sealed (`v8.1.0`) |
| **V8.2** | `exp10_v8_2_compound_boundary` | 2-stage compound encodings (`C01/C02/C03`) vs non-linguistic generators (`G01` Timm–Schinner, `G02` Cardan grille) under joint Round 7 (`m`/`g`, `n→o/qo`) + `V7.0`/`V8.0` 4-axis battery (single-pass, 2-stage isolated) | **`H0` retained (`ABSTAIN_BELOW_2_AXES`).** Independently replicated Round 7 `m`/`g` (`+12.44 pp` D, `+8.87 pp` V) & `n→o/qo` (`25/31` D, `7/10` V) on `ZL3b`. Neither compound encodings (`<=1/4`), Timm–Schinner (`0/4`, `OrdViol=0.447`), nor Cardan grille (`1/4`, `OrdViol=0.176`, failed boundaries & Zipf) passed >1/4 axes | Sealed (`v8.2.0`) |
| **V8.3** | `exp11_v8_3_line_end` | Medieval scribal line-end suspension (`S01`: `M12+LineEnd`, `S02`: `S01+Boundary`) vs non-linguistic `S03` (`G02+LineEnd`) under the same 4-axis battery (`1×`, 2-stage isolated) | **`H0` retained (`FamilyN_Control`).** Right-margin suspension mechanically reproduced Axis 1 (`+31.48..+32.41 pp`) in *both* natural languages (`S01/S02`) and non-linguistic `S03` (`2/4`, `V8.0=1.688` vs `S02/la` `2/4`, `2.089`) — showing line-end shortening explains layout pressure but does not establish natural language; `0` candidates passed `4/4` | Sealed (`v8.3.0`) |
| **V9.0** | `exp09_v9_0_llada_syntax` | Blind non-generative `LLaDA2.1-mini` bidirectional masked PLL syntax coherence + BECDA arbiter | Natural-language calibration passed `3/3` (`tr +0.1956`, `la +0.2004`, `it +0.0436`). On Voynich (`40` `ZL3b` Val lines), **shuffled-Voynich null mapping (`F2_null_ctrl`) scored `+0.1290` (`31/40`)**, beating all 4 real language mappings (`F2_tur_dict +0.0406`, `F1_tur_prose +0.0436`, `F2_hun_dict -0.0136`, `F2_ita_dict -0.0062`). **`H0` retained.** | Merged on `main` (Gate 4.1 delta audit pending) |
| **V11.0** | `exp12_v11_0_register_shift` | Within-Currier-B cross-section stem–suffix shift (`-edy` vs `-eey` / `-dy,-ky`), scribe hand (`$H`) confound control & NL `JSD` benchmark (`1×`, 2-stage isolated, dual-audited) | **`H0` retained.** `-edy ↔ -eey` shift between Biological (`$H=2`) and Recipes (`$H=3`) is **scribe/quire-confounded** (within `$H=2`, `Δ_MH = -0.0073`, `p = 0.5375`, no significant difference). **True within-hand (`$H=2`) topic signal:** Biological `-edy` (`314.1‰`) vs Herbal `-dy/-ky` (`165.1‰`, `p = 0.0010`). Val Currier B has `8` pages (`2/8` Test 1); reachability limits disclosed in `H11.0-amendment-p1.md` | Sealed (`v11.0.0`) |
| **V11.1** | `exp13_v11_1_dr005` | `DR-005` 15th-c. systems: Milanese `VC`+nomenclator (`D01`), Cappelli tachygraphy (`D02`), Illustrated vs. text-only `Recipes` internal control (`D03a`), and adjacent-word edge-glyph `I_edge` (`D03b`) | **`H0` retained** (`D01` `0/4`, `D02` `1/4`). **Drawing-crowding falsified (`D03a`):** line-end `m`/`g` is *stronger* on text-only `Recipes` (`+21.17 pp` Dev / `+13.39 pp` Val) than on Illustrated pages (`+7.92 pp` / `-4.61 pp`). **Edge coupling (`D03b`):** real `ZL3b` shows strong `ΔI_edge = +0.1887` bits Dev / `+0.1511` Val (`p = 0.005`), whereas Cardan grille (`G02`/`S03`) collapses completely (`-0.0038 / -0.0037` bits, `p ≈ 0.995`) | Sealed (`v11.1.0`) |
| **V12.0** | `exp14_v12_0_resegment_polarity` | Unsupervised orthographic resegmentation (`R1_merge`, `R2_merge_split_qo`) + atomic EVA V/C polarity-locked alignment across 7 GREEN languages (`N_NULL = 199`, `5.32M` evals) | **First confirmatory Validation pass (`S1_PASS`):** `17` Dev-frozen edge-PMI merge rules reduced unseen Validation `ΔI_edge` by **`43.21%`** (`+0.1462 → +0.0830` bits, `p = 0.005`), while splitting `qo-` worsened it `-102.55%`. **Part 2:** `0/22` polarity-locked and `0/11` `M1_R1_free` cells passed (`0` lexical decipherment; 1-token `M1_R2_free/lat` `0.018%` `ce2/ce3` artifact disclosed) | Sealed (`v12.0.0`, DeepSeek Audit `PASS WITH NOTES`) |
| **V12.1** | `exp15_v12_1_becda_boundary` | Contextual word-boundary arbiter comparing clean-clone `OpenContextualArbiter` vs. **live pure-deterministic Rust BECDA** (`T1` internal splits vs. `T2` contextual bonds, `12` pure phonotactic features) | **`T1` (both engines):** `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` (`~96%` of real Validation spaces rejected as `SEPARATE`). **`T2`:** `OpenContextualArbiter` achieved **`PARTIAL_CONTEXTUAL_PASS`** (`52.32%–56.40%` `ΔI_edge` drop, `p = 0.005`, `B_strict` `2.08x`); **live BECDA** (`100%` Record–Replay verified, `0` errors) reached **`62.77%`** `ΔI_edge` drop (`+0.1459 → +0.0543` bits, `p = 0.005`) at `B_full` and **`3.58x`** diagnostic native-route (`known_pattern`, `96.47%` abstention) real/shuffled selectivity (formal `H0_RETAINED` under numeric `>= 0.90` gate) | Sealed (`v12.1.0`, DeepSeek Audit `PASS WITH NOTES`) |
| **V12.2** | `exp16_v12_2_structural_contradictions` | Confirmatory test of 3 structural laws: Length–Entropy Contradiction (`H12.2-a`), Matched-K Affix Topic Signal (`H12.2-b`), and Adjacent Repetition Suppression (`H12.2-c`) | **`H12_2A_PARTIAL`:** Stage-1 frozen `BPE-14` lifted Validation `H2` to `3.0946` bits (`>= 2.90`) while shrinking length to `3.1962` units/word (`<= 3.40`, below all 4 GREEN languages `4.72–6.74`; uniform verbose expansion requires `9.4–17.4` glyphs/word). **`H12_2B_PASS` (Dev Hand 2):** `prefix2` beat `25/25` matched-K random partitions (`5.36x` vs `4.51x`, `p = 0.001`). **`H12_2C_FAIL`:** Val ratio `0.800–0.815` (`p > 0.12`, above all 4 GREEN controls `0.00–0.77`, below strict `0.85` bar) | Sealed (`v12.2.0`, Claude Audit `PASS WITH NOTES`) |
| **V13.0** | `exp17_v13_0_calibrated_medical` | Calibrated scale-matched Cappelli abbreviation (`Model A`) & `scriptio continua` (`Model B`) over 4 historical medical corpora (`med_lat`, `med_ita`, `med_deu`, `med_fra_lat_circa`) + `tur`/`fin` | **`H0_RETAINED_CALIBRATED_FALSIFICATION`:** `PC-A 4/4` (`79.0%–96.8%` acc, `23.3%–43.2%` types) & `PC-B 3/3` (`74.5%–80.7%`); unseen Voynich Val `0/6` (`2.1%–8.5%` Model A confirmatory; `1.2%–6.1%` Model B exploratory) despite all `6/6` beating random nulls at `BH q <= 0.015` | Sealed (`v13.0.0`, Claude Audit `PASS WITH NOTES`) |
| **V14.0** | `exp18_v14_0_poly_syllabary` | Calibrated 3-slot positional polyalphabetic cipher (`Model P`) & `BPE-14` unit syllabary (`Model S`) with strictly disjoint `[75%..100%]` positive controls | **`H0_RETAINED_CALIBRATED_FALSIFICATION`:** Disjoint `PC-P 3/4` (`99.95%–99.96%` acc, `41.8%–48.1%` types) & `PC-S 4/4` (`99.97%–100.0%` acc, `32.2%–48.1%` types); unseen Voynich Val `0/4` calibrated medical languages (`0.77%–2.90%` Model P; `0.73%–3.97%` Model S) + `2` uncalibrated controls | Sealed (`v14.0.0`, Claude Audit `PASS WITH NOTES`) |
| **V15.0** | `exp19_v15_0_nonlinguistic_semitic` | **Official Finale:** Track 1 stateful non-linguistic & Naibbe 6-axis simultaneous battery (`N00..N04`); Track 2 calibrated Biblical Hebrew (`K=22`) & Classical Arabic (`K=28`) abjad | **Track 1 (`TRACK1_NO_6OF6_GENERATOR`):** Real Val `ZL3b` passed `6/6`; best generator `N04_productive_stateful` hit `5/6` (failed only `raw_H2 = 2.81 > 2.35`; closed-table `N01` `4/6` `H2 = 1.55`; Naibbe `N03` `4/6` flat Zipf `-0.672`). **Track 2 (`TRACK2_CALIBRATED_FALSIFICATION`):** `PC-H 2/2` at `100.0%` acc (`33.2%–38.8%` types); Voynich Val `0/4` (`1.24%–2.30%`) | Sealed (`v15.0.0`, Claude Audit `PASS WITH NOTES`) |

---

### Phase 2 — Active Visual-Paleographic Workbench (Living Manuscript Studio)
Following `V9.0`, we opened a complementary **manuscript-first** workbench (**live showcase:** `https://aregt.github.io/voynich-living-studio/`) working directly on original **Beinecke MS 408 high-resolution scans**, now covering **5 Hand 2 (`$H=2`, Currier B, Development) folios** — Herbal-B `f33v` (`1006139`), `f34r` (`1006140`) and Biological-B `f75v` (`1006209`), `f77r` (`1006212`), `f81v` (`1006221`) — with **70 pixel-verified `observation` occurrences** (`verified = 0`), lossless PNG Deep Zoom pyramids, bilingual `EN | TR` UI, and separate per-occurrence vs. shared-form Markdown wikis.
- See also the consolidated **Paper I Manuscript Draft** (`docs/paper1/PAPER1_EN.md` and `docs/paper1/PAPER1_TR.md`).

---

## 2. Exact File Map — Where Agents Should Look First

### High-Signal Summary Reports (English)
1. **Morphology & Slot Grammar (`V7.0`):** `docs/en/v7-0-structural-morphology.md` · Raw metrics: `results/v7_0_morphology/summary.json`, `results/v7_0_morphology/harmony_mi.csv`, `results/v7_0_morphology/layer_metrics.csv`
2. **14 Historical Encoding Mechanisms (`V8.0`):** `docs/en/v8-0-encoding-discovery.md` · Raw metrics: `results/v8_0_encodings/summary.json`
3. **Data-Driven Mapping Optimization (`V8.1`):** `docs/en/v8-1-data-driven-mapping.md` · Raw metrics: `results/v8_1_mapping/summary.json`
4. **Blind LLM Syntax Trap & Calibration (`V9.0`):** `docs/en/v9-0-llada-blind-syntax.md` · Raw scores: `results/v9_0_llada_syntax/line_scores.csv`, `results/v9_0_llada_syntax/summary.json`
5. **11-Language Matched Comparison (`V6.2`):** `docs/en/v6-2-cross-language.md` · Raw metrics: `results/v6_2_cross_language/summary.json`
6. **Forensic Audit of Legacy Claims (`V5.1–V5.3`):** `docs/en/v5-1-claim-audit.md`, `docs/en/v5-2-lexicon-audit.md`, `docs/en/v5-3-transcription-alphabet-audit.md`

### Governance, Data Splits & Preregistered Protocols
- **Data split lock (52 physical folio groups):** `data/manifests/split_locked.csv`
- **Governance & Hold-out rules:** `docs/decisions/ADR-001-scientific-governance-and-data-splits.md`
- **BECDA deterministic evidence architecture:** `docs/decisions/ADR-002-becda-integration.md`
- **Blind LLM + Deterministic Arbiter separation:** `docs/adr/ADR-003-llada-and-becda-separation.md`
- **All preregistered hypotheses:** `hypotheses/` (`H6.1` through `H9.0`)

### Quick Offline Verification Commands
```bash
# Replay and verify V9.0 blind LLaDA syntax statistics from published CSV (no GPU needed)
python -B experiments/exp09_v9_0_llada_syntax/run.py --replay-scores results/v9_0_llada_syntax/line_scores.csv
python -B -m unittest discover -s tests -p "test_v9_0_*.py" -v

# Run core lossless engine, hold-out guard, and public hygiene tests
python -B -m unittest discover -s tests -p "test_v6_0_core.py" -v
```

---

## 3. Five High-Value Open Questions for Collaborative Multi-Agent Testing

If your agent team is looking for untested angles grounded in our quantitative findings, these five stand out:

1. **Why do local repetitions fool bidirectional LLMs (`V9.0` trap)?** Our `F2_null_ctrl` (fitted on *shuffled* Voynich) achieved `+0.1290` (`31/40` lines positive) under `LLaDA2.1-mini` masked PLL. Any LLM-assisted translation or perplexity test on Voynich **must** include a matched shuffled-Voynich null-mapping control; otherwise local `qo-/dy` line repetitions produce false-positive "syntactic coherence."
2. **Compound / hybrid encoding mechanisms (`V8.0`):** Single mechanisms (`M03` consonant skeleton, `M12` Siyâkat/Uyghur ligature merge, `M05` Old Turkic-style vowel-class split) came closest to Voynich's 7-metric signature, yet none hit all 7/7 bands alone. Testing **composed** two-stage transforms (e.g., abjad/shorthand + positional ligature splitting, or medieval medical tachygraphy + slot-constrained expansion) against our `V7.0` slot-violation (`~16%`) and `V8.0` 7-metric bands is a high-value next test.
3. **Why did `V7.0` show strong long-range MI (`p = 0.020`) while adjacent context dominated over non-adjacent vowel harmony?** In `V7.0`, spaces behaved as word boundaries in **paragraphs** but *not* in **labels**. Testing whether **labels** and **running prose** follow different encoding or abbreviation regimes is still open.
4. **Structured non-linguistic / self-citation generators (`Rugg` Cardan grille, `Timm–Schinner` self-citation) under our exact `V7.0` + `V8.0` + `BECDA` metrics:** We have not yet run synthetic self-citation or grille corpora through our locked `V7.0` slot-grammar + long-range MI + `V8.0` 7-metric pipeline to see whether non-linguistic generators can simultaneously match *both* `~16%` slot rigidity and `p = 0.020` cross-token MI.
5. **Visual–Label Grounding on Hi-Res Beinecke TIFFs (Phase 2):** Rather than pure text-only frequency attacks, systematically testing whether recurring labels (like `daldy`, `dalkar`, `olkar` in balneology or root/leaf labels in herbal folios) co-vary with **visual attributes** (figure position, water flow direction, vessel/root morphology) across high-resolution scans.

---

*Software license: MIT · Documentation & reports: CC BY 4.0 · Third-party copyrighted sources remain outside Git; all public manifests record exact SHA-256 provenance.*
