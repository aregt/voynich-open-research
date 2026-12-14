# V8.1 · Data-driven automatic mapping and generalization (Exp08)

**Gate 3.3 independent audit pending. H0 retained.** No decipherment or historical language identification is established.

[H8.1 protocol](../../hypotheses/H8.1-data-driven-mapping.md) a2f81d2 · v8.0.0 / 9cf80d1 · [Türkçe](../tr/v8-1-data-driven-mapping.md)

## Design and isolation

ZL3b (CC0) is primary; v101 is secondary, another representation of the same manuscript, not independent historical evidence. Locked 31 D and 10 V groups. D/V tokens ZL3b 24,588/6,326; v101 24,088/6,123. 962 v101 and 1,126 ZL3b closed loci and unassigned f116v were excluded before body decoding pursuant to [H7.0 amendment](../../hypotheses/H7.0-amendment-f116v.md). No override. Prior V exposure is not erased by this study.

Only D bodies entered fitting. All 2,244 fitted models froze before V decode; SHA-256: `473e34c0362d00c83699207f1325c983ef3029cc22e27817b467dde792c6be8e`. Four matched prose targets (4,000 D tokens per tr/la/it/fi corpus) use their A-tur/A-lat/A-ita/A-fin K=71 lexicons. A separate exploratory seven-target dictionary-model track uses each A key once to train the ngram model; no equal prose exists here for oui/cum/hun. B K=482 is secondary, absent for oui/cum, never used in fitting. [Corpora](../../data/manifests/green_corpora.json) · [Lexicons](../../data/manifests/green_lexicons.json) · [Transcriptions](../../data/manifests/green_transcriptions.json).

F1 maps one source sign to one target character, not an injection (96/156 D signs versus 40 target characters). F2 adds 24 D-ranked context parameters (8 bigrams, 8 initial, 8 final); each source sign still emits one character. Explicit replacement for unseen signs, counted in CSV. No deletion or claim of reversibility. B roots with symbols outside the common alphabet cannot match. IVTFF escapes remain atomic under the Exp06 token projection.

50 independent within-token shuffles preserve glyph multiset and length; shared across language/family comparisons; D and V shuffled independently. Same 8 restarts × 200 proposals plus initialization per fit, 3,608,352 evaluations per complete run. SHA-256 streams, geometric schedule (0.5→0.01), one slot per proposal. The synthetic 10-second speed test led to a lower budget than 32×5,000, to prioritize 50 controls and the time ceiling; finite search, no global optimum claim.

## Generalization

x/y: token/original-source-type rates of a full dictionary key of length at least 3 matching the mapped prefix. CE2/CE3: within-token add-one-smoothed conditional cross-entropies in bits. Utility U=2(x+y)−(CE2+CE3)/2; greater is better. Null mean is the mean of 50 independently fitted V control utilities. Natural entropy differences, transliteration and small dictionaries affect comparability.

### ZL3b — Prose model

| F | Lang | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Null mean U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.6232 / 5.6112 | 5.3598 / 5.3602 | -5.4857 | -5.5053 | 0.0196 |
| F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.5469 / 5.5255 | 5.3773 / 5.3741 | -5.4498 | -5.5389 | 0.0891 |
| F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.7778 / 5.8351 | 5.3596 / 5.3604 | -5.5978 | -5.5723 | -0.0255 |
| F1 | tur | 1.310% / 1.222% | 0.759% / 1.151% | 6.0157 / 6.0904 | 5.4063 / 5.4253 | -5.7197 | -5.7793 | 0.0597 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.7566 / 5.5915 | 5.3189 / 5.2835 | -5.4375 | -5.6898 | 0.2523 |
| F2 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.8800 / 5.8846 | 5.4271 / 5.4248 | -5.6547 | -5.6815 | 0.0268 |
| F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.8683 / 5.8993 | 5.3693 / 5.3718 | -5.6355 | -5.7061 | 0.0706 |
| F2 | tur | 0.000% / 0.000% | 0.000% / 0.000% | 5.7972 / 6.0076 | 5.4440 / 5.5368 | -5.7722 | -5.8982 | 0.1260 |

### ZL3b — Dictionary model (exploratory)

