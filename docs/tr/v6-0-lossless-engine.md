# V6.0 · WP-6.2 — Gate 2.1 düzeltmeleri, temiz A–Z sözlük ve kayıpsız deney

Durum: keşifsel bulgu. Dal `v6.0-lossless-engine-and-becda`; Gate 2.1 (`PASS WITH NOTES`, 05fc535) sonrası. `main` birleştirmesi ve `v6.0.0` etiketi Gate 2.2 bağımsız denetimini bekler.

Kod: [clean_az.py](../../src/voynich/lexicon/clean_az.py) · [match.py](../../src/voynich/lexicon/match.py) · [ledger.py](../../src/voynich/evaluation/ledger.py) · [becda.py](../../src/voynich/evaluation/becda.py) · [run.py](../../experiments/exp03_v6_0_lossless/run.py) · [testler](../../tests/test_v6_0_lexicon_and_exp.py)  
Sonuçlar: [lexicon_profile.json](../../results/v6_0_lossless/lexicon_profile.json) · [metrics.json](../../results/v6_0_lossless/metrics.json) · `results/v6_0_lossless/` içinde dört defter manifesti

## 1. Kapatılan Gate 2.1 notları

| Madde | Değişiklik |
|---|---|
| P1-1 defterin üzerine yazılması | `EvidenceLedger` dosyayı `"x"` kipiyle açar. Var olan bir defter veya eski bir manifest koşuyu durdurur. Koşucu eski defterleri yalnız açık `--replace` bayrağıyla siler. |
| P1-2 yarım kalan koşular | `EvidenceLedger` ve `RecordingEngine` bağlam yöneticisidir. İstisnada dosya tanıtıcısı kapanır, bir `abort` kaydı (hata türü ve iletisi) eklenir ve manifest `status: "aborted"` der. `verify`, `ReplayEngine` ve `replay_metrics` yarım defteri reddeder; yalnız `allow_partial=True` ile okunur. Başarısız bir motor çağrısı, yeniden fırlatılmadan önce `error` kaydı olarak yazılır; yeniden oynatma aynı çağrıda `RecordedFailure` verir. |
| P1-3 servis içi ad | BECDA ortam bayrağının adı koddan, testlerden ve ADR'den çıkarıldı. Adaptör nötr bir `semantic_env: str \| None = None` parametresi alır. Manifest `semantic_flag_checked`, `semantic_expected` ve `neural_allowed` alanlarını yazar. `allow_semantic=True` ise `neural_allowed` doğrudur; sabit bir `neural=False` beyanı yoktur. |
| P2 `ReplayEngine.learn` | `DecisionEngine` protokolündeki gibi `date` alır; farklı tarih `ReplayMismatch` verir. `RecordingEngine.learn` da `date` alır ve koşu sabitinden farklı değeri reddeder. |
| P2 çekimserlik | `rule_human_review` ve `rule_reject`, `ask_human` ve `no_suggestion` ile birlikte açık çekimserlik sayılır. Hiçbir zaman puanlanmaz. |
| P2 hijyen testi | `test_public_tree` yerel profil, ev ve `workspace/...` yollarını ve düz yazılmış sırları reddeder. Projeye özel terimler kamusal testte listelenmez; `VOYNICH_PRIVATE_TERMS` ile adı verilen, takip edilmeyen isteğe bağlı bir dosya bunları ekler. |
| P2 ADR-002 | `ardic-original` duman sayısı düzeltildi: 1.519 `UNMAPPED` karakter (bu profilde `d` işaretinin 2 geçişinin değeri yok); diğer üç profilde 1.517. |
| P2 durum ve yollar | AGENTS.md `v5.3.0 / V6.0` gösterir. Kamusal belgeler artık yerel `workspace/...` yolu vermez; yerel DR-001/DR-002 belgelerini adıyla anar. |

Bayrak adı bu dalda 05fc535 işlemesinin geçmişinde durur; `main` dalında yoktur. Geçmişten silmek geçmişi yeniden yazmayı gerektirir; bu iş paketinin kapsamında değildir.

### Gate 2.2 düzeltmeleri

- Kamusal hijyen testi artık projeye özel hiçbir terim taşımıyor.
- Tanımsız bir `semantic_env` bayrağı reddedilir; `semantic_flag_checked` yalnız `0` olarak tanımlı bayrakta doğrudur.
- Canlı BECDA koşuları koşuya özgü kiracı kullanır. Çevrimdışı defterler öncekiyle bayt düzeyinde aynıdır.
- Kontrol karşılaştırması aşağıda tek kaydırma örneği olarak yeniden ifade edildi.

