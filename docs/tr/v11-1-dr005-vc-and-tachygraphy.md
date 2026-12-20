# Exp13 (V11.1) — DR-005 Tarihsel Sistemler: Milano VC-Heceli Şifre, Cappelli Tıp Stenosu, Kenar-Glif Bağı (`I_edge`) ve Çizimli vs. Çizimsiz İç Kontrol

- **Dal:** `v11.1-dr005-vc-and-tachygraphy` (taban `bc47417`, `v11.0.0`)
- **Ön-kayıt:** [hypotheses/H11.1-dr005-vc-and-tachygraphy.md](../../hypotheses/H11.1-dr005-vc-and-tachygraphy.md) (`c35bad2` commit'inde donduruldu, LF SHA-256 `7f0d6003abb5a88674c5fafd87c8f14e9ebd29524319052ea31fea25143f270c`, değiştirilmedi)
- **Sabit tohum:** `20261223` (test başına `199` deterministik permütasyon)
- **Nihai Karar:** **`H0_RETAINED`** (`Q1 = H0_RETAINED_4AXIS`, `Q2 = MIXED_OR_INCONCLUSIVE`, `Q3 = ZL3B_EDGE_COUPLED`)

## 1. Yönetişim, İki Aşamalı İzolasyon ve Tekrarlanabilirlik

- **İki aşamalı bayt-düzeyi ayrıştırma:** Aşama 1 (`fit_and_freeze_development`) yalnızca `Development` (`31` fiziksel grup) kayıtlarını çözdü; tüm `D01` Milano kod tablolarını, `D02` Cappelli kısaltma tabloları ile sağ-marj eşiklerini, `G02_cardan_grille` üreteç parametrelerini, `S03` satır-sonu kurallarını ve `boundary_battery` işaret sınıflarını kanonik SHA-256 ile dondurdu (`frozen_tables_sha256 = 60b3f9ab25192fa09b731a3a1de64327a8e0d86141fe801e273c76cd2137d12d`). Aşama 1 boyunca `926` `Validation`, `1.126` `Prospective Hold-out` ve `1` `f116v` gövdesi çözülmeden atlandı.
- **Sıfır Hold-out erişimi:** Aşama 2 yalnızca `Validation` (`10` fiziksel grup, `207` Currier B `P`-katmanı satırı) gövdelerini çözdü; `1.126` `Prospective Hold-out` ve `1` `f116v` gövdesine **0** erişim yapıldı (`holdout_access = []`).
- **Tek-geçiş (`1×`) yerleştirme:** GREEN düzyazı korpusları (`tr`, `la`, `it`, `fi`) döngüsel tekrar olmaksızın tek geçişte yerleştirildi (`Dev <= 4.000`, `Val <= 1.000` token).
- **Determinizm ve temiz CSV:** `PYTHONHASHSEED=11` ve `PYTHONHASHSEED=99` koşuları bayt düzeyinde özdeş `results/v11_1_dr005/summary.json` ve `results/v11_1_dr005/metrics.csv` üretti. `metrics.csv` içindeki `p_adjusted` sütunu yalnızca gerçek çoklu-test düzeltilmiş (`BH-FDR`) değerleri taşır; düzeltmesiz gerçek `ZL3b` satırlarında boş (`""`) bırakılmıştır.

## 2. 4-Eksenli Batarya ve `I_edge` Validation Özeti

| Model / Aile | Dil | Val Eksen | A1 (`pp`, `p`) | A2 (`pp`, `p`) | A3 (`OrdViol`) | A4 (`V8.0` mes.) | `I_obs` (bit) | `I_shuf` (bit) | `Delta_I_edge` (bit) | `I_edge p` (`BH q`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gerçek `ZL3b` (Dev)** | voynich | `4/4` | `+12,44` (`0,005`) | `+9,34` (`0,005`) | `0,160` (GEÇTİ) | `0,000` | `0,2169` | `0,0283` | **`+0,1887`** | `0,005` (`—`) |
| **Gerçek `ZL3b` (Val)** | voynich | `2/4` | `+8,87` (`0,125`) | `+3,22` (`0,060`) | `0,187` (GEÇTİ) | `0,000` | `0,1898` | `0,0387` | **`+0,1511`** | `0,005` (`—`) |
| **`D01` Milano VC** | `tr` | `0/4` | `+3,65` (`0,505`) | `-2,01` (`0,660`) | `0,265` (KALDI) | `2,665` | `2,1408` | `1,8227` | `+0,3182` | `0,005` (`0,010`) |
| **`D01` Milano VC** | `la` | `0/4` | `+3,70` (`0,395`) | `+1,18` (`0,380`) | `0,284` (KALDI) | `2,649` | `2,0036` | `1,9093` | `+0,0942` | `0,010` (`0,014`) |
| **`D01` Milano VC** | `it` | `0/4` | `+9,13` (`0,320`) | `-3,28` (`0,860`) | `0,236` (KALDI) | `2,447` | `1,4726` | `1,3601` | `+0,1125` | `0,005` (`0,010`) |
| **`D01` Milano VC** | `fi` | `0/4` | `+9,23` (`0,200`) | `-1,75` (`0,590`) | `0,308` (KALDI) | `2,668` | `1,5322` | `1,4341` | `+0,0981` | `0,005` (`0,010`) |
| **`D02` Cappelli** | `tr` | `1/4` | `+32,64` (`0,005`) | `+0,78` (`0,445`) | `0,270` (KALDI) | `2,234` | `1,2847` | `0,9962` | `+0,2886` | `0,005` (`0,010`) |
| **`D02` Cappelli** | `la` | `1/4` | `+30,22` (`0,020`) | `-8,56` (`0,975`) | `0,247` (KALDI) | `2,194` | `1,0924` | `1,0307` | `+0,0617` | `0,010` (`0,014`) |
| **`D02` Cappelli** | `it` | `1/4` | `+30,22` (`0,005`) | `+4,74` (`0,145`) | `0,248` (KALDI) | `2,460` | `1,1555` | `1,0733` | `+0,0822` | `0,005` (`0,010`) |
| **`D02` Cappelli** | `fi` | `1/4` | `+21,58` (`0,020`) | `-1,01` (`0,605`) | `0,235` (KALDI) | `2,376` | `0,8478` | `0,8346` | `+0,0131` | `0,305` (`0,381`) |
| **`G02` Cardan** | sent. | `1/4` | `-0,34` (`0,655`) | `+0,92` (`0,270`) | `0,170` (GEÇTİ) | `1,754` | `0,0029` | `0,0067` | `-0,0038` | `0,995` (`1,000`) |
| **`S03` `G02+LE`** | sent. | `2/4` | `+31,48` (`0,005`) | `+0,92` (`0,300`) | `0,170` (GEÇTİ) | `1,728` | `0,0029` | `0,0066` | `-0,0037` | `1,000` (`1,000`) |

## 3. Bileşen Bazında Bulgular

### Bileşen 1 (`D01`) — 1446–1447 Milano Visconti–Sforza `VC` + Nomenklatör Şifresi
- **4-Eksenli Batarya:** Dört GREEN dilin tamamında Validation'da `0/4` eksende kaldı (ortalama `V8.0` mesafesi `2,607`, en iyi `it = 2,447`). `80` nomenklatör işareti ve `32` `VC` hece işareti eklemek yuva entropisini (`H_slot = 0,826–0,912`, `ZL3b = 0,684`) şişirdi; `OrdViol` (`0,236–0,308`, hedef `[0,12, 0,20]`), Eksen 1 ve Eksen 2 sağlanamadı.

### Bileşen 2 (`D02`) — Cappelli / *Notae Tironianae* Tıp Stenosu + Satır-Sonu Kısaltma
- **4-Eksenli Batarya:** Dört dilin tamamında **Eksen 1'i geçti** (`+21,58` – `+32,64 pp`, `p = 0,005–0,020`); `OrdViol` (`0,235–0,270`, ort. `0,250`) ve `V8.0` mesafesinde (`2,194–2,460`, en iyi `la = 2,194`) hem `D01`'i (`2,607`) hem önceki `M12`/`S01`'i (`OrdViol = 0,322–0,326`) iyileştirdi, ancak Eksen 3 (`<= 0,20`), Eksen 2 (`-1,01 pp` ort.) ve Eksen 4'ü geçemedi (`1/4`).
- **Q1 Aile Lideri:** `S03:synthetic` (`G02+LineEnd`, `2/4` eksen, `V8.0 = 1,728`); hiçbir aday `4/4` eksene ulaşamadı (`Q1 = H0_RETAINED_4AXIS`).

### Bileşen 3 (`D03a`) — Gerçek `ZL3b` Çizimli vs. Çizimsiz Tarif Sayfaları İç Kontrolü

| Bölünme | Katman (Gruplar) | `n_cont` / `n_para` | `m`/`g` Devam % | `m`/`g` Paragraf % | `mg_diff_pp` | `perm_p` (`BH q`, `Bonf x2`) | Geçti (`>=+5 pp`, `p<=0,05`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Development** | Çizimli (`Bio + Herbal-B`, 8 grup) | `731` / `94` | `%12,18` | `%4,26` | **`+7,92 pp`** | `0,005` (`0,005`, `0,010`) | GEÇTİ |
| **Development** | Çizimsiz `Recipes` (Quire 20, 4 grup) | `556` / `188` | `%29,68` | `%8,51` | **`+21,17 pp`** | `0,005` (`0,005`, `0,010`) | GEÇTİ |
| **Validation** | Çizimli (`Herbal-B` `26-31`, 1 grup) | `38` / `8` | `%7,89` | `%12,50` | **`-4,61 pp`** | `0,790` (`0,790`, `1,000`) | KALDI |
| **Validation** | Çizimsiz `Recipes` (`105-114`, 1 grup) | `116` / `45` | `%26,72` | `%13,33` | **`+13,39 pp`** | `0,065` (`0,130`, `0,130`) | KALDI (`p=0,065`) |

- Validation `Recipes` (`105-114`) `+13,39 pp` ile yönü korudu ancak `p = 0,065` ön-kayıtlı `0,05` eşiğinin hemen üzerinde kaldığından katı ön-kayıt kararı **`MIXED_OR_INCONCLUSIVE`** oldu.
- Buna karşın **saf çizim-sıkışması hipotezi (`ILLUSTRATION_DRIVEN_LINE_END`) açıkça yanlışlandı:** her iki bölünmede de satır-sonu `m`/`g` fazlalığı çizimli sayfalarda değil, **çizimsiz Quire 20 Tarif (`Recipes`) sayfalarında çok daha güçlüdür** (`+21,17 pp` Dev, `+13,39 pp` Val; çizimli sayfalarla fark Dev'de `-13,25 pp`, Val'de `-18,00 pp`).

### Bileşen 3 (`D03b`) — Komşu Kelime Kenar-Glif Karşılıklı Bilgisi (`I_edge`)
- **Gerçek `ZL3b`**, her iki bölünmede de güçlü ve dar alfabeli kenar-glif bağı sergiler (`Q3 = ZL3B_EDGE_COUPLED`):
  - `Development` (`21.256` çift): `I_obs = 0,2169` bit, `I_shuf_mean = 0,0283` bit, **`Delta_I_edge = +0,1887` bit (`p = 0,005`)**.
  - `Validation` (`5.400` çift): `I_obs = 0,1898` bit, `I_shuf_mean = 0,0387` bit, **`Delta_I_edge = +0,1511` bit (`p = 0,005`)**.
- **Dil-dışı `G02` ve `S03` `I_edge` testinde tamamen çöktü:** Validation'da `I_obs = 0,0029` bit ve `Delta_I_edge = -0,0038 / -0,0037` bit (`p = 0,995–1,000`, `BH q = 1,000`). Bağımsız kelime üretimi + satır-sonu kısaltması, Voynich'in kelimeler arası kenar-glif bağını üretememektedir.
- **`D01` / `D02` için metodolojik şerh:** Altı doğal dil hücresi (`D01` `tr/la/it/fi`, `D02` `tr/it`) ön-kayıtlı `Delta_I_edge >= 0,0756` bit ve `BH q <= 0,05` eşiğini geçti (`+0,082` – `+0,318` bit). Ancak bu modellerin ham `I_obs` (`1,16–2,14` bit) ve karıştırma taban değerleri (`0,99–1,91` bit), tekil nomenklatör/brevigraf işaretlerinin kenar-glif envanterini büyütmesi ve kelime-düzeyi dizimsel eşdizimlerin doğrudan kenar-glife yansıması nedeniyle `ZL3b`'nin (`0,039` bit) `25–50` katıdır. Sonuç olarak, Voynich'in **küçük alfabe (`I_shuf = 0,028–0,039` bit)** içinde **yüksek kenar-glif bağı (`Delta_I_edge = +0,151–0,189` bit)** birleşimi henüz hiçbir aday modelce eşleştirilememiştir.
