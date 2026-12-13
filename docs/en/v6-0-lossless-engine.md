# V6.0 · WP-6.2 — Gate 2.1 fixes, clean A–Z lexicon and the lossless experiment

Status: exploratory finding. Branch `v6.0-lossless-engine-and-becda`, after Gate 2.1 (`PASS WITH NOTES`, 05fc535). Merge to `main` and the `v6.0.0` tag wait for the Gate 2.2 independent review.

Code: [clean_az.py](../../src/voynich/lexicon/clean_az.py) · [match.py](../../src/voynich/lexicon/match.py) · [ledger.py](../../src/voynich/evaluation/ledger.py) · [becda.py](../../src/voynich/evaluation/becda.py) · [run.py](../../experiments/exp03_v6_0_lossless/run.py) · [tests](../../tests/test_v6_0_lexicon_and_exp.py)  
Results: [lexicon_profile.json](../../results/v6_0_lossless/lexicon_profile.json) · [metrics.json](../../results/v6_0_lossless/metrics.json) · four ledger manifests in `results/v6_0_lossless/`

## 1. Gate 2.1 notes closed

| Item | Change |
|---|---|
| P1-1 ledger overwrite | `EvidenceLedger` opens with mode `"x"`. An existing ledger or a stale manifest stops the run. The runner deletes old ledgers only with the explicit `--replace` flag. |
| P1-2 partial runs | `EvidenceLedger` and `RecordingEngine` are context managers. On an exception the file handle is closed, an `abort` entry (error type and message) is added, and the manifest says `status: "aborted"`. `verify`, `ReplayEngine` and `replay_metrics` refuse an aborted ledger, unless `allow_partial=True`. A failing engine call is written as an `error` entry before it is raised again; replay raises `RecordedFailure` at the same call. |
| P1-3 service-internal name | The BECDA environment-flag name is removed from the code, the tests and the ADR. The adapter takes a neutral `semantic_env: str \| None = None`. The manifest records `semantic_flag_checked`, `semantic_expected` and `neural_allowed`. `neural_allowed` is `true` when `allow_semantic=True`; there is no fixed `neural=False` claim. |
| P2 `ReplayEngine.learn` | It takes `date` as in the `DecisionEngine` protocol; a different date raises `ReplayMismatch`. `RecordingEngine.learn` also takes `date` and refuses a value that differs from the run constant. |
| P2 abstentions | `rule_human_review` and `rule_reject` join `ask_human` and `no_suggestion` as explicit abstentions. They are never scored. |
| P2 hygiene test | `test_public_tree` refuses local profile, home and `workspace/...` paths and literal secrets. Project-private terms are not listed in the public test; an optional untracked file named by `VOYNICH_PRIVATE_TERMS` adds them. |
| P2 ADR-002 | The `ardic-original` smoke figure is corrected: 1,519 `UNMAPPED` characters (2 occurrences of `d` have no value in that profile), against 1,517 in the other three profiles. |
| P2 status and paths | AGENTS.md shows `v5.3.0 / V6.0`. Public documents no longer give local `workspace/...` paths; they name the local DR-001/DR-002 documents. |

The flag name stays in the history of commit 05fc535 on this branch. It is not on `main`. Removing it from history would need a history rewrite, which is not part of this package.

### Gate 2.2 fixes

- The public hygiene test no longer carries any project-private term.
- A `semantic_env` flag that is not set is refused; `semantic_flag_checked` is true only for a flag set to `0`.
- Live BECDA runs have run-specific tenants. The offline ledgers are byte-identical to before.
- The control comparison is restated below as a single rotation sample.

## 2. Clean A–Z historical Old Turkic lexicon

The V5.2 independent layer was 79.38 % A/E/É (1,132 of 1,426 keys). The runner recomputes this figure from the V5.2 audit. There were three causes. Dirim's thesis covers only Clauson's A/E/É section. The legacy Clauson regex lost most other heads. And V5.2 kept only keys already inside the V5 dictionary.

WP-6.2 builds a new layer from the raw sources. It does not use the legacy regex or its derived files (`old_turkic_clean*.json`, `old_turkic_merged.json`).