## 2. Temiz A–Z tarihsel Eski Türkçe sözlük

V5.2 bağımsız katmanının %79,38'i A/E/É ile başlıyordu (1.426 anahtarın 1.132'si). Koşucu bu sayıyı V5.2 denetiminden yeniden hesaplar. Üç nedeni vardı. Dirim tezi yalnız Clauson'un A/E/É bölümünü kapsar. Miras Clauson regex'i diğer başlıkların çoğunu kaybetti. V5.2 de yalnız V5 sözlüğünde zaten bulunan anahtarları tuttu.

WP-6.2 katmanı ham kaynaklardan yeniden kurar. Miras regex'i ve türev dosyalarını (`old_turkic_clean*.json`, `old_turkic_merged.json`) kullanmaz.

- **Clauson EDT (`clauson_edt.csv`).** Aday, tek bir başlık biçimi taşıyan satırdır. Bu satırın hemen ardından parantez içinde İngilizce açıklama gelir ya da satır doğrudan bir köken işareti satırını (`D`, `VU`, `PU`, `S`, `F` …) izler. Biçimin başlık olup olmadığına önceki satır karar verir. Reddedilenler: çapraz başvuru ve düzyazı (4.876), açık alıntı içindeki biçimler (803), düzyazıdan sonra gelen işaretsiz ASCII biçimler (765; İngilizce kelime riski), `*` yeniden kurulmuş biçimler (272), `xııı` gibi yüzyıl rakamları (56) ve üç ön madde sayfası. Kabul edilenler: 8.921 satır, 9.031 biçim (eğik çizgili varyantlar ayrıldı), 7.055 anahtar. Bu biçimlerde miras regex 742 kez aynı anahtarı verdi, 4.005 kez baş harfleri kesilmiş bir anahtar verdi, 4.284 kez hiçbir şey vermedi.
- **Starling (`starling_turkic_etymology.json`).** Yalnız `Old Turkic` sütunu kullanılır. Tırnaklı açıklamalar, kaynak etiketleri, notlar ve anlam numaraları silinir. Virgüllü listeler köken etiketi korunarak varyantlara ayrılır. Eğik çizgili seçenekler (8) ve çok kelimeli parçalar (32) reddedilir. 1.031 satır → 1.201 biçim, 1.074 anahtar. V5.2'nin çok biçimli diye ayırdığı 530 satırdan 494'ü artık en az bir biçim verir.
- **Dirim (`330933_entries.json` ve ikinci dökümü).** `ya da` seçenekleri varyant olarak tutulur, kaçak parantezler silinir ve virgüllü varyantlar ayrılır. İç boşluklu, harfsiz, alfabe dışı karakterli veya baş harfi A/E/É dışında kalan (tez kapsamı dışı) anahtarlar reddedilir. Dirim, Clauson'un ön sesli `g`'sini `ġ` olarak yazar: 114 `ġ` anahtarından 102'si bir Clauson `g` başlığıyla, 5'i `ğ` ile eşleşir. Bu yüzden `ġ → g` yalnız Dirim'e uygulanan bir kuraldır. Dirim ve Clauson tek ailedir: ortak anahtar, iki kaynaklı **tek** kayıttır. Dirim 1.102 anahtar verir; 855'i Clauson ile ortak, 247'si yenidir.
- **ATA (`ATA_SPECIFIC_WORDS`, 33 kelime)** ayrı `ata_hypothesis_manual` katmanında kalır. Temiz sözlükte yer almaz ve eşleştirmede kullanılmaz (Kural 5). Bu kelimelerin 23'ü bağımsız anahtar olarak da geçer.

Tek karşılaştırma anahtarına normalleştirme (profilde bildirilir): eşsesli numaraları, `:` uzunluk işaretleri ve tireler silinir; `č→ç, š→ş, ɣ→ğ, ɨ/ï/ĭ→ı, é/ä/ə→e, ḏ→d, q→k, ñ→n` ve benzerleri birleştirilir; Starling'de `j→y`, Dirim'de `ġ→g` uygulanır.

**Profil** (7.638 anahtar; tüm kaynaklar YELLOW olduğu için sözlüğün kendisi yerelde kalır):

