# ADR-001 — Scientific governance and data splits / Bilimsel yönetişim ve veri ayrımı

Date / Tarih: 2026-12-13  
Status / Durum: proposed split, governance adopted for WP-0.2; PM gate pending / ayrım taslak, yönetişim WP-0.2 kapsamında benimsenmiştir; PM kapısı bekleniyor.

## EN

### Scientific governance

1. Preregister the question, null and alternative hypotheses, immutable data revision, primary and secondary metrics, controls, statistical test, failure and stopping criteria before confirmatory experiments.
2. Record provenance and rights of every raw or derived source. GREEN requires documented redistribution rights; YELLOW is unresolved and RED restricted/private. Keep both outside Git.
3. Freeze LLM scoring, reading selection and verification until V9. Auxiliary literature, coding and critique are allowed. Later model-assisted results must remain separately reported.
4. Preserve original bytes. Verify archives and restore before approved cleanup. Model weights remain in place with hashes checked; original operating environments preserved pending explicit cleanup.
5. Tag each reading, dictionary headword and rule by origin (independent historical source, ATA, researcher assumption, computational discovery, expert review). Evidence used to generate a hypothesis cannot independently confirm it.
6. Record candidate counts, character loss, morphological alternatives, lexicon size, fuzzy matching and selection criteria. Match search budgets in control comparisons.
7. Independent reproduction and expert review of critical results. Revisions with adverse findings are preserved.
8. Publish negative results, methods, raw metrics where rights permit and uncertainty in both languages. Do not optimize outcomes after observing test results.

### Exposure and technical key

Previous V4 processed 4,419 physical records (4,417 unique IDs) out of 4,486 (4,484 unique). The remaining 67 rose labels lack V4 output, but earlier reports discuss the section and the character counter could read it. Human exposure is unknown. No genuinely untouched manuscript subset can be certified. The two duplicated labels at physical lines 1587/1591 and 1588/1592 represent different contents.

Immutable key = lowercase SHA-256 of exact source bytes + ":" + 1-based physical line number (`source_sha256 + raw_line`). Preserve original label, token ordinal, source version, and image reference separately. Never deduplicate by original label. Alternative transcriptions of the same physical region share the same split group.

### Four statuses and initial allocation

- Development: historical examples and all method design.
- Validation: compare fixed candidate methods and select tuning parameters, never report validation as untouched.
- Prospective Hold-out: after approval, no inspection, scoring, model training or prompt exposure during development. Only evaluate frozen protocol at V10; report deviations. Historical exposure remains disclosed. Public draft group labels do not constitute technical access control.
- External Validation: independent data, independent transcriptions and expert reviews; not an internal folio allocation. Alternative transcription alone is a robustness check, not independent manuscript content.

The draft is in [split_draft.csv](../../data/manifests/split_draft.csv). 101 groups cover all 4,486 physical records. Same leaf fronts/backs and numbered panel extensions group together; 85, 86 and rose grouped conservatively. Physical bifolio, foldouts and related panels require authoritative verification before approval. Section/hand balance has not been validated.

All groups explicitly named in historical documents or targeted by scripts are forced to Development, excluding the automatically produced full-text and comparison HTML. The CSV records each reason. Additional mandatory groups are 22, 75, 108, 33 and the rose group. Sort remaining group IDs by ascending SHA-256 of UTF-8 `voynich-v5.1-wp02-20261213|GROUP_ID`. First 20 are Validation; next 20 Prospective Hold-out; remainder Development. No score was used. Counts: Development 61 groups / 2,902 records; Validation 20 / 739; Prospective Hold-out 20 / 845. External Validation not yet sourced.

Before activation, verify physical groupings and representation, adjust only on documented non-outcome metadata, record source hash and approved exact CSV revision, and keep a separate access log. The raw file and historical results already exist locally; procedural isolation must exclude all hold-out records from subsequent tuning, including archived outputs. An evaluator independent of method design should control final evaluation. WP-0.3 is historical reproduction only and must not expand the three selected folios. Any accidental test access is recorded; a compromised set cannot be relabeled blind.

## TR

### Bilimsel yönetişim

