# V5.3 · Transcription and alphabet audit

**Exploratory finding.** Before generating sounds, V5 reduces 12,464 distinct spellings to 3,188 sequences. On three development folios, 347 of 446 selected matches have one- or two-letter stems (77.8%). These figures measure loss and search flexibility. They establish neither manuscript language nor translation accuracy.

## Identity and transcription

The UTF-8 source round-tripped exactly, including line endings, across 244,430 bytes. The 4,486 records have 4,484 unique labels. Physical lines 1587 and 1591 share 67v2.outer_ring_east_1, while 1588 and 1592 share _2. Each key combines the full source SHA-256, a colon and the one-based physical line. Retain label, page, optional image reference, line ending and body. Token ordinals start at one. Unicode offsets in the body are zero-based, end exclusive.

The [file inventory](../../results/v5_3_alphabet/file_inventory.csv) includes labels and line endings. The [body table](../../results/v5_3_alphabet/all_glyphs.csv) has 174 distinct code points including the dot. This count cannot establish the number of manuscript glyphs. Excluding dot, comma, hyphen and equals from consideration, the signs reaching 1% of 165,905 token characters exactly match the 17 common codes in the [v101 frequency table](https://voynichtranscription.co.uk/mappings.php). For example, v101 8, 9 and 4 correspond to EVA d, y and q. Together with mixed case, numerals and extended characters, this strongly supports the [Glen Claston v101](https://mail.voynich.nu/transcr.html) family. The exact release, transfer history and encoding of rare signs remain unresolved. Rights status stays YELLOW.

Numeric loci are provisional P (3,978), explicit label/labels loci provisional L (138). U comprises 129 circular, 79 radial, eight spiral and 154 other records. Rose is a separate region with 30 label records, 11 rings and 26 others. DR-001's 160 units use different segmentation. These heuristics cannot establish paragraph boundaries from images.

## Provenance and loss

The [15 rules](../../results/v5_3_alphabet/rules.csv) retain engine order and alternatives. AhmetArdic.pdf page 3 provides drawn sound comparators and page 4 illustrates syllables. Neither authenticates the raw-code-to-drawing bridge. For example, 8 and d receive the same sounds. Applying the EVA d analogy to v101 d is a project assumption. Page 5 gives BAR/VAR for 1, EKİ for 2 and YEDİ/YETİ for 7. The engine's b/bi/v, k/ki and y/ye alternatives are project interpretations. It has no rule for 3, also discussed there. A source hypothesis cannot independently validate itself.

V5 splits on periods and whitespace and silently skips unmapped codes. Singletons have a separate position. The [development sample](../../results/v5_3_alphabet/dev3_glyphs.csv) comprises 22v, 75v and 108r. Alphabetic loss uses Python isalpha().

| Measure | Three folios | Full source |
|---|---:|---:|
| Lines / tokens |111 / 915|4,486 / 38,242|
| Affected / alphabetically affected tokens |798 / 761|30,381 / 28,539|
| Empty projections |9|437|
| Discarded characters / total |1,517 / 4,194|54,267 / 165,905|
| Alphabetic characters lost |1,283|45,090|
| Character loss |36.17%|32.71%|
| Types → retained sequences |579 → 272|12,464 → 3,188|
| Type contraction |53.02%|74.42%|

Full-source losses comprise 5,330 initial, 37,013 medial, 11,666 final and 258 singleton characters. Just c, e, h and C account for 37,177 omissions. Contraction is one minus the number of distinct retained sequences including empty divided by raw types. Removing commas, hyphens and equals from the initial counts leaves 544 and 10,641 types. Contraction remains 50% and 70.04%. Markup and glyph losses cannot be fully separated.

## Search flexibility

We checked the product of per-code option counts against engine output. An empty projection produces one empty path. Morphology chooses at most one longest eligible suffix per candidate, leaving at least two letters after stripping. Repeated tokens retain their weight. The p95 rank is the ceiling of 0.95 × n.

| Min / median / p95 / max | [Three folios](../../results/v5_3_alphabet/dev3_paths.csv) | [Full source](../../results/v5_3_alphabet/all_paths.csv) |
|---|---|---|
| Engine paths |1 / 8 / 24 / 96|1 / 8 / 32 / 2,048|
| Distinct nonempty sounds |0 / 8 / 24 / 96|0 / 8 / 32 / 2,048|
| Distinct nonempty stems |0 / 6 / 24 / 96|0 / 6 / 32 / 2,048|

Exact lookup used the S0 dictionary on 8,562 development paths. ATA receives 20 points, others 10, suffixes add three and the first tie wins. V5.2 S0 had zero fuzzy winners. The 838 short matching paths covered 347 tokens. Selected stems comprised 15 one-letter and 332 two-letter matches. [With three retained signs](../../results/v5_3_alphabet/dev3_by_length.csv), short selections at four, eight and twelve paths were 12/112, 23/124 and 43/89. Across lengths, tokens with at least 32 paths yielded 0/31. Length and sign composition vary too, precluding a causal interpretation. The full-source audit counted 429,321 paths without dictionary scoring.

## Physical lock

[Layfield and Davis, Table 5](https://journals.openedition.org/digitalmedievalist/2331) reduced the 101 draft groups to 52 physical groups. Counts below are lines in broad strata. The only eligible biological sheet, 79–80, went to Hold-out. Prior exposure kept the full Rose sheet in Development. Validation therefore lacks biology and neither evaluation set represents Rose. No external source has been acquired. Historical blindness cannot be claimed. The technical lock awaits Gate 1.2 and independent approval.

| | Dev | Validation | Hold-out | External |
|---|---:|---:|---:|---:|
| Herbal |981|373|396|0|
| Astronomical |165|43|95|0|
| Biological |645|0|174|0|
| Pharmaceutical |48|109|118|0|
| Recipes |744|161|179|0|
| Cosmological/Rosettes |255|0|0|0|
| Σ |2838|686|962|0|

[ADR-001](../decisions/ADR-001-scientific-governance-and-data-splits.md) · [CSV](../../data/manifests/split_locked.csv) · [SHA-256](../../data/manifests/split_locked.sha256) · [Exp02](../../experiments/exp02_v5_3_alphabet_audit/README.md) · [JSON](../../results/v5_3_alphabet/metrics.json)
