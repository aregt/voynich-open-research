# V12.1 / Exp15 — Bağlamsal Kelime-Sınırı Hakemi: Canlı BECDA ve Açık Deterministik Referans Motoru Karşılaştırması

- **Ön kayıt:** [H12.1-becda-boundary-arbiter.md](../../hypotheses/H12.1-becda-boundary-arbiter.md) (Commit `050c251`, SHA-256 `07aef97d6d12d6a7767ec81b299d32b0f259ead443e5c9f0a540f3b082c9ff62`, Commit 2'de değiştirilmedi)
- **Dal:** `v12.1-becda-boundary-arbiter` (`main` `3f68ea2`, etiket `v12.0.0` tabanlı)
- **Sabit tohum ve karar tarihi:** `20261225` (`199` satır-içi kenar-MI permütasyonu ve `199` eşleşmiş-sayılı rastgele birleştirme permütasyonu, `p_min = 0,005`)
- **Veri izolasyonu:** İki aşamalı bayt-düzeyinde ayrıştırma (`HoldoutGuard` + `ivtff.permitted_lines`). Aşama 1 yalnızca `Development` (`31` fiziksel grup, `2.646` `P`-katmanı satırı) lokuslarını çözdü; tüm PMI tablolarını, V12.0 `R1_pmi17` kurallarını, `T1`/`T2` eğitim kümelerini ve `OpenContextualArbiter` ağırlıklarını dondurdu (`freeze_sha256 = 837da2abda75e57f5dd4cf74cb7322d30f037c98766d8bfa087cca093b20562a`), bu sırada `926` `Validation`, `1.126` `Prospective Hold-out` ve `1` `f116v` lokusunu gövdesi çözülmeden atladı. Aşama 2 yalnızca `Validation` (`10` fiziksel grup, `622` `P`-katmanı satırı, `4.705` gerçek bitişik çift ve `4.705` satır-içi karıştırılmış çift) lokuslarını çözdü. `holdout_access = []`.
- **Yayımlanan çıktılar:** [summary.json](../../results/v12_1_becda_boundary/summary.json), [metrics.csv](../../results/v12_1_becda_boundary/metrics.csv) (temiz-klon çevrimdışı mod) ve [live_becda_summary.json](../../results/v12_1_becda_boundary/live_becda_summary.json) (temizlenmiş canlı saf-deterministik BECDA özeti ve Record–Replay SHA-256 doğrulaması; yerel JSONL defterleri ve anahtarlar kesinlikle repo dışındadır).

## Yönetici Özeti

1. **Görev T1 (`T1_internal_split` — Voynich Boşlukları Rastgele İç-Kelime Kesimleri midir?):**
   - **Karar (iki motor tam mutabık):** **`T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS`**.
   - Development'tan alınan `8.000` dengeli kayıt (`4.000` gerçek iç-kelime bölünmesi `len >= 4`, `k in [2..len-2]` vs. farklı satırlardan `4.000` bağımsız kelime çifti) ve `12` saf fonotaktik/bağlam özelliği (`mseen` sızıntısı yok) üzerinde eğitilen **hem** `OpenContextualArbiter` (`B_full`'de `%3,97` gerçek birleştirme, `%15,65` `Delta_I_edge` düşüşü) **hem** de **Canlı BECDA** (`B_full`'de `%4,17` gerçek birleştirme, `%12,71` düşüş) gerçek Validation boşluklarının `~%96`'sını `SEPARATE` olarak ayırdı. Voynich boşlukları genel rastgele kelime-içi kesimler değildir.
2. **Görev T2 (`T2_contextual_bond` — Yüksek-Kontrastlı Kenar Bağlarında Bağlamsal Seçici Çekimserlik):**
   - Yalnızca Development'taki `4.629` yüksek-kontrastlı bitişik çift (`1.519` güçlü bağ `MERGE`, `3.110` itiş/nötr `SEPARATE`; `15.221` ara çift hariç) üzerinde eğitildi:
   - **Açık Deterministik Referans Motoru (`OpenContextualArbiter`, `--mode offline`):** **`PARTIAL_CONTEXTUAL_PASS`**.
     - Ham `Delta_I_edge` düşüşünde üç kapının tamamında V12.0 `R1_pmi17` (`%43,07`) tabanını geçti: `B_strict` `%52,32`, `B_balanced` `%55,02`, `B_full` `%56,40` (tümünde `reduction_perm_p = 0,005`; `C2` ve `C3` GEÇTİ).
     - Ancak `B_strict` seçicilik oranı **`2,08x`** (`411` gerçek / `198` karıştırılmış) düzeyinde kalarak ön-kayıtlı `3,0x` eşiğinin (`C1 = False`) ve `R1_pmi17` seçiciliğinin (`2,34x`, birim verimlilik `6,62` vs. `5,99`) altında kaldı.
   - **Canlı Saf-Deterministik BECDA (`becda-http-v2`, `allow_semantic=False`, `--mode live-becda`, Record–Replay `%100` doğrulandı, `0` hata):** **`H0_RETAINED`** (ön-kayıtlı sayısal güven eşiklerine göre).
     - `B_full` kapısında Canlı BECDA tüm modeller arasında en yüksek `Delta_I_edge` düşüşüne ulaştı: **`%62,77`** (`+0,1459` -> `+0,0543` bit, `480` uygulanan birleştirme; eşleşmiş-sayılı rastgele ortalama `%8,80`, `reduction_perm_p = 0,005`, seçicilik `1,50x`, birim verimlilik `5,24`; `C2` ve `C3` GEÇTİ).
     - Buna karşın saf-deterministik BECDA (`allow_semantic=False`, anlamsal katman kapalı), `9.410` Validation kaydının tamamında tutucu sabit sayısal `confidence = 0,50` döndürdüğü için `B_strict >= 0,90` ve `B_balanced >= 0,75` kapılarında `%100,0` çekimser kaldı (`0` birleştirme); dolayısıyla `C1` sağlanmadı ve resmi ön-kayıt kararı `H0_RETAINED` oldu.
     - **Doğrulayıcı-olmayan tanısal bulgu (BECDA yerel yönlendirmesi):** Saf-deterministik BECDA seçici çekimserliğini sayısal olasılık yerine yerel `route` alanı (`known_pattern` vs. `ask_human`) üzerinden ifade etti: gerçek Validation çiftlerinin **`%96,47`**'sinde (`4.539 / 4.705`), karıştırılmış çiftlerin **`%97,34`**'ünde (`4.580 / 4.705`) çekimser kaldı. Çekimser kalmadığı `known_pattern` kararlarında Canlı BECDA **`86` gerçek birleştirmeye karşı yalnızca `24` karıştırılmış birleştirme** önerdi — bu **`3,58x`** yerel gerçek/karıştırılmış seçiciliğe karşılık gelir (`T1`'de `16` vs. `5` = `3,20x`, `%0,34` oran), yani hem `R1_pmi17` (`2,34x`) hem de `OpenContextualArbiter` (`2,08x`) üstündedir. Bu ölçüm ön-kayıtlı `>= 0,90` sayısal eşiği yerine BECDA yerel rotasını kullandığından, resmi `H0_RETAINED` kararını değiştirmeksizin kesinlikle tanısal bulgu olarak raporlanır.

---

## Validation Sonuçları (`10` Grup, `622` `P`-Katmanı Satırı, `4.705` Bitişik Çift)

### Taban Modeller (`R0_raw` ve V12.0 `R1_pmi17`)

| Temsil | Gerçek Öneri | Karışık Öneri | Uygulanan | Gerçek Oran | Seçicilik | `Delta_I_edge` (bit) | Düşüş | Rastgele Ort. Düşüş | Birim Verim | `red_perm_p` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R0_raw` | 0 | 0 | 0 | %0,00 | — | +0,1459 | +%0,00 | +%0,00 | 0,00 | 0,0050\* |
| `R1_pmi17` (17 kural) | 306 | 131 | 276 | %6,50 | 2,34x | +0,0831 | +%43,07 | +%7,64 | 6,62 | 0,0050 |

\* *`R0_raw` satırı `edge_mi_perm_p = 0,0050` değerini gösterir (`I_obs = 0,1887`, `I_shuf = 0,0428` bit; V12.0'daki `+0,1462` ile aradaki `0,0003` bitlik fark, özdeş `I_obs = 0,188700` üzerinde `20261225` tohumlu bağımsız karıştırma çekimlerinden kaynaklanır).*

### Açık Deterministik Referans Motoru (`OpenContextualArbiter`, `--mode offline`)

| Görev | Kapı | Eşik | Gerçek Öneri | Karışık Öneri | Uygulanan | Gerçek Oran | Seçicilik | Kapı Çekims. | `Delta_I_edge` (bit) | Düşüş | Rastgele Ort. | Birim Verim | `red_perm_p` | Karar |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `T1_internal_split` | `B_strict` | 0,90 | 30 | 20 | 30 | %0,64 | 1,50x | %14,50 | +0,1414 | +%3,07 | +%0,33 | 4,81 | 0,0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_balanced` | 0,75 | 78 | 45 | 75 | %1,66 | 1,73x | %6,50 | +0,1365 | +%6,42 | +%0,49 | 3,87 | 0,0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_full` | 0,00 | 187 | 112 | 171 | %3,97 | 1,67x | %0,00 | +0,1231 | +%15,65 | +%1,38 | 3,94 | 0,0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T2_contextual_bond` | `B_strict` | 0,90 | 411 | 198 | 368 | %8,74 | 2,08x | %8,69 | +0,0696 | +%52,32 | +%8,20 | 5,99 | 0,0050 | `PARTIAL_CONTEXTUAL_PASS` |
| `T2_contextual_bond` | `B_balanced` | 0,75 | 503 | 283 | 448 | %10,69 | 1,78x | %2,51 | +0,0656 | +%55,02 | +%9,44 | 5,15 | 0,0050 | `PARTIAL_CONTEXTUAL_PASS` |
| `T2_contextual_bond` | `B_full` | 0,00 | 551 | 359 | 487 | %11,71 | 1,53x | %0,00 | +0,0636 | +%56,40 | +%9,76 | 4,82 | 0,0050 | `PARTIAL_CONTEXTUAL_PASS` |

### Canlı Saf-Deterministik BECDA (`becda-http-v2`, `allow_semantic=False`, `--mode live-becda`)

| Görev | Kapı | Eşik | Gerçek Öneri | Karışık Öneri | Uygulanan | Gerçek Oran | Seçicilik | Kapı Çekims. | `Delta_I_edge` (bit) | Düşüş | Rastgele Ort. | Birim Verim | `red_perm_p` | Karar |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `T1_internal_split` | `B_strict` | 0,90 | 0 | 0 | 0 | %0,00 | — | %100,00 | +0,1463 | -%0,27 | +%0,00 | 0,00 | 1,0000 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_balanced` | 0,75 | 0 | 0 | 0 | %0,00 | — | %100,00 | +0,1460 | -%0,06 | +%0,00 | 0,00 | 1,0000 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T1_internal_split` | `B_full` | 0,00 | 196 | 118 | 183 | %4,17 | 1,66x | %0,00 | +0,1274 | +%12,71 | +%1,74 | 3,05 | 0,0050 | `T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS` |
| `T2_contextual_bond` | `B_strict` | 0,90 | 0 | 0 | 0 | %0,00 | — | %100,00 | +0,1457 | +%0,11 | +%0,00 | 0,00 | 1,0000 | `H0_RETAINED` |
| `T2_contextual_bond` | `B_balanced` | 0,75 | 0 | 0 | 0 | %0,00 | — | %100,00 | +0,1459 | -%0,02 | +%0,00 | 0,00 | 1,0000 | `H0_RETAINED` |
| `T2_contextual_bond` | `B_full` | 0,00 | 564 | 376 | 480 | %11,99 | 1,50x | %0,00 | +0,0543 | +%62,77 | +%8,80 | 5,24 | 0,0050 | `H0_RETAINED` |

### Tanısal Yerel BECDA Yönlendirme Özeti (Doğrulayıcı-Olmayan)

| Görev | Temiz Kiracı | Eğitim Kaydı | Val Kaydı | Gerçek `ask_human` (Çekims.) | Gerçek `known_pattern` (`MERGE` / `SEPARATE`) | Karışık `known_pattern` (`MERGE` / `SEPARATE`) | Yerel Seçicilik | Record–Replay | Defter SHA-256 |
|---|---|---:|---:|---:|---|---|---:|---|---|
| `T1_internal_split` | `v12-overnight-claude-lab01` | 8.000 | 9.410 | 4.546 (%96,62) | 159 (`16` / `143`) | 127 (`5` / `122`) | 3,20x | Evet (`0` hata) | `3c0609e8f33981e88fea12ea3f688b27cb7de7d5995e9faeff93f5eec53a4d5c` |
| `T2_contextual_bond` | `v12-2-reading-arbiter-live02` | 4.629 | 9.410 | 4.539 (%96,47) | 166 (`86` / `80`) | 125 (`24` / `101`) | **3,58x** | Evet (`0` hata) | `5ab0d1fe53236a8bdbd812d62fdbaef45ff15310124d4a79ccb1f3c2ce42337b` |

---

## Bilimsel Yorum ve Sonraki Adımlar

1. **Genel rastgele iç-kelime kesimleri değil:** Her iki motor da görülmemiş Validation üzerinde (`T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS`) gerçek Voynich boşluklarının `~%96`'sının rastgele kelime-içi bölünmelere benzemediğini doğruladı.
2. **Gerçek bağlamsal kenar bağı 17 statik kuralın ötesine uzanıyor:** Her iki bağlamsal motor Validation `Delta_I_edge` değerini V12.0 `R1_pmi17` (`%43,07`) tabanından belirgin biçimde daha fazla düşürdü (`OpenContextualArbiter`: `%52,32–%56,40`; Canlı BECDA `B_full`: `%62,77`; eşleşmiş-sayılı rastgele ortalamaya karşı `p = 0,005`).
3. **Neden `H12.1` altında tam `S2_SELECTIVE_BOND_PASS` tetiklenmedi:**
   - Toplamsal lojistik referans (`OpenContextualArbiter`), `B_strict` kapısında kapsama karşılık seçicilikten (`2,08x < 3,0x`) ödün vererek **`PARTIAL_CONTEXTUAL_PASS`** aldı.
   - Canlı saf-deterministik BECDA yerel olarak `%96,47` çekimser kalıp `known_pattern` rotasında `3,58x` seçiciliğe ulaştı; ancak saf deterministik modda sayısal `confidence` alanı `0,50`'de sabit kaldığından ön-kayıtlı `>= 0,90` / `>= 0,75` sayısal kapılarında `%100` çekimser kalarak resmi `H0_RETAINED` kararı verdi. Gelecek BECDA ön kayıtları (`V12.2+`), lojistik olasılık kesimleri yerine doğrudan BECDA'nın yerel rota sözleşmesini (`confident` / `known_pattern` vs. `ABSTAIN`) eşiklemelidir.

## Yeniden Üretim

```bash
# Temiz-klon deterministik çevrimdışı yeniden üretim (PYTHONHASHSEED 11 ve 99 bayt-özdeş)
python -B experiments/exp15_v12_1_becda_boundary/run.py --mode offline

# Doğrulama test paketi
python -B -m unittest tests/test_v12_1_becda_boundary.py
```
