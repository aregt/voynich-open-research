# Geçmiş maruziyet • WP-0.1

Ham metin 4.486 fiziksel satır ve 4.484 benzersiz kimlik içeriyor. 67v2.outer_ring_east_1 (1587, 1591) ve 67v2.outer_ring_east_2 (1588, 1592) farklı metinlerde tekrarlanıyor. Birleştirme yapılmadı. Teknik anahtar olarak kaynak özeti ve raw_line birlikte kullanılmalı.

|Çıktı|Fiziksel kayıt|Benzersiz kimlik|
|---|---:|---:|
|V3_candidate|3775|3775|
|V4|4419|4417|
|V4select|111|111|
|V5|111|111|
|comparison_global|111|111|
|early|3775|3775|
|early_html|3775|3775|
|summary_candidate|85|85|

Sütunlar farklı çıktılarda aynı kayıtları içerir. V4 başlık dizisi ham dosyanın sayısal folyo dizisiyle birebir aynı. 4.417 benzersiz V4 kimliği ve 67 rose kimliği toplam 4.484 eder. V4 fiziksel satır karşılığı 4.419 + 67 = 4.486. V5 ve seçili V4 aynı 111 konumda.

## Kanıt düzeyi ve okuma anahtarı

- records içindeki outputs, TXT için 1 tabanlı dosya satırı (varsa başlık). V4 doğrudan kimlik, diğerleri folyo, sayı ve sıra eşlemesi. Sıra metnin doğruluğunu kanıtlamaz. early ve V3_candidate için 181 sayfanın her birinde sayı eşit. V1 ve V2 için ayrı sürüm etiketli çıktı yok. Erken sürümler kesin atanmıyor. V3 adayı summarize_folios.py yorumuna dayanır.
- early_html, iki giriş satırı dahil .line eleman sırası. comparison_global, üç folyonun ortak sıra numarası. Örneğin karşılaştırmadaki 75v Satır 17 ham 75v.label_text_1 kaydıdır. 75v.9 bu tabloda 28. sırada. summary_candidate için sözcük filtresinden geçen 85 satır özet sırasıyla eşleştirildi.
- references açık satır atfı, page_sources sayfa anması, possible_scripts statik kapsam. Kod yorumları, örnekler ve varsayılan değerler de sayılır. document_index HTML görünür metni, PDF metin katmanı, Markdown ve kod taramasıdır. Görsellere OCR yapılmadı. İnsan erişimi, çalıştırma veya kural ayarlama geçmişi çıkarılamaz. Sayfa anması tüm satırların okunduğu anlamına gelmez.
- 108r.58 beş kaynakta etiketlenmiş ancak ham kimlik yok. 108r.50 son numaralı kayıt. Örnek üreten generate_html_report_v4.py bağımsız kanıt sayılmaz. ATA kaynağında 33v başlıca konudur.

## Rozetler ve veri ayrımı

67 rose kaydının V4 başlığı yok. Sayısal filtre ve debug_map_text.py bu kimlikleri kapsamıyor. analyze_map_directions.py tam 86v. önekini arıyor, mevcut 86v3–86v6 ile uyuşmuyor. analyze_chars.py tüm satır gövdelerini okuyabilir. htm/viyo/01.htm ve index.html rozetleri tartışıyor. Bu nedenle rose için hiç görülmemiş iddiası kurulamaz.

Öneri: 22v, 75v, 108r ve aynı yaprakları geliştirmeye ayır. 33v, açık örnekler ve rozetleri ayrıca incele. Diğer gruplardan doğrulama ve ileriye dönük kapalı test oluştur. Dış doğrulama için bağımsız veri ve uzman değerlendirmesi aranmalı. Bu pakette ayrım yapılmadı. Aynı metnin farklı transkripsiyonları aynı grupta kalmalı.

## Birlikte tutulacak aday gruplar

