# V8.3 / Exp11 — Satır-Genişliğine Duyarlı Ortaçağ Kâtip Kısaltması ve Sınır Geçişi Modeli

- **Ön-kayıt:** [H8.3-line-end-abbreviation.md](../../hypotheses/H8.3-line-end-abbreviation.md) (`04788e1` commit'inde mühürlendi, LF SHA-256 `ae6e346ffc6ad68de73c7bf9080cfcc06a6ed959e4d54bd8eb616f797a834baf`, değiştirilmedi)
- **Sabit tohum:** `20261221`
- **Birincil dil tabanı:** `M12` (`V8.2 / Exp10` tekil tabanları arasında en düşük `V8.0` Validation mesafesi: `2.183`)
- **Nihai karar:** **`H0_RETAINED`** (Validation üzerinde `4/4` ekseni geçen aday: `0`)
- **Aile karşılaştırması:** **`FamilyN_Control`** (`S03 = G02+LineEnd`: `2/4` eksen, Val `V8.0` mesafesi `1.688` vs. en iyi dilsel aday `S02/la`: `2/4` eksen, Val `V8.0` mesafesi `2.089`)
- **Hold-out & Aşama-1 Validation bütünlüğü:** `11` kilitli Prospective Hold-out grubunda **`0`** çözülmüş erişim (`1,126` `ZL3b` kaydı + `1` kilit dışı `f116v` kaydı gövdesi çözülmeden atlandı). Aşama 1 (`fit_and_freeze_development`) dondurma bitene kadar `926` `Validation` kaydını da çözmeden atlar; Aşama 2 `3,332` `Development` kaydını atlar.
- **Dondurulan Development tabloları SHA-256:** `9c0e26102d07805834d6086fc9e563e4417032f60e2a7139a2f8300230705de5`

## 1. Amaç ve Tasarım

`Exp11`, `V8.2 / Exp10` sonrasında **satır-genişliğine duyarlı ortaçağ kâtip kısaltması (sağ marj kesmesi)** kuralının — isteğe bağlı **satır-içi kelime-sınırı geçiş kuralıyla** birlikte — `boundary_battery.py` 4-eksenli bataryasını birlikte geçip geçemediğini sınar:

- **`S01` (`FamilyL_Scribal`):** `M12` (tekrarsız tek-geçişli `1×`) + yalnızca Development devam eden satırlarında kalibre edilen sağ-marj satır-sonu kısaltması (75. yüzdelik karakter genişliği `margin_width_q`, `len(last_word) >= 3`, devam eden satırda kuyruk `"m"` ile değiştirilir; paragraf sonlarında `%0`).
- **`S02` (`FamilyL_Scribal`):** `S01` + yalnızca `S01` Development satırlarından kalibre edilen deterministik soldan-sağa kelime-sınırı benzeşmesi (`trigger_final` -> `assimilated_inits` başlangıçları `target_init`'e çevrilir).
- **`S03` (`FamilyN_Control`):** `G02_cardan_grille` (tohum `20261221`) + **birebir aynı** sağ-marj satır-sonu kısaltma kuralı (`1,447` Dev devam satırında `margin_width_q = 65`).
- **Referans tabanlar (kazanan havuzu ve aile karşılaştırması dışında):** Gerçek `ZL3b`, `M12` (`4` dil) ve `G02_cardan_grille`.

## 2. Yan Yana Validation Karşılaştırma Tablosu (4 Eksen)

Tekrarsız tek-geçişli (`1×`) değerlendirme (`ZL3b` Validation: `10` fiziksel grup, **`207`** Currier B `P`-katmanı satırı: `154` devam + `53` paragraf sonu). `M12`, `S01`, `S02` için 4 dil ortalaması; `G02_cardan_grille` ve `S03` için tek sentetik derlem.

| Aile | Model | Dev `V8.0` Mesafe | Val `V8.0` Mesafe | `M12`'den İyi? | E1 `m`/`g` (pp) | E1 Zengin (pp) | E2 Eşdeğer (pp) | E2 Ham B (pp) | `OrdViol` | `Zipf` | `SD_L` | `rep3` | Geçen `[E1,E2,E3,E4]` | En İyi Hücre |
|---|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|---|
| Gerçek | **`ZL3b`** | `0.000` | `0.000` | — | **`+8.87`** (`p=0.090`) | `+7.82` (`p=0.175`) | `+3.22` (`p=0.025`) | **`+13.96`** | **`0.187`** | **`-0.713`** | **`1.884`** | **`0.1255`** | — | Dev `4/4`, Val `2/4` |
| Taban | `M12` | `2.509` | `2.183` | ref | `+0.62` | `+3.81` | `+1.04` | `+7.74` | `0.320` | `-0.560` | `2.752` | `0.1812` | `[0, 0, 0, 0]` | `0/4` (`la`) |
| Taban | `G02_cardan_grille` | `2.564` | `1.716` | Evet | `-4.24` | `+8.67` | `-0.63` | `+1.46` | **`0.174`** | `-0.400` | `0.886` | `0.0022` | `[0, 0, 1, 0]` | `1/4` |
| `FamilyL_Scribal` | **`S01`** (`M12+LineEnd`) | `2.546` | `2.199` | Hayır | `+32.41` | `+33.00` | `+1.04` | `+7.74` | `0.322` | `-0.547` | `2.746` | `0.1765` | `[4, 0, 0, 0]` | `1/4` (`la`) |
| `FamilyL_Scribal` | **`S02`** (`S01+Boundary`) | `2.568` | `2.205` | Hayır | `+32.41` | `+33.00` | `+18.33` | `+7.74` | `0.326` | `-0.540` | `2.746` | `0.1670` | `[4, 4, 0, 0]` | `2/4` (`la`) |
| `FamilyN_Control` | **`S03`** (`G02+LineEnd`) | `2.379` | **`1.688`** | **Evet** | `+31.48` | `+29.96` | `-0.63` | `+1.46` | **`0.174`** | `-0.467` | `0.889` | `0.0027` | `[1, 0, 1, 0]` | **`2/4`** (`1.688`) |

## 3. Temel Bilimsel Bulgular

1. **Satır-sonu kısaltması Eksen 1'i evrensel olarak tetikler — hem doğal dilde hem dil-dışı ızgarada.** 75. yüzdelik sağ-marj kuralı Eksen 1 geçişini `S01`'de `0/4`'ten `4/4`'e (`+32.41 pp` ham `m`/`g`, `+33.00 pp` zenginleştirilmiş; paragraf sonunda `%0`), `S03` (`G02+LineEnd`) kontrolünde ise `-4.24 pp`'den `+31.48 pp`'ye (`p = 0.005`) çıkarır. Etki tamamen geometrik olduğundan gerçek `ZL3b`'yi (`+8.87 pp` Val / `+12.44 pp` Dev) aşar ve dilsel ile dil-dışı üretimi tek başına ayırt edemez.
2. **Kelime-sınırı geçişi (`S02`) Eksen 2'yi çözer ancak yuva gramerini ve küresel geometriyi düzeltemez.** `S02`, 4 dilin tamamında hem Eksen 1 (`4/4`) hem Eksen 2 (`4/4`, ort. `+18.33 pp` eşdeğer kontrast, tüm `p <= 0.020`) eşiklerini geçerek `2/4` eksene ulaşır. Ancak ne kısaltma ne de sınır geçişi `OrdViol`'u (`0.322–0.326` vs. `[0.12, 0.20]`) veya `V8.0` 7-ölçütlü mesafesini (`2.199–2.205`, tekil `M12` `2.183`'ten hafifçe *kötü*) iyileştirir.
3. **Dil-dışı `S03` (`G02+LineEnd`) ön-kayıtlı eşitlik bozucuyu kazanır — fakat Eksen 2 ve Eksen 4'te açıkça takılır.** `G02`'ye satır-sonu kısaltması eklemek Validation `V8.0` mesafesini `1.716`'dan `1.688`'e indirir (Zipf `-0.400 -> -0.467`) ve `2/4` ekseni (Eksen 1 ve 3) geçerek `H8.3` Karar Sorusu 2 uyarınca `S02/la`'nın (`2/4`, `2.089`) önüne geçer. Buna karşın `S03`; Eksen 2'de (`-0.63 pp` eşdeğer, `+1.46 pp` ham B vs. `ZL3b` `+13.96 pp`), kelime uzunluğu yayılımında (`SD_L = 0.889` vs. `1.884`), Zipf eğiminde (`-0.467` vs. `-0.713`) ve 3-satırlık tekrarda (`0.0027` vs. `0.1255`) gerçek Voynich'ten kökten ayrışır.
4. **Sonuç:** Sağ-marj kâtip kısaltması ve yerel sınır benzeşmesi Eksen 1 ve Eksen 2'nin mekanik varlığını açıklayabilir; ancak **ne `M12` tabanlı dilsel kâtip modelleri (`S01`/`S02`) ne de kısaltmalı Cardan ızgarası (`S03`) 4 ekseni birlikte üretebilir**. `H8.3` uyarınca **`H0` korunur** (`4/4` aday: `0`).

## 4. Yeniden Üretim ve Çıktılar

- `results/v8_3_line_end/summary.json`
- `results/v8_3_line_end/metrics.csv` (`30` satır, SHA-256 `1de3e002287c58a015e38b9a65e2bb3ea4e0f74660a4af3a030e54e981f48ac6`)
- `PYTHONHASHSEED=11` ve `PYTHONHASHSEED=99` koşularında bayt düzeyinde birebir özdeştir.
