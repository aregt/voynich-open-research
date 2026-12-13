# V6.1 · Üç istatistiksel kontrol

**Üç profil de [ön kayıtlı](../../hypotheses/H6.1-null-controls.md) başarı ölçütünün altında kaldı.**
Geliştirmede ve doğrulamada üçü de aynı uzunluktaki kelimelerin aynı
konumlarını karıştıran kontrolü geçti. Hiçbiri eşit sayıda seçenek sunan
rastgele alfabelere karşı anlamlı üstünlük göstermedi. Sonuç, glifler
arasındaki bağımlılıkların eşleşmeyi etkilediğini gösteriyor. Önerilen ses
değerlerini veya metnin dilini doğrulamıyor.

Ön kayıt `d949ae4` · başlangıç `v6.0.0` (`3845081`) · Gate 2.3 bağımsız inceleme bekliyor.
[Özet ve testler](../../results/v6_1_controls/summary.json) · [Ham skorlar](../../results/v6_1_controls/runs.csv) · [English](../en/v6-1-statistical-controls.md)

## Gözlemler

V5, `v5-legacy` profilidir. Özgün, `ardic-original` profilidir.
`ardic-no-whole-words` profilinde 1, 2 ve 7 işaretleri korunur, sesleri
`UNMAPPED` olur. Bu değişiklik hem hazır kelimeleri hem o konumlardan
geçen ses yollarını etkiler. Özgün profilin doğrulamada ulaştığı 1.980
uzun köklü tokenın yalnız 395'i kalır. Farkı yalnızca hazır kelimelerden
doğan yanlış eşleşme sayısı olarak yorumlayamayız.

H en az üç harfli köke ulaşan token sayısı, T bütün tokenlar, S aranan
yolların toplamıdır. H/S, 100 yol başına kaç tokenın uzun köke ulaştığını
yüzde olarak gösterir. Bir token en fazla bir kez paya girer. P akan metin,
L etiket, U diğer düzenlerdir. Katman sütunlarında payda o katmandaki token sayısıdır.

### Geliştirme

| Profil | Token | 3+ kök | H/T (%) | H/S (%) | Herhangi kök (%) | P 3+ (%) | L 3+ (%) | U 3+ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V5 | 24088 | 2291 | 9,51 | 0,964 | 68,26 | 9,56 | 11,71 | 8,80 |
| Özgün | 24088 | 7113 | 29,53 | 3,668 | 68,53 | 30,46 | 15,05 | 22,70 |
| 1/2/7 kapalı | 24088 | 1281 | 5,32 | 0,863 | 45,24 | 5,29 | 8,36 | 5,16 |

### Doğrulama

