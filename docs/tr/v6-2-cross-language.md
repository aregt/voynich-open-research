# V6.2 · Çoklu dil karşılaştırması (Araştırma C)

**Hiçbir dil [ön kayıtlı](../../hypotheses/H6.2-cross-language.md) ölçütü karşılamadı. H0 korunur.**
Aynı kayıpsız glif gösterimi, aynı 64 yollu arama ve 10.000 rastgele alfabe
altında Voynich geliştirme ve doğrulama metinleri hiçbir kontrol dilinin en az
üç harfli köklerine aynı paneldeki diğer dillerden anlamlı derecede daha sık
ulaşmadı. Türkçe, Eski Türkçe ve Kumanca hiçbir profilde öne çıkmadı. Sonuç,
metnin anlamı veya dili hakkında bir şey söylemez.

Ön kayıt `e062abf` · başlangıç `v6.1.0` (`7fbbc65`) · Gate 2.4 bağımsız inceleme bekliyor.
[Özet ve testler](../../results/v6_2_cross_language/summary.json) · [Karşılaştırma tablosu](../../results/v6_2_cross_language/language_comparison.csv) · [Sözlük profilleri](../../results/v6_2_cross_language/lexicon_profiles.json) · [English](../en/v6-2-cross-language.md)

## Sözlükler ve bütçe

- GREEN, CC-BY-4.0 CLDF sürümleri, [green_lexicons.json](../../data/manifests/green_lexicons.json)
  içinde SHA-256 ile sabit: NorthEuraLex v4.1 (Dellert vd. 2020) ve
  savelyevturkic v2.1 (Savelyev ve Robbeets 2020). Ham sürümler yerel
  önbellekte kalır. Dengelenmiş paneller atıfla birlikte
  [depodadır](../../data/lexicons/green_v6_2.json).
- Tek bir IPA tablosu her dilin CLDF `Segments` alanını profillerin
  ulaştığı alfabeye çevirir. Uzunluk ve ikincil boğumlanma işaretleri düşer.
  11 dilin bütün segmentleri tabloda tanımlıdır.
- **Panel A (birincil):** 175 ortak Concepticon kavramında 11 sözlük, kavram
  başına bir anahtar, sonra her anahtar uzunluğunda eşit sayı: K = 71.
  Türkçe, Fince, Macarca, Halha Moğolcası, Latince, İtalyanca, Almanca,
  Farsça ve Standart Arapça (NorthEuraLex), Eski Türkçe ve Kumanca (Savelyev).
- **Panel B (ikincil):** dokuz NorthEuraLex dili, 954 kavram, K = 482.
- **OT-v6:** V6.0 temiz A–Z Eski Türkçe sözlüğü (7.638 anahtar, YELLOW,
  yerel), her panelin uzunluk hedeflerine alt-örneklendi. Ayrı etiketlidir.

## Gözlemler

x en az üç harfli köke ulaşan tokenların, y aynı şeyi yapan farklı kelime
tiplerinin payıdır (yüzde). Geliştirmede 24.088 token ve 8.390 tip,
doğrulamada 6.123 token ve 3.208 tip vardır.

### Panel A

| Sözlük | v5-legacy Gel. x / y | ardic-original Gel. x / y | ardic-no-whole-words Gel. x / y | v5-legacy Doğ. x / y | ardic-original Doğ. x / y | ardic-no-whole-words Doğ. x / y |
|---|---:|---:|---:|---:|---:|---:|
| Türkçe | 0,09 / 0,20 | 0,00 / 0,01 | 0,00 / 0,01 | 0,16 / 0,25 | 0,02 / 0,03 | 0,02 / 0,03 |
| Fince | 0,06 / 0,06 | 0,03 / 0,02 | 0,03 / 0,02 | 0,03 / 0,06 | 0,03 / 0,06 | 0,03 / 0,06 |
| Macarca | 2,75 / 0,58 | 2,75 / 0,58 | 2,75 / 0,57 | 3,77 / 0,62 | 3,74 / 0,56 | 3,76 / 0,59 |
| Halha Moğolcası | 0,01 / 0,02 | 0,00 / 0,00 | 0,00 / 0,00 | 0,02 / 0,03 | 0,02 / 0,03 | 0,02 / 0,03 |
| Latince | 0,47 / 0,80 | 0,00 / 0,01 | 0,00 / 0,01 | 0,46 / 0,69 | 0,00 / 0,00 | 0,00 / 0,00 |
| İtalyanca | 0,10 / 0,17 | 0,01 / 0,01 | 0,01 / 0,01 | 0,28 / 0,41 | 0,05 / 0,09 | 0,05 / 0,09 |
| Almanca | 0,03 / 0,07 | 0,67 / 0,94 | 0,00 / 0,00 | 0,03 / 0,06 | 0,75 / 0,75 | 0,00 / 0,00 |
| Farsça | 0,55 / 0,10 | 0,61 / 0,11 | 0,55 / 0,10 | 0,42 / 0,16 | 0,46 / 0,22 | 0,42 / 0,16 |
| Standart Arapça | 0,00 / 0,00 | 0,00 / 0,01 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| Eski Türkçe (Clauson 1972) | 0,01 / 0,02 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| Kumanca (Codex Cumanicus) | 0,03 / 0,07 | 15,46 / 13,21 | 0,01 / 0,04 | 0,08 / 0,16 | 18,13 / 15,74 | 0,07 / 0,12 |
| V6.0 temiz A–Z Eski Türkçe, alt örneklem | 0,10 / 0,11 | 0,00 / 0,00 | 0,00 / 0,00 | 0,24 / 0,12 | 0,00 / 0,00 | 0,00 / 0,00 |

