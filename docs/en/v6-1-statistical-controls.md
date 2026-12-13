# V6.1 · Three statistical controls

**None of the three profiles met the [preregistered](../../hypotheses/H6.1-null-controls.md) criterion.**
In both splits all three exceeded the control that shuffles slots within
equal-length words. None significantly outperformed random alphabets with
the same number of options per glyph. Dependencies between glyphs affect
matching. The results establish neither the proposed sound values nor the
language of the text.

Preregistration `d949ae4` · base `v6.0.0` (`3845081`) · Gate 2.3 awaits independent review.
[Summary and tests](../../results/v6_1_controls/summary.json) · [Raw scores](../../results/v6_1_controls/runs.csv) · [Türkçe](../tr/v6-1-statistical-controls.md)

## Observations

V5 denotes `v5-legacy` and Original denotes `ardic-original`.
In `ardic-no-whole-words`, glyphs 1, 2 and 7 remain in place as
`UNMAPPED`. This changes both the embedded words and the phonetic paths
through those positions. Of the original 1,980 Validation tokens with a
long root, only 395 remain. The difference cannot be interpreted as a count
of false hits caused solely by embedded words.

H counts tokens reaching a root of at least three letters, T counts all
tokens and S sums the paths searched. H/S expressed as a percentage gives
successful tokens per 100 searched paths. Each token contributes at most
once to H. Layer columns divide long hits by tokens within running text
(P), labels (L) or other layouts (U).

### Development

| Profile | Tokens | 3+ hits | H/T (%) | H/S (%) | Any root (%) | P 3+ (%) | L 3+ (%) | U 3+ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V5 | 24088 | 2291 | 9.51 | 0.964 | 68.26 | 9.56 | 11.71 | 8.80 |
| Original | 24088 | 7113 | 29.53 | 3.668 | 68.53 | 30.46 | 15.05 | 22.70 |
| 1/2/7 off | 24088 | 1281 | 5.32 | 0.863 | 45.24 | 5.29 | 8.36 | 5.16 |

### Validation

| Profile | Tokens | 3+ hits | H/T (%) | H/S (%) | Any root (%) | P 3+ (%) | L 3+ (%) | U 3+ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V5 | 6123 | 732 | 11.95 | 1.028 | 76.09 | 13.04 | 10.53 | 5.57 |
| Original | 6123 | 1980 | 32.34 | 3.375 | 76.34 | 33.91 | 20.00 | 24.27 |
| 1/2/7 off | 6123 | 395 | 6.45 | 0.875 | 51.30 | 7.12 | 6.32 | 2.44 |

P/L/U counts are 21,481 / 299 / 2,308 in Development and 5,167 / 95 / 861
in Validation. With 1/2/7 off, Validation labels produce only six long
hits. One additional hit changes the rate by about 1.05 percentage points.

## Controls and decision

- **A** Randomly reassign ordered bundles within each option-count class.
  Singleton classes stay fixed. Both T and S are constant, giving identical
  p values for the two statistics. Of 500 assignments, 309 in Development
  and 315 in Validation reached or exceeded the V5 rate.
- **B** Shuffle each glyph column independently among equal-length words
  within split and layer. Slot frequencies are exact. Adjacencies may change.
- **C** Fit a second-order character chain within each split and layer using
  two start markers and one end marker. Sample using the last two glyphs
  and the probability of ending at the required length. Lengths are exact.
  Realized bigram and trigram counts fluctuate. The model is fitted on the
  same data, so its p values are approximate model-based comparisons.

Each control has 500 draws. The primary family contains 18 tests per split.
One-sided p = (k+1)/501 counts ties in k. A profile must exceed each of the
three null means on both metrics in both splits with Benjamini–Hochberg q
and Bonferroni p both at most 0.05. With 500 draws only k=0 can pass the
primary Bonferroni threshold. P, L and U each have separate secondary families
of 18 tests per split. Any-root rates have separate families of nine per
split and layer, including all layers. There is no global FDR guarantee
across families. Dependence limits interpretation of BH.

Means below refer to the control draws. The last three columns give H/T
first and H/S second. Comparisons used unrounded ratios.

### Development

