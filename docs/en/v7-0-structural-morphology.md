# V7.0 · Sign order, endings and spaces

**Gate 3.1 awaits independent review.** [H7.0](../../hypotheses/H7.0-structural-morphology.md) frozen at 30f06e8 on v6.2.0 (22647e2). [Türkçe](../tr/v7-0-structural-morphology.md)

Sign order is strongly constrained. In both Validation transcriptions, approximately 16% of unequal sign pairs ran against the best common order. Shuffling within tokens raised that share to 48–49%. Signs two, three and four positions apart remained dependent after controlling for length and position. **These results identify no language, reading or vowel harmony.**

The boundary result differs by layout. Paragraph spaces showed more branching than all three comparisons. Labels did not reproduce this pattern. Ending prediction succeeded on a small subset. In ZL3b the engine scored 747 of 6,112 eligible examples and got 651 right.

## Scope and representation

Under [ADR-001](../decisions/ADR-001-scientific-governance-and-data-splits.md), D is Development (31 groups) and V is Validation (10 groups). Validation has historical exposure. The [P1-01 entry](../../data/manifests/holdout_access_log.json) documents a single in-memory decode in V6.2. Closed bodies were never tokenized, scored or exposed for human review during that check. Scientific impact was zero.

Exp06 read page IDs from bytes and excluded the same 11 groups before decoding bodies. This blocked 962 v101 records and 1,126 ZL3b loci across 50 closed pages. The lock omits f116v; its header and only locus were excluded separately without decoding or assigning them to 116r, formally logged as a preregistration deviation from H7.0's *"Reject unknown pages"* rule in [H7.0-amendment-f116v.md](../../hypotheses/H7.0-amendment-f116v.md). Other unknown pages stop the run. Ros, 101r and 101v map to the corresponding joined lock entries. The 176 permitted pages contributed 2,838 + 686 v101 records and 3,332 + 926 ZL3b records. Both transcriptions represent the same manuscript and share evidence.

