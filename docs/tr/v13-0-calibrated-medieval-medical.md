# V13.0 (`Exp17`) — Kalibreli Ölçek-Eşleşmeli Orta Çağ Tıp Şifre Çözümleme ve Yanlışlama Testi

- **Dal / Tohum:** `v13.0-calibrated-medieval-medical` / `tohum = 20261224` (`199` dengeli çoklu-küme boş-model permütasyonu)
- **Ön-Kayıt:** [H13.0-calibrated-medieval-medical.md](../../hypotheses/H13.0-calibrated-medieval-medical.md) (LF SHA-256: `e714e9209c34271b10a5b27bcee2e3c61a9a0b5653ce9f4811b18ab6027449bd`, Commit 1'den beri değişmedi) + denetim sonrası zeyil: [H13.0-amendment-p1.md](../../hypotheses/H13.0-amendment-p1.md)
- **Aşama 1 Dondurulmuş Paket SHA-256:** `0c4c8f078125c50f` (tam özet: [summary.json](../../results/v13_0_calibrated_medical/summary.json))
- **Veri Kilidi:** İki aşamalı bayt düzeyinde `Development` (`3.332` lokus, `stage1_deferred = 926`) -> görülmemiş `Validation` (`926` lokus, `stage2_deferred = 3.332`). `Prospective Hold-out` (`1.126` lokus) ve `f116v` (`1` lokus) gövdesi **hiç çözülmedi** (`holdout_access = []`).
- **Ön-Kayıtlı Nihai Karar:** **`H0_RETAINED_CALIBRATED_FALSIFICATION`**

---

## 1. Motivasyon ve Kamu Malı Tarihsel Tıp/Bitki Derlemleri

`V12.2`, Voynich `ZL3b` metnini 14 BPE birleştirmesiyle (`BPE-14`, `ZL3b` üzerinde `37–39` özgün sembol) sıkıştırmanın doğal dil koşullu entropisini (`Validation H2 = 3,095` bit) geri getirdiğini, ancak ortalama kelime uzunluğunu **`3,20` birim/kelime** düzeyine indirdiğini göstermişti (kısaltmasız modern/klasik dillerde `4,72-6,74` harf/kelime).

`V13.0`, bu ölçek uyuşmazlığını **dört gerçek Kamu Malı klasik ve Orta Çağ tıp/bitki derlemi** ([data/medieval_corpora/manifest.json](../../data/medieval_corpora/manifest.json)) ve GREEN `tur`/`fin` kontrolleriyle doğrudan sınar:

| Derlem | Tarihsel Kaynak (Kamu Malı) | Ham Token | Ham `mean_len` | Cappelli `mean_len` | Cappelli `H2` (bit) |
|---|---|---:|---:|---:|---:|
| `med_lat` | Celsus, *De medicina libri octo* (MS 1. yy Klasik Latince, 1891 basımı) | 22.045 | 5,481 | **3,261** | 3,578 |
| `med_ita` | *Libro della cura delle malattie* (14. yy Floransa İtalyancası, 1863) | 12.329 | 4,676 | **3,009** | 3,421 |
| `med_deu` | Konrad von Megenberg, *Das Buch der Natur: Von den Kräutern* (14. yy Orta Yüksek Almanca, 1861) | 18.308 | 4,213 | **2,763** | 3,594 |
| `med_fra_lat_circa` | Salerno *Circa Instans* (12–14. yy Orta Çağ Latince + Eski Fransızca geleneği, 1886) | 24.507 | 4,793 | **3,007** | 3,636 |
| `tur` | GREEN Türkçe kontrolü | 5.000 | 6,770 | 3,879 | 3,542 |
| `fin` | GREEN Fince kontrolü | 5.000 | 6,148 | 3,544 | 3,495 |

---

## 2. Zorunlu Pozitif Kontrol Kalibrasyon Kapısı (`4/4` ve `3/3` PASS)

Harf çökmesini önleyen **dengeli 33-sembollü çözücü** (`26` harfin tamamı kapsanır, harf başına en fazla `2` şifre sembolü) önce gerçek 1400'ler tıp metinlerinden üretilen 33-sembollü homofonik şifreler üzerinde sınandı:

| İz | Dil | `symbol_accuracy` | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | `stream_cov_len4` | Durum |
|---|---|---:|---:|---:|---:|---:|---|
| `PC_A_homophonic33` | `med_lat` | **0,7896** | 0,4268 | **0,2329** (296) | 0,3440 | — | **PASS** |
| `PC_A_homophonic33` | `med_ita` | **0,8357** | 0,5292 | **0,2665** (267) | 0,4392 | — | **PASS** |
| `PC_A_homophonic33` | `med_deu` | **0,9240** | 0,6500 | **0,3382** (344) | 0,4086 | — | **PASS** |
| `PC_A_homophonic33` | `med_fra_lat_circa` | **0,9682** | 0,6968 | **0,4315** (491) | 0,3530 | — | **PASS** |
| `PC_B_scriptio_continua33` | `med_lat` | **0,7454** | — | — | — | 0,1130 | **PASS** |
| `PC_B_scriptio_continua33` | `med_ita` | **0,8066** | — | — | — | 0,1898 | **PASS** |
| `PC_B_scriptio_continua33` | `med_deu` | **0,7826** | — | — | — | 0,1427 | **PASS** |

*Kalibrasyon ve Kapsam Notları (bkz. [H13.0-amendment-p1.md](../../hypotheses/H13.0-amendment-p1.md)):* (1) Pozitif kontroller `33` homofonik sembol kullanırken, `ZL3b` `BPE-14` fiilen `37–39` özgün sembol üretmektedir (her ikisi de `max_per_letter = 2` altında `26` harfin tamamını kapsar). (2) `PC_B` gerçek boşluksuz şifrelerde `%74,5–%80,7` sembol doğruluğu ve `%11,3–%19,0` uzunluk `>=4` akış kapsaması vermiştir; dolayısıyla `H13.0`'daki `0,35` Model B eşiği kalibresiz kalmış olup üç gerçek kontrol de bu eşiği geçemez. Bu nedenle Model B sonucu **keşifseldir** (Voynich'in `%1,2–%6,1` değeri deneysel `PC_B` bandının da `2–10` kat altındadır); birincil kalibreli yanlışlama kanıtı **Model A**'dan gelir. (3) Commit 1 öncesi Development kalibrasyonunda `PC_B med_lat` `0,5734` almış, aynı 2.500-tokenlik test dilimleri kullanılmış ve ayrıca keşifsel bir `BPE-6` (`<= 26` sembol) denemesi (`%1,3–%6,3` tip isabeti) yapılmıştır.