### Panel B

| Sözlük | v5-legacy Gel. x / y | ardic-original Gel. x / y | ardic-no-whole-words Gel. x / y | v5-legacy Doğ. x / y | ardic-original Doğ. x / y | ardic-no-whole-words Doğ. x / y |
|---|---:|---:|---:|---:|---:|---:|
| Türkçe | 1,34 / 0,79 | 0,66 / 0,30 | 0,63 / 0,20 | 1,58 / 1,31 | 0,65 / 0,47 | 0,62 / 0,41 |
| Fince | 0,98 / 0,58 | 0,81 / 1,01 | 0,36 / 0,32 | 1,57 / 0,84 | 0,93 / 1,06 | 0,54 / 0,47 |
| Macarca | 0,20 / 0,41 | 15,70 / 13,68 | 0,07 / 0,12 | 0,26 / 0,47 | 18,28 / 15,99 | 0,11 / 0,19 |
| Halha Moğolcası | 0,00 / 0,01 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| Latince | 0,59 / 0,57 | 0,02 / 0,06 | 0,00 / 0,01 | 0,75 / 0,72 | 0,03 / 0,06 | 0,02 / 0,03 |
| İtalyanca | 3,48 / 1,86 | 3,47 / 2,37 | 2,76 / 1,38 | 4,93 / 2,90 | 4,28 / 3,09 | 3,64 / 2,15 |
| Almanca | 0,67 / 0,43 | 1,11 / 0,70 | 0,32 / 0,07 | 0,46 / 0,47 | 0,88 / 0,75 | 0,18 / 0,12 |
| Farsça | 0,82 / 0,37 | 0,83 / 0,30 | 0,74 / 0,21 | 0,59 / 0,41 | 0,59 / 0,41 | 0,56 / 0,34 |
| Standart Arapça | 0,54 / 0,10 | 0,55 / 0,11 | 0,54 / 0,10 | 0,41 / 0,12 | 0,41 / 0,12 | 0,41 / 0,12 |
| V6.0 temiz A–Z Eski Türkçe, alt örneklem | 0,84 / 0,37 | 1,24 / 1,16 | 0,74 / 0,26 | 0,80 / 0,47 | 1,14 / 1,00 | 0,67 / 0,28 |

## Testler ve karar

Bir sözlüğün özgüllüğü, oranından panelin diğer üyelerinin ortalama oranının
çıkarılmasıdır. Sıfır dağılım H6.1'in A kontrolünden gelir: profilin sıralı
ses kümeleri eşit dallanma sınıfı içinde karıştırılır. Her çekim iki ayrım,
iki panel ve tüm sözlükler için ortaktır; farkın sıfır dağılımı eşleşiktir.
N = 10.000, p = (k+1)/10.001, eşitlikler k'ya dahildir. Birincil aile her
ayrımda 66 testtir (3 profil × 11 sözlük × x, y). Bonferroni için k ≤ 6 gerekir.

- **Birincil:** hiçbir test BH veya Bonferroni düzeltmesini geçmedi. En
  küçük p, `v5-legacy` profilinde Macarca token oranıdır: geliştirmede
  k = 15 (p = 0,0016, q = Bonferroni = 0,106), doğrulamada k = 14
  (p = 0,0015, q = Bonferroni = 0,099). Tip oranında fark yoktur
  (k = 467 ve 497).
