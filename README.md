# Voynich Open Research

Computational Investigation of the Turkic Language Hypothesis in the Voynich Manuscript

[ Türkçe ](README.tr.md) · [Governance and data splits](docs/decisions/ADR-001-scientific-governance-and-data-splits.md)

**Status** · V5.1.0 approved (VO-Audit-V5.1-Sol, PASS WITH NOTES). [V5.2 lexicon audit](docs/en/v5-2-lexicon-audit.md) awaits Gate 1.1 review. The historical 446/915 candidate matches on three folios establish neither language nor translation accuracy.

## Research tracks

- A — trace and test the ATA alphabet and Turkic hypotheses.
- B — language-neutral glyph, word, morphology and distribution analysis.
- C — compare historical languages under matched search budgets and control corpora.

## Layout

- `src/voynich`: Python research package.
- `data/manifests`: sanitized provenance, historical exposure and provisional split; source data stay outside Git.
- `experiments`, `results`, `tests`: reproducible work.
- `docs/en`, `docs/tr`, `docs/decisions`, `docs/references`: bilingual documentation and decisions.
- `hypotheses`, `notebooks`, `publications`: research artifacts.

## Local workspace and reproducibility

Full reproduction requires the private archive. The consistency test works from the repository alone.

    python -B experiments/exp00_v5_baseline/run.py
    python -B tests/test_v5_baseline.py -v

V5.2 also requires the private `../resources/dictionaries` mirror.

    python -B experiments/exp01_v5_2_lexicon_audit/run.py
    python -B -m unittest discover -s tests -v

## BECDA roadmap

Prepare ADR-002 during V5.2 and V5.3. Plan deterministic BECDA evidence recording and scoring from V6.0. Cite BECDA in Methods and References in the V10.0 paper. V5.2 scoring remains unchanged. The pre-V9 LLM freeze remains in effect.

[WP-0.3](experiments/exp00_v5_baseline/README.md) · [V5.1](docs/en/phase-0.md)

## Evidence and publication

Each experiment will record sources, parameters, code revision, metrics, all outcomes and limitations. Publish bilingual findings, including failed experiments. The candidate splits are prospective only because most records occurred in earlier outputs. No final hold-out access is authorized before V10 evaluation once the split is approved. See ADR-001.

Original software: MIT. Original documents and articles: CC BY 4.0, see LICENSE-DOCS. Third-party materials are excluded. Cite the project and exact revision using CITATION.cff, plus original data sources.
