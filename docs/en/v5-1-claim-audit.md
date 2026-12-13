# V5.1 · Historical claim audit

Private archive lines are one-based. Counts · [baseline.json](../../results/v5_1_baseline/baseline.json)

|Claim|Status|Assessment|Evidence|
|---|---|---|---|
|V5 446/915 (48.74%)|Verified|Dictionary coverage. Translation accuracy is unmeasured.|baseline.matches / tokens|
|Silent alphabetic loss 358/446 (80.3%)|Verified|At least one alphabetic character is absent from the mapping in each affected hit. Counts positions, not glyphs.|ata_turkic_engine.py · transcribe / str.isalpha|
|DO 63/446 (14.1%)|Partial|Count verified. English to do occurs under et-. Extraction error is likely. Removal effect unmeasured.|clauson_edt.csv 11770–11774 · old_turkic_merged.json 606|
|330933 · TDK / Kaşgarlı|Incorrect or unsupported|Title page identifies Gülşen Dirim’s Clauson A/E/É thesis. Lineage of the two derivatives is incomplete. No independent TDK evidence.|voynich_v5_comparison.html 30 · 330933.txt 17–25 · src/ata_dictionary_v5.py 76–78|
|V4 445 → V5 446 (+1) · AŞU|Verified|Position comparison to archived V4. No lost coverage. Reading unverified.|108r.37 · raw_line 3897 · #10|
|old_turkic_clean.json = old_turkic_clean_v2.json|Verified|Identical SHA-256. One source of evidence.|baseline.json · input_sha256|
|108r.58|Incorrect or unsupported|Absent from this transcription. Last numbered line 108r.50. Hard-coded example.|Voynich_Faz1_Raporu.html 237 · generate_html_report_v4.py 23–26 · WP-0.1|
|75v.9 · Channel water|Incorrect or unsupported|Hard-coded in report generator. The archived V4 output differs.|generate_html_report_v4.py 9–13 · voynich_specific_translation.txt 138–140|
|92% morphological agreement|Unverified|No documented denominator, gold annotations or evaluation calculation.|Voynich_Faz1_Raporu.html 155–156|
|Dominant SOV order|Unverified|Formatter joins glosses in order. No measured subject, object or verb distribution.|Voynich_Faz1_Raporu.html 159–160, 195 · scan_full_manuscript.py 16–48|
