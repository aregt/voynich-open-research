# V5.3 · Transkripsiyon ve alfabe denetimi

**Keşifsel bulgu.** V5, 12.464 ayrı yazım biçimini ses üretiminden önce 3.188 diziye indiriyor. Üç geliştirme folyosundaki 446 eşleşmenin 347'sinde seçilen kök bir veya iki harfli (%77,8). Bu sayılar motorun seçeneklerini ve kaybını ölçer. Metnin dili ve çeviri doğruluğu hakkında hüküm vermez.

## Transkripsiyon ve kimlik

UTF-8 kaynak, satır sonları dahil 244.430 bayt olarak aynen yeniden kuruldu. 4.486 satırdaki 4.484 etiketten ikisi yineleniyor. 67v2.outer_ring_east_1 için 1587 ve 1591, _2 için 1588 ve 1592 ayrı kayıtlardır. Anahtar tam kaynak SHA-256 özeti, iki nokta ve 1 tabanlı fiziksel satırdır. Etiket, sayfa, isteğe bağlı görüntü bağı, satır sonu ve gövde korunur. Sözcük sırası 1'den başlar. Gövdedeki Unicode aralığı sıfır tabanlıdır, bitiş hariçtir.

[Dosya envanteri](../../results/v5_3_alphabet/file_inventory.csv) etiketleri ve satır sonlarını içerir. [Gövde tablosunda](../../results/v5_3_alphabet/all_glyphs.csv) nokta dahil 174 ayrı kod noktası var. Bunlar yazmadaki bağımsız glif sayısını vermez. Nokta, virgül, tire ve eşittir dışarıda bırakıldığında 165.905 token karakterinin en az %1'i kadar görülen işaretlerin kümesi [v101 tablosundaki](https://voynichtranscription.co.uk/mappings.php) 17 sık kodla tam örtüşüyor. Örneğin v101'de 8, 9 ve 4 sırasıyla EVA d, y ve q karşılığıdır. Karma büyük/küçük harfler, rakamlar ve genişletilmiş karakterlerle birlikte bu sonuç [Glen Claston v101](https://mail.voynich.nu/transcr.html) ailesini güçlü biçimde destekliyor. Özgün sürüm, aktarım zinciri ve nadir karakterlerin kodlaması doğrulanamadı. Kaynak YELLOW kalır.

Sayısal konumlar P adayı (3.978), açık label/labels konumları L adayı (138). U grubunda 129 dairesel, 79 radyal, 8 sarmal ve 154 diğer kayıt var. Rose bağımsız bir bölge alanıdır, 30 etiket, 11 halka ve 26 diğer kaydı içerir. DR-001'deki 160 birim farklı bir sayım düzeyidir. Bu kurallar görüntüye dayalı paragraf tespiti sağlamaz.

## Köken ve kayıp

[15 kural](../../results/v5_3_alphabet/rules.csv) arşiv motorunun sırasını ve tüm seçeneklerini korur. AhmetArdic.pdf s. 3'teki çizimler ses karşılaştırması, s. 4 hece örneği sağlar. Hiçbiri ham koddan çizime giden bağı doğrulamaz. Örneğin 8 ve d aynı seslere bağlanmış. EVA d karşılığını v101 d koduna da uygulamak proje varsayımıdır. Sayfa 5'te 1 için BAR/VAR, 2 için EKİ ve 7 için YEDİ/YETİ var. Motorun b/bi/v, k/ki, y/ye seçenekleri projeye aittir. Aynı sayfadaki 3 için motorda kural yoktur. Kaynakta geçen bir öneri bağımsız dil kanıtı sayılmaz.

V5 noktada ve boşlukta böler. Tanınmayan kodlar sessizce atılır. Tek karakterli birimler ayrı sayılır. [Üç folyo](../../results/v5_3_alphabet/dev3_glyphs.csv) 22v, 75v ve 108r'dir. Alfabetik ölçüt Python isalpha() sonucudur.

| Ölçü | Üç folyo | Tam kaynak |
|---|---:|---:|
| Satır / sözcük konumu |111 / 915|4.486 / 38.242|
| Kayıplı / alfabetik kayıplı konum |798 / 761|30.381 / 28.539|
| Boş kalan |9|437|
| Atılan karakter / toplam |1.517 / 4.194|54.267 / 165.905|
| Alfabetik karakter kaybı |1.283|45.090|
| Karakter kaybı |%36,17|%32,71|
| Biçim → korunan dizi |579 → 272|12.464 → 3.188|
| Biçim daralması |%53,02|%74,42|

Tam metinde 5.330 baş, 37.013 iç, 11.666 son ve 258 tek karakter kaybı var. Yalnız c, e, h ve C toplam 37.177 kez atılıyor. Daralma, boş dizi dahil bir eksi korunan benzersiz dizi sayısının ham biçim sayısına oranıdır. Virgül, tire ve eşittir ilk sayımdan da çıkarılırsa 544 ve 10.641 biçim kalır. Daralma %50 ve %70,04 olur. İşaretleme kaybı ile glif kaybı tam ayrılamıyor.

## Arama serbestliği

Her tanınan kodun seçenek sayıları çarpıldı ve motorun gerçek çıktısıyla karşılaştırıldı. Boş giriş bir boş yol üretir. Her yolda en uzun uygun tek ek denenir, kökte en az iki harf bırakılır. Tekrarlı konumlar korunur. p95 sıralı dizinin yukarı yuvarlanan 0,95 × n sırasıdır.

| Min / ortanca / p95 / maks | [Üç folyo](../../results/v5_3_alphabet/dev3_paths.csv) | [Tam kaynak](../../results/v5_3_alphabet/all_paths.csv) |
|---|---|---|
| Motor yolları |1 / 8 / 24 / 96|1 / 8 / 32 / 2.048|
| Benzersiz dolu sesler |0 / 8 / 24 / 96|0 / 8 / 32 / 2.048|
| Benzersiz dolu kökler |0 / 6 / 24 / 96|0 / 6 / 32 / 2.048|

8.562 geliştirme yolunda S0 sözlüğüyle tam arama yapıldı. ATA 20, diğerleri 10 puan, ek 3 puan, eşitlikte ilk aday. V5.2 S0'da yaklaşık kazanan yoktu. 838 kısa eşleşme yolu 347 konumda toplandı. Seçilen 15 kök tek, 332 kök iki harfli. [Üç işaret kaldığında](../../results/v5_3_alphabet/dev3_by_length.csv) 4, 8 ve 12 yoldaki kısa seçimler sırasıyla 12/112, 23/124 ve 43/89. Tüm uzunluklar birlikteyken 32 ve üzeri yolda 0/31. Uzunluk ve işaret bileşimi de değişiyor. Nedensellik çıkarılamaz. Tam kaynakta 429.321 yol sayıldı, sözlük taranmadı.

## Fiziksel kilit

[Layfield ve Davis, Tablo 5](https://journals.openedition.org/digitalmedievalist/2331) temelinde 101 taslak grup 52 fiziksel gruba indi. Aşağıdaki sayılar satırdır. Bölümler kaba tabakalardır. Biyolojide uygun tek çift 79–80 kapalı teste ayrıldı. Rose geçmişte incelendiğinden bütünü geliştirmede kaldı. Bu nedenle doğrulama biyolojiyi, iki değerlendirme kümesi de Rose'u temsil etmiyor. Dış kaynak henüz yok. Tarihsel körlük iddiası yok. Teknik kilit Gate 1.2 ve bağımsız onay bekliyor.

| | Dev | Validation | Hold-out | External |
|---|---:|---:|---:|---:|
| Herbal |981|373|396|0|
| Astronomical |165|43|95|0|
| Biological |645|0|174|0|
| Pharmaceutical |48|109|118|0|
| Recipes |744|161|179|0|
| Cosmological/Rosettes |255|0|0|0|
| Σ |2838|686|962|0|

[ADR-001](../decisions/ADR-001-scientific-governance-and-data-splits.md) · [CSV](../../data/manifests/split_locked.csv) · [SHA-256](../../data/manifests/split_locked.sha256) · [Exp02](../../experiments/exp02_v5_3_alphabet_audit/README.md) · [JSON](../../results/v5_3_alphabet/metrics.json)
