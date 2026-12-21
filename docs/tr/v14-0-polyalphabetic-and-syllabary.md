# V14.0 (`Exp18`) — Kalibreli 3-Konumlu Çok-Alfabeli (Polyalphabetic) ve 38–40 Birimli Hece Yazısı (Syllabary) Testi

- **Dal / Tohum:** `v14.0-polyalphabetic-and-syllabary` / `tohum = 20261227` (`199` eşleşmiş-yapılı boş-model permütasyonu)
- **Ön-Kayıt:** [H14.0-polyalphabetic-and-syllabary.md](../../hypotheses/H14.0-polyalphabetic-and-syllabary.md) (LF SHA-256: `7020298166c12dda7048a4159044599801fbce28b46690b27741ed0179471826`, Commit 1'den beri değişmedi) + denetim sonrası zeyil: [H14.0-amendment-p1.md](../../hypotheses/H14.0-amendment-p1.md)
- **Aşama 1 Dondurulmuş Paket SHA-256:** `ffb1bf1534694ecf` (tam özet: [summary.json](../../results/v14_0_poly_syllabary/summary.json))
- **Veri Kilidi:** İki aşamalı bayt düzeyinde `Development` (`3.332` lokus, `stage1_deferred = 926`) -> görülmemiş `Validation` (`926` lokus, `stage2_deferred = 3.332`). `Prospective Hold-out` (`1.126` lokus) ve `f116v` (`1` lokus) gövdesi **hiç çözülmedi** (`holdout_access = []`).
- **Ayrık Derlem Bölünmesi:** `[%0..%60]` dil modeli eğitimi, `[%60..%75]` kullanılmayan kalibrasyon tamponu, `[%75..%100]` görülmemiş `Exp18` pozitif kontrol dilimi (`<= 2.000` token/derlem).
- **Ön-Kayıtlı Nihai Karar:** **`H0_RETAINED_CALIBRATED_FALSIFICATION`**

---

## 1. Sınanan İki Yeni Şifre / Yazı Ailesi

`V13.0` (`v13.0.0`) tek-alfabeli homofonik Cappelli kısaltmalı şifreleri yanlışladıktan sonra, `V14.0` dört Kamu Malı klasik/Orta Çağ tıp derlemi (`med_lat` MS 1. yy Celsus, `med_ita` 14. yy Floransa, `med_deu` 14. yy Orta Yüksek Almanca, `med_fra_lat_circa` 12–14. yy Salerno/Camus 1886 — son bölümde İtalyanca editoryal notlar içerir) ve GREEN `tur`/`fin` kontrolleri üzerinde yapısal olarak tamamen farklı iki aileyi sınar:

1. **Model P (`3`-Konumlu Çok-Alfabeli Şifre):** Kelime başı (`Start`), orta (`Mid`) ve son (`End`) konumları için 3 bağımsız alfabe; Voynich'in aşırı konum katılığının (`OrdViol = 0,160–0,165`) konuma-bağlı bir şifreden gelip gelmediğini doğrudan test eder.
2. **Model S (`38–40` Birimli Hece/Çift-Harf Yazısı — Syllabary):** Voynich `BPE-14`'ün `37–39` birimini (`3,06–3,20` birim/kelime), her dilin `38–40` birimlik hece/çift-harf envanterine 1'e 1 eşleyerek kısaltma gerektirmeden tam uzunlukta kelimelere açar.

---

## 2. Zorunlu Ayrık Pozitif Kontrol Kalibrasyon Kapısı (`PC-P 3/4` ve `PC-S 4/4` PASS)

| İz | Dil | Doğruluk | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | Durum |
|---|---|---:|---:|---:|---:|---|
| `PC_P_3slot_poly` | `med_lat` | **0,9995** | 0,6910 | **0,4379** (427) | 0,2504 | **PASS** |
| `PC_P_3slot_poly` | `med_ita` | **0,9996** | 0,7540 | **0,4809** (302) | 0,3422 | **PASS** |
| `PC_P_3slot_poly` | `med_deu` | 0,8132 | 0,4765 | 0,1759 (152) | 0,4460 | `False` |
| `PC_P_3slot_poly` | `med_fra_lat_circa` | **0,9996** | 0,6815 | **0,4182** (404) | 0,2722 | **PASS** |
| `PC_S_syllabary` | `med_lat` | **1,0000** | 0,6910 | **0,4379** (427) | 0,2504 | **PASS** |
| `PC_S_syllabary` | `med_ita` | **0,9997** | 0,7540 | **0,4809** (302) | 0,3422 | **PASS** |
| `PC_S_syllabary` | `med_deu` | **1,0000** | 0,6810 | **0,3218** (278) | 0,3517 | **PASS** |
| `PC_S_syllabary` | `med_fra_lat_circa` | **1,0000** | 0,6815 | **0,4182** (404) | 0,2722 | **PASS** |

---

## 3. Görülmemiş `Validation` Sonuçları (`0/4` Kalibreli Tıp Dili + `2` Kalibresiz Kontrol)

*Kapsam notu (bkz. [H14.0-amendment-p1.md](../../hypotheses/H14.0-amendment-p1.md)):* Yalnızca 4 klasik/Orta Çağ tıp derlemi `PC-P`/`PC-S` ile kalibre edilmiştir; `tur` (`37` birim) ve `fin` (`34` birim; kusursuz çözümlemede dahi `0,1922 < 0,20` verir) kalibresiz kontrollerdir.

### Model P — 3-Konumlu Çok-Alfabeli (`PC-P` tabanı: `%41,8–%48,1` tip kurtarma, `top10 < 0,35`)

| Dil | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | Null Ort. | `p_value` | `BH q` | Geçti mi? |
|---|---:|---:|---:|---:|---:|---:|---|
| `med_lat` | 0,0770 | **0,0140** (29) | 0,8659 | 0,0035 | 0,005 | 0,005 | `False` |
| `med_ita` | 0,1367 | **0,0174** (36) | 0,8585 | 0,0054 | 0,005 | 0,005 | `False` |
| `med_deu` | 0,1416 | **0,0290** (60) | 0,6233 | 0,0073 | 0,005 | 0,005 | `False` |
| `med_fra_lat_circa` | 0,1606 | **0,0251** (52) | 0,7556 | 0,0077 | 0,005 | 0,005 | `False` |
| `tur` | 0,0885 | **0,0077** (16) | 0,9618 | 0,0018 | 0,005 | 0,005 | `False` |
| `fin` | 0,0496 | **0,0082** (17) | 0,9659 | 0,0004 | 0,005 | 0,005 | `False` |

### Model S — 38–40 Birimli Hece Yazısı (`PC-S` tabanı: `%32,2–%48,1` tip kurtarma, `top10 < 0,36`)

| Dil | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | Null Ort. | `p_value` | `BH q` | Geçti mi? |
|---|---:|---:|---:|---:|---:|---:|---|
| `med_lat` | 0,1536 | **0,0285** (59) | 0,7029 | 0,0082 | 0,005 | 0,006 | `False` |
| `med_ita` | 0,1628 | **0,0223** (46) | 0,7682 | 0,0097 | 0,005 | 0,006 | `False` |
| `med_deu` | 0,2381 | **0,0397** (82) | 0,5710 | 0,0163 | 0,005 | 0,006 | `False` |
| `med_fra_lat_circa` | 0,2116 | **0,0324** (67) | 0,6424 | 0,0140 | 0,005 | 0,006 | `False` |
| `tur` | 0,1168 | **0,0097** (20) | 0,9309 | 0,0043 | 0,005 | 0,006 | `False` |
| `fin` | 0,0469 | **0,0073** (14) | 0,9840 | 0,0032 | 0,010 | 0,010 | `False` |

---

## 4. Bilimsel Sonuç ve Yeniden Üretim

1. **Sınanan her iki model de kalibreli tıp derlemlerinde yanlışlandı (`0/4` kalibreli dil + `2` kalibresiz kontrol):** Gerçek şifrelerde `Model P` geçen `3/4` tıp derleminde **`%99,95–%99,96`** sembol çözümleme doğruluğu (`%41,8–%48,1` tip kurtarma; `med_deu` `%81,32` / `%17,59` ile `PC-P` eşiğinin altında kaldı), `Model S` ise hedef dil birim bölümlemesiyle `4/4` tıp derleminde **`%99,97–%100,0`** birim çözümleme doğruluğu (`%32,2–%48,1` tip kurtarma; bağımsız denetimdeki şifreli-metin bölümleme ve görülmemiş token testleri de 4 tıp dilinin eşiği geçtiğini doğruladı) elde etti. Görülmemiş Voynich `Validation` verisinde sınanan bu iki özgül model **`8–30 kat` aşağıda** (`%0,73–%3,97` tip kurtarma, `top10 = %57,1–%98,4`) kaldı ve okunabilir tek bir cümle üretmedi.
2. **Yeniden Üretim:** `data/transcriptions/ZL3b-n.txt` sağlandıktan sonra `python -B experiments/exp18_v14_0_poly_syllabary/run.py` ve `pytest tests/test_v14_0_poly_syllabary.py`.
