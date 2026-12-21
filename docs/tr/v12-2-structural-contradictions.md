# V12.2 / Exp16 — Üç Yapısal Çelişki ve Doğal Dil Ayrımının Görülmemiş Validation Doğrulaması

- **Ön kayıt:** [H12.2-structural-contradictions.md](../../hypotheses/H12.2-structural-contradictions.md) (Commit `f485aa7`, LF SHA-256 `c5a9eb288d0fcb48e9557c43d13e47334d681498328e5e677792f29d1d137d1a`, Commit 2'de değiştirilmedi)
- **Dal:** `v12.2-structural-contradictions` (`main` `66f297a`, etiket `v12.1.0` tabanlı)
- **Sabit tohum ve karar tarihi:** `20261226`
- **Veri izolasyonu:** İki aşamalı bayt-düzeyinde ayrıştırma (`HoldoutGuard` + `ivtff.parse`). Aşama 1 yalnızca `Development` (`31` fiziksel grup, `2.646` `P`-katmanı satırı, `22.496` token) lokuslarını çözdü; `14` adımlık BPE birleştirme tablosunu (`bpe14_sha256 = ed67076acb9072c4fbd7c24b55e3bb14737d1a72cd348a4eb88cd7a1d38db55c`) ve V12.0 `R1_merge` kurallarını (`17` kural, `r1_rules_sha256 = 9ac1c4fe91c7a43659c9ffaae15a5691470e88ea89566ee96a2398a562ff5ad2`, birleşik `freeze_sha256 = 100b5bf237deec17f4dea2d6464463ccd9664944b81a8f741fcd4ed099231e67`) dondururken `926` `Validation`, `1.126` `Prospective Hold-out` ve `1` `f116v` lokusunu gövdesi çözülmeden atladı. Aşama 2 yalnızca `Validation` (`10` fiziksel grup, `622` `P`-katmanı satırı, `5.327` token, `4.705` bitişik çift; `3.332` `Development`, `1.126` `Prospective Hold-out` ve `1` `f116v` lokusu çözülmeden atlandı) lokuslarını çözdü. `holdout_access = []`.
- **Yayımlanan çıktılar:** [summary.json](../../results/v12_2_structural_contradictions/summary.json) ve [metrics.csv](../../results/v12_2_structural_contradictions/metrics.csv) (`40` satır, kanonik UTF-8 LF, `0` CRLF, SHA-256 `c9744ff0ecc7d362dbc8c26486cc3c3ff743f004c5b243cba805fddd798793c4`).
- **Denetim ve Provenans Şerhi (`VO-Audit-V12.2-Claude`, `PASS WITH NOTES`):**
  - *P1-1 (Ham Validation değerlerinin önceki yayını):* Validation ham `H2 = 2,1519` bit ve `mean_len = 5,0133` değerleri `H12.2` ön-kaydından önce `v12.0.0` ve `v12.1.0` sürümlerinde yayımlanmıştı; dolayısıyla ham eşik geçişi kör bir doğrulama kanıtı değildir. Validation üzerinde yeni ölçülen doğrulayıcı bileşen yalnızca **Aşama 1 dondurulmuş `BPE-14` (`H2 = 3,0946`, `mean_len = 3,1962`)** testidir (ham eşik hariç tutulsa da resmi `H12_2A_PARTIAL` kararı değişmez).
  - *P2-2 / P2-3 / P2-4 (Duyarlılık ve kapsam):* 5 tekrarlı verbose benzetimlerinde dil geçiş sayıları tohuma duyarlıdır (basit tekdüze verbose model "imkânsız" yerine "çok düşük olasılıklı" olarak yorumlanmalıdır); `H12.2-b` birincil `PASS` kararı yalnızca **Development El 2** ile sınırlıdır (bağımsız 300 rastgele bölümlemede `prefix2` sağlam `p = 0,010`, `suffix2` tekdüze rastgele bölümlemede sınırda `p = 0,51`; Validation Currier B'de ikisi de rastgelenin altındadır).

---

## Yönetici Özeti

| Hipotez | Doğrulayıcı Kapsam | Ön-Kayıt Kararı | Temel Sayısal Bulgu |
|---|---|---|---|
| **H12.2-a** (Uzunluk–Entropi Çelişkisi) | Görülmemiş Validation (`622` P-satırı) + 4 GREEN düzyazı kontrolü (`4.000`'er kelime) | **`H12_2A_PARTIAL`** | **Validation Voynich iki eşiği de kesin biçimde geçti:** Ham `H2 = 2,1519` bit (`<= 2,25`), `mean_len = 5,0133` (`<= 5,50`); dondurulmuş BPE-14 `H2 = 3,0946` bit (`>= 2,90`), `mean_len = 3,1962` (`<= 3,40`). GREEN kontrollerinde `4/4` dil düz metin eşiğini geçti (`4,72–6,74` harf, `3,05–3,23` bit) ve `3/4` dil (`la`, `it`, `fi`) `H2 <= 2,25` düzeyine ancak `9,43–15,99` glif/kelime (`>= 8,50`) ile inebildi. Resmi kararın `H12_2A_PARTIAL` olmasının tek nedeni, Türkçe'nin (`tr`, `33` harfli alfabe) `x2,5` genişletmede dahi (`17,3862` glif/kelime) `H2 = 2,3041 > 2,25` üzerinde kalmasıdır — bu sonuç basit verbose şifre çelişkisini zayıflatmak yerine daha da keskinleştirir. |
| **H12.2-b** (Ek-Taşımalı Konu Sinyali, Eşleşmiş-K Kontrollü) | Birincil: Dev El 2 `Bio-B` (`15` sayfa) vs. `Herbal-B` (`12` sayfa), `999` permütasyon. İkincil: Val Currier B (`4` vs. `4` sayfa, kesin `C(8,4)=70`) | **`H12_2B_PASS`** | Birincil Dev El 2'de (tüm görünümlerde `p = 0,001`), **hem** `prefix2` (`5,3611x` vs. eşleşmiş-K rastgele `4,5128x`, `z = +2,03`, `25/25` bölümlemeyi geçti) **hem** de `suffix2` (`4,7553x` vs. eşleşmiş-K rastgele `4,5843x`, `z = +0,40`, `18/25`) eşleşmiş-K rastgele kontrolünü aştı (`H12_2B_PASS`); ancak ham `1,83x -> 4,76x` son-ek sıçramasının ~%94'ü sözcük-dağarcığı sıkışmasından (`1.510 -> 113`) kaynaklanmaktadır. İkincil el-karışık Validation Currier B'de (`$H=2` vs. `$H=3`, kesin `p = 0,0286`), **her iki** ek de (`suffix2` `1,8965x` vs. `2,2150x`; `prefix2` `1,9090x` vs. `2,2218x`) eşleşmiş-K rastgele bölümlemelerin *altında* kaldı (`1/25`). |
| **H12.2-c** (Bitişik Tekrar Bastırmasının Yokluğu) | Görülmemiş Validation (`R0_raw`, `R1_merge`, `622` P-satırı) + 4 GREEN düzyazı kontrolü (`fixed_8` + `val_template`, `199` permütasyon) | **`H12_2C_FAIL`** | Validation Voynich, Development'taki `1,0053` (`R0`) / `1,0249` (`R1`) değerinden **`0,8001`** (`R0`, `26/4.705`, `p = 0,125`) ve **`0,8149`** (`R1`, `24/4.429`, `p = 0,140`) düzeyine geriledi — istatistiksel olarak anlamlı bir bastırma görülmemesine (`p > 0,12`) ve `4/4` doğal dilin tamamının üzerinde kalmasına (`0,0000–0,7666`, ort. `0,2180`) karşın ön-kayıtlı `>= 0,85` eşiğinin altında kaldı; ayrıca diyalog ağırlıklı Fince metin (`fi`, `0,7666`) `<= 0,70` eşiğinin üzerinde çıktı (`3/4` GREEN geçti). |

---

## 1. H12.2-a — Uzunluk–Entropi Çelişkisi (Basit Verbose Şifre Yanlışlaması)

### 1.1 Aşama 1 Dondurulmuş BPE-14 Tablosu (`Development` `R0_raw`, `2.646` `P`-Satırı, `22.496` Token)

Deterministik 14 birleştirme (`bpe14_sha256 = ed67076acb9072c4fbd7c24b55e3bb14737d1a72cd348a4eb88cd7a1d38db55c`):
`ch` (`6.399`), `dy` (`4.378`), `ai` (`4.032`), `ok` (`3.785`), `ol` (`3.212`), `ee` (`3.119`), `sh` (`2.915`), `in` (`2.573`), `che` (`2.537`), `aiin` (`2.338`), `qok` (`2.148`), `ot` (`2.020`), `ar` (`1.914`), `al` (`1.686`).

### 1.2 Voynich Development ve Görülmemiş Validation (`622` `P`-Satırı, `5.327` Token)

| Bölme | Temsil | Kelime | Dağarcık | `mean_len` | `H1` (bit) | `H2` (bit) | Ön-Kayıt Eşiği | Durum |
|---|---|---:|---:|---:|---:|---:|---|---|
| Development | `raw` | 22.496 | 39 | 4,9880 | 3,9073 | 2,0413 | Betimsel | — |
| Development | `bpe14` (öğrenilen) | 22.496 | 53 | 3,0844 | 4,7859 | 3,0499 | Betimsel | — |
| **Validation** | **`raw`** | **5.327** | **38** | **5,0133** | **3,9172** | **2,1519** | `H2 <= 2,25` ve `len <= 5,50` | **GEÇTİ** |
| **Validation** | **`bpe14` (dondurulmuş)** | **5.327** | **52** | **3,1962** | **4,7381** | **3,0946** | `H2 >= 2,90` ve `len <= 3,40` | **GEÇTİ** |

### 1.3 GREEN Doğal Dil Düz Metin ve Verbose Kontrolleri (`4.000`'er Kelime, `5` Tekrar Ortalaması)

| Dil | Düz Metin `len` / `H2` | Verbose `x1,5` `len` / `H2` | Verbose `x2,0` `len` / `H2` | Verbose `x2,5` `len` / `H2` | `H2 <= 2,25` Oranları | `H2 <= 2,25`'te En Küçük `len` | Çelişki Kontrolü |
|---|---:|---:|---:|---:|---|---:|---|
| `la` (Latince) | `5,8813` / `3,1383` | `8,6063` / `2,2771` | `12,2238` / `2,0380` | `14,5845` / `2,1207` | `2.0`, `2.5` | `12,2238` (`>= 8,50`) | **GEÇTİ** |
| `it` (İtalyanca) | `4,7178` / `3,0547` | `6,7944` / `2,3268` | `9,4349` / `2,0787` | `11,8771` / `2,1321` | `2.0`, `2.5` | `9,4349` (`>= 8,50`) | **GEÇTİ** |
| `fi` (Fince) | `6,2455` / `3,2319` | `9,6406` / `2,2793` | `12,1714` / `2,1871` | `15,9910` / `2,1156` | `2.0`, `2.5` | `12,1714` (`>= 8,50`) | **GEÇTİ** |
| `tr` (Türkçe) | `6,7400` / `3,1479` | `10,7570` / `2,3524` | `12,1392` / `2,3822` | `17,3862` / `2,3041` | *yok* | *yok* (`17,39`'da bile `H2 > 2,25`) | **RESMİ BAŞARISIZ**\* |

\* *Ön-kayıtlı kural `{1,5, 2,0, 2,5}` oranlarından en az birinin `mean_H2 <= 2,25` düzeyine ulaşmasını gerektirdiği için resmi karar **`H12_2A_PARTIAL`** (`3/4` GREEN geçiş) oldu. Bilimsel açıdan Türkçe çelişkiyi daha da şiddetlendirmektedir: `33` harfli alfabe `17,39` glif/kelime genişlemesinde bile (`Validation` Voynich'in `3,47` katı) `H2 <= 2,25` düzeyine inememektedir.*

---

## 2. H12.2-b — Ek-Taşımalı Konu Sinyali (Eşleşmiş Sözcük-Dağarcığı Kontrollü)

### 2.1 Birincil Kontrollü Karşılaştırma: Development El 2 (`$H=2`, `Bio-B` 15 Sayfa / `4.709` Token vs. `Herbal-B` 12 Sayfa / `1.387` Token; `999` Permütasyon, `p_min = 0,001`)

| Görünüm | `K` (Dağarcık) | `JSD_obs` (bit) | `JSD_null` Ort. | `oran` (`obs / null`) | `p_perm` | Eşleşmiş-K Rastgele Ort. `oran` (`SD`, `[min, maks]`) | `fark` (`ek - rast.`) | 25 Bölümlemeye Göre `z` | Geçilen Bölümleme |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `word` | 1.510 | 0,4679 | 0,2561 | 1,8269x | 0,0010 | — | — | — | — |
| `stem` | 903 | 0,3188 | 0,1550 | 2,0572x | 0,0010 | — | — | — | — |
| **`suffix2`** | **113** | **0,1021** | **0,0215** | **4,7553x** | **0,0010** | **`4,5843x`** (`0,4315`, `[3,6014, 5,7182]`) | **+0,1710** | +0,40 | 18 / 25 |
| **`prefix2`** | **132** | **0,1450** | **0,0270** | **5,3611x** | **0,0010** | **`4,5128x`** (`0,4170`, `[3,8983, 5,3343]`) | **+0,8482** | **+2,03** | **25 / 25** |

- **Birincil Doğrulayıcı Karar:** **`H12_2B_PASS`** (hem `suffix2` hem `prefix2` `p = 0,001 <= 0,01` verir ve eşleşmiş-K rastgele kelime bölümlemesinin ortalama oranını aşar).
- **Kritik yöntemsel bulgu:** `1.510` kelimeyi rastgele `113` veya `132` sınıfa indirgemek JSD oranını kendiliğinden `1,83x`'ten `4,51x–4,58x` düzeyine çıkarır. Dolayısıyla ham `suffix2` sıçramasının (`1,83x -> 4,76x`) ~%94'ü sözcük-dağarcığı boyut sıkışmasından gelir (`+0,17x` artık, `z = +0,40`, `18/25` bölümleme); buna karşın **`prefix2` gerçekten rastgele kelime sıkışmasının üzerinde konu sinyali taşır** (`+0,85x`, `z = +2,03`, `25/25` eşleşmiş rastgele bölümlemenin tamamını geçer).

### 2.2 İkincil Örneklem-Dışı Kontrol: Validation Currier B (`Herbal-B` 4 Sayfa / `396` Token, `$H=2` vs. `Pharma-Recipes-B` 4 Sayfa / `1.614` Token, `$H=3`; Kesin `C(8,4) = 70`)

| Görünüm | `K` (Dağarcık) | `JSD_obs` (bit) | `JSD_null` Ort. | `oran` (`obs / null`) | Kesin `p` (`n_ge / 70`) | Eşleşmiş-K Rastgele Ort. `oran` (`[min, maks]`) | `fark` (`ek - rast.`) | 25 Bölümlemeye Göre `z` | Geçilen Bölümleme |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `word` | 1.009 | 0,6341 | 0,5215 | 1,2159x | 0,0286 (`2/70`) | — | — | — | — |
| `stem` | 627 | 0,4277 | 0,3355 | 1,2748x | 0,0286 (`2/70`) | — | — | — | — |
| `suffix2` | 87 | 0,1086 | 0,0573 | 1,8965x | 0,0286 (`2/70`) | `2,2150x` (`[1,7099, 2,5824]`) | -0,3185 | -1,48 | 1 / 25 |
| `prefix2` | 110 | 0,1295 | 0,0679 | 1,9090x | 0,0286 (`2/70`) | `2,2218x` (`[1,8922, 2,6189]`) | -0,3128 | -1,58 | 1 / 25 |

- **Ön-kayıtlı şerhler:** (i) Kesin `C(8,4)=70` sayımında `p <= 0,01` erişilemezdir (`p_min_kombinatorik = 1/70 = 0,0143`, simetrik `JSD(A, B) == JSD(B, A)` nedeniyle `p_min_sim = 2/70 = 0,0286`; her görünüm `35` sırasız bölme içinde `1.` sırada yer alır); (ii) `Herbal-B` (`$H=2`) vs. `Pharma-Recipes-B` (`$H=3`) kâtip eliyle tam karışmıştır (`0` ortak el). Eşleşmiş-K sözcük dağarcığı kontrol edildiğinde Validation Currier B'de **ne** `suffix2` **ne** de `prefix2` rastgele kelime sınıfı sıkışmasını aşamaz (ikisi de yalnızca `1/25` bölümlemeyi geçer).

---

## 3. H12.2-c — Bitişik Özdeş Kelime Tekrar Bastırmasının Yokluğu (`199` Satır-İçi Permütasyon)

| Korpus | Katman / Çerçeve | Satır | Bitişik Çift | Gözlenen | `rep_obs` | `rep_exp` | `suppression_ratio` | `p_suppress` | Eşik Kontrolü |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Voynich `ZL3b` `P` | Development `R0_raw` | 2.646 | 19.850 | 204 | 0,010277 | 0,010223 | 1,0053 | 0,5500 | Betimsel |
| Voynich `ZL3b` `P` | Development `R1_merge` | 2.646 | 18.763 | 191 | 0,010180 | 0,009933 | 1,0249 | 0,6450 | Betimsel |
| **Voynich `ZL3b` `P`** | **Validation `R0_raw`** | **622** | **4.705** | **26** | **0,005526** | **0,006907** | **0,8001** | **0,1250** | `< 0,85` (**KALDI**) |
| **Voynich `ZL3b` `P`** | **Validation `R1_merge`** | **622** | **4.429** | **24** | **0,005419** | **0,006650** | **0,8149** | **0,1400** | `< 0,85` (**KALDI**) |
| GREEN `la` | `fixed_8` (`val_template`) | 500 (490) | 3.500 (3.510) | 0 (0) | 0,000000 (0,000000) | 0,003232 (0,002737) | **0,0000** (`0,0000`) | 0,0050 (0,0050) | `<= 0,70` (**GEÇTİ**) |
| GREEN `it` | `fixed_8` (`val_template`) | 500 (490) | 3.500 (3.510) | 3 (3) | 0,000857 (0,000855) | 0,008118 (0,007611) | **0,1056** (`0,1123`) | 0,0050 (0,0050) | `<= 0,70` (**GEÇTİ**) |
| GREEN `fi` | `fixed_8` (`val_template`) | 500 (490) | 3.500 (3.510) | 15 (16) | 0,004286 (0,004558) | 0,005591 (0,006359) | **0,7666** (`0,7168`) | 0,1150 (0,0400) | `> 0,70` (**KALDI**) |
| GREEN `tr` | `fixed_8` (`val_template`) | 500 (490) | 3.500 (3.510) | 0 (0) | 0,000000 (0,000000) | 0,007350 (0,007526) | **0,0000** (`0,0000`) | 0,0050 (0,0050) | `<= 0,70` (**GEÇTİ**) |
| GREEN 4-dil ort. | `fixed_8` (`val_template`) | — | — | — | — | — | **0,2180** (`0,2073`) | — | `3/4` geçti |

- **Resmi Karar:** **`H12_2C_FAIL`**.
- **Yorum:** Görülmemiş Validation setinde (`10` fiziksel grubun `5`'i tamamen Currier A Bitkisel, `58-65` karışık, `26-31` Currier B Bitkisel olup `622` `P`-satırı `71-72` grubunda `P`-satırı bulunmadığından `9` gruptan gelir; taban tekrar oranı Development'taki `0,0103`'e karşılık `0,0055`), Voynich'in gözlenen/beklenen bitişik tekrar oranı `0,8001` (`R0_raw`) ve `0,8149` (`R1_merge`) çıktı. Her iki değer de istatistiksel olarak anlamlı bir bastırma göstermemekte (`p = 0,125–0,140`) ve `4/4` doğal dil kontrolünün tamamının üzerinde kalmaktadır (noktalama temizlenince konuşmacı/ikileme tekrarları içeren Fince diyalog metni `0,7666` / `0,7168` dahil). Ancak ön-kayıtlı `>= 0,85` alt sınırının `0,035–0,050` altında kalınması (ve Fince'nin `0,70` üstünde olması), görülmemiş Validation üzerinde kesin `>= 0,85 vs <= 0,70` ayrım iddiasını yanlışlamıştır.

---

## 4. Yeniden Üretim ve Doğrulama

```bash
# 1. Temiz klonda sabitlenmiş GREEN girdileri indir (ZL3b + 4 düzyazı korpusu)
python -B scripts/fetch_green_transcriptions.py
python -B scripts/fetch_green_corpora.py

# 2. Temiz-klon deterministik yeniden üretim (PYTHONHASHSEED 11 ve 99 bayt-özdeş)
python -B experiments/exp16_v12_2_structural_contradictions/run.py

# 3. Doğrulama test paketi
python -B -m pytest tests/test_v12_2_structural_contradictions.py tests/test_v6_0_core.py -v
```
