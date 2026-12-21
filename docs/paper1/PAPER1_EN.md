# Preregistered, Leakage-Free Structural and Cross-Linguistic Constraints on the Voynich Manuscript (Beinecke MS 408)

**Version:** Paper I Final Synthesis (Consolidating All 19 Audited Releases `v5.1.0` – `v15.0.0`, `Exp00` – `Exp19`)  
**Repository:** `https://github.com/aregt/voynich-open-research`  
**Living Paleographic Companion:** `https://aregt.github.io/voynich-living-studio/`  
**Date:** December 21, 2026  

---

## Abstract

Claimed decipherments of the 15th-century Voynich Manuscript (Beinecke MS 408) routinely collapse when subjected to lossless transcription accounting, balanced multi-language controls, calibrated positive-control benchmarks, and out-of-sample evaluation. We report a complete 19-release (`v5.1.0`–`v15.0.0`), strictly preregistered, byte-reproducible computational investigation governed by a locked 52-group physical folio split (`31` Development, `10` Validation, and `11` sealed Prospective Hold-out groups — `1,126` `ZL3b` / `962` `v101` loci plus `f116v`, kept permanently at **zero decoded accesses** as a scientific bequest for future researchers), two-stage byte-level parsing isolation, cross-family independent audits, and a deterministic selective-abstention decision-memory arbiter (**BECDA**, HTTP `/v2` with Record–Replay ledgers).

Our results establish two complementary bodies of evidence:
1. **Rigorous Falsification of Common Decipherment & Generation Families (`H0` retained across all reading claims):** Forensic auditing (`V5.1`–`V5.3`) exposed silent character loss collapsing `74.42%` of unique forms and manual-lexicon artifacts inflating hit rates to `48.74%`. Across budget-matched 11-language dictionary trials (`V6.2`), 14 single-stage (`V8.0`) and 2-stage compound (`V8.2`) historical encodings, scribal right-margin suspension (`V8.3`), 15th-century Milanese `VC`+nomenclator ciphers and Cappelli tachygraphy (`V11.1`), blind `LLaDA2.1-mini` bidirectional masked-LM syntax scoring (`V9.0`, where a shuffled-Voynich null mapping beat all four real-language mappings `31/40`), V/C polarity-constrained resegmented alignment across 7 languages (`V12.0`), and an exploratory 16-language beyond-1-to-1 battery (abjad, BPE compression, template alignment, CV/VC syllables with real-cipher positive controls recovering `20%–29%` of types vs. `1%–2%` on Voynich), **no historical language or readable decipherment survived controls**. Simultaneously, non-linguistic generators (`Timm–Schinner` self-citation `0/4`; `Cardan` grille `G02`/`S03`) collapsed completely (`ΔI_edge ≈ -0.004` bits, `p ≈ 0.995`) against Voynich's cross-word edge coupling (`+0.1887` bits Dev / `+0.1511` bits Val, `p = 0.005`), and uniform verbose encoding (`1` letter `→ 2–3` glyphs) failed to match Voynich's low `H2` and short word length simultaneously (`V12.2`).
2. **Confirmed Language-Neutral Structural Laws:** Strict out-of-sample `Validation` and same-scribe controls established: (i) rigid internal slot grammar (`~16%` order violations vs. `48%–49%` shuffled) and `4/4` long-range mutual information (`p_bonf = 0.020`) (`V7.0`); (ii) a true within-scribe (`$H=2`) topic shift between Biological `-edy` (`314.1‰`) and Herbal `-dy/-ky` (`165.1‰`, `p = 0.0010`), distinguishing real topic variation from scribe-confounded `-edy ↔ -eey` (`$H=2` vs. `$H=3`) (`V11.0`), with `prefix2` carrying excess topic signal beyond `25/25` matched-vocabulary random partitions (`5.36x` vs. `4.51x`, `p = 0.001`, `V12.2`); (iii) line-end `m`/`g` asymmetry is *stronger* on text-only `Recipes` (`+21.17 pp`) than on illustrated folios (`+7.92 pp`), refuting pure drawing-crowding (`V11.1`); (iv) **first confirmatory `Validation` structural pass (`S1_PASS`, `V12.0`):** `17` Development-frozen edge-PMI merge rules reduced unseen Validation `ΔI_edge` by **`43.21%`** (`p = 0.005`), while splitting `qo-` worsened it `-102.55%`; and (v) **contextual word-boundary arbitration (`V12.1`):** both an open deterministic reference (`-52.32%..-56.40%`) and **live pure-deterministic Rust BECDA** (`-62.77%` at `B_full`, `p = 0.005`, and **`3.58x`** diagnostic native-route real/shuffled selectivity at `96.47%` abstention) confirmed that Voynich spaces are distinct from random mid-word cuts (`T1`, `~96%` `SEPARATE`) yet harbor strong contextual edge coupling extending well beyond static rules.

---

## 1. Governance, Data Isolation, and Audit Discipline