| | |
|---|---|
| A/E payı | **%16,95** (1.295 anahtar); V5.2: %79,38 |
| Baş harf A–Z (katlanmış) | K 1.339 · S 881 · Y 842 · A 792 · T 772 · B 758 · E 503 · O 467 · U 412 · C 367 · I 296 · M 79 · D 29 · G 27 · N 20 · X 15 · L 13 · P 10 · V 5 · Z 4 · H 2 · R 2 · W 2 · J 1 |
| Anahtar uzunluğu | 1: 13 · 2: 146 · 3: 636 · 4: 1.189 · 5: 2.496 · 6: 1.597 · 7: 726 · 8: 622 · 9: 140 · 10: 39 · 11+: 34 |
| Köken | yalnız Clauson 5.581 · Clauson+Dirim 751 · Clauson+Starling 619 · üçü birden 104 · yalnız Dirim 232 · Dirim+Starling 15 · yalnız Starling 336 |
| Aile | Clauson ailesi 6.564 · iki aile 738 · yalnız Starling 336 |

Ünlüyle başlayan anahtarlar sözlüğün %32'sidir (A, E, I, O, U; ı, ö, ü dahil). Bu oran, ünlüyle başlayan kelimeleri en başa koyan Clauson sıralamasıyla uyumludur. D, G, L, R gibi baş harflerin az olması Eski Türkçe ses dizimiyle uyuşur. Profil dosyası yalnız sayılar ve özetler içerir: biçim ve açıklama yoktur.

## 3. Kayıpsız deney

**Kapsam.** 2.838 Development ve 686 Validation kaydı (31 + 10 grup), 30.211 token, 130.684 glif. 962 Prospective Hold-out kaydı, tokenlara ayrılmadan önce ayrım durumuna göre atılır. Her motor çağrısı `HoldoutGuard`'dan bir kez daha geçer ve her defter `holdout_access: []` kaydeder.

**Eşleştirme.** Her token, her profil altında kayıpsız bölütlenir. İlk 64 aday yolunun her biri (her profil için aynı bütçe, bildirilen seçenek sırası) ilk `UNMAPPED` öğesine kadar okunur; çünkü eşlenmeyen glifin sesi yoktur. Bu öneki başlatan en uzun sözlük anahtarı köktür. Tokenın sonucu en uzun köküdür (`r0` … `r5+` kutuları). Kök bulunsun ya da bulunmasın her token sayılır. Tabloda arama serbestliğini gösteren bütçe sınırına takılan token sayısı ve eşleşen yol payı da yer alır.

**Kaydedilen kararlar.** Her profil için bir kiracı (`vy6-<profil>-wp62-null`) ve bir defter vardır. Development ile öğrenilir, Validation tahmin edilir. Alanlar: katman (P/L/U), ilk ve son glif, glif sayısı. Kod: kök kutusu. NullReferenceEngine ile varsayılan koşu dış servis gerektirmez. Kayıttan sonra `ReplayEngine` her defteri yeniden oynatır; kararlar ve ölçütler birebir aynı olmalıdır. Geçici klasörde yapılan ikinci koşu bayt düzeyinde aynı defterleri vermelidir. İki denetim de geçti. Defter SHA-256 değerleri `metrics.json` ve manifestlerde yer alır.

### Sonuçlar (Development + Validation, tüm katmanlar)

| Profil | Yol | Sınırlanan | Herhangi kök | Kök ≥3 | Kısa kök payı | Ort. kök harfi | Kelime seçenekli kök ≥3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| v5-legacy | 334.191 | 365 | %69,85 | **%10,01** | %85,67 | 1,270 | 0 |
| ardic-original | 269.518 | 226 | %70,11 | %30,10 | %57,07 | 1,491 | 9.093'ün 7.066'sı |
| neutral-identity | 30.211 | 0 | %0 | %0 | — | 0 | 0 |
| control-rotated | 292.825 | 233 | %70,70 | **%22,25** | %68,52 | 1,595 | 0 |

Her profil, ayrım ve katmanda bildirim dışı karakter kaybı 0, boş dizi 0'dır. `UNMAPPED` karakter sayısı 42.697'dir (`ardic-original` profilinde 42.968).

| Katmana göre kök ≥3 | P (akan metin, 26.648) | L (etiket, 394) | U (diğer düzenler, 3.169) |
|---|---:|---:|---:|
| v5-legacy | %10,23 | %11,42 | %7,92 |
| ardic-original | %31,13 | %16,24 | %23,13 |
| control-rotated | %23,55 | %15,48 | %12,21 |

Development ve Validation aynı yönü gösterir. Kök ≥3 oranı v5-legacy için %9,51 / %11,95, control-rotated için %22,60 / %20,90'dır.

