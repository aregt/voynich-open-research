# Phase 0 · V5.1 closing report

WP-0.3 technical output. PM and independent review pending. No release tag.

## What was measured?

WP-0.1 inventoried sources and prior claims. WP-0.2 verified restoration of 89 non-model files. WP-0.3 ran unchanged V5 only on 22v, 75v and 108r. UTF-8 text matched the archive after newline normalization.

Lines / token positions / matches / matches with alphabetic loss — **111 / 915 / 446 / 358**. Coverage 446/915 (48.74%). Alphabetic loss 358/446 (80.3%). DO share 63/446 (14.1%). The sole gain over archived V4 was 108r.37 · raw_line 3897 · #10 (AŞU).

## Exploratory finding

A permutes mappings within equal sound-option counts. B shuffles within each distinct projected sequence. Both retain multiplicities and count exact stem hits. Observed 446. Seed 20261213. One-sided Monte Carlo correction (number of scores at least as high as observed + 1) / (runs + 1).

|Experiment|Runs|Min|Median|Max|≥ observed|Corrected p|Reference|
|---|---:|---:|---:|---:|---:|---:|---|
|A|500|128|305.5|553|35|0.07185629|Match|
|B|500|224|300.0|400|0|0.00199601|Match|

## Limitations and negative results

A did not meet the 5% threshold. No B run reached the observation. This indicates sensitivity to sign order. No comparative language test was performed. All three folios were previously seen and controls are exploratory. Rates do not measure translation accuracy. Only summaries survive from the historical runs. Dictionary defects and alphabetic loss were deliberately retained. Neither 92% agreement nor SOV dominance was verified.

workspace/deep_research/DR-001-green-sources-and-voynich-transcriptions.md exists for V5.2 and V5.3. This unverified document was excluded from analysis.

[JSON](../../results/v5_1_baseline/baseline.json) · [CSV](../../results/v5_1_baseline/runs.csv) · [Audit](v5-1-claim-audit.md)
