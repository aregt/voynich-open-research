# V15.0 (`Exp19`) — Durum-Bağımlı Dil-Dışı / Naibbe 6-Eksenli Sentez ve Kalibreli Semitik Abjad Testi

- **Dal / Tohum:** `v15.0-nonlinguistic-and-semitic` / `tohum = 20261228` (`199` permütasyon)
- **Ön-Kayıt:** [H15.0-nonlinguistic-and-semitic.md](../../hypotheses/H15.0-nonlinguistic-and-semitic.md) (LF SHA-256: `32e2a22782350b1242edbe7efb0e7a2e9f6b8e0eb9c652701a1593ac15976982`, Commit 1'den beri değişmedi) + denetim sonrası zeyil: [H15.0-amendment-p1.md](../../hypotheses/H15.0-amendment-p1.md)
- **Aşama 1 Dondurulmuş Paket SHA-256:** `5419a7307cbf21fe` (tam özet: [summary.json](../../results/v15_0_nonlinguistic_semitic/summary.json))
- **Veri Kilidi:** İki aşamalı bayt düzeyinde `Development` (`3.332` lokus, `stage1_deferred = 926`) -> görülmemiş `Validation` (`926` lokus, `619` çok-kelimeli `P`-satırı, `5.325` kelime, `stage2_deferred = 3.332`). `Prospective Hold-out` (`1.126` lokus) ve `f116v` (`1` lokus) gövdesi **hiç çözülmedi** (`holdout_access = []`).
- **Ön-Kayıtlı Kararlar:**
  - **İz 1:** **`TRACK1_NO_6OF6_GENERATOR`** (`REAL_ZL3b_Val = 6/6`; en iyi üreteç `N04_productive_stateful = 5/6`)
  - **İz 2:** **`TRACK2_CALIBRATED_FALSIFICATION`** (`PC-H = 2/2`, `%100,0` ünsüz çözümleme doğruluğu; Voynich Validation `0/4`)

---

## 1. İz 1 (`Model N`) — Görülmemiş `Validation` Üzerinde 6-Eksenli Eşzamanlı Yapısal Batarya

Beş üretecin tamamı yalnızca `Development` `ZL3b` (ve Naibbe için `med_lat` `[%0..%60]`) üzerinde eğitilip görülmemiş `619` `Validation` satır şablonunda sınandı:

| Model | `raw_len / H2` | `BPE-14 len / H2` | `OrdViol` | `Delta_I_edge` (`p`) | `line_end_mg` (`p`) | `Zipf` | Eksen |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`REAL_ZL3b_Val`** | **4,99 / 2,14** | **3,17 / 3,09** | **0,268** | **+0,1446** (`0,005`) | **+14,70 pp** (`0,005`) | **-0,842** | **6/6** |
| `N00_stateless_grille` | 4,56 / 1,51 | 2,45 / 2,16 | 0,207 | +0,0005 (`0,400`) | +0,38 pp (`0,285`) | -1,058 | 2/6 |
| `N01_stateful_grille` | 4,53 / 1,55 | 2,50 / 2,25 | 0,203 | +0,1021 (`0,005`) | +13,33 pp (`0,005`) | -1,042 | 4/6 |
| `N02_naibbe_lat` | 4,82 / 1,95 | 3,06 / 2,71 | 0,242 | +0,0008 (`0,365`) | +12,09 pp (`0,005`) | -0,450 | 2/6 |
| `N03_naibbe_edge_lat` | 4,97 / 2,00 | 3,14 / 2,65 | 0,234 | +0,2084 (`0,005`) | +9,85 pp (`0,005`) | -0,672 | 4/6 |
| `N04_productive_stateful` | 4,63 / **2,81** | 3,37 / 3,57 | 0,227 | +0,1231 (`0,005`) | +13,69 pp (`0,005`) | -0,761 | **5/6** |

*Denetim notu ([H15.0-amendment-p1.md](../../hypotheses/H15.0-amendment-p1.md)):* `N02` ve `N03` kod içinde de %12 satır-sonu `m/g` kuralını içermiştir (bu kural olmadan `1/6` ve `3/6` alırlar; dolayısıyla `TRACK1_NO_6OF6_GENERATOR` kararı daha da güçlenir). Bağımsız 30-tohum sağlamlık denemelerinde hiçbir üreteç `6/6`'ya ulaşmamıştır (`N04` yarısında `4/6` almıştır).

**Ana Yapısal Bulgu:** Kenar bağı + satır-sonu kuralı eklendiğinde Cardan ızgarası `2/6`'dan `4/6`'ya (`N01`), üretken kombinasyonel ızgara ise **`5/6`'ya (`N04`)** çıkıyor; ancak net bir **entropi–üretkenlik kıskacı** ortaya çıkıyor: kapalı tablo ızgarası (`N01`) fazla düşük `H2` (`1,55 < 1,95`), serbest ön-ek+gövde+son-ek ızgarası (`N04`) fazla yüksek `H2` (`2,81 > 2,35`), Naibbe 6-kart Latince şifreleri (`N02`/`N03`) ise fazla düz Zipf (`-0,450` / `-0,672`) ve düşük `BPE-14 H2` (`2,65–2,71 < 2,85`) üretiyor.

---

## 2. İz 2 (`Model H`) — Kalibreli Semitik Ünsüz Abjad Testi (`heb_abjad` ve `ara_abjad`)

İki açık lisanslı ünsüz abjad derlemi ([data/semitic_corpora/manifest.json](../../data/semitic_corpora/manifest.json)): İbranice (`heb_abjad`: Yaratılış 1–30 WLC, Kamu Malı, `11.696` token, `K = 22` ünsüz, `mean_len = 3,74`) ve Klasik Arapça (`ara_abjad`: 2–5. sureler Tanzil Projesi `CC BY 3.0`, `16.257` token, `K = 28` ünsüz, `mean_len = 4,30`); tamamen ayrık bölünmelerle (`[%0..%60]` eğitim, `[%60..%75]` kullanılmayan kalibrasyon tamponu, `[%75..%100]` görülmemiş `Exp19` test dilimi).

### Ayrık Pozitif Kontrol (`PC-H`: `2/2` PASS)

| Dil | `symbol_accuracy` | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | Durum |
|---|---:|---:|---:|---:|---|
| `heb_abjad` (`K = 22`) | **1,0000** | 0,5945 | **0,3322** (294) | 0,2742 | **PASS** |
| `ara_abjad` (`K = 28`) | **1,0000** | 0,6430 | **0,3876** (364) | 0,2823 | **PASS** |

### Görülmemiş Voynich `Validation` (`0/4` PASS)

| Hücre (`Ölçek : Dil`) | `token_hit_rate` | `type_hit_rate` (`tip`) | `top10_share` | Null Ort. | `p_value` | `BH q` | Geçti mi? |
|---|---:|---:|---:|---:|---:|---:|---|
| `RAW:heb_abjad` | 0,0471 | **0,0124** (24) | 0,9124 | 0,0038 | 0,005 | 0,005 | `False` |
| `RAW:ara_abjad` | 0,0761 | **0,0140** (29) | 0,8691 | 0,0014 | 0,005 | 0,005 | `False` |
| `BPE6:heb_abjad` | 0,1446 | **0,0230** (41) | 0,7584 | 0,0090 | 0,005 | 0,005 | `False` |
| `BPE6:ara_abjad` | 0,0642 | **0,0157** (32) | 0,8129 | 0,0039 | 0,005 | 0,005 | `False` |

**Özet:** Dengeli abjad çözücümüz görülmemiş şifreli İbranice ve Klasik Arapça metinleri **`%100,0` ünsüz çözümleme doğruluğuyla** (`%33,2–%38,8` dağınık kelime tipi kurtarma) kırarken, görülmemiş Voynich `Validation` hem `RAW` hem de uzunluk-eşleşmeli `BPE-6` ölçeğinde **`14–28 kat` aşağıda** (`%1,24–%2,30` tip kurtarma, `top10 = %75,8–%91,2`) kalmıştır.

**Yeniden Üretim:** `data/transcriptions/ZL3b-n.txt` sağlandıktan sonra `python -B experiments/exp19_v15_0_nonlinguistic_semitic/run.py` ve `pytest tests/test_v15_0_nonlinguistic_semitic.py`.