1. Doğrulayıcı deneyden önce soru, sıfır ve alternatif hipotezler, değişmez veri sürümü, birincil ve ikincil ölçütler, kontroller, istatistiksel test, başarısızlık ve durdurma kriterleri kaydedilir.
2. Her ham veya türetilmiş kaynağın kökeni ve hakları kaydedilir. GREEN belgeli yeniden dağıtım izni, YELLOW belirsizlik, RED kısıtlı veya özel içerik demektir. Son ikisi Git dışında kalır.
3. V9'a kadar LLM puanlaması, okuma seçimi ve doğrulaması dondurulur. Yardımcı literatür, kod ve eleştiri çalışmaları yapılabilir. Daha sonra model destekli sonuçlar ayrı raporlanır.
4. Özgün baytlar korunur. Temizlik onayından önce arşiv ve geri yükleme doğrulanır. Model ağırlıkları yerinde bütünlük kontrolüyle korunur. Özgün ortamlar ayrıca temizlik kararı alınana kadar tutulur.
5. Her okuma, sözlük maddesi ve kural kökenine göre etiketlenir (bağımsız tarihsel kaynak, ATA, araştırmacı varsayımı, algoritmik keşif, uzman incelemesi). Hipotez üretimindeki kanıt bağımsız doğrulama sayılamaz.
6. Aday sayıları, karakter kaybı, morfolojik alternatifler, sözlük büyüklüğü, yaklaşık eşleşme ve seçim ölçütleri kaydedilir. Kontrol karşılaştırmalarında arama bütçeleri dengelenir.
7. Kritik bulgular bağımsız olarak yeniden üretilir ve gerektiğinde uzman incelemesine sunulur. Olumsuz bulgu içeren sürümler korunur.
8. Negatif sonuçlar, yöntemler, izinli ham ölçümler ve belirsizlikler iki dilde yayımlanır. Test sonucunu gördükten sonra başarı ölçütleri değiştirilmez.

### Geçmiş maruziyet ve teknik anahtar

V4 geçmişte 4.486 fiziksel kaydın 4.419'unu (4.484 benzersiz kimliğin 4.417'sini) işlemiş. 67 rose kaydı için V4 çıktısı yok, fakat eski raporlar bölümü tartışıyor ve karakter sayacı bölümü okuyabiliyor. İnsan maruziyeti bilinmiyor. Hiç görülmemiş bir alt küme bulunduğu garanti edilemez. 1587/1591 ve 1588/1592 fiziksel satırlarındaki çift etiketler farklı içerikler taşıyor.

Değişmez anahtar = özgün kaynak baytlarının küçük harfli SHA-256 özeti + ":" + 1 tabanlı fiziksel satır (`source_sha256 + raw_line`). Özgün etiket, kelime sırası, kaynak sürümü ve görüntü referansı ayrıca tutulur. Özgün etikete göre kayıt silinmez. Aynı fiziksel bölgenin alternatif transkripsiyonları aynı veri grubuna atanır.

### Dört statü ve ilk atama

- Development (Geliştirme): Geçmiş örnekler ve yöntem geliştirme.
- Validation (Doğrulama): Sabit aday yöntemlerin karşılaştırılması ve ayar seçimi. Görülmemiş veri olarak raporlanmaz.
- Prospective Hold-out (İleriye dönük kapalı test): Onay sonrasında yöntem geliştirirken incelenmez, puanlanmaz, eğitime veya promptlara girmez. V10'da dondurulmuş protokolle değerlendirilir. Tarihsel maruziyet açıklanır. Taslak grup isimlerinin açık olması teknik erişim denetimi değildir.
- External Validation (Dış doğrulama): Bağımsız veriler, transkripsiyonlar ve uzman değerlendirmeleri. İç folyo ataması değildir. Aynı el yazmasının farklı transkripsiyonu tek başına bağımsız metin sayılmaz.

Taslak [split_draft.csv](../../data/manifests/split_draft.csv) dosyasındadır. 101 grup 4.486 kayıt içerir. Aynı yaprağın ön/arka yüzleri ile numaralı panel uzantıları birlikte tutulur. 85, 86 ve rose ihtiyaten bir grupta. Bifolio, katlama ve panel ilişkileri yetkin kaynaktan doğrulanmadan ayrım kesinleşmez. Bölüm ve yazıcı dengesi henüz doğrulanmadı.

Tarihsel belgelerde açıkça adı geçen veya scriptlerde hedeflenen gruplar geliştirmeye zorunlu atanır (otomatik tam metin ve karşılaştırma HTML'leri hariç). CSV gerekçeleri içerir. 22, 75, 108, 33 ve rose grubu ayrıca zorunludur. Kalan gruplar UTF-8 `voynich-v5.1-wp02-20261213|GROUP_ID` SHA-256 özetinin artan sırasına göre düzenlenir. İlk 20 doğrulama, sonraki 20 kapalı test, kalanlar geliştirme. Puan kullanılmadı. Geliştirme 61 grup / 2.902 kayıt, doğrulama 20 / 739, kapalı test 20 / 845. Harici veri henüz belirlenmedi.

Etkinleştirmeden önce fiziksel grupları ve temsil dengesini doğrula. Yalnız sonuçlardan bağımsız meta veriyle belgelenmiş düzeltme yap. Kaynak özetini ve onaylı CSV revizyonunu kaydet, ayrı erişim günlüğü tut. Ham metin ve geçmiş çıktılar yerelde bulunduğundan ileriki ayarlarda arşiv dahil kapalı kayıtlar kullanılmamalı. Son ölçümü mümkünse yöntem tasarımından bağımsız değerlendirici kontrol etmeli. WP-0.3 yalnız tarihsel yeniden üretimdir ve üç seçili folyonun kapsamını genişletmez. Kazara erişim kayda alınır. Etkilenen veri kümesi kör olarak sunulamaz.
