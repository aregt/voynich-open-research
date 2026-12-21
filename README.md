# Voynich Open Research

**Preregistered, Deterministic, and Independently Audited Computational Investigation of the Voynich Manuscript (Beinecke MS 408)**

[Türkçe](README.tr.md) · [**Guide for AI Agents & Research Teams (`FOR_AI_AGENTS.md`)**](FOR_AI_AGENTS.md) · [Governance & Data Splits (ADR-001)](docs/decisions/ADR-001-scientific-governance-and-data-splits.md) · [BECDA Integration (ADR-002)](docs/decisions/ADR-002-becda-integration.md) · [Blind LLM & Arbiter Separation (ADR-003)](docs/adr/ADR-003-llada-and-becda-separation.md)

---

## Project Status

- **Phase 0 (Legacy V1–V5):** Historical ML/phonetic and lexicon-matching trials (`446/915` candidate hits on 3 folios), forensically audited and reproduced in `V5.1–V5.3`.
- **Phase 1 (`V5.1 – V15.0`, Official Series Complete):**
  - **19 sealed & independently audited tagged releases (`v5.1.0` → `v15.0.0`):** deterministic byte-identical reproduction, two-stage byte-level `Development → Validation` isolation, cross-family independent audits, and permanent `Prospective Hold-out` protection (`11` physical folio groups, `1,126` `ZL3b` / `962` `v101` loci + `f116v`, **`0` decoded accesses across all releases** — preserved untouched as a scientific bequest for future researchers).
  - **`V9.0` (`Exp09` — Blind `LLaDA2.1-mini` Syntax Coherence & BECDA Arbiter):** Merged to `main` (`H0` retained).
  - **Paper I Final Synthesis (EN & TR):** [PAPER1_EN.md](docs/paper1/PAPER1_EN.md) · [PAPER1_TR.md](docs/paper1/PAPER1_TR.md)