| F | Lang | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Null mean U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | cum | 0.000% / 0.000% | 0.000% / 0.000% | 5.2564 / 5.2714 | 5.3569 / 5.3590 | -5.3152 | -5.3059 | -0.0093 |
| F1 | fin | 0.504% / 0.960% | 0.490% / 0.873% | 5.3003 / 5.2876 | 5.3189 / 5.3027 | -5.2679 | -5.2966 | 0.0288 |
| F1 | hun | 0.000% / 0.000% | 0.000% / 0.000% | 5.1504 / 5.1847 | 5.3655 / 5.3665 | -5.2756 | -5.3288 | 0.0532 |
| F1 | ita | 0.378% / 0.768% | 0.680% / 0.992% | 5.1907 / 5.1743 | 5.3582 / 5.3519 | -5.2297 | -5.3016 | 0.0720 |
| F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.2930 / 5.2861 | 5.3625 / 5.3609 | -5.3235 | -5.3045 | -0.0191 |
| F1 | oui | 0.000% / 0.000% | 0.000% / 0.000% | 5.2049 / 5.1880 | 5.3087 / 5.3031 | -5.2456 | -5.3100 | 0.0644 |
| F1 | tur | 1.310% / 1.222% | 0.759% / 1.151% | 5.2494 / 5.2287 | 5.3597 / 5.3610 | -5.2566 | -5.3119 | 0.0553 |
| F2 | cum | 0.187% / 0.244% | 0.111% / 0.198% | 5.2360 / 5.2952 | 5.3161 / 5.3303 | -5.3066 | -5.3350 | 0.0284 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.3052 / 5.3350 | 5.3634 / 5.3609 | -5.3480 | -5.3319 | -0.0161 |
| F2 | hun | 0.793% / 0.646% | 1.233% / 0.794% | 5.2685 / 5.2427 | 5.3369 / 5.3287 | -5.2451 | -5.3480 | 0.1028 |
| F2 | ita | 1.672% / 2.025% | 1.850% / 2.104% | 5.3241 / 5.3355 | 5.3556 / 5.3561 | -5.2667 | -5.3317 | 0.0650 |
| F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.1601 / 5.2348 | 5.2983 / 5.3203 | -5.2775 | -5.3416 | 0.0640 |
| F2 | oui | 0.000% / 0.000% | 0.000% / 0.000% | 5.2193 / 5.2471 | 5.3259 / 5.3337 | -5.2904 | -5.3421 | 0.0517 |
| F2 | tur | 2.562% / 1.798% | 3.494% / 2.541% | 5.1992 / 5.1989 | 5.3428 / 5.3387 | -5.1481 | -5.3440 | 0.1959 |

### v101 — Prose model

| F | Lang | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Null mean U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.7570 / 5.8016 | 5.3502 / 5.3534 | -5.5775 | -5.6379 | 0.0603 |
| F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.6164 / 5.6443 | 5.3810 / 5.3811 | -5.5127 | -5.6585 | 0.1458 |
| F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.6241 / 5.6624 | 5.3757 / 5.3794 | -5.5209 | -5.7021 | 0.1812 |
| F1 | tur | 0.000% / 0.000% | 0.000% / 0.000% | 6.1455 / 6.2858 | 5.3242 / 5.3804 | -5.8331 | -5.9172 | 0.0841 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.9592 / 5.9359 | 5.3673 / 5.3678 | -5.6519 | -5.7694 | 0.1176 |
| F2 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.9391 / 5.9375 | 5.3806 / 5.3705 | -5.6540 | -5.7586 | 0.1046 |
| F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% | 5.9962 / 5.9458 | 5.3677 / 5.3685 | -5.6572 | -5.8070 | 0.1499 |
| F2 | tur | 0.083% / 0.072% | 0.016% / 0.031% | 5.9768 / 6.1593 | 5.4944 / 5.5144 | -5.8359 | -5.9899 | 0.1540 |

### v101 — Dictionary model (exploratory)

