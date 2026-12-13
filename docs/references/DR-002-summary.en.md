# DR-002 · Historical Turkic and control-language lexicons

The source is the local deep-research document DR-002 (not distributed; text extracted from PDF). The licence classes and counts below are the document's proposals. Source versions, licence statements and counts were not verified independently. This summary grants no redistribution right. WP-6.1 added none of these sources to the repository.

## Two lanes, two layers

DR-002 surveys lexicons in two lanes:

- **Lane 1:** five historical Turkic periods.
- **Lane 2:** the Research C control languages. These are agglutinative Eurasian languages (Mongolian, Hungarian, Finnish) and 14th–15th-century European and Near Eastern languages (Latin, Middle High German, Italian, Persian, Arabic).

Each lane has two layers:

| Layer | Definition | Example candidates (DR-002) |
|---|---|---|
| Layer 1 · balanced core | 1,000–3,000 items on a shared concept list. Gives equal lexicon size and a neutral concept space across languages. | NorthEuraLex, IDS, WOLD (Lexibank/CLDF) |
| Layer 2 · full A–Z | Complete lexicon at root or lemma level. | LiLa Lemma Bank, Kotus, ReM, UD_Italian-Old, Lane; for Lane 1, Wilkens 2021 (PDF only) |

**The main finding is an asymmetry.** The control languages have machine-readable sources for both layers. For no historical Turkic period did DR-002 find a verified, openly licensed, full A–Z lexicon in a first-priority format (CSV, TSV, JSON, CLDF, TEI-XML). Comparisons between Turkic and the controls must therefore match layer and lexicon size. If they do not, a difference in sources can look like a difference in language (ADR-001 Rule 6).

## Three licence classes

| Class | Scope (DR-002 proposal) | Project decision |
|---|---|---|
| GREEN | CC-BY-4.0 CLDF cores, Kotus (CC BY), verified public-domain editions | Stays YELLOW under ADR-001 until the rights statement, version, attribution, access date and file hash are verified. Only then may it enter the repository. |
| AMBER-Copyleft | Wilkens 2021 and LiLa (CC BY-SA), ReM, UD_Italian-Old, emMorph, Omorfi, Lane derivatives | Cannot be relicensed under MIT or CC-BY-4.0. Acquired locally and kept isolated. Derivative terms are reviewed separately. |
| YELLOW/RED | Copyrighted or non-commercial (NC) sources: OpenITI (CC BY-NC-SA), TDK Tarama Sözlüğü, copyrighted DLT editions, etc. | Raw data is not published. Used only in the local pipeline, with academic citation. Only summary statistics are shared. |

For ADR-002: only Evidence Ledgers derived from GREEN data may be published. Ledgers produced with AMBER or YELLOW/RED lexicons stay local; only aggregate metrics and their SHA-256 hashes leave the machine. Each lexicon family uses its own BECDA tenant.
