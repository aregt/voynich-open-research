# V7.0 · İşaret sırası, sonekler ve boşluklar

**Gate 3.1 bağımsız denetimi bekleniyor.** [H7.0](../../hypotheses/H7.0-structural-morphology.md) ön kaydı 30f06e8, taban v6.2.0 (22647e2). [English](../en/v7-0-structural-morphology.md)

Metinde işaretlerin sırası güçlü biçimde kısıtlı. Doğrulamada iki yazıçevriminde de işaret çiftlerinin yaklaşık %16’sı en iyi ortak sırayı ihlal etti. Kelime içi karıştırmada bu oran %48–49’a çıktı. İki, üç ve dört konum arayla duran işaretler arasında, uzunluk ve konum korunduğunda da bağımlılık görüldü. **Bu bulgular bir dil, okuma veya ünlü uyumu tanımlamıyor.**

Boşluk testi paragraflarla etiketleri ayırıyor. Paragraflarda gerçek boşlukların iki yanındaki çeşitlilik üç karşılaştırmanın da üzerinde. Etiketlerde bu sonuç tekrarlanmadı. Sonek tahmini ise az sayıda örnekte başarılı. ZL3b’de motor 6.112 örneğin 747’sini puanladı, 651’ini doğru bildi.

## Veri sınırı

[ADR-001](../decisions/ADR-001-scientific-governance-and-data-splits.md) uyarınca D geliştirme (31 grup), V doğrulama (10 grup). Doğrulamanın geçmişte kullanıldığı biliniyor. [P1-01 kaydı](../../data/manifests/holdout_access_log.json) V6.2’deki tek seferlik bellek içi çözümlemeyi belgeliyor. Kapalı kayıtlar o kontrolde tokenlara ayrılmadı ve puanlanmadı. İnsan incelemesi yapılmadı. Bilimsel sonuçlara etkisi sıfırdı.

Exp06, sayfa kimliğini bayt düzeyinde denetleyip aynı 11 grubu ayırdı. v101’de 962, ZL3b’de 50 sayfada 1.126 kapalı gövde çözümlenmedi. Kilitte bulunmayan f116v başlığı ve tek konumu ayrıca dışlandı ve 116r’ye aktarılmadı; bu durum H7.0 ön kaydındaki *"bilinmeyen sayfaları reddet"* kuralından açık bir protokol sapması olarak [f116v zeylinde](../../hypotheses/H7.0-amendment-f116v.md) kayıt altına alındı. Diğer bilinmeyen sayfalar koşuyu durdurur. Ros, 101r ve 101v ilgili birleşik kilit sayfalarına eşlendi. İzinli 176 sayfada v101 için 2.838 + 686, ZL3b için 3.332 + 926 kayıt var. Aynı el yazmasının iki gösterimi bağımsız tarihsel kanıt sağlamaz.

