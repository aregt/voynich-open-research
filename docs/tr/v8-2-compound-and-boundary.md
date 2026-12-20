# V8.2 / Exp10 — Bileşik İki Aşamalı Kodlamalar ve Dil-Dışı Üreticiler vs. Round 7 Sınır + V7.0/V8.0 Bataryası

- **Ön-kayıt:** [H8.2-compound-and-boundary.md](../../hypotheses/H8.2-compound-and-boundary.md) (`b839457` commit'inde mühürlendi, LF SHA-256 `2dfb15667683fec15f9e1c18dc38e0e246648d891abc6c5bf1fe90a03e922395`)
- **Sabit tohum:** `20261220`
- **Nihai karar:** **`H0_RETAINED`** (Validation üzerinde `4/4` ekseni geçen aday: `0`)
- **Aile karşılaştırması:** **`ABSTAIN_BELOW_2_AXES`** (Aile A en iyi `C01/tr` = `1/4`; Aile B en iyi `G02_cardan_grille` = `1/4`)
- **Hold-out bütünlüğü:** `11` kilitli Prospective Hold-out grubunda **`0`** çözülmüş erişim (`1,126` `ZL3b` kaydı gövdesi çözülmeden atlandı; kilit dışı `1` `f116v` kaydı `H7.0-amendment-f116v.md` uyarınca atlandı).
- **Dondurulan Development tabloları SHA-256:** `f276df6bb8b09c30e0bde4c58477de4c68b195a8ad97a00b024a50a146ce406d`

## 1. Amaç ve Tasarım

`Exp10`, `V7.0` (`OrdViol` yuva grameri + katmanlı uzak MI) ve `V8.0` (7-ölçütlü yapısal mesafe) bataryamızı `alxbouchard/voynich-research` Round 7'nin iki sert yapısal ölçütüyle birleştirir:

1. **Eksen 1 (Satır-Sonu vs. Paragraf-Sonu):** Currier B `P`-katmanı devam eden satırları (`<$>` yok) vs. paragraf sonları (`<$>` var); hem ham `m`/`g` farkı (Round 7 `+16.26 pp` referansıyla) hem de Development'ta dondurulan en çok zenginleşen 2 işaret sınıfı (`>= +5.0 pp`, permütasyon `p <= 0.05`).
2. **Eksen 2 (Kelime Sınırı Geçişi):** Satır içi ardışık çiftlerde `(w_i, w_{i+1})` ham `n -> o/qo` vs. `l -> o/qo` farkı, alfabe-bağımsız Development-dondurulmuş eşdeğer kontrast (`>= +5.0 pp`, permütasyon `p <= 0.05`) ve gerçek `ZL3b` fiziksel folyo grubu tutarlılığı.
3. **Eksen 3 (`V7.0` Yuva Grameri & Uzak MI):** `OrdViol` hedef bant `[0.12, 0.20]` içinde VE katmanlı permütasyon uzak MI (`d = 2, 3, 4`, `199` çekim, Bonferroni `x3`) üçünde de `excess > 0` ve `p_bonf <= 0.05`.
4. **Eksen 4 (`V8.0` 7-Ölçütlü Mesafe):** `exp07` ile birebir aynı 7-gruplu RMS standart mesafe (`7/7` bant + tekil `M03` ortalama Validation mesafesinden `2.420` kesin olarak düşük).

İki rakip aile tekil `V8.0` tabanlarıyla (`M03`, `M12`, `M05`) yan yana sınandı:
- **Aile A (GREEN `tr`, `la`, `it`, `fi` üzerinde iki aşamalı bileşik kodlamalar):** `C01` (`M03 -> M12`), `C02` (`M03 -> M05`), `C03` (`M12 -> M05`).
- **Aile B (`ZL3b` Dev üzerinde kalibre edilmiş dil-dışı üreticiler):** `G01_timm_schinner` (copy-and-mutate öz-atıf) ve `G02_cardan_grille` (Rugg tarzı `12 x 12` morfem-yuvası tablosu).

## 2. Gerçek `ZL3b` Tabanı ve Round 7 Karşılaştırması

| Ayrım | E1 `m`/`g` Devam % | E1 `m`/`g` Paragraf % | E1 `m`/`g` Fark (pp) | E1 Zengin (`m`/`l`) (pp) | E2 `n->o/qo` vs `l->o/qo` Tümü (pp) | E2 Currier B (pp) | E2 Eşdeğer (`y`/`n->o/qo`) (pp) | `OrdViol` (yaklaşık / kesin) | MI `d2/d3/d4` Fazla (bit) | Folyo-Grup Tutarlılığı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Dev** (`31` grup) | `%21.01` | `%8.57` | **`+12.44`** (`p=0.005`) | **`+16.06`** | **`+10.40`** | **`+11.47`** | **`+9.34`** (`p=0.005`) | `0.160` / `0.145` | `+0.774 / +0.442 / +0.229` | `25/31` pozitif (ort. `+8.10 pp`) |
| **Val** (`10` grup) | `%22.08` | `%13.21` | **`+8.87`** (`p=0.155`) | **`+7.82`** | **`+8.84`** | **`+13.96`** | `+3.22` (`p=0.035`) | `0.187` / `0.160` | `+0.727 / +0.409 / +0.213` | `7/10` pozitif (ort. `+5.25 pp`, `p=0.0576`) |

*Referans notu:* `ZL3b` Development Currier B `P` satırlarında (`n_cont = 1,447`, `n_para = 315`) `m`/`g` devam–paragraf sonu farkı (`+12.44 pp`) `alxbouchard` Round 7 referansıyla (`+16.26 pp`) aynı yön ve büyüklüktedir. Validation'da (`n_cont = 154`, `n_para = 53`) yön korunur (`+8.87 pp`). `n -> o/qo` geçişi fiziksel folyo gruplarının `25/31`'inde (Dev) ve `7/10`'unda (Val, kesin `2^10` işaret-değişim `p = 0.0576`) pozitiftir.

## 3. Yan Yana Validation Karşılaştırma Tablosu (4 Eksen)

`Baseline` ve `Aile A` için 4 dil ortalaması; `Aile B` için tek sentetik derlem.

| Aile | Model | Dev `V8.0` Mesafe | Val `V8.0` Mesafe | `M03`'ten İyi? | E1 `m`/`g` (pp) | E1 Zengin (pp) | E2 Eşdeğer (pp) | E2 Ham B (pp) | `OrdViol` (Val) | Geçen `[E1, E2, E3, E4]` | En İyi Hücre |
|---|---|---:|---:|:---:|---:|---:|---:|---:|---:|:---:|---|
| Gerçek | **`ZL3b`** | `0.000` | `0.000` | — | **`+8.87`** | **`+7.82`** | `+3.22` | **`+13.96`** | **`0.187`** | — | Dev `4/4`, Val `2/4` |
| Taban | `M03` | `2.472` | `2.420` | ref | `+0.11` | `+0.97` | `-1.29` | `-1.17` | `0.265` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Taban | `M12` | `2.505` | `2.179` | Evet | `+0.18` | `+0.15` | `+1.49` | `+8.14` | `0.319` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Taban | `M05` | `2.640` | `2.362` | Evet | `0.00` | `-5.13` | `+2.33` | `0.00` | `0.305` | `[0, 1, 0, 0]` | `1/4` (`fi`) |
| Aile A | **`C01`** (`M03->M12`) | `2.693` | `2.655` | Hayır | `-0.14` | `+1.98` | `+4.36` | `-0.07` | `0.246` | `[0, 1, 0, 0]` | `1/4` (`tr`) |
| Aile A | **`C02`** (`M03->M05`) | `2.612` | `2.728` | Hayır | `0.00` | `+4.24` | `+3.70` | `0.00` | `0.268` | `[1, 1, 0, 0]` | `1/4` (`la`) |
| Aile A | **`C03`** (`M12->M05`) | `2.622` | `2.342` | Evet | `0.00` | `+0.15` | `-1.45` | `0.00` | `0.292` | `[0, 1, 0, 0]` | `1/4` (`fi`) |
| Aile B | **`G01_timm_schinner`** | `4.505` | `4.039` | Hayır | `-1.24` | `-8.42` | `+1.52` | `-5.05` | `0.447` | `[0, 0, 0, 0]` | `0/4` |
| Aile B | **`G02_cardan_grille`** | `2.471` | **`1.714`** | **Evet** | `-3.65` | `-4.93` | `-1.73` | `-2.31` | **`0.176`** | `[0, 0, 1, 0]` | `1/4` |

## 4. Temel Bilimsel Bulgular

1. **İki aşamalı bileşik kodlamalar boşluğu kapatmıyor.** `C01` (`M03 -> M12`) `OrdViol`'u tekil tabanlara göre biraz düşürse de (`0.246` vs. `0.265–0.319`), hedef `[0.12, 0.20]` bandının üstünde kalır ve `V8.0` mesafesini kötüleştirir (`2.655` vs. tekil `M12` `2.179`). `M05` kalın/ince bölünmesi eklemek (`C02`, `C03`) uzak `MI`'yı `~0.8–1.8` bite şişirerek gerçek Voynich'in (`0.89 / 0.54 / 0.32`) çok üstüne taşır.
2. **Timm–Schinner öz-atıf üreticisi (`G01`) tamamen başarısız (`0/4` eksen).** 1–2 slotluk kopyalama/mutasyon yuva gramerini yıkar (`OrdViol = 0.447`), Zipf eğimini (`-0.470` vs. `-0.713`) ve `top100` kütlesini (`0.125` vs. `0.399`) çökerterek en kötü `V8.0` mesafesini (`4.039`) üretir.
3. **Cardan ızgarası (`G02`) yuva katılığını yakalar ancak diğer tüm eksenleri kaçırır.** `G02_cardan_grille` en düşük `V8.0` Validation mesafesini (`1.714`) elde eder ve Eksen 3'ü geçen **tek** modeldir (`OrdViol = 0.176`, MI `d2/d3/d4` hepsi `p_bonf = 0.015`). Buna karşın satır/paragraf sonu farkı (`-3.65 pp`), kelime sınırı geçişi (`-2.31 pp`), kelime uzunluğu yayılımı (`SD_L = 0.894` vs. `1.884`), Zipf (`-0.396`) ve 3-satırlık tekrar (`0.0035` vs. `0.1255`) gerçek Voynich'ten kökten ayrışır.
4. **Sonuç:** `H8.2` kuralları uyarınca **`H0` korunur** ve aile karşılaştırmasında **çekimser** kalınır (`ABSTAIN_BELOW_2_AXES`).

## 5. Yeniden Üretim ve Çıktılar

- `results/v8_2_compound_boundary/summary.json`
- `results/v8_2_compound_boundary/metrics.csv` (`54` satır, SHA-256 `a2e17de40e786c953a35f6925f120242d7b62a3f28b9b77571effca85bd0700f`)
- `PYTHONHASHSEED=11` ve `PYTHONHASHSEED=99` koşularında bayt düzeyinde birebir özdeştir.