- **Clauson EDT (`clauson_edt.csv`).** A candidate is a line that holds one headword form and is directly followed by an English gloss in parentheses, or that directly follows an etymology marker line (`D`, `VU`, `PU`, `S`, `F` …). The line before decides whether the form is a head. Rejected: cross-references and prose (4,876), forms inside an open quotation (803), unmarked ASCII forms after prose (765, the English-word risk), reconstructed `*` forms (272), century numerals such as `xııı` (56), and the three front-matter pages. Accepted: 8,921 lines, 9,031 forms (slash variants split), 7,055 keys. On these forms the legacy regex gave the same key 742 times, a key with leading letters cut 4,005 times, and nothing 4,284 times.
- **Starling (`starling_turkic_etymology.json`).** Only the `Old Turkic` column is used. Quoted glosses, source tags, notes and sense numbers are removed. Comma lists are split into variants with the origin kept. Slash alternations (8) and multi-word pieces (32) are rejected. 1,031 rows → 1,201 forms, 1,074 keys. 494 of the 530 rows that V5.2 set aside as multi-form now give at least one form.
- **Dirim (`330933_entries.json` and its second export).** `ya da` alternates are kept as variants, stray parentheses are removed and comma variants are split. Keys with an internal space, no letters, characters outside the alphabet, or an initial outside A/E/É (the thesis scope) are rejected. Dirim writes Clauson's front `g` as `ġ` (102 of 114 `ġ` keys match a Clauson `g` head, 5 match `ğ`), so `ġ → g` is a Dirim-only rule. Dirim and Clauson are one family: a shared key is **one** entry with two sources. 1,102 Dirim keys, 855 shared with Clauson, 247 new.
- **ATA (`ATA_SPECIFIC_WORDS`, 33 words)** stays in the separate `ata_hypothesis_manual` layer. It is not in the clean lexicon and is not used for matching (Rule 5). 23 of its words also occur as independent keys.

Normalization to one comparison key (declared in the profile): homonym numbers, `:` length marks and hyphens are removed; `č→ç, š→ş, ɣ→ğ, ɨ/ï/ĭ→ı, é/ä/ə→e, ḏ→d, q→k, ñ→n` and others are merged; Starling `j→y`; Dirim `ġ→g`.

**Profile** (7,638 keys; the lexicon itself stays local because all sources are YELLOW):

| | |
|---|---|
| A/E share | **16.95 %** (1,295 keys); V5.2: 79.38 % |
| Initial A–Z (folded) | K 1,339 · S 881 · Y 842 · A 792 · T 772 · B 758 · E 503 · O 467 · U 412 · C 367 · I 296 · M 79 · D 29 · G 27 · N 20 · X 15 · L 13 · P 10 · V 5 · Z 4 · H 2 · R 2 · W 2 · J 1 |
| Key length | 1: 13 · 2: 146 · 3: 636 · 4: 1,189 · 5: 2,496 · 6: 1,597 · 7: 726 · 8: 622 · 9: 140 · 10: 39 · 11+: 34 |
| Origin | Clauson only 5,581 · Clauson+Dirim 751 · Clauson+Starling 619 · all three 104 · Dirim only 232 · Dirim+Starling 15 · Starling only 336 |
| Family | Clauson family 6,564 · both families 738 · Starling only 336 |

Vowel-initial keys are 32 % of the lexicon (A, E, I, O, U, including ı, ö, ü). This fits Clauson's order, which puts vowel-initial words first. The low counts of D, G, L, R and similar initials agree with Old Turkic phonotactics. The profile file holds counts and hashes only: no forms and no glosses.

## 3. Lossless experiment

**Scope.** 2,838 Development and 686 Validation records (31 + 10 groups), 30,211 tokens and 130,684 glyphs. The 962 Prospective Hold-out records are dropped by split status before tokenization. Every engine call passes the `HoldoutGuard` again, and every ledger records `holdout_access: []`.

**Matching.** Each token is segmented without loss under each profile. Each of its first 64 candidate paths (the same budget for every profile, in declared option order) is read until the first `UNMAPPED` element, because an unmapped glyph has no sound. The longest lexicon key that starts that prefix is the root. The token's outcome is its longest root (bins `r0` … `r5+`). Every token is counted, with or without a root. The table also shows budget-capped tokens and the share of matched paths, which describe search freedom.

**Recorded decisions.** For each profile there is one tenant (`vy6-<profile>-wp62-null`) and one ledger. Learn on Development; predict on Validation. Fields: layer (P/L/U), first and last glyph, glyph count. Code: the root bin. The NullReferenceEngine and the default run need no external service. After recording, `ReplayEngine` replays every ledger, and decisions and metrics must be identical. A second run in a scratch folder must give byte-identical ledgers. Both checks passed. The ledger SHA-256 values are in `metrics.json` and in the manifests.

### Results (Development + Validation, all layers)