René Zandbergen ve Gabriel Landini’nin [ZL3b](https://www.voynich.nu/data/ZL3b-n.txt) sürümünü [yayıncının CC0 beyanı](https://voynich.nu/roadmap.html#cop) ve [özgün dosyanın SHA-256 kaydı](https://depot.quantumlynxresearch.com/releases/88e258d1-cccb-4ad1-ae2a-e91c3d31b9bf) ile doğruladık. Doğrudan indirmede alan adı çözülemediği için [manifestteki](../../data/manifests/green_transcriptions.json) bayt özdeş aynayı kullandık. Lisans yazıçevrimini kapsıyor.

İzinli kayıtlar özgün baytlarına geri çevrildi. Analizde v101 için Exp03 tokenlarını aynen kullandık. ZL3b’de yorum ve düzen işaretlerini ayırdık, 630 seçenek noktasında ilk okumayı aldık ve 631 alternatifi kullanmadık. 2.211 belirsiz aralığı da sınır saydık. 329 birleşik işareti açtık, 147 sayısal kodu tek birim saydık ve 175 belirsiz işareti koruduk. EVA kod noktaları fiziksel gliflerle birebir örtüşmeyebilir. İki gösterim arasındaki farkların bir kısmı bu tercihlerden kaynaklanabilir. Currier, el ve çizim bölümü için iki metinde de IVTFF sayfa etiketleri kullanıldı. P/L sınıfı her kaynağın kendi konum bilgisinden gelir. Bilinmeyenler toplamda tutuldu.

## Metin profili

N token sayısı, V farklı token sayısıdır. Entropiler bit cinsindendir. h₂_in token içindeki, h₂_sp aynı satırdaki boşluğu geçen sonraki işaretin koşullu entropisidir. Son iki sütun ilk 100 tipin payını ve aynı sayfa ve kesitte önceki iki satırda görülen tokenların oranını verir. Zipf eğimi tüm tiplerde log frekansın log sıraya doğrusal regresyonudur.

| Metin | N | V | h₁ | h₂_in | h₂_sp | MeanL ± SD | Zipf | İlk 100 | Tekrar |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v101 D | 24088 | 8390 | 4,325 | 2,712 | 3,392 | 4,302 ± 1,648 | -0,708 | 0,354 | 0,075 |
| v101 V | 6123 | 3208 | 4,299 | 2,835 | 3,299 | 4,420 ± 1,724 | -0,566 | 0,309 | 0,056 |
| ZL3b D | 24588 | 5728 | 3,893 | 2,085 | 2,946 | 4,955 ± 1,815 | -0,883 | 0,455 | 0,112 |
| ZL3b V | 6326 | 2519 | 3,887 | 2,200 | 2,889 | 5,059 ± 1,848 | -0,713 | 0,399 | 0,073 |

## Yuva, sıra ve sınır testi

H_slot, işaret bilindiğinde ilk, iç veya son konumun belirsizliğidir. Tek işaret başta sayılır. OrdViol eşit olmayan bütün sıralı konum çiftlerinde en düşük terslik payıdır. İki yönde de görülen çiftlerin zorunlu bedelini ayırıp kalan ağırlıklı grafikte döngüleri kırmanın en düşük maliyetini tam sayılı optimizasyonla bulduk. Döngüsüzlük ve sıfır optimizasyon açığı gerekir. Karıştırmada sırayı yeniden kurduk. Bu tek kontrol çekiminden p değeri çıkarılmadı.

| Metin | H_slot | Karışık | OrdViol | Karışık | Boşluk | İç | İkili | Rastgele |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v101 D | 0,798 | 1,442 | 0,147 | 0,488 | 2,985 | 2,644 | 2,918 | 2,937 |
| v101 V | 0,826 | 1,425 | 0,165 | 0,479 | 3,018 | 2,736 | 2,998 | 2,950 |
| ZL3b D | 0,658 | 1,356 | 0,145 | 0,492 | 2,581 | 2,020 | 2,271 | 2,288 |
| ZL3b V | 0,684 | 1,346 | 0,160 | 0,487 | 2,638 | 2,116 | 2,342 | 2,332 |

Son dört sütun ileri ve geri birer işaretlik Harris dallanma entropilerinin ortalamasıdır. Her satırda gerçek boşlukları token içi kesimlerle, boşluksuz satırda her iki işaretten sonraki kesimlerle ve aynı sayıda rastgele kesimle karşılaştırdık. v101 doğrulamasında boşluk ile ikili kesim arasındaki fark yalnızca 0,020 bit. ZL3b’de fark 0,296 bit. Dört toplamda ve dört P kesitinde de üç fark pozitif. Dört L kesitinde de ölçüt geçmedi. ZL3b doğrulamasında etiketlerde yalnız 45 boşluk var. Küçük örneklemin entropi tahminini aşağı çekmesi beklenir. DR-004 için bu sonuç sözcük sınırıyla uyumlu bir ipucu sağlar. Sabit ikili kesim kontrolü olası bütün heceleme kurallarını sınamaz.

| Metin | P / L · N | P / L · OrdViol | A / B · N | A / B · OrdViol |
| --- | ---: | ---: | ---: | ---: |
| v101 D | 21481 / 299 | 0,143 / 0,171 | 5642 / 17018 | 0,174 / 0,129 |
| v101 V | 5167 / 95 | 0,162 / 0,185 | 3252 / 1963 | 0,171 / 0,144 |
| ZL3b D | 22496 / 646 | 0,139 / 0,202 | 5871 / 17210 | 0,162 / 0,125 |
| ZL3b V | 5327 / 324 | 0,152 / 0,195 | 3364 / 2010 | 0,161 / 0,136 |

B’de sıra ihlali A’dan, P’de ise L’den her iki ayrımda ve gösterimde daha düşük. Katmanlar ayrı ayrı süzüldü. El, bölüm, satır biçimi ve örneklem büyüklüğü etkileri ayrıştırılmadı.

## Uzak bağımlılık ve sonek ailesi

Hücreler gözlenen MI / 199 permütasyonun ortalamasını gösteriyor. Sağ işareti aynı uzunluk ve sol konum içinde, boş olmayan soneki ise aynı gövde ve sonek uzunluklarında yer değiştirdik. Son sütun gövdenin ilk işaretiyle sonekin tamamını karşılaştırır.

| Metin | d = 2 | d = 3 | d = 4 | Gövde–sonek |
| --- | ---: | ---: | ---: | ---: |
| v101 D | 0,713 / 0,175 | 0,353 / 0,118 | 0,188 / 0,083 | 1,180 / 0,582 |
| v101 V | 0,645 / 0,184 | 0,336 / 0,158 | 0,247 / 0,174 | 1,338 / 0,736 |
| ZL3b D | 0,919 / 0,179 | 0,529 / 0,122 | 0,263 / 0,069 | 0,624 / 0,252 |
| ZL3b V | 0,856 / 0,149 | 0,504 / 0,116 | 0,275 / 0,081 | 0,718 / 0,347 |

16 birincil hücrenin her birinde gözlenene ulaşan çekim sayısı sıfırdı. Üst kuyruk p = 1/200 = 0,005. Her metin ve ayrımda dört test için Bonferroni sonrası p = 0,020. Bu çözünürlükte daha küçük bir değer bildirilemez. Dört ölçüt de ön kayıttaki ortak imza koşulunu geçti. Tekrarlanan biçimler, yakın işaret zincirleri ve yazıçevrimi tercihleri de bu sonucu üretebilir. Permütasyonlar bu açıklamaları elemez.

Her kesitte 0–2 ön ve 0–3 son işaret çıkaran adaylar ile bölünmemiş biçimi karşılaştırdık. En az iki işaretlik gövdeyi destekleyen biçimlerin frekansı, çıkarılan her işaret için ikiye bölündü. Eşitlikte daha az kesim ve daha kısa önek seçildi. Bu kural sık kısa parçaları kayırabilir. Aynı veride sonek seçimi ve MI ölçümü bağımsız kanıt sağlamaz.

| Metin | Aday | Bölünen token | Gövde | En az iki sonekli gövde |
| --- | ---: | ---: | ---: | ---: |
| v101 D | 72.883 | 20.345 | 1.264 | 234 |
| v101 V | 27.175 | 5.048 | 624 | 108 |
| ZL3b D | 57.596 | 19.803 | 1.104 | 242 |
| ZL3b V | 24.939 | 5.249 | 594 | 112 |

[Paradigma dosyası](../../results/v7_0_morphology/affix_paradigms.json) önek ve sonek sayılarını, gövde başına çeşit dağılımını ve birden çok sonek alan gövdelerin anonim frekanslarını içerir.

## Yapısal tahmin ve çekimserlik

[ADR-002](../decisions/ADR-002-becda-and-evidence-ledger.md) uyarınca her yazıçevrimi için üç ayrı kiracı kullandık. Yalnız D’de öğrenip V’de tahmin ettik. Alanlar ilk 1–2 ve son 1–3 işaret, orta işaret, uzunluk, satır konumu, önceki son ve sonraki ilk işaret ile katmandır. P/L tahmininde katman kaldırıldı. Sonek görevinde son işaret önce gizlendi, bütün yerel alanlar kalan bölümden hesaplandı. Hedef D’nin en sık on son işareti ve diğer sınıfıdır. Bu görev çok işaretli eklerin çözümünü ölçmez.

| Görev | N | Otomatik | ask_human | no_suggestion | Kapsam | Doğru | Doğruluk | Çoğunluk¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v101 A/B | 5215 | 412 | 1091 | 3712 | 0,079 | 277 | 0,672 | 0,485 |
| ZL3b A/B | 5374 | 699 | 1610 | 3065 | 0,130 | 476 | 0,681 | 0,496 |
| v101 P/L | 5262 | 757 | 771 | 3734 | 0,144 | 756 | 0,999 | 0,999 |
| ZL3b P/L | 5651 | 1336 | 1050 | 3265 | 0,236 | 1322 | 0,990 | 0,983 |
| v101 sonek | 6001 | 235 | 1813 | 3953 | 0,039 | 191 | 0,813 | 0,387 |
| ZL3b sonek | 6112 | 747 | 2015 | 3350 | 0,122 | 651 | 0,871 | 0,337 |

¹ D’deki çoğunluk sınıfının aynı puanlanan V altkümesindeki doğruluğu. Kapsam otomatik kararların tüm uygun örneklere oranı. Çekimserler doğruluk paydasına girmez. Her karar defteri SHA-256 zinciriyle doğrulanıp yeniden oynatıldı. [Özet](../../results/v7_0_morphology/summary.json) sınıf başına yolları, tüm doğrulamada çoğunluk başarısını ve manifestleri gösterir.

**P/L başarısı sınıf dengesizliğine duyarlı.** v101’de 95 L örneğinden yalnız biri puanlandı ve yanlış çıktı. ZL3b’de 324 L örneğinin 23’ü puanlandı ve dokuzu doğru çıktı. Satır konumu etiket düzenini dolaylı gösterebilir. ZL3b’de sonek doğruluğu %87,15 iken kapsam %12,22. Bu sonuçlar tam alan eşleşmesi kullanan NullReferenceEngine’e aittir. 8085 üzerindeki yerel sağlık çağrısı zaman aşımına uğradı. HTTP akışı yerel test sunucusunda sınandı. Canlı BECDA performansı ölçülmedi.

## Tip düzeyinde yapısal referans

[V6.2 panelleri](../../data/lexicons/green_v6_2.json) A’da 71, B’de 482 farklı biçim içerir. Her biçim bir kez sayılır. Ham MI küçük listelerde seyrek çiftlerden etkilenir. Boyları dengelenmiş sözlüklerle tekrar içeren metinler doğrudan dil yakınlığı sıralamasına elvermez. Kaynaklar NorthEuraLex v4.1 ve Savelyev–Robbeets v2.1, CC-BY-4.0. [Atıflar](../../data/manifests/green_lexicons.json)

| Tip listesi | MeanL | SD | h₂_in | H_slot | OrdViol | MI₂ | MI₃ | MI₄ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A-arb | 4,521 | 1,124 | 2,347 | 1,265 | 0,358 | 1,339 | 1,228 | 1,927 |
| A-cum | 4,521 | 1,124 | 2,586 | 1,112 | 0,292 | 1,412 | 1,078 | 1,588 |
| A-deu | 4,535 | 1,173 | 2,245 | 0,930 | 0,164 | 1,364 | 1,409 | 1,086 |
| A-fin | 4,535 | 1,173 | 2,565 | 1,047 | 0,291 | 1,169 | 1,261 | 1,004 |
| A-hun | 4,521 | 1,124 | 2,490 | 1,091 | 0,299 | 1,734 | 1,743 | 2,018 |
| A-ita | 4,549 | 1,231 | 2,403 | 0,960 | 0,271 | 1,188 | 1,179 | 0,995 |
| A-khk | 4,521 | 1,124 | 2,476 | 1,101 | 0,273 | 1,287 | 1,325 | 1,231 |
| A-lat | 4,521 | 1,124 | 2,351 | 1,000 | 0,216 | 1,329 | 1,192 | 1,050 |
| A-oui | 4,521 | 1,124 | 2,479 | 0,928 | 0,229 | 1,755 | 1,619 | 1,354 |
| A-pes | 4,521 | 1,124 | 2,227 | 1,100 | 0,295 | 1,557 | 1,449 | 1,861 |
| A-tur | 4,563 | 1,297 | 2,383 | 1,006 | 0,237 | 1,795 | 1,433 | 1,597 |
| B-arb | 5,438 | 1,717 | 2,739 | 1,194 | 0,383 | 0,499 | 0,375 | 0,446 |
| B-deu | 5,463 | 1,764 | 2,907 | 1,009 | 0,276 | 0,571 | 0,482 | 0,484 |
| B-fin | 5,517 | 1,921 | 3,028 | 1,068 | 0,323 | 0,354 | 0,299 | 0,389 |
| B-hun | 5,415 | 1,642 | 3,246 | 1,132 | 0,364 | 0,710 | 0,597 | 0,631 |
| B-ita | 5,481 | 1,802 | 2,908 | 0,937 | 0,297 | 0,463 | 0,410 | 0,365 |
| B-khk | 5,575 | 2,106 | 2,964 | 1,034 | 0,344 | 0,596 | 0,462 | 0,465 |
| B-lat | 5,465 | 1,752 | 2,931 | 1,032 | 0,314 | 0,410 | 0,322 | 0,337 |
| B-pes | 5,664 | 2,233 | 2,898 | 1,056 | 0,322 | 0,730 | 0,510 | 0,585 |
| B-tur | 5,498 | 1,869 | 3,126 | 1,000 | 0,283 | 0,852 | 0,656 | 0,705 |

## Yeniden üretim

Python 3.12.10, NumPy 2.2.6, SciPy 1.16.2 ve yerel v101 arşivi kullanıldı. İlk kurulumda `python -B scripts/fetch_green_transcriptions.py` ile önbelleği hazırlayın. Alternatifler `--mirror` ve indirilmiş dosya için `--source`. Önbelleği `--offline` ile doğrulayabilirsiniz.

```sh
python -B experiments/exp06_v7_0_morphology/run.py
```

Tohum ve sabit karar tarihi 20261216. Akışlar kaynak, ayrım, kesit ve kontrole göre SHA-256 ile ayrılır. [Kesitler](../../results/v7_0_morphology/layer_metrics.csv) ve [MI tablosu](../../results/v7_0_morphology/harmony_mi.csv) bütün karşılaştırmaları içerir. İki çevrimdışı koşunun on yayımlanabilir dosyası ve altı defteri bayt özdeştir. Defterler geçicidir. Saklamak için `--ledgers` ile depo dışında yeni bir dizin verin. Saf deterministik hizmette canlı seçenek `--engine becda --becda-url http://127.0.0.1:8085`. Canlı sonuçlar ayrı dizine yazılır. [Testler](../../tests/test_v7_0_morphology.py) tam yeniden üretimi de kapsar.