- **Türk dilleri:** Türkçe `v5-legacy` altında 11 sözlükte 5., Ardıç
  profillerinde 6.–7. sıradadır. Eski Türkçe tokenların %0,00–0,01'ine
  ulaştı. Kumanca `ardic-original` altında %15,46 (geliştirme) ve %18,13
  (doğrulama) oranına ulaştı; ancak rastgele alfabeler de ortalama 7,93 ve
  9,12 puanlık özgüllük verdi (k = 2.865 ve 2.820). 1, 2 ve 7 `UNMAPPED`
  olunca Kumanca %0,01 ve %0,07'ye düştü.
- **İkincil:** Panel B'de `v5-legacy` altında İtalyanca yalnız doğrulamada
  ve yalnız x için özgüllüğü geçti (k = 4, Bonferroni 0,027); mutlak x iki
  ayrımda da geçti (k = 7 ve 5). Tip oranı ve geliştirme özgüllüğü geçmedi.
  Macarca `ardic-original` altında %15,70 ve %18,28'e çıktı, hazır kelimeler
  olmadan %0,07 ve %0,11'e indi. OT-v6 hiçbir testi geçmedi. İkincil sonuç
  birincil başarısızlığı telafi edemez.
- H/S, x ile aynı p değerlerini verir; çünkü A kontrolü her yol bütçesini
  korur. Karşılaştırma CSV'si her test için H/S, sıra, k, p, q ve Bonferroni
  değerlerini içerir.

`ardic-original` profilinin hazır kelime seçenekleri eşleşmeleri sözlükler
arasında kaydırır (Kumanca, Macarca, Almanca). Rastgele alfabeler de aynı
kümeleri taşıdığı için bu, tek bir atamanın değil seçenek kümelerinin
özelliğidir.

## Kapsam, yeniden üretim ve sınırlılıklar

[Koşucu](../../experiments/exp05_v6_2_cross_language/run.py) · [Puanlayıcı](../../experiments/exp05_v6_2_cross_language/scoring.py) · [Sözlük katmanı](../../src/voynich/lexicon/multilingual.py) · [İndirme](../../scripts/fetch_green_lexicons.py) · [Testler](../../tests/test_v6_2_cross_language.py)

- Transkripsiyonun her okuması `HoldoutGuard.permitted_lines` üzerinden
  geçer. 11 kapalı grubun (962 kayıt) gövdeleri hiç çözülmez; kapalı test
  erişimi sıfırdır. Exp03 artık aynı yolla okur (V6.1 P1-3). Kapalı kayıtta
  bozuk bayt içeren test kalıcıdır. Yeni Exp03 okuyucusunun eskisiyle bir
  kerelik eşdeğerlik denetimi, eski Exp03'ün her koşuda yaptığı gibi kapalı
  gövdeleri bellekte bir kez çözdü; hiçbiri tokenlara ayrılmadı, puanlanmadı
  veya gösterilmedi.
- Yeni puanlayıcı, simülasyondan önce her profil, ayrım, sözlük ve tipte
  Exp04 referans puanlayıcısıyla birebir uyuştu. 10.000 çekim toplu sayımlar
  olarak yayımlandı (`null_draws.csv.gz`); testler her p, q ve kararı
  bunlardan yeniden hesaplar. 24 ve 12 işçili koşular bayt düzeyinde aynı
  çıktı ve defter verdi.
- BECDA hazırlığı: Panel A'nın her sözlüğü için ayrı kiracı ve Kanıt Defteri
  (`v5-legacy`, geliştirmede kök sınıfı öğrenme, doğrulamada tahmin),
  çevrimdışı `NullReferenceEngine` ile kaydedildi, yeniden oynatıldı ve
  doğrulandı. Defterler yerelde kalır (YELLOW transkripsiyon); 12 manifest
  depodadır. `--engine becda --becda-url http://127.0.0.1:8085` aynı
  defterleri canlı tekrarlar.
- Koşudan önce bildirilen sınırlılıklar: NorthEuraLex fiilleri mastar
  biçimindedir, Savelyev biçimleri köktür; Panel A küçüktür (K = 71); IPA
  biçimleri modern veya yeniden kurulmuştur; profiller Türkçe için
  kurulmuştur ve A kontrolü ses envanterini korur; doğrulama kümesi tarihsel
  maruziyete sahiptir.

```sh
python -B scripts/fetch_green_lexicons.py
python -B experiments/exp05_v6_2_cross_language/run.py
python -B -m pytest -q tests
```