We verified René Zandbergen and Gabriel Landini’s [ZL3b](https://www.voynich.nu/data/ZL3b-n.txt) against the [publisher's CC0 statement](https://voynich.nu/roadmap.html#cop) and the [native file SHA-256](https://depot.quantumlynxresearch.com/releases/88e258d1-cccb-4ad1-ae2a-e91c3d31b9bf). Direct DNS resolution failed. The [manifest](../../data/manifests/green_transcriptions.json) records the byte-identical mirror used. The grant covers transliterations.

All permitted records round-trip to the original bytes. The analytical view preserves Exp03 tokens for v101. In ZL3b we separated annotations and layout, took the first reading at 630 alternative sites, left 631 alternatives unused and counted 2,211 uncertain spaces as boundaries. We unwrapped 329 ligatures, kept 147 numeric escapes atomic and retained 175 unreadable signs. EVA code points need not correspond one-to-one to physical glyphs. These choices can account for some differences between transcriptions. Both inherit Currier, hand and illustration from IVTFF page metadata. Each uses its own P/L locus convention. Unknowns remain in totals.

## Text profile

N counts tokens, V distinct types. Entropies are in bits. h₂_in and h₂_sp condition the next sign on the current sign within tokens and across same-line spaces respectively. The last columns give the share of the top 100 types and the fraction recurring in either of the preceding two lines of the same page and slice. Zipf slopes regress log frequency on log rank across all types.

| Text | N | V | h₁ | h₂_in | h₂_sp | MeanL ± SD | Zipf | Top 100 | Repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v101 D | 24088 | 8390 | 4.325 | 2.712 | 3.392 | 4.302 ± 1.648 | -0.708 | 0.354 | 0.075 |
| v101 V | 6123 | 3208 | 4.299 | 2.835 | 3.299 | 4.420 ± 1.724 | -0.566 | 0.309 | 0.056 |
| ZL3b D | 24588 | 5728 | 3.893 | 2.085 | 2.946 | 4.955 ± 1.815 | -0.883 | 0.455 | 0.112 |
| ZL3b V | 6326 | 2519 | 3.887 | 2.200 | 2.889 | 5.059 ± 1.848 | -0.713 | 0.399 | 0.073 |

## Slots, order and boundary test

H_slot measures uncertainty about initial, internal or final position given a sign. Singletons count as initial. OrdViol minimizes the backward fraction of all unequal within-token pairs. We separate the inevitable cost of pairs seen in both directions and solve a minimum weighted feedback arc problem by integer optimization. Acyclicity and zero optimization gap are required. We refit the order on one shuffle. No p value is inferred from that draw.

| Text | H_slot | Shuffled | OrdViol | Shuffled | Space | Inside | Every 2 | Random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v101 D | 0.798 | 1.442 | 0.147 | 0.488 | 2.985 | 2.644 | 2.918 | 2.937 |
| v101 V | 0.826 | 1.425 | 0.165 | 0.479 | 3.018 | 2.736 | 2.998 | 2.950 |
| ZL3b D | 0.658 | 1.356 | 0.145 | 0.492 | 2.581 | 2.020 | 2.271 | 2.288 |
| ZL3b V | 0.684 | 1.346 | 0.160 | 0.487 | 2.638 | 2.116 | 2.342 | 2.332 |

The last four columns average forward and backward one-sign Harris branching entropies. We compared observed spaces to token interiors, cuts every two signs in the unspaced line, and a random placement with the same count per line. Validation v101 exceeds the two-sign comparison by just 0.020 bits, compared with 0.296 in ZL3b. All four full-text cells and all four P cells exceed all three controls. All four L cells fail the criterion. ZL3b Validation labels contain only 45 spaces. Small samples can depress empirical entropy. This is a word-boundary-like signal for DR-004. A fixed two-sign grid cannot test every possible syllabification.

| Text | P / L · N | P / L · OrdViol | A / B · N | A / B · OrdViol |
| --- | ---: | ---: | ---: | ---: |
| v101 D | 21481 / 299 | 0.143 / 0.171 | 5642 / 17018 | 0.174 / 0.129 |
| v101 V | 5167 / 95 | 0.162 / 0.185 | 3252 / 1963 | 0.171 / 0.144 |
| ZL3b D | 22496 / 646 | 0.139 / 0.202 | 5871 / 17210 | 0.162 / 0.125 |
| ZL3b V | 5327 / 324 | 0.152 / 0.195 | 3364 / 2010 | 0.161 / 0.136 |

B has lower order violation than A, and P lower than L across both sources and splits. These are marginal comparisons. Hand, section, layout and sample size remain confounded.

## Long-range dependence and ending families

Each cell gives observed MI / mean over 199 permutations. We permuted right partners within length and left position, and nonempty suffixes within stem and suffix lengths. The last column pairs the first stem sign with the entire suffix.

| Text | d = 2 | d = 3 | d = 4 | Stem–suffix |
| --- | ---: | ---: | ---: | ---: |
| v101 D | 0.713 / 0.175 | 0.353 / 0.118 | 0.188 / 0.083 | 1.180 / 0.582 |
| v101 V | 0.645 / 0.184 | 0.336 / 0.158 | 0.247 / 0.174 | 1.338 / 0.736 |
| ZL3b D | 0.919 / 0.179 | 0.529 / 0.122 | 0.263 / 0.069 | 0.624 / 0.252 |
| ZL3b V | 0.856 / 0.149 | 0.504 / 0.116 | 0.275 / 0.081 | 0.718 / 0.347 |

No permutation reached the observed statistic in any of the 16 primary cells. Upper-tail p = 1/200 = 0.005. Bonferroni p = 0.020 for four tests per source and split. The experiment cannot resolve smaller values. All four measures met the preregistered consistency criterion. Repeated forms, chains of local dependencies and transcription conventions remain viable explanations.

In each slice we compared stripping 0–2 initial and 0–3 final signs with leaving a form intact. We halved the frequency support for a stem of at least two signs per sign removed. Ties favored fewer removed signs and then shorter prefixes. This heuristic can favor frequent short fragments. Selecting suffixes and measuring MI on the same sample provide dependent evidence.

| Text | Candidates | Segmented tokens | Stems | Stems with ≥2 endings |
| --- | ---: | ---: | ---: | ---: |
| v101 D | 72,883 | 20,345 | 1,264 | 234 |
| v101 V | 27,175 | 5,048 | 624 | 108 |
| ZL3b D | 57,596 | 19,803 | 1,104 | 242 |
| ZL3b V | 24,939 | 5,249 | 594 | 112 |

The [paradigm file](../../results/v7_0_morphology/affix_paradigms.json) reports prefix and suffix counts, a variety histogram and anonymous frequency profiles for stems with multiple endings.

## Structural prediction and abstention

Following [ADR-002](../decisions/ADR-002-becda-and-evidence-ledger.md), three tenants per transcription learned on D only and predicted V. Features include initial 1–2 and final 1–3 signs, center sign, length, line position, neighboring edge signs and layer. Layer is removed for P/L. For suffix prediction, all current-token fields are computed after hiding the last sign. Classes are the ten most frequent D endings and OTHER. This proxy cannot evaluate multi-sign morphological analysis.

| Task | N | Auto | ask_human | no_suggestion | Coverage | Correct | Accuracy | Majority¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v101 A/B | 5215 | 412 | 1091 | 3712 | 0.079 | 277 | 0.672 | 0.485 |
| ZL3b A/B | 5374 | 699 | 1610 | 3065 | 0.130 | 476 | 0.681 | 0.496 |
| v101 P/L | 5262 | 757 | 771 | 3734 | 0.144 | 756 | 0.999 | 0.999 |
| ZL3b P/L | 5651 | 1336 | 1050 | 3265 | 0.236 | 1322 | 0.990 | 0.983 |
| v101 suffix | 6001 | 235 | 1813 | 3953 | 0.039 | 191 | 0.813 | 0.387 |
| ZL3b suffix | 6112 | 747 | 2015 | 3350 | 0.122 | 651 | 0.871 | 0.337 |

¹ Accuracy of the D majority class on the same scored V subset. Coverage is the fraction of eligible examples automatically decided. Accuracy excludes abstentions. Every decision ledger passed SHA-256 chain verification and replay. The [summary](../../results/v7_0_morphology/summary.json) includes routes by class, majority accuracy on all Validation examples and manifest references.

**Class imbalance dominates the P/L result.** Only one of 95 v101 L examples was scored, incorrectly. Of 324 ZL3b L examples, 23 were scored and nine were correct. Line position can proxy layout. ZL3b suffix accuracy of 87.15% covers just 12.22% of examples. Results belong to the exact-match NullReferenceEngine. The local health check on port 8085 timed out. HTTP integration was tested against a local stand-in. Live BECDA performance remains unmeasured.

## Type-level structural reference

[V6.2 panels](../../data/lexicons/green_v6_2.json) contain 71 distinct forms per language in A and 482 in B, each counted once. Sparse pairs inflate raw MI in small lists. Frequency-weighted texts and length-balanced type lists do not support a direct language ranking. Sources are NorthEuraLex v4.1 and Savelyev–Robbeets v2.1, CC-BY-4.0. [Attribution](../../data/manifests/green_lexicons.json)

| Type list | MeanL | SD | h₂_in | H_slot | OrdViol | MI₂ | MI₃ | MI₄ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A-arb | 4.521 | 1.124 | 2.347 | 1.265 | 0.358 | 1.339 | 1.228 | 1.927 |
| A-cum | 4.521 | 1.124 | 2.586 | 1.112 | 0.292 | 1.412 | 1.078 | 1.588 |
| A-deu | 4.535 | 1.173 | 2.245 | 0.930 | 0.164 | 1.364 | 1.409 | 1.086 |
| A-fin | 4.535 | 1.173 | 2.565 | 1.047 | 0.291 | 1.169 | 1.261 | 1.004 |
| A-hun | 4.521 | 1.124 | 2.490 | 1.091 | 0.299 | 1.734 | 1.743 | 2.018 |
| A-ita | 4.549 | 1.231 | 2.403 | 0.960 | 0.271 | 1.188 | 1.179 | 0.995 |
| A-khk | 4.521 | 1.124 | 2.476 | 1.101 | 0.273 | 1.287 | 1.325 | 1.231 |
| A-lat | 4.521 | 1.124 | 2.351 | 1.000 | 0.216 | 1.329 | 1.192 | 1.050 |
| A-oui | 4.521 | 1.124 | 2.479 | 0.928 | 0.229 | 1.755 | 1.619 | 1.354 |
| A-pes | 4.521 | 1.124 | 2.227 | 1.100 | 0.295 | 1.557 | 1.449 | 1.861 |
| A-tur | 4.563 | 1.297 | 2.383 | 1.006 | 0.237 | 1.795 | 1.433 | 1.597 |
| B-arb | 5.438 | 1.717 | 2.739 | 1.194 | 0.383 | 0.499 | 0.375 | 0.446 |
| B-deu | 5.463 | 1.764 | 2.907 | 1.009 | 0.276 | 0.571 | 0.482 | 0.484 |
| B-fin | 5.517 | 1.921 | 3.028 | 1.068 | 0.323 | 0.354 | 0.299 | 0.389 |
| B-hun | 5.415 | 1.642 | 3.246 | 1.132 | 0.364 | 0.710 | 0.597 | 0.631 |
| B-ita | 5.481 | 1.802 | 2.908 | 0.937 | 0.297 | 0.463 | 0.410 | 0.365 |
| B-khk | 5.575 | 2.106 | 2.964 | 1.034 | 0.344 | 0.596 | 0.462 | 0.465 |
| B-lat | 5.465 | 1.752 | 2.931 | 1.032 | 0.314 | 0.410 | 0.322 | 0.337 |
| B-pes | 5.664 | 2.233 | 2.898 | 1.056 | 0.322 | 0.730 | 0.510 | 0.585 |
| B-tur | 5.498 | 1.869 | 3.126 | 1.000 | 0.283 | 0.852 | 0.656 | 0.705 |

## Reproduction

Python 3.12.10, NumPy 2.2.6, SciPy 1.16.2 and the local v101 archive. Prepare the cache once with `python -B scripts/fetch_green_transcriptions.py`. Alternatives include `--mirror` or `--source` with an existing binary download. Check with `--offline`.

```sh
python -B experiments/exp06_v7_0_morphology/run.py
```

Seed and fixed decision date 20261216. SHA-256 separates streams by source, split, slice and control. [Slice metrics](../../results/v7_0_morphology/layer_metrics.csv) and [MI](../../results/v7_0_morphology/harmony_mi.csv) contain all comparisons. Two offline runs produced ten byte-identical public files and six identical ledgers. Ledgers are temporary by default. Supply `--ledgers` with a fresh external directory to retain them. For a pure deterministic service add `--engine becda --becda-url http://127.0.0.1:8085`. Live runs use a separate output directory. [Tests](../../tests/test_v7_0_morphology.py) include full reproduction.