Aynı sayıdaki ön ve arka yüzler, katlama uzantıları ve birleşik etiketler birlikte. 85, 86 ve rose ihtiyaten tek grupta. Bunlar kimlik tabanlı adaylardır. Fiziksel katlama ilişkileri görüntülerle doğrulanmalı.

- 1 — 1r, 1v
- 2 — 2r, 2v
- 3 — 3r, 3v
- 4 — 4r, 4v
- 5 — 5r, 5v
- 6 — 6r, 6v
- 7 — 7r, 7v
- 8 — 8r, 8v
- 9 — 9r, 9v
- 10 — 10r, 10v
- 11 — 11r, 11v
- 13 — 13r, 13v
- 14 — 14r, 14v
- 15 — 15r, 15v
- 16 — 16r, 16v
- 17 — 17r, 17v
- 18 — 18r, 18v
- 19 — 19r, 19v
- 20 — 20r, 20v
- 21 — 21r, 21v
- 22 — 22r, 22v
- 23 — 23r, 23v
- 24 — 24r, 24v
- 25 — 25r, 25v
- 26 — 26r, 26v
- 27 — 27r, 27v
- 28 — 28r, 28v
- 29 — 29r, 29v
- 30 — 30r, 30v
- 31 — 31r, 31v
- 32 — 32r, 32v
- 33 — 33r, 33v
- 34 — 34r, 34v
- 35 — 35r, 35v
- 36 — 36r, 36v
- 37 — 37r, 37v
- 38 — 38r, 38v
- 39 — 39r, 39v
- 40 — 40r, 40v
- 41 — 41r, 41v
- 42 — 42r, 42v
- 43 — 43r, 43v
- 44 — 44r, 44v
- 45 — 45r, 45v
- 46 — 46r, 46v
- 47 — 47r, 47v
- 48 — 48r, 48v
- 49 — 49r, 49v
- 50 — 50r, 50v
- 51 — 51r, 51v
- 52 — 52r, 52v
- 53 — 53r, 53v
- 54 — 54r, 54v
- 55 — 55r, 55v
- 56 — 56r, 56v
- 57 — 57r, 57v
- 58 — 58r, 58v
- 65 — 65r, 65v
- 66 — 66r, 66v
- 67 — 67r1, 67r2, 67v1, 67v2
- 68 — 68r1, 68r2, 68r3, 68v1, 68v2, 68v3
- 69 — 69r, 69v
- 70 — 70r1, 70r2, 70v1, 70v2
- 71 — 71r, 71v
- 72 — 72r1, 72r2, 72r3, 72v1, 72v2, 72v3
- 73 — 73r, 73v
- 75 — 75r, 75v
- 76 — 76r, 76v
- 77 — 77r, 77v
- 78 — 78r, 78v
- 79 — 79r, 79v
- 80 — 80r, 80v
- 81 — 81r, 81v
- 82 — 82r, 82v
- 83 — 83r, 83v
- 84 — 84r, 84v
- 85-86-rose — 85r1, 85r2, 86v3, 86v4, 86v5, 86v6, rose
- 87 — 87r, 87v
- 88 — 88r, 88v
- 89 — 89r1, 89r2, 89v1, 89v2
- 90 — 90r1, 90r2, 90v1, 90v2
- 93 — 93r, 93v
- 94 — 94r, 94v
- 95 — 95r1, 95r2, 95v1, 95v2
- 96 — 96r, 96v
- 99 — 99r, 99v
- 100 — 100r, 100v
- 101 — 101r1-r2, 101v2-v1
- 102 — 102r1, 102r2, 102v1, 102v2
- 103 — 103r, 103v
- 104 — 104r, 104v
- 105 — 105r, 105v
- 106 — 106r, 106v
- 107 — 107r, 107v
- 108 — 108r, 108v
- 111 — 111r, 111v
- 112 — 112r, 112v
- 113 — 113r, 113v
- 114 — 114r, 114v
- 115 — 115r, 115v
- 116 — 116r
