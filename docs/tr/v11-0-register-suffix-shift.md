# V11.0 / Exp12 — Currier B İçi Bölümler Arası Kök–Sonek Kayması ve Validation Genelleme Testi

- **Ön-kayıt:** [H11.0-register-suffix-shift.md](../../hypotheses/H11.0-register-suffix-shift.md) (`aec48c6` commit'inde mühürlendi, LF SHA-256 `b9433156665dd358422ce88ef36f45c379cd8191f0574a37d17c01f5ed5bee65`, değiştirilmedi)
- **Sonuç sonrası düzeltme eki (post-hoc):** [H11.0-amendment-p1.md](../../hypotheses/H11.0-amendment-p1.md) — **Uyarı:** Bu protokolde olumlu kararlar (`PASS_TEST1`, `PASS_TEST2_CLEAN`, `H11_CONFIRMED_PURE_REGISTER_SHIFT`, `H11_PARTIAL_SECTION_GENERALIZES_HAND_CONFOUNDED`) kilitli Validation kümesinde **erişilemezdir** (`C(8,4) = 70` -> tam `p_min = 0,014286 > 0,01`, `1.000` permütasyonda `8/8` için `p = 18/1001 = 0,017982`; Validation bölümleri arasında veya `Biyolojik-B` ile `Tarif-B` arasında ortak Davis kâtibi yoktur). Dolayısıyla deneyin doğrulayıcı gücü **sınırlı/keşifseldir**; orijinal ön-kayıtlı `H0_RETAINED` sonucu değiştirilmeden korunmuştur.
- **Sabit tohum ve permütasyon:** `20261222` (`1.000` permütasyon)
- **Karar Sorusu 1 (Test 1 — `Dev -> Val` 4-bölüm sınıflandırması):** **`REJECT_TEST1`** (`combined_nb` Validation doğruluğu `%25,0` [`2/8` sayfa], `macro_f1_present = 0,3667`, `p_acc = 0,5065`, `p_f1 = 0,4436`; karşılaştırma için Development grup-dışarıda `LOGO` doğruluğu `%89,13` [`41/46`], `Macro-F1 = 0,9106`)
- **Karar Sorusu 2 (Test 2 — Aynı gövdede `-edy <-> -eey` kayması ve el/kâtip kontrolü):** **`PARTIAL_HAND_CONFOUNDED`** (örneklem-dışı aynı gövde kayması hem `Dev Biyolojik-B vs. Val Tarif-B` [`Delta_MH = +0,1521`, `p = 0,0050`, `p_bonf4 = 0,0200`, `7/8` gövde pozitif, `3` gövde `BH q <= 0,05`, tam grup sırası `1/5`] hem de saf Validation içi `Val Bitkisel-B vs. Val Tarif-B` [`Delta_MH = +0,1166`, `p = 0,0340`, `7/8` gövde pozitif] karşılaştırmalarında doğrulandı; ancak `Biyolojik-B` [`$H=2`, Quire 13] ile `Tarif-B` [`$H=3`, Quire 20] arasında ortak Davis kâtibi/eli `0`'dır)
- **Karar Sorusu 3 (Test 3 — Doğal dil JSD/L1 büyüklük referansı):** **`EXCEEDS_MONO_REGISTER_DRIFT`** (örneklem-dışı Voynich `JSD_10 = 0,0730–0,0833` bit vs. GREEN 4-dil ardışık `1.000` kelimelik blok ortalaması `0,0246` bit ve Voynich bölüm-içi grup ortalaması `0,0456` bit)
- **Nihai Karar:** **`H0_RETAINED`**
- **İki aşamalı veri izolasyonu ve Hold-out bütünlüğü:** `11` kilitli Prospective Hold-out grubunda **`0`** çözülmüş erişim (`1.126` `ZL3b` kaydı + `1` kilit dışı `f116v` kaydı gövdesi çözülmeden atlandı). Aşama 1 dondurma tamamlanana kadar `926` `Validation` kaydını çözmeden atlar (`frozen_tables_sha256 = d9317c2e057795324d537c8cfd774f22bb343e5dbbddca7c0d9c0f21f0c46d4e`); Aşama 2 `3.332` `Development` kaydını atlar.

## 1. Kilitli Veri Ayrımı Altında Currier B Kapsamı (`ZL3b`)

Yalnızca `Currier B` sayfaları (`$L=B`, `?` ve `@` içermeyen `uzunluk >= 3` temiz tokenler):
- **Development (`53` Currier B sayfası, `13` fiziksel grup, `14.748` `P_only` token; `64` Currier `A` ve `13` Currier `U` sayfası dışlandı):** `Bitkisel-B` (`15` sayfa, `4` grup, `1.651` `P` token, El `2` ve `5`), `Biyolojik-B` (`16` sayfa, `4` grup, `4.773` `P` token, El `2`), `Astronomik–Kozmolojik-B` (`7` sayfa, `1` grup `85-86-rose`, `1.498` `P` token, El `2` ve `4`), `Farmasötik/Tarif-B` (`15` sayfa, `4` grup, `6.826` `P` token, El `3`).
- **Validation (toplam `8` Currier B sayfası — `4` Bitkisel-B, `4` Tarif-B, `0` Biyolojik-B, `0` Astronomik-B; `2` fiziksel grup, `1.811` `P_only` token):** `Bitkisel-B` (`26-31` grubu, Quire 4, El `2`, `4` sayfa, `347` `P` token) ve `Farmasötik/Tarif-B` (`105-114` grubu, Quire 20, El `3`, `4` sayfa, `1.464` `P` token). Kilitli `split_locked.csv` ve `ZL3b` `$L=` etiketleri altında `Biyolojik` bölümünde `0` Validation grubu vardır; `71-72` Astronomik grubu (`8` sayfa, `219` lokus; tüm `U` toplamı `10` sayfa, `226` lokus) Currier `U`, `88-89` Farmasötik ile diğer `6` Bitkisel Validation grubu (`24` sayfa; tüm `A` toplamı `28` sayfa, `493` lokus) ise Currier `A` olduğundan Validation Currier B kümesinde **`0` Biyolojik-B ve `0` Astronomik-B sayfası** yer alır.

## 2. Test 1 — Saf Konu / Bölüm Genellemesi (`Dev -> Val`)

| İz (`Track`) | Model | Dev LOGO (`46` syf, `12` grp) Doğruluk | Dev LOGO Macro-F1 | Val (`8` syf, `2` grp) Doğruluk | Val `macro_f1_present` | Val Sayfa-Perm `p_acc` | Val Sayfa-Perm `p_f1` |
|---|---|---:|---:|---:|---:|---:|---:|
| `P_only` (Birincil) | `word_nb` | `%84,78` | `0,8666` | `%25,00` (`2/8`) | `0,3667` | `0,5205` | `0,4386` |
| `P_only` (Birincil) | `suffix_nb` | `%73,91` | `0,8189` | `%25,00` (`2/8`) | `0,3667` | `0,5105` | `0,4545` |
| **`P_only` (Birincil)** | **`combined_nb`** | **`%89,13`** | **`0,9106`** | **`%25,00` (`2/8`)** | **`0,3667`** | **`0,5065`** | **`0,4436`** |
| `P_plus_L` (Ek kontrol) | `combined_nb` | `%91,30` | `0,9319` | `%25,00` (`2/8`) | `0,3667` | `0,4945` | `0,4176` |

**Tanısal bulgu:** `Development` içinde grup-dışarıda (`LOGO`) sınıflandırma `%89,13` (`41/46`) doğruluğa ulaşırken, hiç görülmemiş `Validation` sayfalarında (`26-31` ve `105-114`) 4-sınıflı tahmin şans düzeyine (`2/8`, `%25,0`) düşmektedir:
1. Görülmemiş `Bitkisel-B` grubu `26-31` (`$H=2`, Quire 4), Development `Bitkisel-B`'ye (`82,87–131,47‰`) kıyasla çok yüksek `-edy` (`239,19‰`) sergilediği için `26r` ve `31r` sayfaları aynı kâtibin (`$H=2`) `Biyolojik-B` sınıfına, `31v` ise `Tarif-B`'ye çekilmiştir (`26v` doğru biçimde `Bitkisel` tahmin edilmiştir).
2. Görülmemiş `Tarif-B` grubu `105-114` (`$H=3`, Quire 20), yüksek `-dy` (`81,97‰`) ve orta düzey `-eey` (`60,11‰`) dağılımı nedeniyle `105r`, `105v` ve `114r` sayfalarında `Astronomik–Kozmolojik-B`'ye kaymıştır (`114v` doğru biçimde `Tarif-B` tahmin edilmiştir). Dolayısıyla saf bölüm kelime/sonek torbası profilleri yeni formalar üzerinde 4-sınıflı ayrımı tek başına koruyamamaktadır.

## 3. Test 2 — Aynı Gövdede `-edy <-> -eey` Kayması ve Kâtip/El Kontrolü

### 3.1 Mantel-Haenszel ve Gövde Bazlı Sonuçlar (`P_only`, Örtüşmesiz Gövde + Sonek)

| Karşılaştırma | Sayfa (`A+B`) | Grup (`C`) | `Delta_MH` (`-edy` vs `-eey`) | Sayfa-Perm `p` (`p_bonf4`) | Grup-Perm `GROUP_PASS` | Pozitif Gövde | `BH q <= 0,05` Gövdeler |
|---|---:|---:|---:|---:|:---:|:---:|---|
| **`Dev Biyolojik-B vs. Val Tarif-B`** | `16 + 4` | `4 vs 1` (`5`) | **`+0,1521`** | **`0,0050`** (`0,0200`) | **Evet** (`sıra 1/5`) | **`7 / 8`** | **`sh-`, `qo-`, `ok-`** (`3`) |
| **`Val Bitkisel-B vs. Val Tarif-B`** | `4 + 4` | `1 vs 1` (`2`) | **`+0,1166`** | **`0,0340`** (`0,1359`) | Hayır (`sıra 1/2`) | **`7 / 8`** | yok (`0`) |
| `Dev Biyolojik-B vs. Dev Tarif-B` | `16 + 15` | `4 vs 4` (`70`) | `+0,2354` | `0,0010` (`0,0040`) | Evet (`1/70 = 0,0143`) | `8 / 8` | `8` gövdenin tümü |
| `Dev Bitkisel-B vs. Dev Tarif-B` | `15 + 15` | `4 vs 4` (`70`) | `+0,2238` | `0,0010` (`0,0040`) | Evet (`1/70 = 0,0143`) | `8 / 8` | `7` gövde |
| `Dev El-2 Biyolojik-B vs. El-2 Bitkisel-B` | `16 + 12` | `4 vs 3` (`35`) | **`-0,0073`** | `0,5375` (`1,0000`) | Hayır | `3 / 8` | `0` (`Delta_MH_edy10 = +0,2840`, `p=0,001`) |
| `Dev El-2 Biyolojik-B vs. El-2 Astro-B` | `16 + 6` | `4 vs 1` (`5`) | **`+0,2050`** | **`0,0010`** (`0,0040`) | Evet (`sıra 1/5`) | `8 / 8` | `6` gövde |

**`Dondurulmuş Dev Biyolojik-B` vs. `Görülmemiş Val Tarif-B`** üzerinde gövde bazında `-edy / (-edy + -eey)` kayması:
- `sh-`: `262/286` (`0,9161`) vs. `12/19` (`0,6316`) -> **`+0,2845`** (`p = 0,0020`, `q_BH = 0,0160`, `p_bonf = 0,0160`)
- `qo-`: `127/138` (`0,9203`) vs. `26/34` (`0,7647`) -> **`+0,1556`** (`p = 0,0110`, `q_BH = 0,0346`, `p_bonf = 0,0879`)
- `ok-`: `81/95` (`0,8526`) vs. `13/21` (`0,6190`) -> **`+0,2336`** (`p = 0,0130`, `q_BH = 0,0346`, `p_bonf = 0,1039`)
- `ch-`: `226/259` (`0,8726`) vs. `36/51` (`0,7059`) -> `+0,1667` (`p = 0,0350`, `q_BH = 0,0699`)
- `ol-`: `78/92` (`0,8478`) vs. `12/16` (`0,7500`) -> `+0,0978` (`p = 0,1389`, `q_BH = 0,1931`)
- `ot-`: `68/80` (`0,8500`) vs. `20/29` (`0,6897`) -> `+0,1603` (`p = 0,1449`, `q_BH = 0,1931`)
- `lk-`: `12/14` (`0,8571`) vs. `4/7` (`0,5714`) -> `+0,2857` (`p = 0,2318`, `q_BH = 0,2649`)
- `qok-`: `296/365` (`0,8110`) vs. `24/29` (`0,8276`) -> `-0,0166` (`p = 0,5844`, `q_BH = 0,5844`)

İkincil `P_plus_L` duyarlılık izi, Test 2'de `Val_Herbal_vs_Val_Pharma` eşiğini geçemediğinden **`REJECT_TEST2`** verir (`Delta_MH = +0,1166`, `p = 0,0579`).

### 3.2 Fiziksel Folyo Grubu ve Davis Eli (`$H`) Tablosu (`P_only`)

| Ayrım | Quire | Grup | Bölüm | El (`$H`) | Sayfa | `P` Token | `-edy` (‰) | `-eey` (‰) | `-dy` (‰) | `-ky` (‰) | `-edy / (-edy + -eey)` |
|---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Dev | `5` | `33-40` | `Herbal` | `2` | `4` | `328` | `103,66` | `30,49` | `125,00` | `42,68` | `0,7727` |
| Dev | `5` | `34-39` | `Herbal` | `2` | `4` | `497` | `128,77` | `12,07` | `124,75` | `34,21` | `0,9143` |
| Dev | `7` | `50-55` | `Herbal` | `2` | `4` | `362` | `82,87` | `22,10` | `127,07` | `44,20` | `0,7895` |
| Dev | `8` | `57-66` | `Herbal` | `5` | `3` | `464` | `131,47` | `21,55` | `172,41` | `51,72` | `0,8592` |
| Dev | `13` | `75-84` | `Biological` | `2` | `4` | `1.287` | `313,13` | `38,85` | `50,51` | `26,42` | `0,8896` |
| Dev | `13` | `76-83` | `Biological` | `2` | `4` | `1.438` | `307,37` | `43,81` | `45,20` | `21,56` | `0,8752` |
| Dev | `13` | `77-82` | `Biological` | `2` | `4` | `1.149` | `305,48` | `61,79` | `18,28` | `21,76` | `0,8318` |
| Dev | `13` | `78-81` | `Biological` | `2` | `4` | `899` | `337,04` | `33,37` | `48,94` | `30,03` | `0,9099` |
| Dev | `14` | `85-86-rose` | `Astro-Cosmo-Zodiac` | `2+4` | `7` | `1.498` | `107,48` | `52,07` | `103,47` | `12,68` | `0,6736` |
| Dev | `20` | `103-116` | `Pharma-Recipes` | `3` | `3` | `1.395` | `158,42` | `111,83` | `35,13` | `20,07` | `0,5862` |
| Dev | `20` | `106-113` | `Pharma-Recipes` | `3` | `4` | `1.751` | `123,93` | `55,97` | `71,96` | `17,13` | `0,6889` |
| Dev | `20` | `107-112` | `Pharma-Recipes` | `3` | `4` | `1.611` | `139,04` | `96,21` | `47,80` | `19,86` | `0,5910` |
| Dev | `20` | `108-111` | `Pharma-Recipes` | `3` | `4` | `2.069` | `223,78` | `109,23` | `26,10` | `9,67` | `0,6720` |
| **Val** | **`4`** | **`26-31`** | **`Herbal`** | **`2`** | **`4`** | **`347`** | **`239,19`** | **`57,64`** | **`74,93`** | **`20,17`** | **`0,8058`** |
| **Val** | **`20`** | **`105-114`** | **`Pharma-Recipes`** | **`3`** | **`4`** | **`1.464`** | **`141,39`** | **`60,11`** | **`81,97`** | **`7,51`** | **`0,7017`** |

**Kâtip / El Yorumu:** Tüm El-2 (`$H=2`) Bitkisel ve Biyolojik grupları (`0,773–0,914`; Val `26-31` dahil `0,806`) ile El-5 Bitkisel grubu (`0,859`), El-3 (`$H=3`, Quire 20) Tarif gruplarının tamamının (`0,586–0,702`; Val `105-114` dahil `0,702`) üzerindedir. Buna karşılık aynı kâtip (`$H=2`) içinde `Biyolojik-B` ile `Bitkisel-B` karşılaştırıldığında `-edy <-> -eey` için **istatistiksel olarak anlamlı fark tespit edilmedi (`p = 0,5375`)** (`Delta_MH = -0,0073`); aynı kâtip içindeki gerçek fark `-edy` (`314,1‰` vs `107,8‰`) ile `-dy/-ky` (`65,4‰` vs `165,1‰`, `p = 0,0010`) arasında ve `$H=2` `Astronomik-B`'ye karşı (`+0,2050`, `p = 0,0010`) oluşmaktadır. Dolayısıyla `Biyolojik-B <-> Tarif-B` arasındaki `-edy <-> -eey` kayması örneklem dışında istatistiksel olarak gerçek olmakla birlikte **El 2 (Quire 13) ile El 3 (Quire 20) kâtip/yazım sınırından bağımsız bir saf dilbilgisel kip olarak ayrılamamaktadır**.

## 4. Test 3 — Doğal Dil Ardışık Blok Sonek Kayması Referansı

| Derlem / Çift | Kapsam | `JSD_10` (bit) | `L1_10` | Kıyas Referansı |
|---|---|---:|---:|---|
| GREEN `tr` | `5 x 1.000` kelime ardışık ort. (`300w` ort.) | `0,0206` (`0,0671`) | `0,2776` | tek-tür hukuk düzyazısı |
| GREEN `la` | `5 x 1.000` kelime ardışık ort. (`300w` ort.) | `0,0256` (`0,0493`) | `0,2645` | tek-tür tarih düzyazısı |
| GREEN `it` | `5 x 1.000` kelime ardışık ort. (`300w` ort.) | `0,0177` (`0,0526`) | `0,2448` | tek-tür edebi düzyazı |
| GREEN `fi` | `5 x 1.000` kelime ardışık ort. (`300w` ort.) | `0,0345` (`0,0568`) | `0,2723` | tek-tür edebi düzyazı |
| **GREEN 4-dil ortalaması** | **`1.000w` ort. (`1,5x` eşik = `0,0369`)** | **`0,0246`** | **`0,2648`** | doğal tek-tür blok sürüklenmesi |
| Voynich Currier B bölüm-içi | Fiziksel grup çiftleri ortalaması | `0,0456` | `0,3796` | aynı bölüm içi forma sürüklenmesi |
| **Voynich `Val Bitkisel-B <-> Val Tarif-B`** | **Görülmemiş Validation (`1.811` token)** | **`0,0730`** | **`0,4689`** | **GREEN `1.000w` ortalamasının `2,97x` katı** |
| **Voynich `Dev Biyolojik-B <-> Val Tarif-B`** | **Ayrım-arası (`6.237` token)** | **`0,0833`** | **`0,6168`** | **GREEN `1.000w` ortalamasının `3,38x` katı** |
| Voynich `Dev Biyolojik-B <-> Dev Tarif-B` | Yalnızca Development (`11.599` token) | `0,041215` | `0,4318` | `< 0,0456` taban (`development_exceeds_floor = false`) |
| Voynich `Dev El-2 Bitkisel-B <-> El-2 Biyolojik-B` | Aynı kâtip (`$H=2`, `5.960` token) | `0,1201` | `0,7605` | GREEN `1.000w` ortalamasının `4,88x` katı |

> **Not:** Test 3 kıyas etiketi (`EXCEEDS_MONO_REGISTER_DRIFT`) yalnızca örneklem-dışı (out-of-sample) çiftlerle (`Val Bitkisel-B <-> Val Tarif-B` ve `Dev Biyolojik-B <-> Val Tarif-B`) belirlenmektedir; örneklem-içi `Dev Biyolojik-B <-> Dev Tarif-B` çifti (`0,041215`) `0,0456` bölüm-içi tabanının altındadır (`development_exceeds_floor = false`).

## 5. Yeniden Üretim ve Çıktılar

- `results/v11_0_register_shift/summary.json` (SHA-256 `6783ee4e92770d52403840187f5ef30cbfcb3193f4617a317dfa35f33c39a9a7`)
- `results/v11_0_register_shift/metrics.csv` (`68` satır, SHA-256 `7bf6f0033a803f68886b3ff2b9b1ddf4ffe1fee9ff9d2fd76f558ce819978aa6`)
- `PYTHONHASHSEED=11` ve `PYTHONHASHSEED=99` koşularında bayt düzeyinde birebir özdeştir.
