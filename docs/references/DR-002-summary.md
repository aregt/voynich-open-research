# DR-002 · Tarihsel Türk dilleri ve kontrol dili sözlükleri

Kaynak belge yerel DR-002 derin araştırma belgesidir (dağıtılmaz; PDF'ten çıkarılmış metin). Aşağıdaki lisans sınıfları ve sayılar belgenin önerileridir. Kaynak sürümleri, lisans beyanları ve sayımlar bağımsız olarak doğrulanmadı. Bu özet yeniden dağıtım izni vermez. WP-6.1 bu kaynaklardan hiçbirini depoya almadı.

## İki kulvar, iki katman

DR-002 sözlükleri iki kulvarda inceliyor:

- **Kulvar 1:** beş tarihsel Türk dili dönemi.
- **Kulvar 2:** Araştırma C kontrol dilleri. Bunlar eklemeli Avrasya dilleri (Moğolca, Macarca, Fince) ile 14.–15. yüzyıl Avrupa ve Yakın Doğu dilleridir (Latince, Orta Yüksek Almanca, İtalyanca, Farsça, Arapça).

Her kulvar iki katmanda ele alınıyor:

| Katman | Tanım | Örnek adaylar (DR-002) |
|---|---|---|
| Katman 1 · dengeli çekirdek | Ortak kavram listesinde 1.000–3.000 madde. Diller arası eşit sözlük büyüklüğü ve tarafsız kavram uzayı sağlar. | NorthEuraLex, IDS, WOLD (Lexibank/CLDF) |
| Katman 2 · tam A–Z | Kök ve lemma düzeyinde tam sözlük. | LiLa Lemma Bank, Kotus, ReM, UD_Italian-Old, Lane; Kulvar 1'de Wilkens 2021 (yalnız PDF) |

**Ana bulgu bir asimetri.** Kontrol dillerinde iki katman için de makinece okunabilir kaynak var. Tarihsel Türk dillerinin hiçbir döneminde doğrulanmış açık lisanslı ve birinci öncelikli biçimde (CSV, TSV, JSON, CLDF, TEI-XML) tam A–Z sözlük bulunamadı. Bu yüzden Türkçe ile kontrol dilleri arasındaki karşılaştırmalar katman ve sözlük boyutu bakımından eşlenmeli. Aksi hâlde kaynak farkı, dil farkı gibi görünebilir (ADR-001 Kural 6).

## Üç lisans sınıfı

| Sınıf | Kapsam (DR-002 önerisi) | Proje kararı |
|---|---|---|
| GREEN | CC-BY-4.0 CLDF çekirdekleri, Kotus (CC BY), doğrulanmış kamu malı baskılar | Hak beyanı, sürüm, atıf, erişim tarihi ve dosya özeti doğrulanana kadar ADR-001 uyarınca YELLOW kalır. Ancak bundan sonra depoya alınabilir. |
| AMBER-Copyleft | Wilkens 2021 ve LiLa (CC BY-SA), ReM, UD_Italian-Old, emMorph, Omorfi, Lane türevleri | MIT veya CC-BY-4.0 altında yeniden lisanslanamaz. Yerelde ve yalıtılmış olarak edinilir. Türev koşulları ayrı incelenir. |
| YELLOW/RED | Telifli veya ticari olmayan (NC) kaynaklar: OpenITI (CC BY-NC-SA), TDK Tarama Sözlüğü, telifli DLT edisyonları vb. | Ham veri yayımlanmaz. Yalnız yerel deney hattında akademik atıfla kullanılır. Paylaşılan tek şey özet istatistiktir. |

ADR-002 açısından: Yalnız GREEN veriden türeyen Kanıt Defterleri yayımlanabilir. AMBER ve YELLOW/RED sözlüklerle üretilen defterler yerelde kalır; dışarıya yalnız toplu ölçütler ve SHA-256 özetleri çıkar. Her sözlük ailesi ayrı bir BECDA kiracısı kullanır.
