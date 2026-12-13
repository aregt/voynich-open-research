# ADR-001 — Scientific governance and data splits / Bilimsel yönetişim ve veri ayrımı

Date / Tarih: 2026-12-13  
Status / Durum — V5.3 technical lock, Gate 1.2 and independent approval pending / V5.3 teknik kilidi, Gate 1.2 ve bağımsız onay bekleniyor.

## V5.3 · [split_locked.csv](../../data/manifests/split_locked.csv)

SHA-256 (UTF-8, LF) `fe165b54e2d78581cb1ded2d8fdc8b8a687480995d8b995daff0e719a4da86b2`

Source / Kaynak SHA-256 `0a96fbcf38e298689589dd8d4d4ba97d4856c2370a94602b83bb1cfd88dbaaae`

[Layfield & Davis, 2026, Table 5](https://journals.openedition.org/digitalmedievalist/2331) · [Q9](https://www.voynich.nu/q09/index.html) · [Q14](https://www.voynich.nu/q14/index.html) · [Q15](https://www.voynich.nu/q15/) · [Q17](https://www.voynich.nu/q17/) · [algorithm / algoritma](../../experiments/exp02_v5_3_alphabet_audit/split.py) · [access / erişim](../../data/manifests/split_access.csv)

**EN.** This lock supersedes the historical draft below. Use extant conjugate leaves, including all recto/verso extensions. Keep f13 and f73 as singletons. Q9 combines 67–68, Q14 retains 85–86–rose. Omit missing leaves. Each alternate transcription inherits the physical group. The lock follows published collation. Exact image-to-locus and IVTFF alignment and hand balance remain unverified.

Use broad section strata by quire, with the herbal sheets 87–90 (pair) and 93–96, 94–95 assigned by illustration. Q9–12 include zodiac and related diagrams. Q14 alone represents Cosmological/Rosettes. Preserve every non-random draft reason as forced Development across the entire sheet. Within each stratum order remaining group keys by the original salted SHA-256 below, using the new hyphenated IDs. Alternate Validation and Prospective Hold-out for seven pairs of groups in Herbal and one pair per other eligible section. Reserve the sole eligible Biological sheet for Hold-out. Remainder Development. This approximates fifths by group, without outcome or line-count tuning.

Development 31/2,838, Validation 10/686, Prospective Hold-out 11/962 (groups/records). External Validation 0, independent source pending. Protect the candidate lock immediately. Exp02 is a pre-activation aggregate audit, never a tuning input. After activation only the independent evaluator may repeat whole-corpus work under logged authorization. Record further access separately. Hash mismatch stops the run. Changes require a new ADR revision and approval.

**TR.** Bu kilit aşağıdaki tarihsel taslağın yerini alır. Mevcut eş yaprakların tüm yüz ve uzantıları birliktedir. f13 ve f73 tek kalır. Q9'da 67–68 birleşir, Q14'te 85–86–rose korunur. Kayıp yapraklara atama yoktur. Alternatif transkripsiyon aynı fiziksel grubu devralır. Kilit yayımlanmış forma düzenine dayanır. Görüntü, konum ve IVTFF'nin birebir eşlenmesi ile yazıcı dengesi doğrulanmadı.

Bölüm tabakaları forma düzeyindedir. Çizimlere göre 87–90 çifti ile 93–96 ve 94–95 çiftleri Herbal kapsamındadır. Q9–12 burçları ve ilişkili diyagramları içerir. Cosmological/Rosettes yalnız Q14'tür. Taslaktaki rastgele olmayan her gerekçe bütün çifti geliştirmeye bağlar. Her bölümde kalan yeni tireli grup adları aşağıdaki eski önekle SHA-256 sırasına girer. Herbal için yedi kez, diğer uygun bölümlerde bir kez sırasıyla doğrulama ve kapalı teste birer grup ayrılır. Biyolojide uygun tek çift kapalı teste gider. Kalanlar geliştirmedir. Hedef yaklaşık beşte birlik grup paylarıdır. Satır sayısı veya sonuçla ayar yapılmaz.

Geliştirme 31/2.838, doğrulama 10/686, ileriye dönük kapalı test 11/962 (grup/kayıt). Dış doğrulama 0, bağımsız kaynak bekleniyor. Aday kilit hemen korunur. Exp02 etkinleşme öncesi toplu denetimdir, ayarda kullanılmaz. Etkinleşmeden sonra tüm metin koşusunu yalnız bağımsız değerlendirici kayıtlı yetkiyle tekrarlayabilir. Sonraki erişimler ayrıca kaydedilir. Özet uyuşmazsa koşu durur. Değişiklik için yeni ADR revizyonu ve onay gerekir.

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
