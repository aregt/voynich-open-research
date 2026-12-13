# V5.1 · Geçmiş iddia denetimi

Satırlar özel arşivde 1 tabanlıdır. Sayımlar · [baseline.json](../../results/v5_1_baseline/baseline.json)

|İddia|Durum|Değerlendirme|Kanıt|
|---|---|---|---|
|V5 446/915 (%48,74)|Doğrulandı|Sözlük eşleşme oranı. Çeviri doğruluğunu ölçmüyor.|baseline.matches / tokens|
|Sessiz harf kaybı 358/446 (%80,3)|Doğrulandı|Eşleşen ham kelimede en az bir alfabetik karakter tabloda yok. Sayı işaret adedi değildir.|ata_turkic_engine.py · transcribe / str.isalpha|
|DO 63/446 (%14,1)|Kısmen|Seçim sayısı kesin. İngilizce to do, et- açıklamasında. Hatalı ayrıştırma güçlü olasılık. Silme etkisi ölçülmedi.|clauson_edt.csv 11770–11774 · old_turkic_merged.json 606|
|330933 · TDK / Kaşgarlı|Hatalı veya Kaynaksız|Kapak Gülşen Dirim’in Clauson A/E/É tezine ait. İki türevin üretim geçmişi eksik. Bağımsız TDK kaynağı sayılamaz.|voynich_v5_comparison.html 30 · 330933.txt 17–25 · src/ata_dictionary_v5.py 76–78|
|V4 445 → V5 446 (+1) · AŞU|Doğrulandı|Arşiv V4 ile konumsal karşılaştırma. Kayıp yok. Okumanın doğruluğu belirsiz.|108r.37 · raw_line 3897 · #10|
|old_turkic_clean.json = old_turkic_clean_v2.json|Doğrulandı|SHA-256 aynı. Bağımsız kaynak sayılmaz.|baseline.json · input_sha256|
|108r.58|Hatalı veya Kaynaksız|Ham metinde yok. Son numaralı satır 108r.50. Örnek kodda sabit.|Voynich_Faz1_Raporu.html 237 · generate_html_report_v4.py 23–26 · WP-0.1|
|75v.9 · Kanal suyu|Hatalı veya Kaynaksız|Rapor üreticisinde sabit. Arşiv V4 satırının çıktısıyla uyuşmuyor.|generate_html_report_v4.py 9–13 · voynich_specific_translation.txt 138–140|
|%92 morfolojik uyum|Doğrulanmadı|Payda, etiketli referans ve değerlendirme hesabı yok.|Voynich_Faz1_Raporu.html 155–156|
|Baskın SOV dizilimi|Doğrulanmadı|Biçimleyici anlamları sırayla birleştiriyor. Özne, nesne ve yüklem dağılımı ölçülmemiş.|Voynich_Faz1_Raporu.html 159–160, 195 · scan_full_manuscript.py 16–48|
