# V5.2 · Lexicon audit

**Exploratory finding.** Of 63 DO winners, 63 lost coverage and 0 switched stems. With the manual ATA layer disabled, 97 matches remained. Neither control was significant at 5% in that condition.

111 lines and 915 positions on 22v, 75v and 108r. S0 archived V5, S1 excludes only DO, S2 strict filter plus ATA, S3 same filter with independent sources only. Transcription, alphabet and morphology fixed. Losses, stem switches and gains compare adjacent stages.

|Arm|Keys|Hits|%|Lost|Switched|New|ATA|Drop|Fuzzy|
|---|---|---|---|---|---|---|---|---|---|
|S0|7321|446|48.74|–|–|–|90|358|0|
|S1|7320|383|41.86|63|0|0|90|297|0|
|S2|1452|178|19.45|205|14|0|90|116|0|
|S3|1426|97|10.6|81|2|0|0|60|0|

Drop counts matched positions with alphabetic characters discarded without notice. V5 awards 20 points for ATA and 10 for other lexical candidates, plus 3 for a suffix. First candidate wins ties. Fuzzy lookup enabled. Disabling ATA preserves independently supported forms.

## Provenance and quarantine

Replayed 6242 keys and glosses exactly from 13 CSV pages. The first definition-bearing line determined provenance. Isolated 14 English infinitive patterns including DO and 4560 prefix truncations. Excluded front matter, fragments, lossy normalization and ambiguous prose. Only intact keys marked by a final colon or hyphen passed.

The two exports of Gülşen Dirim’s Clauson A/E/É adaptation share 1155 raw keys. First export takes priority. Required expected initial and letters, allowing structured length marks and an optional sense prefix. v2 is a byte copy and merged a derived union. Starling required a single Old Turkic form. No key outside V5 was added.

|Source|Records|Accepted|Quarantine|
|---|---|---|---|
|330933 (1)_entries.json|1156|1|1155|
|330933_entries.json|1166|1126|40|
|ATA_SPECIFIC_WORDS|33|33|0|
|old_turkic_clean.json|6242|230|6012|
|old_turkic_clean_v2.json|6242|0|6242|
|old_turkic_merged.json|7350|0|7350|
|starling_turkic_etymology.json|2017|101|1916|

S3 Clauson-only, Starling-only and shared forms account for 1325, 69, 32 keys and 40, 15, 42 hits respectively. ATA overlaps 7 keys. Quarantine keys combine file digest and one-based JSON record order. One primary reason per rejection.

## Paired controls

Each arm uses seed 20261213 and V5.1 draw order. A permutes signs of equal sound multiplicity. B shuffles within each distinct projected sequence. Repetition weights preserved. Exact stem coverage equals observation. Upper-tail p = (≥ observed + 1) / (runs + 1). No multiplicity correction.

|Arm|Test|Runs|Min|Median|Max|≥ observed|p|
|---|---|---|---|---|---|---|---|
|S2|A|500|8|78.5|264|26|0.05389222|
|S2|B|500|55|106.0|179|1|0.00399202|
|S3|A|500|4|66.0|263|163|0.32734531|
|S3|B|500|31|81.0|151|129|0.25948104|

Only B crossed 5% in S2. This did not persist in S3. Filtering can discard genuine words and cannot resolve homographs. Independence is relative to the ATA list. The alphabet still relies on ATA. Coverage loss on three previously seen folios identifies neither translation errors nor manuscript language.

[JSON](../../results/v5_2_lexicon/metrics.json) · [CSV](../../results/v5_2_lexicon/runs.csv) · [Quarantine](../../results/v5_2_lexicon/quarantine_summary.json)
