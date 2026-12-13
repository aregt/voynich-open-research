# Voynich Open Research

Computational Investigation of the Turkic Language Hypothesis in the Voynich Manuscript

[ Türkçe ](README.tr.md) · [Governance and data splits](docs/decisions/ADR-001-scientific-governance-and-data-splits.md)

**Status:** Phase 0, V5.1 work in progress. The manuscript's language and decipherment remain unresolved. Historical V5 produced 446 dictionary matches in 915 token positions across 111 lines of three selected folios. These are candidate matches, not verified readings. Earlier exploratory controls and dictionary contamination require independent evaluation. WP-0.3 is awaiting review.

## Research tracks

- A — trace and test the ATA alphabet and Turkic hypotheses.
- B — language-neutral glyph, word, morphology and distribution analysis.
- C — compare historical languages under matched search budgets and control corpora.

## Layout

- `src/voynich`: Python research package (initial skeleton).
- `data/manifests`: sanitized provenance, historical exposure and provisional split; source data stay outside Git.
- `experiments`, `results`, `tests`: future reproducible work.
- `docs/en`, `docs/tr`, `docs/decisions`, `docs/references`: bilingual documentation and decisions.
- `hypotheses`, `notebooks`, `publications`: research artifacts.

## Local workspace and reproducibility

Full reproduction requires the private archive. The consistency test works from the repository alone.

    python -B experiments/exp00_v5_baseline/run.py
    python -B tests/test_v5_baseline.py -v

[WP-0.3](experiments/exp00_v5_baseline/README.md) · [V5.1](docs/en/phase-0.md)

## Evidence and publication

Each experiment will record sources, parameters, code revision, metrics, all outcomes and limitations. Publish bilingual findings, including failed experiments. The candidate splits are prospective only because most records occurred in earlier outputs. No final hold-out access is authorized before V10 evaluation once the split is approved. See ADR-001.

Original software: MIT. Original documents and articles: CC BY 4.0, see LICENSE-DOCS. Third-party materials are excluded. Cite the project and exact revision using CITATION.cff, plus original data sources.