| Profile | Paths | Capped | Any root | Root ≥3 | Short-root share | Mean root letters | Root ≥3 from a word option |
|---|---:|---:|---:|---:|---:|---:|---:|
| v5-legacy | 334,191 | 365 | 69.85 % | **10.01 %** | 85.67 % | 1.270 | 0 |
| ardic-original | 269,518 | 226 | 70.11 % | 30.10 % | 57.07 % | 1.491 | 7,066 of 9,093 |
| neutral-identity | 30,211 | 0 | 0 % | 0 % | — | 0 | 0 |
| control-rotated | 292,825 | 233 | 70.70 % | **22.25 %** | 68.52 % | 1.595 | 0 |

Undeclared character loss: 0. Empty sequences: 0, for every profile, split and layer. `UNMAPPED` characters: 42,697 (42,968 in `ardic-original`).

| Root ≥3 by layer | P (running text, 26,648) | L (labels, 394) | U (other layouts, 3,169) |
|---|---:|---:|---:|
| v5-legacy | 10.23 % | 11.42 % | 7.92 % |
| ardic-original | 31.13 % | 16.24 % | 23.13 % |
| control-rotated | 23.55 % | 15.48 % | 12.21 % |

Development and Validation agree in direction. For v5-legacy the root ≥3 rate is 9.51 % vs 11.95 %; for control-rotated it is 22.60 % vs 20.90 %.

**Ledger decisions (6,123 Validation tokens, NullReferenceEngine).** Abstention / accuracy on scored records: v5-legacy 56.15 % / 96.91 % · ardic-original 46.02 % / 98.18 % · control-rotated 38.89 % / 96.15 % · neutral-identity 12.71 % / 100 %. The neutral profile is trivially predictable (every bin is `r0`). These numbers test the record–replay machinery; they are not evidence for a reading.

### Interpretation

1. **This experiment gives no evidence for the inherited V5 mapping.** `control-rotated` puts the same option sets on different signs. It reaches a root of 3 or more letters in 22.25 % of tokens; `v5-legacy` reaches one in 10.01 %. Do not read this as a measured gap between V5 and chance. `control-rotated` is **one** rotation sample: it is the upper end of the 14 possible rotations (about 4 % to 22 %, checked at Gate 2.2 and not stored as a result), not a summary of their distribution. It is also not fully budget-matched: 292,825 paths against 334,191 for `v5-legacy`. A full test of V5 (10.01 %) against the distribution of random assignments is left to V6.1. 85.67 % of v5-legacy roots are 1–2 letters long. The broad match rate (about 70 % for all phonetic profiles) shows only that short Turkic roots are easy to hit. The negative result for V5 is kept (Rule 8).
2. **The `ardic-original` lead is a construction effect.** Its signs `1`, `2` and `7` map to whole words (`bar/var`, `eki`, `yedi/yeti`). 7,066 of its 9,093 long-root tokens (77.7 %) begin with such an option. The lead over `control-rotated` is therefore not independent evidence.
3. **Labels (L)** are short and few (394 tokens). Their high any-root rate (≈ 86–88 %) comes from short roots.

### Limits

- Exploratory. No hold-out access, no significance test and no reading claim.
- The match uses prefix roots without morphology. Suffix analysis and a shuffled-lexicon control come later.
- Clauson heads come from an OCR web text. The structural rules reduce English and prose noise but do not remove it. The profile reports every rejection class.
- The raw-code bridge of the source drawing is still unverified (ADR-002).
- The live BECDA run has not been done. It is ready as one command (below).

## 4. Reproduce

```sh
python -B experiments/exp03_v6_0_lossless/run.py --replace
python -B experiments/exp03_v6_0_lossless/run.py --engine becda --becda-url http://127.0.0.1:8085 --replace
python -B -m pytest -q tests
```

The default run needs only the private archive. It does not need BECDA or a network. A BECDA run writes `ledger_becda_*.jsonl` and `metrics_becda.json`. It reads the API key from the variable named by `--becda-key-env` (default `BECDA_API_KEY`). `--semantic-env NAME` makes the adapter check a local flag, which must be set to `0`. Each live run uses new tenants (a random run id, or `--run-id ID`; a reused id reuses engine memory). Ledgers (`*.jsonl`) and the lexicon (`data/dictionaries/clean_az_v6.json`) stay local because they come from YELLOW sources (ADR-002). Their manifests, hashes and aggregate metrics are public.

## 5. Acceptance (Gate 2.2)

- [x] P1-1, P1-2, P1-3 and all P2 items closed, with tests.
- [x] A/E share 79.38 % → 16.95 %, documented with the full A–Z profile.
- [x] 0 Prospective Hold-out accesses, 0 undeclared character losses, 0 private paths or copyrighted definitions in Git, 0 files over 5 MB in the public tree.
- [x] Record–Replay passed for all four ledgers; byte-identical rerun; full test suite passed.
