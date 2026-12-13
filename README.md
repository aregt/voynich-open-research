# Voynich Open Research

Computational Investigation of the Turkic Language Hypothesis in the Voynich Manuscript

[ Türkçe ](README.tr.md) · [Governance and data splits](docs/decisions/ADR-001-scientific-governance-and-data-splits.md)

**Status:** Phase 0, V5.1 work in progress. The manuscript's language and decipherment remain unresolved. Historical V5 produced 446 dictionary matches in 915 token positions across 111 lines of three selected folios. These are candidate matches, not verified readings. Earlier exploratory controls and dictionary contamination require independent evaluation. WP-0.3 will reproduce the historical baseline and audit previous claims.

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

Python 3.12 is the intended initial runtime. There is no runnable V5 entry point in this initial repository. The original implementation and source files are preserved in the verified private archive; the historical paths and hashes are in the manifests. A clean checkout currently supports metadata review only. WP-0.3 will add the reproduction command and actual baseline outputs. No model, manuscript scan or unlicensed dictionary is bundled. No network acquisition is implied by the manifests.

## Evidence and publication

Each experiment will record sources, parameters, code revision, metrics, all outcomes and limitations. Publish bilingual findings, including failed experiments. The candidate splits are prospective only because most records occurred in earlier outputs. No final hold-out access is authorized before V10 evaluation once the split is approved. See ADR-001.

Original software: MIT. Original documents and articles: CC BY 4.0, see LICENSE-DOCS. Third-party materials are excluded. Cite the project and exact revision using CITATION.cff, plus original data sources.
