# V6.2 · Cross-language comparison (Research C)

**No language met the [preregistered](../../hypotheses/H6.2-cross-language.md) criterion. H0 is retained.**
Under the same lossless glyph representation, the same 64-path search and
10,000 random alphabets, the Voynich Development and Validation texts reached
the 3+ letter roots of no control language significantly more often than
those of the other languages in the same panel. Turkish, Old Turkic and Cuman
were not preferred under any profile. The result says nothing about the
meaning or the language of the text.

Preregistration `e062abf` · base `v6.1.0` (`7fbbc65`) · Gate 2.4 awaits independent review.
[Summary and tests](../../results/v6_2_cross_language/summary.json) · [Comparison table](../../results/v6_2_cross_language/language_comparison.csv) · [Lexicon profiles](../../results/v6_2_cross_language/lexicon_profiles.json) · [Türkçe](../tr/v6-2-cross-language.md)

## Lexicons and budget

- GREEN, CC-BY-4.0 CLDF releases, pinned by SHA-256 in
  [green_lexicons.json](../../data/manifests/green_lexicons.json):
  NorthEuraLex v4.1 (Dellert et al. 2020) and savelyevturkic v2.1
  (Savelyev & Robbeets 2020). Raw releases stay in a local cache; the
  balanced panels are [public](../../data/lexicons/green_v6_2.json) with
  attribution.
- One IPA table maps the CLDF `Segments` of every language to the alphabet
  that the profiles reach. Length and secondary articulation marks drop.
  All segments of the 11 languages are declared.
- **Panel A (primary):** 11 lexicons on 175 shared Concepticon concepts, one
  key per concept, then the same number of keys per key length: K = 71.
  Turkish, Finnish, Hungarian, Khalkha Mongolian, Latin, Italian, German,
  Western Farsi and Standard Arabic (NorthEuraLex), Old Turkic and Cuman
  (Savelyev).
- **Panel B (secondary):** the nine NorthEuraLex languages, 954 concepts, K = 482.
- **OT-v6:** the V6.0 clean A–Z Old Turkic lexicon (7,638 keys, YELLOW,
  local), subsampled to the length targets of each panel. Labelled apart.

## Observations

x is the share of tokens that reach a root of at least three letters, y the
share of distinct word types that do (percent). Development has 24,088 tokens
and 8,390 types, Validation 6,123 tokens and 3,208 types.

### Panel A

| Lexicon | v5-legacy Dev x / y | ardic-original Dev x / y | ardic-no-whole-words Dev x / y | v5-legacy Val x / y | ardic-original Val x / y | ardic-no-whole-words Val x / y |
|---|---:|---:|---:|---:|---:|---:|
| Turkish | 0.09 / 0.20 | 0.00 / 0.01 | 0.00 / 0.01 | 0.16 / 0.25 | 0.02 / 0.03 | 0.02 / 0.03 |
| Finnish | 0.06 / 0.06 | 0.03 / 0.02 | 0.03 / 0.02 | 0.03 / 0.06 | 0.03 / 0.06 | 0.03 / 0.06 |
| Hungarian | 2.75 / 0.58 | 2.75 / 0.58 | 2.75 / 0.57 | 3.77 / 0.62 | 3.74 / 0.56 | 3.76 / 0.59 |
| Khalkha Mongolian | 0.01 / 0.02 | 0.00 / 0.00 | 0.00 / 0.00 | 0.02 / 0.03 | 0.02 / 0.03 | 0.02 / 0.03 |
| Latin | 0.47 / 0.80 | 0.00 / 0.01 | 0.00 / 0.01 | 0.46 / 0.69 | 0.00 / 0.00 | 0.00 / 0.00 |
| Italian | 0.10 / 0.17 | 0.01 / 0.01 | 0.01 / 0.01 | 0.28 / 0.41 | 0.05 / 0.09 | 0.05 / 0.09 |
| German | 0.03 / 0.07 | 0.67 / 0.94 | 0.00 / 0.00 | 0.03 / 0.06 | 0.75 / 0.75 | 0.00 / 0.00 |
| Western Farsi | 0.55 / 0.10 | 0.61 / 0.11 | 0.55 / 0.10 | 0.42 / 0.16 | 0.46 / 0.22 | 0.42 / 0.16 |
| Standard Arabic | 0.00 / 0.00 | 0.00 / 0.01 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| Old Turkic (Clauson 1972) | 0.01 / 0.02 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| Cuman (Codex Cumanicus) | 0.03 / 0.07 | 15.46 / 13.21 | 0.01 / 0.04 | 0.08 / 0.16 | 18.13 / 15.74 | 0.07 / 0.12 |
| Old Turkic V6.0 clean A-Z, subsampled | 0.10 / 0.11 | 0.00 / 0.00 | 0.00 / 0.00 | 0.24 / 0.12 | 0.00 / 0.00 | 0.00 / 0.00 |

### Panel B

