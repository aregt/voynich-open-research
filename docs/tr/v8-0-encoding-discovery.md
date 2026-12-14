# V8.0 | Exp07 | Hangi kodlamalar v101 yapısına yaklaşıyor?

Gate 3.2 bağımsız denetim bekliyor. [Ön kayıt](../../hypotheses/H8.0-encoding-discovery.md)
463afa0, taban 22647e2. DR-004'ten uyarlanan 14 profil, dört dil, 56 hücre.
**Hiçbir hücre bütün bantlara girmedi.** Denenen sabit parametrelerle ortak uyum
hipotezi desteklenmedi. Başka kodlamalar, tarihsel kullanım ve dil kimliği açık kalıyor.

## Yakınlık ve bilgi kaybı

Dört dilin ortalama uzaklığı küçüldükçe uyum artar. Sıralama yalnız geliştirme
(D) verisinden gelir. Doğrulama (V) sıralamayı değiştirmez.

|Profil|D|V|D diller arası aralık|
|---|---:|---:|---:|
|M03 ünsüz iskeleti|1,894|2,209|1,493–2,527|
|M12 birleşme ve son ek|2,011|2,028|1,791–2,142|
|M05 ön/art ayrımı|2,108|2,192|1,988–2,376|
|M01 ve M02|2,207|2,227|2,097–2,346|
|M08 çift harf|3,070|3,192|3,048–3,095|
|M06B_hom|3,396|3,552|3,336–3,440|
|H-V8|3,883|4,156|3,865–3,911|

En yakın D hücresi Latince M03 (1,493). V'de en düşük değer Latince M12
(1,710). Bu son gözlem keşifseldir. Latince M03'te boşluklu entropi 3,118
(hedef 2,644), uzunluk 3,545 (4,302), sıralama ihlali 0,256 (0,158).
M03'te aynı kodun birden fazla açık birime karşılık geldiği örneklerin payı
Türkçede %39,60, Latincede %41,84, İtalyancada %58,42 ve Fincede %53,48.
M12 için sırasıyla %0,88, %7,44, %17,52 ve %1,58. Sözcük veya M08 harf çifti
sınırları verilince sekiz tersinir profilde 198.870 birimin tamamı geri döndü.
M08 sözcük sınırlarını kaybeder. D+V üzerinde gözlenen benzersizlik ve koşullu
entropi, görülmemiş metinde tek çözümü garanti etmez.

M08, M06B_hom ve H-V8 dört dili birbirine yakın, hedeften uzak değerlere taşıdı.
Üçünde de Türkçe D uzaklığı en düşük. Tek örnek ve farklı metin türleri bu
küçük farkı dile bağlamaya izin vermez. M06B_hom D iç entropisi 1,998–2,140
bit ile tasarım hedefine yaklaştı. v101 için ölçülen değer 2,712. Uzunluk
sapması 1,112–1,128 (hedef 1,648), iki işaret aralıklı karşılıklı bilgi
2,431–2,439 bit (hedef 0,713). Şablon, uzak işaretleri fazlasıyla bağımlı kılıyor.

## Yöntem ve sınırlar

[Kaynak ve haklar](../../data/manifests/green_corpora.json) Türkçe resmî
Anayasa metnini (5846 m.31 serbest kullanım), Caesar, Manzoni ve Kivi'nin
Project Gutenberg kamu malı metinlerini belgeler. NFC, Türkçe I/İ dönüşümü,
küçük harf ve alfabetik diziler. Dil başına ilk 5.000 sözcük önce 4.000/1.000
ayrıldı. Latince ve İtalyanca akrabadır. Dört bağımsız aile varsayılmadı.
Tablolar yalnız D'den öğrenildi. Ortak yazım yaklaşımı y'yi ünlü sayar.
Her yazılı ünlü bir çekirdek, aradaki son ünsüz sonraki hecenin başıdır.
En sık 12 son ikili, gerçek çekim ekleri için yaklaşık göstergedir.
[Simülasyonlar](../../src/voynich/encodings/catalog.py) tarihsel alfabelerin
birebir kopyaları değildir. Fanqie parçaları sıklık sıralı sekizli basamaklarla,
görülmemiş parçalar kaçış işaretiyle kodlanır. Homofonlar sabit konum
özetiyle seçilir. Sonuçlara bakarak yeniden ayar yapılmadı.