- **Physical Folio Split (`data/manifests/split_locked.csv`):** All `52` physical bifolio groups are locked into `31` Development, `10` Validation (`622` `P`-layer lines, `4,705` adjacent pairs), and `11` Prospective Hold-out groups (`1,126` `ZL3b` / `962` `v101` loci, plus `f116v` excluded).
- **Two-Stage Byte-Level Isolation (`V8.2`–`V12.2`):** Stage 1 decodes *only* `Development` loci (leaving Validation, Hold-out, and `f116v` undecoded at the raw byte level) and freezes every rule table, model, and threshold with a SHA-256 digest before Stage 2 decodes `Validation`. Permanent poisoning-immunity unit tests corrupt all `1,126` Hold-out loci, `f116v`, and all `926` Validation loci during Stage 1 to prove identical frozen digests (`holdout_access = []`).
- **2-Commit Preregistration & Cross-Family Independent Audits:** Every major experiment (`V8.2`–`V12.2`) seals its hypothesis protocol in Commit 1 (verified untouched by Git blob SHA in Commit 2) and passes read-only clean-clone audits conducted by an independent AI model family (including byte-identical `PYTHONHASHSEED=11` vs. `99` LF reproduction and zero private-path/term hygiene scans).
- **Deterministic Decision-Memory Engine (BECDA):** Accessed solely via its public HTTP `/v2` contract (`allow_semantic=False`, pure deterministic Rust core, `Record–Replay` verified JSONL ledgers stored outside Git with SHA-256 digests published in `results/`). Across `V6.2`, `V7.0`, `V8.0`, `V9.0`, and `V12.1`, over **`589,000` live BECDA decision records** were executed and replay-verified with `0` errors.

---

## 2. Consolidated Quantitative Results (`V5.1` – `V15.0`)

| Release | Experiment | Core Test | Headline Audited Outcome |
|---|---|---|---|
| `v5.1.0`–`v5.3.0` | `Exp00`–`Exp02` | Forensic audit of legacy `446/915` claims | Silent loss collapsed `74.42%` of unique forms; removing 33 manual entries eliminated significance (`p = 0.327 / 0.259`) |
| `v6.0.0`–`v6.2.0` | `Exp03`–`Exp05` | Lossless engine + 1,500 controls + 11 languages | `0` undeclared loss; `0/66` primary 11-language tests passed (`H0`); live BECDA `362,532` records (`12/12` replay) |
| `v7.0.0` | `Exp06` | Language-neutral morphology (`ZL3b`, `v101`) | Rigid slot grammar (`~16%` vs `48–49%`); `4/4` long-range MI (`p_bonf = 0.020`); paragraph vs. label space split; BECDA `87.15%` acc @ `12.22%` cov (`171,347` records) |
| `v8.0.0`–`v8.1.0` | `Exp07`–`Exp08` | 14 historical encodings + unsupervised F1/F2 | Closest: `M03` (`1.894`), `M12` (`2.011`), `M05` (`2.108`), `0/56` hit `7/7` bands; `3.6M` evals/run `H0` retained in prose |
| `v8.2.0`–`v8.3.0` | `Exp10`–`Exp11` | Compound encodings vs. `Timm–Schinner`/`Cardan` + line-end suspension | Replicated `m`/`g` (`+12.44 pp`) & `n→o/qo` (`25/31`); `0` passed `4/4`; line-end suspension reproduces Axis 1 in both NL and `G02` |
| `V9.0` (`main`) | `Exp09` | Blind `LLaDA2.1-mini` PLL + BECDA arbiter | `3/3` NL sanity passed; shuffled-Voynich null (`+0.1290`, `31/40`) beat all 4 real mappings (`H0`); BECDA abstained `39/40–40/40` |
| `v11.0.0` | `Exp12` | Within-Currier-B stem–suffix shift & `$H` control | `-edy ↔ -eey` is scribe-confounded (`$H=2` vs `$H=3`; within `$H=2`, `Δ_MH = -0.0073`, `p = 0.5375`); true within-`$H=2` topic contrast is `-edy` vs `-dy/-ky` (`p = 0.0010`) |
| `v11.1.0` | `Exp13` | `DR-005` Milanese `VC`, Cappelli, illustrated control, `I_edge` | `D01` `0/4`, `D02` `1/4` (`H0`); text-only `Recipes` `m`/`g` (`+21.17 pp`) refutes drawing-crowding; real `ZL3b` `ΔI_edge = +0.1887/+0.1511` bits (`p = 0.005`) falsifies `G02`/`S03` (`-0.004`) |
| `v12.0.0` | `Exp14` | Unsupervised resegmentation + V/C polarity (7 langs) | **`S1_PASS`:** `17` Dev-frozen rules cut Val `ΔI_edge` by **`43.21%`** (`p = 0.005`); `qo-` split worsened `-102.55%`; `0/22` V/C polarity lexical signal |
| `v12.1.0` | `Exp15` | Contextual word-boundary arbiter (Live BECDA vs. Open Ref) | `T1`: `~96%` spaces distinct from random mid-word cuts; Open Ref `PARTIAL_CONTEXTUAL_PASS` (`-52.3%..-56.4%`); **Live BECDA** **`-62.77%`** (`B_full`, `p = 0.005`) & **`3.58x`** diagnostic native-route selectivity (`96.47%` abstention) |
| `v12.2.0` | `Exp16` | Length–entropy contradiction, matched-K affix signal, repetition suppression | Frozen `BPE-14` lifted Val `H2` to `3.095` bits at `3.20` units/word (`H12_2A_PARTIAL`); Dev `$H=2` `prefix2` beat `25/25` matched-K random partitions (`5.36x` vs `4.51x`, `H12_2B_PASS`); Val repetition ratio `0.800–0.815` (`H12_2C_FAIL`) |
| `v13.0.0` | `Exp17` | Calibrated Cappelli (`Model A`) & `scriptio continua` (`Model B`) over 4 historical medical corpora | `PC-A 4/4` (`79.0%–96.8%` acc, `23.3%–43.2%` types) & `PC-B 3/3` (`74.5%–80.7%`); unseen Voynich Val `0/6` (`2.1%–8.5%` Model A confirmatory; `1.2%–6.1%` Model B exploratory) despite all `6/6` beating random nulls (`BH q <= 0.015`) |
| `v14.0.0` | `Exp18` | Calibrated 3-slot polyalphabetic (`Model P`) & `BPE-14` syllabary (`Model S`) | Disjoint `[75%..100%]` `PC-P 3/4` (`99.95%–99.96%` acc, `41.8%–48.1%` types) & `PC-S 4/4` (`99.97%–100.0%` acc, `32.2%–48.1%` types); unseen Voynich Val `0/4` calibrated medical languages (`0.77%–2.90%` Model P; `0.73%–3.97%` Model S) + `2` uncalibrated controls |
| `v15.0.0` | `Exp19` | **Official Finale:** Stateful non-linguistic / Naibbe 6-axis battery & Semitic abjad | **Track 1:** Real Val `ZL3b` `6/6`; 5 Dev generators peaked at `5/6` (`N04` failed `raw_H2 = 2.81`; `N01` `4/6` `H2 = 1.55`; Naibbe `N03` `4/6` flat Zipf `-0.672`). **Track 2:** Hebrew (`K=22`) & Arabic (`K=28`) `PC-H 2/2` at `100.0%` acc (`33.2%–38.8%` types); Voynich Val `0/4` (`1.24%–2.30%`) |