| Profile | Control | Mean H/T (%) | Mean H/S (%) | p | BH q | Bonferroni p |
|---|---|---:|---:|---:|---:|---:|
| V5 | A | 11.09 | 1.124 | 0.6188 / 0.6188 | 0.6188 / 0.6188 | 1.0000 / 1.0000 |
| V5 | B | 7.72 | 0.734 | 0.0020 / 0.0020 | 0.0036 / 0.0036 | 0.0359 / 0.0359 |
| V5 | C | 8.85 | 0.897 | 0.0020 / 0.0020 | 0.0036 / 0.0036 | 0.0359 / 0.0359 |
| Original | A | 24.09 | 2.993 | 0.2954 / 0.2954 | 0.3323 / 0.3323 | 1.0000 / 1.0000 |
| Original | B | 26.62 | 2.936 | 0.0020 / 0.0020 | 0.0036 / 0.0036 | 0.0359 / 0.0359 |
| Original | C | 28.73 | 3.581 | 0.0080 / 0.0100 | 0.0131 / 0.0150 | 0.1437 / 0.1796 |
| 1/2/7 off | A | 3.31 | 0.537 | 0.2076 / 0.2076 | 0.2669 / 0.2669 | 1.0000 / 1.0000 |
| 1/2/7 off | B | 1.87 | 0.268 | 0.0020 / 0.0020 | 0.0036 / 0.0036 | 0.0359 / 0.0359 |
| 1/2/7 off | C | 4.64 | 0.761 | 0.0020 / 0.0020 | 0.0036 / 0.0036 | 0.0359 / 0.0359 |

### Validation

| Profile | Control | Mean H/T (%) | Mean H/S (%) | p | BH q | Bonferroni p |
|---|---|---:|---:|---:|---:|---:|
| V5 | A | 14.11 | 1.214 | 0.6307 / 0.6307 | 0.6307 / 0.6307 | 1.0000 / 1.0000 |
| V5 | B | 9.09 | 0.743 | 0.0020 / 0.0020 | 0.0051 / 0.0051 | 0.0359 / 0.0359 |
| V5 | C | 11.24 | 0.974 | 0.0379 / 0.0619 | 0.0758 / 0.1114 | 0.6826 / 1.0000 |
| Original | A | 26.27 | 2.742 | 0.3034 / 0.3034 | 0.3413 / 0.3413 | 1.0000 / 1.0000 |
| Original | B | 28.88 | 2.691 | 0.0020 / 0.0020 | 0.0051 / 0.0051 | 0.0359 / 0.0359 |
| Original | C | 31.67 | 3.330 | 0.1078 / 0.2355 | 0.1764 / 0.3028 | 1.0000 / 1.0000 |
| 1/2/7 off | A | 4.02 | 0.545 | 0.2355 / 0.2355 | 0.3028 / 0.3028 | 1.0000 / 1.0000 |
| 1/2/7 off | B | 2.56 | 0.304 | 0.0020 / 0.0020 | 0.0051 / 0.0051 | 0.0359 / 0.0359 |
| 1/2/7 off | C | 5.71 | 0.782 | 0.0020 / 0.0080 | 0.0051 / 0.0180 | 0.0359 / 0.1437 |

**Under C**, the profile with 1/2/7 off passed both metrics in Development.
In Validation H/T passed, but three draws reached or exceeded the observed
H/S (q=0.0180, Bonferroni p=0.1437). The choice of denominator affects the
decision. The summary includes k, SD, z and Cliff's delta for the observation
against 500 draws. These do not estimate uncertainty across manuscript groups.

## Scope and reproduction

[Runner](../../experiments/exp04_v6_1_controls/run.py) · [Generators](../../src/voynich/statistics/null_models.py) · [Adjustments](../../src/voynich/statistics/corrections.py) · [Tests](../../tests/test_v6_1_controls.py)

- Development covers 31 groups and 2,838 records, Validation 10 groups and
  686 records. The entire source file is read as bytes for integrity and
  page routing. HoldoutGuard excludes the 962 bodies of 11 closed groups
  before decoding. Zero overrides, analysis or training on closed text.
  Validation has historical exposure.
- The clean V6.0 A–Z lexicon has 7,638 keys without adding ATA_SPECIFIC_WORDS.
  Search up to 64 ordered paths per token and take the longest dictionary
  prefix before the first unmapped sign. Repeated paths count toward the
  budget. No morphology, semantic validation, BECDA or LLM scoring.
- Observations use the V6.0 engine directly. Draws cache root checks on
  repeated prefixes while retaining path multiplicity. Both calculations
  agreed in all 18 observed profile × split × layer cells.
- CPython 3.12, standard library, seed `20261214`. Requires the private archive.
  If the local dictionary is absent it is rebuilt in memory from dictionary
  inputs alone. A assignments are shared across splits, B/C texts across
  profiles. The 1,500 draws yield 36,000 aggregate rows. Two full runs with
  10 and 7 workers produced byte-identical CSV and JSON. Restricted data stay local.

```sh
python -B experiments/exp04_v6_1_controls/run.py
python -B -m pytest -q tests
```

V6.0 maintenance counts failed calls separately on replay, without inferring
prediction counts for unknown batch sizes. Exp03 checks for existing ledgers
and manifests before writing the dictionary or profile. The V5.2 regression
scanner receives a filtered copy of only three Development pages. Point
`VOYNICH_PRIVATE_TERMS` to the local list for the private-term check.