| F | Lang | D x/y | V x/y | CE2 D/V | CE3 D/V | V U | Null mean U | ΔU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | cum | 0.511% / 0.072% | 0.212% / 0.125% | 5.2271 / 5.2497 | 5.3431 / 5.3576 | -5.2969 | -5.3274 | 0.0305 |
| F1 | fin | 0.104% / 0.131% | 0.147% / 0.187% | 5.2920 / 5.3154 | 5.3443 / 5.3447 | -5.3234 | -5.3054 | -0.0180 |
| F1 | hun | 0.004% / 0.012% | 0.000% / 0.000% | 5.3300 / 5.3611 | 5.3567 / 5.3557 | -5.3584 | -5.3245 | -0.0339 |
| F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% | 5.2252 / 5.2093 | 5.3503 / 5.3514 | -5.2803 | -5.3108 | 0.0305 |
| F1 | lat | 0.008% / 0.024% | 0.000% / 0.000% | 5.2260 / 5.2228 | 5.3291 / 5.3377 | -5.2802 | -5.3272 | 0.0469 |
| F1 | oui | 0.004% / 0.012% | 0.000% / 0.000% | 5.2293 / 5.1975 | 5.3445 / 5.3464 | -5.2720 | -5.3314 | 0.0594 |
| F1 | tur | 0.191% / 0.286% | 0.065% / 0.094% | 5.2286 / 5.2114 | 5.3491 / 5.3501 | -5.2776 | -5.3350 | 0.0574 |
| F2 | cum | 0.000% / 0.000% | 0.000% / 0.000% | 5.3164 / 5.3579 | 5.3000 / 5.3277 | -5.3428 | -5.3539 | 0.0111 |
| F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% | 5.2399 / 5.3057 | 5.3544 / 5.3560 | -5.3308 | -5.3456 | 0.0147 |
| F2 | hun | 0.000% / 0.000% | 0.000% / 0.000% | 5.3117 / 5.2990 | 5.3558 / 5.3557 | -5.3274 | -5.3621 | 0.0347 |
| F2 | ita | 0.004% / 0.012% | 0.000% / 0.000% | 5.2874 / 5.3383 | 5.3622 / 5.3621 | -5.3502 | -5.3528 | 0.0026 |
| F2 | lat | 1.358% / 0.429% | 0.931% / 0.468% | 5.3517 / 5.3457 | 5.3497 / 5.3526 | -5.3212 | -5.3562 | 0.0350 |
| F2 | oui | 0.000% / 0.000% | 0.000% / 0.000% | 5.3213 / 5.3537 | 5.3574 / 5.3582 | -5.3560 | -5.3571 | 0.0011 |
| F2 | tur | 0.000% / 0.000% | 0.000% / 0.000% | 5.3391 / 5.3790 | 5.3139 / 5.3363 | -5.3577 | -5.3584 | 0.0007 |

## Primary test and decision (ZL3b prose)

Ten paired physical V groups; all 1,024 exact sign flips of mean utility differences, ties included. Contrasts: real minus mean of 50 controls, real minus other three targets in the same family. Both must pass BH and Bonferroni over 16 tests, positive mean difference, plus pooled x and y strictly greater and CE2 strictly lower. Sign-flip inference assumes independent symmetric group differences and is conditional on the realized null ensemble. The Monte Carlo rank of 50 optimized shuffles is separately reported (minimum p=1/51, too coarse for 16-way Bonferroni).

| F | Lang | Contrast | Mean ΔU | p | BH q | Bonferroni | Direction | Pass |
|---|---|---|---:|---:|---:|---:|---|---|
| F1 | fin | null | 0.0081 | 0.2266 | 0.4028 | 1.0000 | False | False |
| F1 | fin | other | 0.1095 | 0.0010 | 0.0039 | 0.0156 | False | False |
| F1 | ita | null | 0.1018 | 0.0020 | 0.0052 | 0.0312 | False | False |
| F1 | ita | other | 0.1887 | 0.0010 | 0.0039 | 0.0156 | False | False |
| F1 | lat | null | -0.0268 | 0.9902 | 1.0000 | 1.0000 | False | False |
| F1 | lat | other | -0.0276 | 0.9766 | 1.0000 | 1.0000 | False | False |
| F1 | tur | null | -0.0049 | 0.5547 | 0.8875 | 1.0000 | True | False |
| F1 | tur | other | -0.2706 | 1.0000 | 1.0000 | 1.0000 | False | False |
| F2 | fin | null | 0.3183 | 0.0010 | 0.0039 | 0.0156 | False | False |
| F2 | fin | other | 0.3210 | 0.0020 | 0.0052 | 0.0312 | False | False |
| F2 | ita | null | 0.0311 | 0.0029 | 0.0067 | 0.0469 | False | False |
| F2 | ita | other | -0.0544 | 0.9785 | 1.0000 | 1.0000 | False | False |
| F2 | lat | null | 0.0801 | 0.0010 | 0.0039 | 0.0156 | False | False |
| F2 | lat | other | -0.0198 | 0.8066 | 1.0000 | 1.0000 | False | False |
| F2 | tur | null | 0.1029 | 0.0303 | 0.0605 | 0.4844 | False | False |
| F2 | tur | other | -0.2468 | 0.9951 | 1.0000 | 1.0000 | False | False |

Only 13/44 real cells had any V root match (17/44 in D); 950/2,200 independently optimized shuffled cells also had positive V rates. In the primary prose track only F1 Turkish had a nonzero ZL3b V root rate (0.759% tokens, 1.151% types). F2 Finnish and F1 Italian both passed the two corrected utility tests alone, but had zero V root matches and failed the required direction criterion. The dictionary-track ZL3b F2 Turkish cell had 3.494% token / 2.541% type matches; This is 221/6,326 tokens and 64/2,519 source types. Across its 50 shuffled cells the x mean/max were 0.054%/0.648%, y mean/max 0.040%/0.391%; U=-5.1481 vs null mean -5.3440 and max -5.3019. It also led the other six same-family dictionary targets descriptively. The dictionary track was trained on the same roots it matches, not on matched independent prose; this is exploratory, not a primary win or corrected inference.

