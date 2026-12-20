# V12.0 / Exp14 — Gözetimsiz Ortografik Yeniden Bölümleme ve Ünlü/Ünsüz Kutuplu Karşılaştırmalı Hizalama

- **Ön kayıt:** [H12.0-resegment-polarity.md](../../hypotheses/H12.0-resegment-polarity.md) (Commit `dbf0296`, SHA-256 `e7a466f197fbec566f4487450c46f08b609655aa8c674cceef4585219096460b`, Commit 2'de değiştirilmedi)
- **Dal:** `v12.0-resegment-polarity` (`main` `e689835` tabanlı)
- **Sabit tohum:** `20261224` (Bölüm 1 için `199` satır-içi permütasyon; Bölüm 2 için `N_NULL = 199` eşleşmiş karıştırılmış kontrol, `RESTARTS = 4`, `STEPS = 120`, `11.000` eşleme / `5.324.000` değerlendirme)
- **Veri izolasyonu:** İki aşamalı bayt-düzeyinde ayrıştırma (`HoldoutGuard` + `ivtff.permitted_lines`). Aşama 1 yalnızca `Development` (`31` fiziksel grup, `2.646` `P`-katmanı satır) lokuslarını çözdü ve tüm birleştirme kuralları ile eşlemeleri dondurdu (`freeze_sha256 = c5da663b68fb34046040d22b0619e9597eb031b822de1a5299030bf3023bda45`); `926` `Validation`, `1.126` `Prospective Hold-out` ve `1` `f116v` lokusu gövdesi çözülmeden atlandı. Aşama 2 yalnızca `Validation` (`10` fiziksel grup, `622` `P`-katmanı satır; `279` `L` ve `25` `U` lokusu `P`-katmanı dışında) lokuslarını çözdü. `holdout_access = []`.
- **Bağımsız Denetim (`VO-Audit-V12.0-Reasonix`):** `PASS WITH NOTES` (`0` P0, `0` P1, `66/66` test PASS, temiz klonda bayt-düzeyinde özdeş `summary.json` ve `metrics.csv`; P2 denetim notları işlendi: `622` Validation `P`-satır sayısı düzeltildi, `metrics.csv` Bölüm 1 `passed=True` alanı yalnızca `R1_merge` kaynaklı birleşik `S1` OR kararını yansıtır, `S1` düşüşünün bağlamsal genellemesi canlı BECDA ile `V12.1`'de sınanacaktır).
- **Yayımlanan çıktılar:** [summary.json](../../results/v12_0_resegment_polarity/summary.json) ve [metrics.csv](../../results/v12_0_resegment_polarity/metrics.csv)

## Özet Bulgular

1. **Bölüm 1 (Ortografik Yeniden Bölümleme — Doğrulayıcı Yapısal Test `S1`):** **`S1_PASS`**.
   - Yalnızca Development'tan öğrenilip dondurulan `17` kenar-PMI birleştirme kuralı (`6` 1-harfli + `11` 2-harfli, `count >= 20`, `log2(PMI) >= 1,50`), görülmemiş Validation paragraf metninde `276` bitişik kelime çiftini (Development'ta `1.087`) birleştirerek `Delta_I_edge` değerini **`%43,21`** oranında düşürdü (`+0,1462` -> `+0,0830` bit; ön-kayıtlı `%35,0` eşiğini geçti).
   - Buna karşılık `qo...` (`len >= 4`) kelimelerini `"qo" + kalan` şeklinde bölmek (`R2_merge_split_qo`) `Delta_I_edge` değerini Validation'da **`-%102,55`** (`+0,1462` -> `+0,2962` bit) ve Development'ta `-%127,52` (`+0,1916` -> `+0,4358` bit) kötüleştirerek `"qo"` öbeğinin boşlukla ayrılan bağımsız bir birim olduğu hipotezini yanlışladı.
2. **Bölüm 2 (Atomik EVA + Ünlü/Ünsüz Kutuplu 7 GREEN Dil Hizalaması):**
   - **Resmi ön-kayıtlı karar:** **`H12_0_POSITIVE_SIGNAL`** (`1/44` taban-dışı hücre: `M1_R2_free / dictionary / lat`, `p_mc = 0,010`, `bh_q = 0,035`, `delta_V_utility_vs_M0 = +0,1598`, `delta_V_x_vs_M0 = +0,000176`).
   - **Kritik bilimsel şerh (sözlüksel çözümleme yok):** Bu tekil resmi eşik geçişi, `R2_merge_split_qo`'nun `"qo"` bölmesinden doğan **bir çapraz-entropi (`ce2`/`ce3`) + tek-token (`V_x = %0,018`, `5.669` tokende yalnız `1` eşleşme; `B_V_x = %0,02`) artifaktıdır**:
     - `55` hücrenin **hiçbiri** `%5` Panel A kök kapsama eşiğine yaklaşamadı (en yüksek `V_x = %1,66`, `M2_R2_polarity / dictionary / hun`, `bh_q = 0,8137`; en yüksek Panel B `B_V_x = %0,34`).
     - Ünlü/ünsüz kutup kilitli modellerin (`M2_R1_polarity` ve `M2_R2_polarity`) **hiçbiri geçmedi (`0/22`, tümü `bh_q >= 0,070`)**; sınıf-korumalı V/C karıştırma null kontrolü, kaba V/C fonotaktik kazancın tamamına yakınını soğurdu.
     - `S1` yapısal testini geçen `R1_merge` üzerindeki `M1_R1_free` modellerinin de **hiçbiri geçmedi (`0/11`**; `prose/tur` yalnız `ce2`/`ce3` ile `bh_q = 0,020` ve `dM0 = +0,3828` aldı ancak `V_x = %0,00` ile sıfır kök eşledi).

---

## Bölüm 1 — Gözetimsiz Ortografik Yeniden Bölümleme (`ZL3b` Paragraf Metni)

Development'ta dondurulan birleştirme kuralları (`rules_1`: `o|r`, `s|a`, `o|k`, `r|a`, `o|l`, `d|y`; `rules_2`: `os|ai`, `es|ai`, `ir|al`, `ar|am`, `or|ai`, `ar|ai`, `ar|al`, `ar|ar`, `ol|ke`, `hy|kc`, `al|ka`):

| Bölüm | Temsil | Token | Tip | TTR | Ort. Uzunluk | `H2` (bit) | `H3` (bit) | `I_obs` (bit) | `Delta_I_edge` (bit) | `Delta_I_edge` Düşüşü | `perm_p` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Development | `R0_raw` | 22.496 | 5.073 | 0,2255 | 4,9880 | 2,0413 | 1,8080 | 0,2122 | +0,1916 | +%0,00 | 0,0050 |
| Development | `R1_merge` | 21.409 | 5.374 | 0,2510 | 5,2412 | 2,0358 | 1,8053 | 0,1555 | +0,1349 | +%29,56 | 0,0050 |
| Development | `R2_merge_split_qo` | 24.620 | 5.096 | 0,2070 | 4,5576 | 2,0135 | 1,7960 | 0,4578 | +0,4358 | -%127,52 | 0,0050 |
| Validation | `R0_raw` | 5.327 | 2.088 | 0,3920 | 5,0133 | 2,1519 | 1,8705 | 0,1887 | +0,1462 | +%0,00 | 0,0050 |
| Validation | **`R1_merge`** | **5.051** | **2.143** | **0,4243** | **5,2873** | **2,1483** | **1,8664** | **0,1247** | **+0,0830** | **+%43,21** | **0,0050** |
| Validation | `R2_merge_split_qo` | 5.669 | 2.046 | 0,3609 | 4,7109 | 2,1137 | 1,8402 | 0,3372 | +0,2962 | -%102,55 | 0,0050 |

---

## Bölüm 2 — Validation Karşılaştırmalı Dil Hizalaması (`M0` vs. `M1` vs. `M2`)

### Düzyazı İzi (4 GREEN Dil: `fin`, `ita`, `lat`, `tur`)

| Model | Dil | `V_x` (%) | `V_y` (%) | `V_utility` | `null_V_u` | `dM0` | `p_mc` | `bh_q` | `B_V_x` (%) | Geçti |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `M0_raw_free` | `fin` | 0,04 | 0,10 | -5,4961 | -5,7038 | +0,0000 | 0,0550 | 0,2200 | 0,04 | Hayır |
| `M0_raw_free` | `ita` | 0,00 | 0,00 | -5,6716 | -5,6916 | +0,0000 | 0,4300 | 0,4950 | 0,00 | Hayır |
| `M0_raw_free` | `lat` | 0,00 | 0,00 | -5,7153 | -5,7201 | +0,0000 | 0,4950 | 0,4950 | 0,02 | Hayır |
| `M0_raw_free` | `tur` | 0,00 | 0,00 | -5,9200 | -5,9421 | +0,0000 | 0,3400 | 0,4950 | 0,00 | Hayır |
| `M1_R1_free` | `fin` | 0,00 | 0,00 | -5,5683 | -5,7160 | -0,0722 | 0,1300 | 0,1733 | 0,00 | Hayır |
| `M1_R1_free` | `ita` | 0,00 | 0,00 | -5,5098 | -5,6869 | +0,1617 | 0,0400 | 0,0800 | 0,00 | Hayır |
| `M1_R1_free` | `lat` | 0,00 | 0,00 | -5,6332 | -5,7158 | +0,0822 | 0,1950 | 0,1950 | 0,02 | Hayır |
| `M1_R1_free` | `tur` | 0,00 | 0,00 | -5,5371 | -5,9358 | +0,3828 | 0,0050 | 0,0200 | 0,00 | Hayır |
| `M1_R2_free` | `fin` | 0,04 | 0,05 | -5,3817 | -5,6914 | +0,1144 | 0,0300 | 0,0400 | 0,05 | Hayır |
| `M1_R2_free` | `ita` | 0,00 | 0,00 | -5,4941 | -5,6823 | +0,1774 | 0,0600 | 0,0600 | 0,00 | Hayır |
| `M1_R2_free` | `lat` | 0,00 | 0,00 | -5,4336 | -5,7117 | +0,2817 | 0,0200 | 0,0400 | 0,02 | Hayır |
| `M1_R2_free` | `tur` | 0,00 | 0,00 | -5,6126 | -5,9202 | +0,3074 | 0,0100 | 0,0400 | 0,04 | Hayır |
| `M2_R1_polarity` | `fin` | 0,00 | 0,00 | -5,3399 | -5,5453 | +0,1563 | 0,1750 | 0,2333 | 0,02 | Hayır |
| `M2_R1_polarity` | `ita` | 0,02 | 0,05 | -5,1463 | -5,5146 | +0,5253 | 0,0700 | 0,1500 | 0,02 | Hayır |
| `M2_R1_polarity` | `lat` | 0,00 | 0,00 | -5,1867 | -5,5533 | +0,5286 | 0,0750 | 0,1500 | 0,06 | Hayır |
| `M2_R1_polarity` | `tur` | 0,02 | 0,05 | -5,6550 | -5,6190 | +0,2649 | 0,4900 | 0,4900 | 0,00 | Hayır |
| `M2_R2_polarity` | `fin` | 0,00 | 0,00 | -5,3605 | -5,5608 | +0,1356 | 0,1300 | 0,3900 | 0,05 | Hayır |
| `M2_R2_polarity` | `ita` | 0,00 | 0,00 | -5,4118 | -5,5444 | +0,2598 | 0,1950 | 0,3900 | 0,00 | Hayır |
| `M2_R2_polarity` | `lat` | 0,00 | 0,00 | -5,6244 | -5,5916 | +0,0909 | 0,4950 | 0,6600 | 0,00 | Hayır |
| `M2_R2_polarity` | `tur` | 0,04 | 0,10 | -5,7256 | -5,6415 | +0,1943 | 0,6650 | 0,6650 | 0,16 | Hayır |

### Sözlük İzi (7 Dengeli Panel A Dili: `cum`, `fin`, `hun`, `ita`, `lat`, `oui`, `tur`)

| Model | Dil | `V_x` (%) | `V_y` (%) | `V_utility` | `null_V_u` | `dM0` | `p_mc` | `bh_q` | `B_V_x` (%) | Geçti |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `M0_raw_free` | `cum` | 0,00 | 0,00 | -5,3722 | -5,3320 | +0,0000 | 0,8950 | 0,8950 | — | Hayır |
| `M0_raw_free` | `fin` | 0,04 | 0,10 | -5,3542 | -5,3251 | +0,0000 | 0,6650 | 0,8342 | 0,04 | Hayır |
| `M0_raw_free` | `hun` | 0,00 | 0,00 | -5,3200 | -5,3389 | +0,0000 | 0,2200 | 0,8342 | 0,15 | Hayır |
| `M0_raw_free` | `ita` | 0,00 | 0,00 | -5,3256 | -5,3284 | +0,0000 | 0,4150 | 0,8342 | 0,00 | Hayır |
| `M0_raw_free` | `lat` | 0,00 | 0,00 | -5,3640 | -5,3363 | +0,0000 | 0,7150 | 0,8342 | 0,00 | Hayır |
| `M0_raw_free` | `oui` | 0,00 | 0,00 | -5,3525 | -5,3372 | +0,0000 | 0,6700 | 0,8342 | — | Hayır |
| `M0_raw_free` | `tur` | 0,04 | 0,10 | -5,3363 | -5,3435 | +0,0000 | 0,3450 | 0,8342 | 0,04 | Hayır |
| `M1_R1_free` | `cum` | 0,00 | 0,00 | -5,3482 | -5,3410 | +0,0240 | 0,5150 | 0,7420 | — | Hayır |
| `M1_R1_free` | `fin` | 0,00 | 0,00 | -5,3444 | -5,3319 | +0,0097 | 0,5300 | 0,7420 | 0,00 | Hayır |
| `M1_R1_free` | `hun` | 0,00 | 0,00 | -5,3485 | -5,3432 | -0,0285 | 0,5250 | 0,7420 | 0,00 | Hayır |
| `M1_R1_free` | `ita` | 0,00 | 0,00 | -5,3424 | -5,3323 | -0,0168 | 0,5200 | 0,7420 | 0,00 | Hayır |
| `M1_R1_free` | `lat` | 0,00 | 0,00 | -5,3725 | -5,3401 | -0,0085 | 0,8750 | 0,8750 | 0,02 | Hayır |
| `M1_R1_free` | `oui` | 0,00 | 0,00 | -5,3619 | -5,3430 | -0,0094 | 0,7500 | 0,8750 | — | Hayır |
| `M1_R1_free` | `tur` | 0,00 | 0,00 | -5,3235 | -5,3465 | +0,0127 | 0,1550 | 0,7420 | 0,06 | Hayır |
| `M1_R2_free` | `cum` | 0,00 | 0,00 | -5,3227 | -5,3326 | +0,0495 | 0,3400 | 0,3450 | — | Hayır |
| `M1_R2_free` | `fin` | 0,00 | 0,00 | -5,2960 | -5,3323 | +0,0581 | 0,1600 | 0,2800 | 0,00 | Hayır |
| `M1_R2_free` | `hun` | 0,00 | 0,00 | -5,3383 | -5,3477 | -0,0183 | 0,2650 | 0,3450 | 0,00 | Hayır |
| `M1_R2_free` | `ita` | 0,00 | 0,00 | -5,2103 | -5,3351 | +0,1153 | 0,0100 | 0,0350 | 0,00 | Hayır |
| **`M1_R2_free`** | **`lat`** | **0,02** | **0,05** | **-5,2042** | **-5,3400** | **+0,1598** | **0,0100** | **0,0350** | **0,02** | **Evet*** |
| `M1_R2_free` | `oui` | 0,00 | 0,00 | -5,3333 | -5,3400 | +0,0192 | 0,3450 | 0,3450 | — | Hayır |
| `M1_R2_free` | `tur` | 0,09 | 0,20 | -5,2807 | -5,3449 | +0,0555 | 0,0350 | 0,0817 | 0,09 | Hayır |
| `M2_R1_polarity` | `cum` | 0,00 | 0,00 | -5,2493 | -5,2367 | +0,1229 | 0,4950 | 0,8700 | — | Hayır |
| `M2_R1_polarity` | `fin` | 0,00 | 0,00 | -5,3096 | -5,2421 | +0,0446 | 0,7700 | 0,8700 | 0,00 | Hayır |
| `M2_R1_polarity` | `hun` | 0,00 | 0,00 | -5,2977 | -5,2626 | +0,0223 | 0,7250 | 0,8700 | 0,06 | Hayır |
| `M2_R1_polarity` | `ita` | 0,08 | 0,09 | -5,2632 | -5,2374 | +0,0624 | 0,5750 | 0,8700 | 0,08 | Hayır |
| `M2_R1_polarity` | `lat` | 0,00 | 0,00 | -5,2978 | -5,2537 | +0,0662 | 0,7500 | 0,8700 | 0,02 | Hayır |
| `M2_R1_polarity` | `oui` | 0,00 | 0,00 | -5,3124 | -5,2550 | +0,0401 | 0,8700 | 0,8700 | — | Hayır |
| `M2_R1_polarity` | `tur` | 0,24 | 0,28 | -5,2430 | -5,2602 | +0,0932 | 0,3150 | 0,8700 | 0,14 | Hayır |
| `M2_R2_polarity` | `cum` | 0,09 | 0,20 | -5,2601 | -5,2561 | +0,1121 | 0,4650 | 0,8137 | — | Hayır |
| `M2_R2_polarity` | `fin` | 0,00 | 0,00 | -5,2571 | -5,2525 | +0,0971 | 0,4550 | 0,8137 | 0,07 | Hayır |
| `M2_R2_polarity` | `hun` | 1,66 | 1,03 | -5,2578 | -5,2656 | +0,0622 | 0,4250 | 0,8137 | 0,00 | Hayır |
| `M2_R2_polarity` | `ita` | 0,02 | 0,05 | -5,2792 | -5,2481 | +0,0465 | 0,6050 | 0,8350 | 0,02 | Hayır |
| `M2_R2_polarity` | `lat` | 0,00 | 0,00 | -5,3220 | -5,2711 | +0,0421 | 0,8350 | 0,8350 | 0,00 | Hayır |
| `M2_R2_polarity` | `oui` | 0,16 | 0,24 | -5,1505 | -5,2700 | +0,2020 | 0,0100 | 0,0700 | — | Hayır |
| `M2_R2_polarity` | `tur` | 0,04 | 0,10 | -5,3067 | -5,2676 | +0,0296 | 0,8000 | 0,8350 | 0,34 | Hayır |

\* *Ön-kayıtlı resmi eşik `ce2`/`ce3` artışı (`+0,1598`) + `1` eşleşen token (`V_x = %0,018`) üzerinden tetiklendi; `R2_merge_split_qo` kaynaklı sözlüksel-olmayan artifakttır, dil çözümlemesi değildir.*

---

## Bölüm 3 — KEŞİFSEL / DOĞRULANMAMIŞ: Development El 2 Minimal Çift Tablosu

> **KEŞİFSEL / DOĞRULANMAMIŞ:** Yalnızca Development El 2 (`$H=2`) verisi üzerindedir; doğrulayıcı ağırlığı sıfırdır.

En yüksek Validation skorlu dondurulmuş `M2_*_polarity` eşlemeleri:
- **Türkik/Uralik:** `M2_R2_polarity / dictionary / oui` (`V_utility = -5,1505`, `V_x = %0,16`, `bh_q = 0,0700`)
- **Romen/Latin:** `M2_R1_polarity / prose / ita` (`V_utility = -5,1463`, `V_x = %0,02`, `bh_q = 0,1500`)

| EVA Kelimesi | Atomik İşaretler | Dev El 2 Sayısı | Türkik/Uralik (`oui`) | Romen/Latin (`ita`) |
|---|---|---:|---|---|
| `chdy` | `ch-d-y` | 58 | `jtì` | `kgi` |
| `chedy` | `ch-e-d-y` | 221 | `jatì` | `kùgi` |
| `shdy` | `sh-d-y` | 15 | `ytì` | `dgi` |
| `shedy` | `sh-e-d-y` | 238 | `yatì` | `dùgi` |
| `qokedy` | `q-o-k-e-d-y` | 168 | `yızatì` | `kàzùgi` |
| `qokeedy` | `q-o-k-ee-d-y` | 132 | `yızûtì` | `kàzıgi` |
| `oldy` | `o-l-d-y` | 16 | `ığtì` | `àtgi` |
| `daldy` | `d-a-l-d-y` | 4 | `tuğtì` | `gutgi` |
| `okar` | `o-k-a-r` | 51 | `ızuk` | `àzut` |
| `olkar` | `o-l-k-a-r` | 11 | `ığzuk` | `àtzut` |