---

## 3. Companion Visual-Paleographic Atlas (Living Manuscript Studio)

To bridge quantitative text analysis with physical codicology, the open bilingual showcase at `https://aregt.github.io/voynich-living-studio/` hosts **5 high-resolution Beinecke MS 408 Hand 2 (`$H=2`, Currier B, Development) folios** — Herbal-B (`f33v`, `f34r`) and Biological-B (`f75v`, `f77r`, `f81v`) — with **70 pixel-verified `observation` bounding boxes** (`verified = 0`), lossless PNG Deep Zoom pyramids, and per-crop vs. shared-form Markdown wikis. Direct inspection reveals striking micro-variation within Hand 2 itself (e.g., `f77r` exhibits `103` `-edy` + `19` `-eey` vs. only `6` `-dy/-ky`, whereas `f34r` balances `19` `-edy` vs. `20` `-dy/-ky` and `f33v` tilts `6` `-edy` vs. `21` `-dy/-ky`).

---

## 4. Constraints on Future Decipherment Proposals

Any future decipherment or generative model of the Voynich Manuscript must simultaneously satisfy **six verified constraints** without accessing our sealed 11-group Hold-out until passing `Validation`:
1. **Zero undeclared glyph loss** and calibrated **positive controls** (recovering `>= 15%` distributed real word types on enciphered natural-language benchmarks, not merely beating random-matrix nulls).
2. **Rigid internal slot grammar (`OrdViol ≈ 0.16`)** together with **non-zero long-range MI (`p_bonf = 0.020`)**.
3. **Strong cross-word edge coupling (`ΔI_edge ≈ +0.15–0.19` bits, `p = 0.005`)** that is reducible by `43%–63%` via contextual boundary merging while keeping `~96%` of spaces distinct from random mid-word cuts (`V12.0`–`V12.1`), ruling out independent grille generators (`G02`/`S03`).
4. **Right-margin line-end `m`/`g` asymmetry stronger on text-only `Recipes` than on illustrated folios** (`V11.1`).
5. **Simultaneous low `H2` (`~2.04–2.15` bits) and short word length (`~5.0` glyphs)** that compresses under 14 BPE merges to `H2 ≈ 3.09` bits at `3.20` units/word — making simple `1-to-1` substitution and uniform verbose expansion (`1 → 2–3` glyphs) highly unlikely (`V12.0`, `V12.2`).
6. **Within-scribe (`$H=2`) topic modulation** carried measurably on `prefix2` beyond matched-vocabulary compression (`V11.0`, `V12.2`).

*License: CC BY 4.0 (`LICENSE-DOCS`). Software: MIT (`LICENSE`). All 11 Prospective Hold-out groups remain sealed (`0` decoded accesses).*