- **Phase 2 (Live — Visual-Paleographic Workbench):** High-resolution Beinecke MS 408 study ([Voynich Living Manuscript Studio](https://aregt.github.io/voynich-living-studio/)) covering **5 Hand 2 folios** (`f33v`, `f34r`, `f75v`, `f77r`, `f81v`) and **70 pixel-verified observations** (`verified = 0`) with lossless PNG Deep Zoom tiles and bilingual `EN | TR` Markdown wikis.

> **Scientific Honesty & Tribute to Craft (`V5.1–V15.0`):** Across all 19 audited releases (`v5.1.0`–`v15.0.0`), **no historical language or readable decipherment has been established (`H0` retained)** — and we close the experimental decipherment series at `v15.0.0` with respect for the 15th-century creator's extraordinary structural craft, leaving the 11-group `Prospective Hold-out` sealed (`0` accesses) for future teams. Rather than searching blindly across an unbounded space, we initially anchored our work on a concrete Turkic / Proto-Turkic thesis as an evolutionary selection filter and then expanded systematically across classical/medieval European medical corpora, Semitic consonantal abjads, polyalphabetic ciphers, syllabaries, and stateful non-linguistic generators. We publish every negative result, calibrated falsification, methodological trap, and genuine language-neutral structural discovery openly so future researchers and AI agent teams can start from higher ground.

---

## Key Findings Across Versions (`V5.1 – V15.0`)

| Release | Focus | Headline Finding | Report |
|---|---|---|---|
| **V5.1** | Legacy V5 baseline + 1,000 controls | `446/915` reproduced byte-identically; Control A `p = 0.0719` (ns), Control B `p = 0.0020` | [V5.1 Report](docs/en/v5-1-claim-audit.md) |
| **V5.2** | Lexicon forensic audit | Removing 33 manual `ATA` entries dropped hits `446 → 97` (`10.60%`) and removed statistical significance (`p = 0.327 / 0.259`) | [V5.2 Report](docs/en/v5-2-lexicon-audit.md) |
| **V5.3** | Transcription & alphabet audit | Legacy engine silently collapsed **74.42%** of unique manuscript word forms; `77.8%` of hits were 1–2 char roots; `52` physical folio groups locked | [V5.3 Report](docs/en/v5-3-transcription-alphabet-audit.md) |
| **V6.0** | Lossless engine + A–Z lexicon + BECDA | `0` undeclared glyph loss; `7,638` balanced A–Z keys; deterministic `Record–Replay` evidence ledger | [V6.0 Report](docs/en/v6-0-lossless-engine.md) |
| **V6.1** | 1,500 statistical controls (A/B/C) | `0/3` profiles passed Random Alphabet (A) & Markov-2 (C) controls | [V6.1 Report](docs/en/v6-1-statistical-controls.md) |
| **V6.2** | 11-language matched comparison | `10,000` draws × `3` profiles on CC-BY-4.0 CLDF lexicons: `H0` retained (`0/66` primary tests passed); live BECDA verified `362,532` records | [V6.2 Report](docs/en/v6-2-cross-language.md) |
| **V7.0** | Language-neutral morphology (`ZL3b` CC0) | Rigid slot grammar (`~16%` violations vs `48–49%` shuffled), `4/4` long-range MI passed (`p_bonf = 0.020`), spaces act as word boundaries in paragraphs (not labels); live BECDA `171,347` records | [V7.0 Report](docs/en/v7-0-structural-morphology.md) |
| **V8.0** | 14 historical encoding mechanisms × 4 languages | Closest to Voynich: **M03 Consonant skeleton**, **M12 Siyâkat/Uyghur merge**, **M05 Old Turkic-style split** (`0/56` met all 7/7 bands); live BECDA `24,000/24,000` | [V8.0 Report](docs/en/v8-0-encoding-discovery.md) |
| **V8.1** | Unsupervised F1/F2 mapping optimization | `H0` retained in prose track; exploratory `ZL3b` 7-language dictionary track showed `F2 Turkish` at `3.494%` token (`2.541%` type) vs `0.054%` null mean (max `0.648%`) | [V8.1 Report](docs/en/v8-1-data-driven-mapping.md) |
| **V8.2** | 2-stage compound encodings vs Timm–Schinner & Cardan grille (`Exp10`, `v8.2.0` PASS) | Replicated Round 7 `m`/`g` (`+12.44 pp` D) & `n→o/qo` (`25/31` D) on `ZL3b`; neither compound encodings (`<=1/4`), Timm–Schinner (`0/4`), nor Cardan grille (`1/4`) passed >1/4 axes (`H0` retained) | [V8.2 Report](docs/en/v8-2-compound-and-boundary.md) |
| **V8.3** | Scribal line-end abbreviation & boundary transition (`Exp11`, `v8.3.0` PASS) | Right-margin suspension triggered Axis 1 (`+31..32 pp`) in *both* languages (`S01/S02`) and non-linguistic `S03` (`G02+LineEnd`, `2/4`, `V8.0=1.688`); `0` passed `4/4` (`H0` retained) | [V8.3 Report](docs/en/v8-3-line-end-abbreviation.md) |
| **V9.0** | Blind `LLaDA2.1-mini` PLL + BECDA arbiter | Natural-language sanity passed `3/3` (`tr/la/it`), but shuffled-Voynich null control (`F2_null_ctrl = +0.1290`, `31/40`) beat all 4 real mappings — proving LLM syntax tests require matched null mappings | [V9.0 Report](docs/en/v9-0-llada-blind-syntax.md) |
| **V11.0** | Within-Currier-B stem–suffix shift & scribe hand control (`Exp12`, `v11.0.0` PASS WITH NOTES) | `-edy ↔ -eey` shift is confounded with `$H=2` vs `$H=3` (within `$H=2`: `Δ_MH = -0.0073`, `p = 0.5375`); true within-`$H=2` topic contrast is `-edy` (`314.1‰`) vs `-dy/-ky` (`165.1‰`, `p = 0.0010`); `H0` retained | [V11.0 Report](docs/en/v11-0-register-suffix-shift.md) |
| **V11.1** | `DR-005` Milanese `VC` cipher, Cappelli tachygraphy, illustrated control & `I_edge` (`Exp13`, `v11.1.0` PASS) | `D01` (`0/4`) & `D02` (`1/4`) failed 4-axis battery (`H0` retained); line-end `m`/`g` is stronger on *text-only* `Recipes` (`+21.17 pp` vs `+7.92 pp` Dev); real `ZL3b` `ΔI_edge = +0.1887/+0.1511` bits (`p=0.005`) completely falsified `G02`/`S03` grilles (`-0.004` bits) | [V11.1 Report](docs/en/v11-1-dr005-vc-and-tachygraphy.md) |
| **V12.0** | Orthographic resegmentation & V/C polarity alignment (`Exp14`, `v12.0.0` PASS WITH NOTES) | **`S1_PASS`:** `17` Dev-frozen edge-PMI rules cut Validation `ΔI_edge` by **`43.21%`** (`p = 0.005`), while splitting `qo-` worsened it `-102.55%`; `0/22` V/C polarity cells and `0/11` `R1_free` cells produced lexical decipherment | [V12.0 Report](docs/en/v12-0-resegment-polarity.md) |
| **V12.1** | Contextual word-boundary arbiter: **Live BECDA** vs. Open Reference (`Exp15`, `v12.1.0` PASS WITH NOTES) | Both engines proved Voynich spaces are distinct from random mid-word cuts (`T1`, `~96%` `SEPARATE`); `OpenContextualArbiter` `PARTIAL_CONTEXTUAL_PASS` (`-52.3%..-56.4%`); **Live BECDA** (`100%` Record–Replay) reached **`-62.77%`** `ΔI_edge` at `B_full` and **`3.58x`** diagnostic native-route (`known_pattern`, `96.47%` abstention) selectivity | [V12.1 Report](docs/en/v12-1-becda-boundary-arbiter.md) |
| **V12.2** | Length–entropy contradiction, matched-K affix signal & repetition suppression (`Exp16`, `v12.2.0` PASS WITH NOTES) | Frozen `BPE-14` lifted Validation `H2` to `3.095` bits while shrinking words to `3.20` units/word (vs `4.7–6.7` in 4 GREEN languages, making uniform verbose ciphers highly unlikely); Dev Hand 2 `prefix2` beat `25/25` matched-K random partitions (`5.36x` vs `4.51x`, `H12_2B_PASS`); Val repetition ratio `0.800–0.815` (`H12_2C_FAIL` vs `0.85` cutoff) | [V12.2 Report](docs/en/v12-2-structural-contradictions.md) |
| **V13.0** | Calibrated classical/medieval medical Cappelli & `scriptio continua` (`Exp17`, `v13.0.0` Claude Audit `PASS WITH NOTES`) | `PC-A` passed `4/4` (`79.0%–96.8%` acc, `23.3%–43.2%` types) & `PC-B` `3/3` (`74.5%–80.7%`) on Celsus, 14th-c. Italian, MHG, and Salernitan corpora; unseen Voynich Val collapsed `0/6` (`2.1%–8.5%` Model A confirmatory; `1.2%–6.1%` Model B exploratory) despite beating random nulls at `BH q <= 0.015` | [V13.0 Report](docs/en/v13-0-calibrated-medieval-medical.md) |
| **V14.0** | Calibrated 3-slot polyalphabetic (`Model P`) & `BPE-14` syllabary (`Model S`) (`Exp18`, `v14.0.0` Claude Audit `PASS WITH NOTES`) | Disjoint `[75%..100%]` positive controls passed `PC-P 3/4` (`99.95%–99.96%` acc, `41.8%–48.1%` types) & `PC-S 4/4` (`99.97%–100.0%` acc, `32.2%–48.1%` types); unseen Voynich Val collapsed `0/4` calibrated medical languages (`0.77%–2.90%` Model P; `0.73%–3.97%` Model S) + `2` uncalibrated controls | [V14.0 Report](docs/en/v14-0-polyalphabetic-and-syllabary.md) |
| **V15.0** | **Official Finale:** Stateful non-linguistic / Naibbe 6-axis battery & Semitic abjad (`Exp19`, `v15.0.0` Claude Audit `PASS WITH NOTES`) | **Track 1:** Real Val `ZL3b` passed `6/6`; 5 Dev-fitted generators peaked at `5/6` (`N04_productive_stateful` failed only `raw_H2 = 2.81 > 2.35`; closed-table `N01` `4/6` `H2 = 1.55 < 1.95`; Naibbe `N03` `4/6` flat Zipf `-0.672`). **Track 2:** Biblical Hebrew (`K=22`) & Classical Arabic (`K=28`) `PC-H 2/2` at `100.0%` acc (`33.2%–38.8%` types); Voynich Val `0/4` (`1.24%–2.30%`) | [V15.0 Report](docs/en/v15-0-nonlinguistic-and-semitic.md) |

---

## Repository Layout

- `FOR_AI_AGENTS.md` — structured onboarding map for AI agents and collaborative teams.
- `src/voynich/` — modular Python research package (lossless segmentation, IVTFF/v101 parsers, HoldoutGuard, encoding catalog, optimization, blind LLaDA scorer, BECDA `/v2` client & replay ledger).
- `experiments/` — reproducible experiment runners (`exp00` through `exp19`).
- `results/` — published aggregate JSON/CSV results and BECDA run manifests (zero private data, zero files > 5 MB).
- `hypotheses/` — preregistered protocols (`H6.1`–`H15.0` + post-hoc audit amendments).
- `docs/en/`, `docs/tr/`, `docs/decisions/`, `docs/adr/` — bilingual reports and architectural decisions.
- `data/manifests/` — sanitized provenance, license manifests, and locked 52-group physical folio split (`split_locked.csv`).
- `tests/` — unit, determinism, hold-out poisoning immunity, and public hygiene test suites.

---

## Quick Verification

```bash
# Core lossless engine, hold-out guard, BECDA protocol & public hygiene
python -B -m unittest discover -s tests -p "test_v6_0_core.py" -v

# V9.0 blind LLaDA syntax statistics replay (offline, byte-identical)
python -B experiments/exp09_v9_0_llada_syntax/run.py --replay-scores results/v9_0_llada_syntax/line_scores.csv
python -B -m unittest discover -s tests -p "test_v9_0_*.py" -v
```

*(Note: Reproducing `V5.1`/`V5.2` from raw legacy archives requires private third-party dictionary mirrors kept outside Git; all `V6.2`–`V9.0` primary evaluations use open `GREEN` CC0 / CC-BY-4.0 resources and published score tables.)*

---

## License & Citation

- **Original software:** MIT License (`LICENSE`).
- **Original documentation & reports:** CC BY 4.0 (`LICENSE-DOCS`).
- **Third-party materials:** Excluded from Git; cite original sources (Beinecke MS 408, `ZL3b` CC0 transcription, NorthEuraLex v4.1, Savelyev Turkic CLDF) and `CITATION.cff`.
- **Deterministic Decision-Memory Engine:** **BECDA** (`https://becda.com`) is used via its public HTTP `/v2` contract as a deterministic, inspectable evidence-recording and abstention-capable arbiter layer (see `ADR-002` and `ADR-003`).