| Profil | Token | 3+ kök | H/T (%) | H/S (%) | Herhangi kök (%) | P 3+ (%) | L 3+ (%) | U 3+ (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V5 | 6123 | 732 | 11,95 | 1,028 | 76,09 | 13,04 | 10,53 | 5,57 |
| Özgün | 6123 | 1980 | 32,34 | 3,375 | 76,34 | 33,91 | 20,00 | 24,27 |
| 1/2/7 kapalı | 6123 | 395 | 6,45 | 0,875 | 51,30 | 7,12 | 6,32 | 2,44 |

Geliştirmede P/L/U sayıları 21.481 / 299 / 2.308, doğrulamada 5.167 / 95 / 861.
Doğrulama etiketlerinde 1/2/7 kapalıyken yalnız 6 uzun eşleşme vardır.
Tek bir ek eşleşme oranı yaklaşık 1,05 yüzde puan değiştirir.

## Kontroller ve karar

- **A** Her glifin alternatif sayısını ve seçenek kümelerinin iç sırasını koruyarak
  kümeleri rastgele dağıtır. Tek üyeli sınıflar sabittir. T ve S değişmediği için
  iki ölçütün p değerleri aynıdır. V5'in gözlenen oranına ulaşan veya onu aşan
  500 atamanın sayısı geliştirmede 309, doğrulamada 315'tir.
- **B** Her ayrım ve katmanda eşit uzunluktaki kelimelerin her glif sütununu
  bağımsız karıştırır. Konum frekansları aynen kalır. Komşu gliflerin birlikte
  görülme sıklığı değişebilir.
- **C** Her ayrım ve katman için iki başlangıç ve bir bitiş işaretiyle ikinci
  dereceden karakter Markov modeli kurar. Son iki glife bağlı geçişler ve
  tam istenen uzunlukta bitme olasılığıyla örnekler. Kelime uzunlukları
  birebir korunur. Örneklerde ikili ve üçlü sayımları dalgalanır. Model aynı
  veriye uyarlandığı için p değerleri model tabanlı yaklaşık karşılaştırmalardır.

Her kontrol için 500 çekim yapıldı. Birincil aile her ayrımda 18 test içerir.
Tek yönlü p = (k+1)/501 hesabında eşitlikler k'ya dahildir. Başarı için
iki ölçütün de her iki ayrımda üç kontrol ortalamasını aşması, hem
Benjamini–Hochberg q hem Bonferroni p değerlerinin en fazla 0,05 olması gerekir.
500 çekimde birincil Bonferroni eşiğini yalnız k=0 geçebilir.
P, L ve U ayrı 18'li, herhangi bir kök oranı her ayrım ve katmanda ayrı 9'lu
ikincil ailelerdir. Aileler genelinde tek bir FDR güvencesi yoktur.
Bağımlı testler BH yorumunu sınırlar.

Tablodaki ortalamalar kontrol koşularına aittir. Son üç sütunda ilk sayı H/T,
ikincisi H/S içindir. Hesaplamada yuvarlama yapılmadı.

### Geliştirme

| Profil | Kontrol | H/T ort. (%) | H/S ort. (%) | p | BH q | Bonferroni p |
|---|---|---:|---:|---:|---:|---:|
| V5 | A | 11,09 | 1,124 | 0,6188 / 0,6188 | 0,6188 / 0,6188 | 1,0000 / 1,0000 |
| V5 | B | 7,72 | 0,734 | 0,0020 / 0,0020 | 0,0036 / 0,0036 | 0,0359 / 0,0359 |
| V5 | C | 8,85 | 0,897 | 0,0020 / 0,0020 | 0,0036 / 0,0036 | 0,0359 / 0,0359 |
| Özgün | A | 24,09 | 2,993 | 0,2954 / 0,2954 | 0,3323 / 0,3323 | 1,0000 / 1,0000 |
| Özgün | B | 26,62 | 2,936 | 0,0020 / 0,0020 | 0,0036 / 0,0036 | 0,0359 / 0,0359 |
| Özgün | C | 28,73 | 3,581 | 0,0080 / 0,0100 | 0,0131 / 0,0150 | 0,1437 / 0,1796 |
| 1/2/7 kapalı | A | 3,31 | 0,537 | 0,2076 / 0,2076 | 0,2669 / 0,2669 | 1,0000 / 1,0000 |
| 1/2/7 kapalı | B | 1,87 | 0,268 | 0,0020 / 0,0020 | 0,0036 / 0,0036 | 0,0359 / 0,0359 |
| 1/2/7 kapalı | C | 4,64 | 0,761 | 0,0020 / 0,0020 | 0,0036 / 0,0036 | 0,0359 / 0,0359 |

### Doğrulama

| Profil | Kontrol | H/T ort. (%) | H/S ort. (%) | p | BH q | Bonferroni p |
|---|---|---:|---:|---:|---:|---:|
| V5 | A | 14,11 | 1,214 | 0,6307 / 0,6307 | 0,6307 / 0,6307 | 1,0000 / 1,0000 |
| V5 | B | 9,09 | 0,743 | 0,0020 / 0,0020 | 0,0051 / 0,0051 | 0,0359 / 0,0359 |
| V5 | C | 11,24 | 0,974 | 0,0379 / 0,0619 | 0,0758 / 0,1114 | 0,6826 / 1,0000 |
| Özgün | A | 26,27 | 2,742 | 0,3034 / 0,3034 | 0,3413 / 0,3413 | 1,0000 / 1,0000 |
| Özgün | B | 28,88 | 2,691 | 0,0020 / 0,0020 | 0,0051 / 0,0051 | 0,0359 / 0,0359 |
| Özgün | C | 31,67 | 3,330 | 0,1078 / 0,2355 | 0,1764 / 0,3028 | 1,0000 / 1,0000 |
| 1/2/7 kapalı | A | 4,02 | 0,545 | 0,2355 / 0,2355 | 0,3028 / 0,3028 | 1,0000 / 1,0000 |
| 1/2/7 kapalı | B | 2,56 | 0,304 | 0,0020 / 0,0020 | 0,0051 / 0,0051 | 0,0359 / 0,0359 |
| 1/2/7 kapalı | C | 5,71 | 0,782 | 0,0020 / 0,0080 | 0,0051 / 0,0180 | 0,0359 / 0,1437 |

**C kontrolünde** 1/2/7 kapalı profil geliştirmede iki ölçütü de geçti.
Doğrulamada H/T geçti, H/S için üç çekim gözleme ulaştı veya onu geçti
(q=0,0180, Bonferroni p=0,1437). Payda değişince karar da değişiyor.
Özette her testin k değeri, standart sapması, z skoru ve gözlemin 500
çekimle karşılaştırıldığı Cliff deltası yer alır. Bunlar belge grupları
arasındaki belirsizliği ölçmez.

## Kapsam ve yeniden üretim

[Koşucu](../../experiments/exp04_v6_1_controls/run.py) · [Üreteçler](../../src/voynich/statistics/null_models.py) · [Düzeltmeler](../../src/voynich/statistics/corrections.py) · [Testler](../../tests/test_v6_1_controls.py)

- Geliştirme 31 grup ve 2.838 kayıt, doğrulama 10 grup ve 686 kayıt.
  Kaynak dosyanın tamamı bütünlük özeti ve sayfa yönlendirmesi için bayt
  olarak okunur. HoldoutGuard kapalı 11 grubun 962 gövdesini metne çevirmeden
  dışlar. İzin istisnası, kapalı metin analizi ve eğitim erişimi sıfırdır.
  Doğrulama daha önce kullanılmıştır.
- V6.0 temiz A–Z sözlüğü 7.638 anahtardır. ATA_SPECIFIC_WORDS eklenmez.
  Her tokenda ilk 64 yol taranır. İlk eşlenmemiş glife kadar olan ses
  dizisinin en uzun sözlük öneki alınır. Yinelenen yollar bütçeye dahildir.
  Biçimbilim, anlam denetimi, BECDA ve LLM puanlaması yoktur.
- Gözlemler doğrudan V6.0 motorundan gelir. Kontrollerde aynı öneki
  tekrarlayan yolların sayısı korunur ve kök araması önbelleğe alınır.
  Gözlenen 18 profil × ayrım × katman hücresinde iki hesap birebir uyuştu.
- CPython 3.12, standart kütüphane, sabit tohum `20261214`. Özel arşiv
  gerekir. Yerel sözlük yoksa yalnız sözlük kaynaklarından bellekte kurulur.
  Aynı A ataması iki ayrımda, aynı B/C metinleri üç profilde kullanılır.
  1.500 çekim 36.000 toplu satır verir. 10 ve 7 işçiyle iki tam koşuda
  CSV ve JSON bayt düzeyinde eşleşti. Hakları sınırlı veri yayımlanmaz.

```sh
python -B experiments/exp04_v6_1_controls/run.py
python -B -m pytest -q tests
```

V6.0 bakımında yeniden oynatma başarısız çağrıları ayrı sayar, bilinmeyen
parti boyutundan tahmin sayısı türetmez. Exp03 eski defter veya manifesti
sözlük ve profil yazımından önce denetler. V5.2 regresyon tarayıcısı yalnız
üç geliştirme sayfasının süzülmüş kopyasını alır. Özel terim denetiminde
`VOYNICH_PRIVATE_TERMS` yerel listeyi gösterir.
