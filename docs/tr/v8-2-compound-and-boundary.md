# V8.2 / Exp10 — Bileşik İki Aşamalı Kodlamalar ve Dil-Dışı Üreticiler vs. Round 7 Sınır + V7.0/V8.0 Bataryası

- **Ön-kayıt:** [H8.2-compound-and-boundary.md](../../hypotheses/H8.2-compound-and-boundary.md) (`b839457` commit'inde mühürlendi, Git blob `c62c96c75a913d66645179959d93eef7845cdef0`, LF SHA-256 `2dfb15667683fec15f9e1c18dc38e0e246648d891abc6c5bf1fe90a03e922395`, değiştirilmedi)
- **Sonuç sonrası (post-hoc) denetim zeyili:** [H8.2-amendment-p1.md](../../hypotheses/H8.2-amendment-p1.md) (`VO-Audit-V8.2-Sol` kapanışı: P1-01 iki aşamalı ayrıştırma, P1-02 tekrarsız tek-geçişli `1×` yerleştirme, P2-01 `207` Validation Currier B satırı, P2-02 gerçek `ZL3b` Eksen 1 `enriched` permütasyon `p`, P2-03 kazanan havuzunun Aile A & B ile sınırlandırılması)
- **Sabit tohum:** `20261220`
- **Nihai karar:** **`H0_RETAINED`** (Validation üzerinde `4/4` ekseni geçen aday: `0`)
- **Aile karşılaştırması:** **`ABSTAIN_BELOW_2_AXES`** (Aile A en iyi `C02/it` = `1/4`; Aile B en iyi `G02_cardan_grille` = `1/4`)
- **Hold-out bütünlüğü:** `11` kilitli Prospective Hold-out grubunda **`0`** çözülmüş erişim (`1,126` `ZL3b` kaydı gövdesi çözülmeden atlandı; kilit dışı `1` `f116v` kaydı `H7.0-amendment-f116v.md` uyarınca atlandı). Aşama 1 (`fit_and_freeze_development`) dondurma bitene kadar `926` `Validation` kaydını da çözmeden atlar; Aşama 2 `3,332` `Development` kaydını atlar.
- **Dondurulan Development tabloları SHA-256:** `9968ac27fa1077300fa3c339d3db6d180f662c45d5a09f3393027316ca3cfbb1`

## 1. Amaç ve Tasarım

`Exp10`, `V7.0` (`OrdViol` yuva grameri + katmanlı uzak MI) ve `V8.0` (7-ölçütlü yapısal mesafe) bataryamızı `alxbouchard/voynich-research` Round 7'nin iki sert yapısal ölçütüyle birleştirir:

1. **Eksen 1 (Satır-Sonu vs. Paragraf-Sonu):** Currier B `P`-katmanı devam eden satırları (`<$>` yok) vs. paragraf sonları (`<$>` var); hem ham `m`/`g` farkı (Round 7 `+16.26 pp` referansıyla) hem de Development'ta dondurulan en çok zenginleşen 2 işaret sınıfı (`>= +5.0 pp`, permütasyon `p <= 0.05`).
2. **Eksen 2 (Kelime Sınırı Geçişi):** Satır içi ardışık çiftlerde `(w_i, w_{i+1})` ham `n -> o/qo` vs. `l -> o/qo` farkı, alfabe-bağımsız Development-dondurulmuş eşdeğer kontrast (`>= +5.0 pp`, permütasyon `p <= 0.05`) ve gerçek `ZL3b` fiziksel folyo grubu tutarlılığı.
3. **Eksen 3 (`V7.0` Yuva Grameri & Uzak MI):** `OrdViol` hedef bant `[0.12, 0.20]` içinde VE katmanlı permütasyon uzak MI (`d = 2, 3, 4`, `199` çekim, Bonferroni `x3`) üçünde de `excess > 0` ve `p_bonf <= 0.05`.
4. **Eksen 4 (`V8.0` 7-Ölçütlü Mesafe):** `exp07` ile birebir aynı 7-gruplu RMS standart mesafe (`7/7` bant + tekil `M03` ortalama Validation mesafesinden `2.422` kesin olarak düşük).

İki rakip aile tekil `V8.0` tabanlarıyla (`M03`, `M12`, `M05`; `H8.2-amendment-p1.md` P2-03 uyarınca `complete_winners_4_of_4` havuzundan çıkarıldı) yan yana sınandı:
- **Aile A (GREEN `tr`, `la`, `it`, `fi` üzerinde iki aşamalı bileşik kodlamalar, tekrarsız tek-geçişli `1×` yerleştirme):** `C01` (`M03 -> M12`), `C02` (`M03 -> M05`), `C03` (`M12 -> M05`). Her Validation düzyazı derlemi (`1,000` kelime) tekrar olmadan `81` devam + `23` paragraf sonu şablon satırına yerleştirilir.
- **Aile B (`ZL3b` Dev üzerinde kalibre edilmiş dil-dışı üreticiler):** `G01_timm_schinner` (copy-and-mutate öz-atıf) ve `G02_cardan_grille` (Rugg tarzı `12 x 12` morfem-yuvası tablosu), tam `ZL3b` geometrisini (`6,326` Validation tokenı) üretir.

## 2. Gerçek `ZL3b` Tabanı ve Round 7 Karşılaştırması

| Ayrım | Currier B Satır (`P`-katmanı) | E1 `m`/`g` Devam % | E1 `m`/`g` Paragraf % | E1 `m`/`g` Fark (pp) | E1 Zengin (`m`/`l`) (pp) | E2 `n->o/qo` vs `l->o/qo` Tümü (pp) | E2 Currier B (pp) | E2 Eşdeğer (`y`/`n->o/qo`) (pp) | `OrdViol` (yaklaşık / kesin) | MI `d2/d3/d4` Fazla (bit) | Folyo-Grup Tutarlılığı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Dev** (`31` grup) | `2,082` (`1,762`) | `%21.01` | `%8.57` | **`+12.44`** (`p=0.005`) | **`+16.06`** (`p=0.005`) | **`+10.40`** | **`+11.47`** | **`+9.34`** (`p=0.005`) | `0.160` / `0.145` | `+0.774 / +0.442 / +0.229` | `25/31` pozitif (ort. `+8.10 pp`) |
| **Val** (`10` grup) | **`207`** (`207`) | `%22.08` | `%13.21` | **`+8.87`** (`p=0.155`) | **`+7.82`** (`p=0.165`) | **`+8.84`** | **`+13.96`** | `+3.22` (`p=0.035`) | `0.187` / `0.160` | `+0.727 / +0.409 / +0.213` | `7/10` pozitif (ort. `+5.25 pp`, `p=0.0576`) |

*Referans notu:* `ZL3b` Development Currier B `P` satırlarında (`n_cont = 1,447`, `n_para = 315`) `m`/`g` devam–paragraf sonu farkı (`+12.44 pp`, `p = 0.005`) `alxbouchard` Round 7 referansıyla (`+16.26 pp`) aynı yön ve büyüklüktedir; `m` ve `l` Development'ta otomatik olarak en zengin 2 işaret sınıfı çıkar (`+16.06 pp`, `p = 0.005`). Validation'da (`207` Currier B satırı, tamamı `P`-katmanı: `n_cont = 154`, `n_para = 53`; P2-01 uyarınca özgün `H8.2` Bölüm 4.3'teki `>300` tahmini düzeltilmiştir) yön korunur (`+8.87 pp`, `p = 0.155`; zenginleştirilmiş `+7.82 pp`, `p = 0.165`). `n -> o/qo` geçişi fiziksel folyo gruplarının `25/31`'inde (Dev) ve `7/10`'unda (Val, kesin `2^10` işaret-değişim `p = 0.0576`) pozitiftir.

## 3. Yan Yana Validation Karşılaştırma Tablosu (4 Eksen)

Tekrarsız tek-geçişli (`1×`) değerlendirme. `Baseline` ve `Aile A` için 4 dil ortalaması; `Aile B` için tek sentetik derlem.

| Aile | Model | Dev `V8.0` Mesafe | Val `V8.0` Mesafe | `M03`'ten İyi? | E1 `m`/`g` (pp) | E1 Zengin (pp) | E2 Eşdeğer (pp) | E2 Ham B (pp) | `OrdViol` (Val) | Geçen `[E1, E2, E3, E4]` | En İyi Hücre |
|---|---|---:|---:|:---:|---:|---:|---:|---:|---:|:---:|---|
| Gerçek | **`ZL3b`** | `0.000` | `0.000` | — | **`+8.87`** | **`+7.82`** | `+3.22` | **`+13.96`** | **`0.187`** | — | Dev `4/4`, Val `2/4` |
| Taban | `M03` | `2.472` | `2.422` | ref | `-0.98` | `-0.59` | `-1.14` | `-1.59` | `0.266` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Taban | `M12` | `2.509` | `2.183` | Evet | `+0.62` | `+3.81` | `+1.04` | `+7.74` | `0.320` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Taban | `M05` | `2.643` | `2.364` | Evet | `0.00` | `-0.89` | `+3.16` | `0.00` | `0.305` | `[0, 2, 0, 0]` | `1/4` (`it`) |
| Aile A | **`C01`** (`M03->M12`) | `2.693` | `2.656` | Hayır | `-0.81` | `+8.47` | `+3.88` | `-0.37` | `0.246` | `[0, 0, 0, 0]` | `0/4` (`tr`) |
| Aile A | **`C02`** (`M03->M05`) | `2.619` | `2.728` | Hayır | `0.00` | `-1.33` | `+4.45` | `0.00` | `0.268` | `[0, 1, 0, 0]` | `1/4` (`it`) |
| Aile A | **`C03`** (`M12->M05`) | `2.623` | `2.343` | Evet | `0.00` | `+1.33` | `-1.03` | `0.00` | `0.292` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Aile B | **`G01_timm_schinner`** | `4.505` | `4.039` | Hayır | `-1.24` | `-8.42` | `+1.52` | `-5.05` | `0.447` | `[0, 0, 0, 0]` | `0/4` |
| Aile B | **`G02_cardan_grille`** | `2.471` | **`1.714`** | **Evet** | `-3.65` | `-4.93` | `-1.73` | `-2.31` | **`0.176`** | `[0, 0, 1, 0]` | `1/4` |

## 4. Temel Bilimsel Bulgular

1. **Döngüsel tekrar kaldırıldıktan sonra da iki aşamalı bileşik kodlamalar boşluğu kapatmıyor.** Tek-geçişli `C01` (`M03 -> M12`) `OrdViol`'u `0.246`'da bırakır (`[0.12, 0.20]` bandının üstü) ve `V8.0` mesafesini kötüleştirir (`2.656` vs. tekil `M12` `2.183`). `C01` pozitif ortalama Eksen 1 zenginleştirilmiş farkı gösterse de (`+8.47 pp`), 4 dilin hiçbiri `p <= 0.05` eşiğini geçemez (`0/4`; en iyi `C01/tr` `p = 0.065`). `M05` kalın/ince bölünmesi eklemek (`C02`, `C03`) uzak `MI`'yı `1.271–1.784` bit (`C02`) ve `0.682–1.330` bit (`C03`) aralığına şişirerek gerçek Voynich'in (`0.890 / 0.543 / 0.320`) çok üstüne taşır. Yalnızca `C02/it` tek bir ekseni geçer (`1/4`, Eksen 2 `+7.35 pp`, `p = 0.050`).
2. **Timm–Schinner öz-atıf üreticisi (`G01`) tamamen başarısız (`0/4` eksen).** 1–2 slotluk kopyalama/mutasyon yuva gramerini yıkar (`OrdViol = 0.447`), Zipf eğimini (`-0.470` vs. `-0.713`) ve `top100` kütlesini (`0.125` vs. `0.399`) çökerterek en kötü `V8.0` mesafesini (`4.039`) üretir.
3. **Cardan ızgarası (`G02`) yuva katılığını yakalar ancak diğer tüm eksenleri kaçırır.** `G02_cardan_grille` en düşük `V8.0` Validation mesafesini (`1.714`) elde eder ve Eksen 3'ü geçen **tek** modeldir (`OrdViol = 0.176`, MI `d2/d3/d4` hepsi `p_bonf = 0.015`). Buna karşın satır/paragraf sonu farkı (`-3.65 pp`), kelime sınırı geçişi (`-2.31 pp`), kelime uzunluğu yayılımı (`SD_L = 0.894` vs. `1.884`), Zipf (`-0.396`) ve 3-satırlık tekrar (`0.0035` vs. `0.1255`) gerçek Voynich'ten kökten ayrışır.
4. **Sonuç:** Döngüsel kelime sarmalamasının kaldırılması ve Development/Validation'ın bayt düzeyinde iki aşamaya ayrılması niteliksel sonucu değiştirmemiştir. `H8.2` ve `H8.2-amendment-p1.md` uyarınca **`H0` korunur** (`4/4` aday: `0`) ve aile karşılaştırmasında **çekimser** kalınır (`ABSTAIN_BELOW_2_AXES`).

## 5. Yeniden Üretim ve Çıktılar

- `results/v8_2_compound_boundary/summary.json`
- `results/v8_2_compound_boundary/metrics.csv` (`54` satır, SHA-256 `f41163f0ad7a0ddfded4390cb9fb2969f2c2bd9e2508b428a0a8ab7c82b09239`)
- `PYTHONHASHSEED=11` ve `PYTHONHASHSEED=99` koşularında bayt düzeyinde birebir özdeştir.