---

## 3. Görülmemiş `Validation` Sonuçları (Model A `0/6`, Model B `0/6`)

Aşama 1'de dondurulan `BPE-14` kuralları ve eşlemeler hiçbir yeniden ayar yapılmadan görülmemiş `Validation` (`926` lokus) üzerinde uygulandı:

### Model A — `BPE-14` vs. Cappelli Kısaltmalı 1400'ler Tıp (`PC-A` tabanı: `type_hit >= 0,233`, `top10 < 0,44`)

| Dil | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | `ll_per_char` | Null Ort. | `p_value` | `BH q` | Geçti mi? |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `med_lat` | 0,2909 | **0,0595** (108) | 0,5707 | -2,4725 | 0,0209 | 0,005 | 0,005 | `False` |
| `med_ita` | 0,3085 | **0,0467** (79) | 0,6719 | -2,3310 | 0,0170 | 0,005 | 0,005 | `False` |
| `med_deu` | 0,3480 | **0,0853** (150) | 0,5035 | -2,3927 | 0,0279 | 0,005 | 0,005 | `False` |
| `med_fra_lat_circa` | 0,3221 | **0,0854** (150) | 0,5370 | -2,4183 | 0,0288 | 0,005 | 0,005 | `False` |
| `tur` | 0,1775 | **0,0205** (32) | 0,9376 | -2,4958 | 0,0057 | 0,005 | 0,005 | `False` |
| `fin` | 0,1848 | **0,0456** (82) | 0,6098 | -2,3900 | 0,0087 | 0,005 | 0,005 | `False` |

### Model B — Boşluksuz `Scriptio Continua` (`PC-B` bandı: `0,113-0,190`; resmî eşik: `>= 0,35`)

| Dil | `stream_cov_len4` | `ll_per_char` | Null Ort. | `p_value` | `BH q` | Geçti mi? |
|---|---:|---:|---:|---:|---:|---|
| `med_lat` | **0,0612** | -2,7914 | 0,0039 | 0,005 | 0,0075 | `False` |
| `med_ita` | **0,0165** | -2,9799 | 0,0028 | 0,015 | 0,0150 | `False` |
| `med_deu` | **0,0568** | -2,7520 | 0,0032 | 0,005 | 0,0075 | `False` |
| `med_fra_lat_circa` | **0,0387** | -2,7762 | 0,0046 | 0,010 | 0,0120 | `False` |
| `tur` | **0,0118** | -2,9272 | 0,0009 | 0,005 | 0,0075 | `False` |
| `fin` | **0,0540** | -2,8767 | 0,0018 | 0,005 | 0,0075 | `False` |

---

## 4. Bilimsel Sonuç

1. **"Rastgele boş-modeli `p = 0,005` ile geçmek" çözümleme değildir:** Birbiriyle ilgisiz 6 dilin tamamı (`med_lat`, `med_ita`, `med_deu`, `med_fra_lat_circa`, `tur`, `fin`), yalnızca sık kısa Voynich dizilerini 1-2 harfli işlevsel dizilere eşlediği için `BH q <= 0,015` ile rastgele boş-modeli geçmektedir (`top10_share = %50,4-%93,8`).
2. **Kalibreli Yanlışlama:** Gerçek 33-sembollü homofonik Cappelli 1400'ler tıp şifrelerini **`%79,0-%96,8` sembol doğruluğu** (`%23,3-%43,2` dağınık kelime tipi kurtarma) ve boşluksuz 1400'ler tıp şifrelerini **`%74,5-%80,7` sembol doğruluğu** ile çözen aynı çözücü, görülmemiş Voynich `Validation` verisinde **`3-5 kat` aşağıda** (`%2,1-%8,5` tip kurtarma, `%1,2-%6,1` akış kapsaması) kalmış ve sıfır okunabilir metin üretmiştir.
3. **Yeniden Üretim:** `data/transcriptions/ZL3b-n.txt` sağlandıktan sonra `python -B experiments/exp17_v13_0_calibrated_medical/run.py` ve `pytest tests/test_v13_0_calibrated_medical.py`.