Exp05'in kilitli v101 okuyucusu HoldoutGuard.permitted_lines ile 2.838/686
kaydı ve 24.088/6.123 tokenı işledi. 11 grubun 962 gövdesi açılmadı.
116v kilit dışında, bilinmeyen sayfa işlemi durdurur. Tüm katmanlar fiziksel
sırada. Tekrar ölçümünde on tokenlık yapay satırlar kullanıldı. Çıktı adedi
ve alfabe büyüklüğü değiştiğinden örneklem yanlılığı özellikle MI'ı etkiler.
[Ölçütler](../../experiments/exp07_v8_0_encodings/metrics.py) her farkı ön kayıt
yarı genişliğine böler, önce grup içi sonra yedi grup arasında kare ortalaması
alır ve karekök uygular. Her iki ayrımda 12 ayrı eşik aranır. Sıralama ihlali
net üstünlük ve komşu değişimleriyle yaklaşık hesaplanır. Bantlar güven aralığı
değildir. Çift sayısı sıfırken verilen sıfır bilgi, kanıt eksikliğini gösterir.

## Yapısal ayırt etme

Her dil ve ilk üç profil için ayrı kiracıda sınıf başına ilk 4.000 D ve 1.000 V
örneği kullanıldı. Sentetik örnek eşinin açık koordinatını yönlendirme için
kullanır. Çiftin sırası tohumlu özetle değişir. Alanlar uzunluk, farklı işaret
sayısı, tekrar örüntüsü, uç eşitliği, komşu tekrar ve uç işaret sayılarıdır.
Tahminde etiket gönderilmez. Aynı v101 örnekleri 12 görevde tekrar kullanılır.

|Motor|Puanlanan / 24.000|Doğru / puanlanan|Çekimser|Hata|
|---|---:|---:|---:|---:|
|NullReferenceEngine|2.247|2.142|21.753|0|
|[BECDA](https://becda.com) HTTP v2|1.802|1.606|22.198|0|

BECDA gerçek örneklerin 241/12.000'ini, sentetiklerin 1.561/12.000'ini
puanladı. %89,12 doğruluk yalnız bu seçilmiş alt kümede geçerli. İki motorda da
hiçbir görev iki sınıfta birden %80 kapsamı geçmedi. **En zor ayırt edilen
aday belirlenemedi.** Düşük kapsam benzerlik kanıtı sayılmaz.

## Yeniden üretim

Python 3.12 ve ADR-001 özel arşivi gerekir. Aşağıdaki son komut isteğe bağlıdır.
Önce saf deterministik hizmette 12 boş kiracıyı yetkilendirin, anahtarı
BECDA_API_KEY aracılığıyla sağlayın. Kiracı biçimi vy6-v80-{dil}-{profil}-{koşu}.
Her seferinde yeni kimlik ve depo dışında yeni bir defter dizini seçin.

~~~sh
python -B scripts/fetch_green_corpora.py
python -B experiments/exp07_v8_0_encodings/run.py
python -B -m unittest discover -s tests
python -B experiments/exp07_v8_0_encodings/run.py --engine becda --becda-url http://127.0.0.1:8085 --run-id audit01 --ledgers ../private-audit01
~~~

[Matris](../../results/v8_0_encodings/encoding_matrix.csv),
[sıralama](../../results/v8_0_encodings/joint_criteria_ranking.csv),
[geri çözüm](../../results/v8_0_encodings/decodability.csv) ve
[çevrimdışı özet](../../results/v8_0_encodings/summary.json) tekrarda bayt özdeş.
[Canlı A](../../results/v8_0_encodings/live/exp07a.json) ve
[canlı B](../../results/v8_0_encodings/live/exp07b.json) temiz, ayrı bellekle
8086'da çalıştı. Her çağrı defterden doğrulandı. Üç CSV özdeş. 24.000 tahminin
yalnız ham kiracı kimliği farklı, dolayısıyla canlı defter ve özet hash'leri
farklıdır. Özel defterler yayımlanmaz. Toplu SHA-256 kayıtları tek başına
bağımsız canlı doğrulama sağlamaz.