| Lexicon | v5-legacy Dev x / y | ardic-original Dev x / y | ardic-no-whole-words Dev x / y | v5-legacy Val x / y | ardic-original Val x / y | ardic-no-whole-words Val x / y |
|---|---:|---:|---:|---:|---:|---:|
| Turkish | 1.34 / 0.79 | 0.66 / 0.30 | 0.63 / 0.20 | 1.58 / 1.31 | 0.65 / 0.47 | 0.62 / 0.41 |
| Finnish | 0.98 / 0.58 | 0.81 / 1.01 | 0.36 / 0.32 | 1.57 / 0.84 | 0.93 / 1.06 | 0.54 / 0.47 |
| Hungarian | 0.20 / 0.41 | 15.70 / 13.68 | 0.07 / 0.12 | 0.26 / 0.47 | 18.28 / 15.99 | 0.11 / 0.19 |
| Khalkha Mongolian | 0.00 / 0.01 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| Latin | 0.59 / 0.57 | 0.02 / 0.06 | 0.00 / 0.01 | 0.75 / 0.72 | 0.03 / 0.06 | 0.02 / 0.03 |
| Italian | 3.48 / 1.86 | 3.47 / 2.37 | 2.76 / 1.38 | 4.93 / 2.90 | 4.28 / 3.09 | 3.64 / 2.15 |
| German | 0.67 / 0.43 | 1.11 / 0.70 | 0.32 / 0.07 | 0.46 / 0.47 | 0.88 / 0.75 | 0.18 / 0.12 |
| Western Farsi | 0.82 / 0.37 | 0.83 / 0.30 | 0.74 / 0.21 | 0.59 / 0.41 | 0.59 / 0.41 | 0.56 / 0.34 |
| Standard Arabic | 0.54 / 0.10 | 0.55 / 0.11 | 0.54 / 0.10 | 0.41 / 0.12 | 0.41 / 0.12 | 0.41 / 0.12 |
| Old Turkic V6.0 clean A-Z, subsampled | 0.84 / 0.37 | 1.24 / 1.16 | 0.74 / 0.26 | 0.80 / 0.47 | 1.14 / 1.00 | 0.67 / 0.28 |

## Tests and decision

The specificity of a lexicon is its rate minus the mean rate of the other
members of its panel. The null comes from control A of H6.1: the ordered
sound bundles of the profile are permuted within each arity class. Each draw
is shared by both splits, both panels and all lexicons, so the null of the
difference is paired. N = 10,000, p = (k+1)/10,001, ties count in k. The
primary family has 66 tests per split (3 profiles × 11 lexicons × x, y).
Bonferroni needs k ≤ 6.

- **Primary:** no test passed BH or Bonferroni. The smallest p was
  Hungarian under `v5-legacy`, token rate: k = 15 in Development
  (p = 0.0016, q = Bonferroni = 0.106) and k = 14 in Validation
  (p = 0.0015, q = Bonferroni = 0.099). Its type rate did not differ
  (k = 467 and 497).
- **Turkic members:** Turkish ranked 5th of 11 under `v5-legacy` and 6th–7th
  under the Ardıç profiles. Old Turkic reached 0.00–0.01 % of tokens.
  Cuman reached 15.46 % (Development) and 18.13 % (Validation) under
  `ardic-original`, but random alphabets gave it a mean specificity of
  7.93 and 9.12 points as well (k = 2,865 and 2,820). With 1, 2 and 7
  `UNMAPPED`, Cuman fell to 0.01 % and 0.07 %.
- **Secondary:** in Panel B, Italian under `v5-legacy` passed specificity
  in Validation for x only (k = 4, Bonferroni 0.027) and absolute x in both
  splits (k = 7 and 5). Its type rate and Development specificity failed.
  Hungarian rose to 15.70 % and 18.28 % under `ardic-original` and fell to
  0.07 % and 0.11 % without the embedded words. OT-v6 passed nothing.
  A secondary result cannot rescue the primary failure.
- H/S gives the same p values as x, because control A keeps every path
  budget. The comparison CSV reports H/S, ranks, k, p, q and Bonferroni for
  every test.

The embedded-word options of `ardic-original` move matches between lexicons
(Cuman, Hungarian, German). The random alphabets move the same bundles too,
so this is a property of the option sets, not of one assignment.

## Scope, reproduction and limitations

[Runner](../../experiments/exp05_v6_2_cross_language/run.py) · [Scorer](../../experiments/exp05_v6_2_cross_language/scoring.py) · [Lexicon layer](../../src/voynich/lexicon/multilingual.py) · [Fetch](../../scripts/fetch_green_lexicons.py) · [Tests](../../tests/test_v6_2_cross_language.py)

- Every transcription read passes `HoldoutGuard.permitted_lines`. Closed
  bodies of 11 groups (962 records) are never decoded; hold-out access is
  zero. Exp03 now reads the same way (V6.1 P1-3). A test with invalid bytes
  in a closed record is permanent. A one-time equivalence check of the new
  Exp03 reader against the old one decoded closed bodies in memory once, as
  the old Exp03 did on each run; none were tokenized, scored or shown.
- The new scorer equals the Exp04 reference scorer for every profile,
  split, lexicon and type before simulation. The 10,000 draws are published
  as aggregate counts (`null_draws.csv.gz`); the tests recompute every p,
  q and decision from them. Runs with 24 and 12 workers gave byte-identical
  outputs and ledgers.
- BECDA readiness: one tenant and one Evidence Ledger per Panel A lexicon
  (`v5-legacy`, learn Development root bins, predict Validation), recorded,
  replayed and verified with the offline `NullReferenceEngine`. The ledgers
  stay local (YELLOW transcription); their 12 manifests are public.
  `--engine becda --becda-url http://127.0.0.1:8085` repeats them live.
- Limitations declared before the run: NorthEuraLex verbs are citation forms,
  Savelyev forms are stems; Panel A is small (K = 71); IPA forms are modern or
  reconstructed; the profiles were built for Turkish, and control A keeps
  their sound inventory; Validation has historical exposure.

```sh
python -B scripts/fetch_green_lexicons.py
python -B experiments/exp05_v6_2_cross_language/run.py
python -B -m pytest -q tests
```
