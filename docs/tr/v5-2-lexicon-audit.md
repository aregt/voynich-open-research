# V5.2 · Sözlük denetimi

**Keşifsel bulgu.** DO seçilen 63 konumdan 63 eşleşme düştü, 0 konum başka köke geçti. ATA katmanı kapatılınca 97 eşleşme kaldı. Bu durumda iki kontrol de %5 düzeyinde anlamlı değil.

22v, 75v ve 108r üzerinde 111 satır, 915 konum. S0 arşiv V5, S1 yalnız DO hariç, S2 sıkı filtre ve ATA, S3 aynı filtreyle yalnız bağımsız kaynaklar. Transkripsiyon, alfabe ve morfoloji sabit. Önceki aşamaya göre kayıp, eşleşen kök değişimi ve kazanım ayrı sayıldı.

|Koşul|Anahtar|Eşleşme|%|Kayıp|Kök değişti|Yeni|ATA|Atım|Yaklaşık|
|---|---|---|---|---|---|---|---|---|---|
|S0|7321|446|48,74|–|–|–|90|358|0|
|S1|7320|383|41,86|63|0|0|90|297|0|
|S2|1452|178|19,45|205|14|0|90|116|0|
|S3|1426|97|10,6|81|2|0|0|60|0|

Atım sütunu, bildirim yapılmadan atılan alfabetik karakterler içeren eşleşmiş konumları sayar. V5 önce ATA’ya 20, diğer sözlük adaylarına 10 puan verir. Ek 3 puan getirir. Eşitlikte ilk aday kalır. Yaklaşık arama açık. ATA kapatıldığında bağımsız kaydı da olan biçimler sözlükte kalır.

## Kaynak zinciri ve karantina

CSV’deki 13 sayfadan 6242 anahtar ve tanım birebir üretildi. İlk tanımı sağlayan satır esas alındı. 14 İngilizce mastar kalıbı (DO dahil) ve 4560 ön eki kesilmiş kayıt ayrıldı. Ön bölüm, bölünmüş parçalar, kayıplı normalleştirme ve belirsiz düz metin dışlandı. Yalnız anahtarı tam koruyan, sonunda iki nokta veya tire bulunan biçimler geçti.

Gülşen Dirim’in Clauson A/E/É aktarımının iki dökümü 1155 ham anahtarı paylaşıyor. İlk dosya öncelikli. Yalnız beklenen baş harf, harf dizisi, düzenli uzunluk işareti ve isteğe bağlı sıra öneki kabul edildi. v2 bayt kopyası, merged türetilmiş birleşim. Starling’de yalnız tek biçimli Old Turkic alanı kabul edildi. V5 dışı anahtar eklenmedi.

|Kaynak|Kayıt|Kabul|Karantina|
|---|---|---|---|
|330933 (1)_entries.json|1156|1|1155|
|330933_entries.json|1166|1126|40|
|ATA_SPECIFIC_WORDS|33|33|0|
|old_turkic_clean.json|6242|230|6012|
|old_turkic_clean_v2.json|6242|0|6242|
|old_turkic_merged.json|7350|0|7350|
|starling_turkic_etymology.json|2017|101|1916|

S3’te yalnız Clauson, yalnız Starling ve ortak kayıtlar sırasıyla 1325, 69, 32 anahtar ve 40, 15, 42 eşleşme verdi. ATA ile örtüşen anahtar sayısı 7. Karantina anahtarı dosya özeti ve 1’den başlayan JSON kayıt sırasıdır. Her redde tek öncelikli neden verildi.

## Eşli kontroller

Her koşulda aynı tohum (20261213) ve V5.1 sırası kullanıldı. A aynı sayıda ses seçeneği olan işaretleri değiştirir. B tanınan her farklı dizinin iç sırasını karıştırır. Tekrarlar ağırlıklarını korur. Tam kök kapsamı gözlemle eşit. Tek yönlü p = (≥ gözlem + 1) / (koşu + 1). Çoklu sınama düzeltmesi yok.

|Koşul|Deney|Koşu|Min|Ortanca|Maks|≥ gözlem|p|
|---|---|---|---|---|---|---|---|
|S2|A|500|8|78,5|264|26|0,05389222|
|S2|B|500|55|106,0|179|1|0,00399202|
|S3|A|500|4|66,0|263|163|0,32734531|
|S3|B|500|31|81,0|151|129|0,25948104|

S2’de yalnız B %5 eşiğini geçti. S3’te bu sonuç korunmadı. Filtre geçerli sözcükleri de eleyebilir ve homografları ayıramaz. Kaynak bağımsızlığı ATA listesine göredir. Alfabe hâlâ ATA’ya dayanır. Önceden görülmüş üç folyoda azalan kapsam, hatalı çeviri sayısını veya el yazmasının dilini göstermez.

[JSON](../../results/v5_2_lexicon/metrics.json) · [CSV](../../results/v5_2_lexicon/runs.csv) · [Quarantine](../../results/v5_2_lexicon/quarantine_summary.json)