**Defter kararları (6.123 Validation tokenı, NullReferenceEngine).** Çekimserlik / puanlananlarda doğruluk: v5-legacy %56,15 / %96,91 · ardic-original %46,02 / %98,18 · control-rotated %38,89 / %96,15 · neutral-identity %12,71 / %100. Nötr profil önemsiz biçimde tahmin edilebilir (tüm kutular `r0`). Bu sayılar kayıt–yeniden oynatma düzeneğini sınar; bir okuma için kanıt değildir.

### Yorum

1. **Bu deney miras V5 eşlemesi için kanıt vermiyor.** `control-rotated`, aynı seçenek kümelerini başka işaretlere verir. Tokenların %22,25'inde 3 veya daha uzun harfli bir köke ulaşır; `v5-legacy` ise %10,01'inde ulaşır. Bu fark, V5 ile rastlantı arasında ölçülmüş bir açık diye okunmamalıdır. `control-rotated` **tek** bir kaydırma örneğidir: 14 olası kaydırmanın üst ucudur (yaklaşık %4 – %22; Gate 2.2'de denetlendi, sonuç dosyası olarak saklanmadı), dağılımın özeti değildir. Tam bütçe eşli de değildir: `v5-legacy` için 334.191 yola karşı 292.825 yol vardır. V5'in (%10,01) rastgele atama dağılımına karşı kapsamlı sınaması V6.1'e bırakıldı. v5-legacy köklerinin %85,67'si 1–2 harflidir. Geniş eşleşme oranı (tüm fonetik profillerde yaklaşık %70) yalnız kısa Türkçe köklere kolay rastlandığını gösterir. V5 için negatif sonuç korunur (Kural 8).
2. **`ardic-original` üstünlüğü bir yapı etkisidir.** Bu profil `1`, `2` ve `7` işaretlerini tam kelimelere eşler (`bar/var`, `eki`, `yedi/yeti`). Uzun köklü 9.093 tokenının 7.066'sı (%77,7) böyle bir seçenekle başlar. Bu yüzden `control-rotated` profiline göre üstünlüğü bağımsız kanıt değildir.
3. **Etiketler (L)** kısa ve azdır (394 token). Yüksek "herhangi kök" oranları (≈ %86–88) kısa köklerden gelir.

### Sınırlar

- Keşifsel. Kapalı test erişimi, anlamlılık testi ve okuma iddiası yoktur.
- Eşleştirme biçimbilimsiz önek kökleri kullanır. Ek çözümlemesi ve karıştırılmış sözlük kontrolü sonraki aşamadadır.
- Clauson başlıkları OCR'lı bir web metninden gelir. Yapısal kurallar İngilizce ve düzyazı gürültüsünü azaltır ama tümüyle gidermez. Profil her ret sınıfını raporlar.
- Kaynak çizimin ham kod köprüsü hâlâ doğrulanmadı (ADR-002).
- Canlı BECDA koşusu yapılmadı. Tek komutla çalışmaya hazırdır (aşağıda).

## 4. Yeniden üretim

```sh
python -B experiments/exp03_v6_0_lossless/run.py --replace
python -B experiments/exp03_v6_0_lossless/run.py --engine becda --becda-url http://127.0.0.1:8085 --replace
python -B -m pytest -q tests
```

Varsayılan koşu yalnız özel arşivi gerektirir. BECDA veya ağ gerekmez. BECDA koşusu `ledger_becda_*.jsonl` ve `metrics_becda.json` yazar. API anahtarını `--becda-key-env` ile adı verilen değişkenden okur (varsayılan `BECDA_API_KEY`). `--semantic-env AD` verilirse adaptör yerel bir bayrağı denetler; bayrak `0` olarak tanımlı olmalıdır. Her canlı koşu yeni kiracılar kullanır (rastgele koşu kimliği veya `--run-id KİMLİK`; yinelenen kimlik motor belleğini yeniden kullanır). Defterler (`*.jsonl`) ve sözlük (`data/dictionaries/clean_az_v6.json`) YELLOW kaynaklardan türediği için yerelde kalır (ADR-002). Manifestleri, özetleri ve toplu ölçütleri kamusaldır.

## 5. Kabul (Gate 2.2)

- [x] P1-1, P1-2, P1-3 ve tüm P2 maddeleri testleriyle kapandı.
- [x] A/E payı %79,38 → %16,95; tam A–Z profiliyle belgelendi.
- [x] 0 Prospective Hold-out erişimi, 0 bildirim dışı karakter kaybı, Git'te 0 özel yol veya telifli tanım, kamusal ağaçta 5 MB'tan büyük 0 dosya.
- [x] Dört defter için Kayıt–Yeniden Oynatma geçti; bayt düzeyinde aynı yeniden koşu; tüm test paketi geçti.