**H0 retained.** Descriptive V utility leaders: ZL3b F2/fin (U=-5.4375); v101 F1/ita (U=-5.5127). Selecting these cells for the structural task is post-fitting and does not independently confirm the language. v101 and the seven-way dictionary track are exploratory and cannot replace the primary criterion.

## Secondary Panel B (prose track)

| Source | F | Lang | D x/y | V x/y |
|---|---|---|---:|---:|
| ZL3b | F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F1 | lat | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F1 | tur | 0.020% / 0.017% | 0.000% / 0.000% |
| ZL3b | F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F2 | ita | 0.008% / 0.035% | 0.016% / 0.040% |
| ZL3b | F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% |
| ZL3b | F2 | tur | 0.004% / 0.017% | 0.000% / 0.000% |
| v101 | F1 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F1 | ita | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F1 | lat | 0.141% / 0.119% | 0.082% / 0.094% |
| v101 | F1 | tur | 0.033% / 0.048% | 0.033% / 0.031% |
| v101 | F2 | fin | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F2 | ita | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F2 | lat | 0.000% / 0.000% | 0.000% / 0.000% |
| v101 | F2 | tur | 0.083% / 0.072% | 0.016% / 0.031% |

All available dictionary-track B results are in the comparison CSV. Never used for fitting.

## Structural stability

Learn D match/no-match, predict V from original token repetition shape, length, distinct signs, edge equality, adjacent repetition count. BlindPrediction strips the gold label; no mapped string or root enters the predictor. Each selected cell has an isolated tenant. NullReferenceEngine is exact-feature memory, not BECDA performance. Coverage and scored accuracy are separate. Majority benchmark is on all V; class counts reveal imbalance.

| Source | Cell | D learn | V records | Scored | Coverage | Correct | Scored accuracy | Majority all V | Errors |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | ZL3b-00-F2-prose-fin | 24588 | 6326 | 6028 | 95.289% | 6028 | 100.000% | 100.000% | 0 |
| v101 | v101-00-F1-prose-ita | 24088 | 6123 | 5896 | 96.293% | 5896 | 100.000% | 100.000% | 0 |

| Source | Class | N | Scored | Correct | Abstained |
|---|---|---:|---:|---:|---:|
| ZL3b | no-match | 6326 | 6028 | 6028 | 298 |
| v101 | no-match | 6123 | 5896 | 5896 | 227 |

**Degenerate task:** both selected prose maps produced zero D and V root matches. All gold labels are no-match. The 100% scored accuracy is identical to the 100% majority benchmark; no positive class was available to test practical discrimination. Coverage alone does not establish structural stability.

Each fit has a private compressed JSONL trace of all initializations and proposals including accept/reject, public count/hash and frozen mapping. Tenant ledgers stay private; manifests, route accounting and exact replay verification are in summary.json. No live BECDA service started. Local HTTP mock exercised CLI engine and blind Record–Replay.

## Reproduction

```sh
PYTHONHASHSEED=17 python -B experiments/exp08_v8_1_mapping/run.py --workers 20
PYTHONHASHSEED=901 python -B experiments/exp08_v8_1_mapping/run.py --workers 16 --out EXTERNAL_OUTPUT --ledgers EXTERNAL_LEDGERS
python -B -m pytest -q tests
```
```sh
python -B experiments/exp08_v8_1_mapping/run.py --engine becda --becda-url http://127.0.0.1:8085 --becda-key-env BECDA_API_KEY --semantic-env YOUR_FLAG_NAME --run-id fresh-id --out EXTERNAL_OUTPUT --ledgers EXTERNAL_LEDGERS
```

Use a fresh external output directory and run ID for an authorized live run with the semantic layer disabled. Use a fresh external ledgers directory to retain the private traces. 133 tests and 247 subtests passed with the private-terms hygiene fixture; the separate published-evidence test also passed (134 total). Full second reproduction in progress.

[Summary](../../results/v8_1_mapping/summary.json) · [Comparison](../../results/v8_1_mapping/mapping_comparison.csv) · [Frozen maps](../../results/v8_1_mapping/learned_mappings.json) · [Controls](../../results/v8_1_mapping/generalization_controls.csv) · [Tests](../../tests/test_v8_1_mapping.py)
