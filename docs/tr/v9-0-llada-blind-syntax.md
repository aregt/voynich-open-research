# V9.0 · Kör LLaDA2.1-mini Sözdizimi Tutarlılığı ve BECDA Ayrımı (Exp09)

**`H0` korunur.** ADR-003 uyarınca `LLaDA2.1-mini` ağırlıklarının kilidi ilk kez yalnızca serbest metin üretmeyen, kör çift-yönlü maske olasılığı (PLL) skorlaması için açıldı. V8.1'de dondurulan dört gerçek dil eşlemesinin hiçbiri hem kelime-sırası karıştırma kontrolünü hem sahte eşleme kontrolünü (`F2_null_ctrl`) geçemedi.

[H9.0 ön kayıt](../../hypotheses/H9.0-llada-blind-syntax.md) (`a9e33f9`) · [ADR-003](../adr/ADR-003-llada-and-becda-separation.md) · taban `v8.1.0` (`47e3a67`) · [English](../en/v9-0-llada-blind-syntax.md)

## 1. Pozitif Doğal Dil Kalibrasyonu (Sanity Check)

`GREEN` Türkçe (`tr`), Latince (`la`) ve İtalyanca (`it`) doğrulama kuyruklarından 10'ar ardışık 7 kelimelik satır (`30` satır çifti) aynı `LLaDA2.1-mini` PLL boru hattıyla skorlandı:

| Dil | Satır | `PLL_real` | `PLL_shuf` | Ort. `Δ_order` | Pozitif Satır | Kalibrasyon |
|---|---:|---:|---:|---:|---:|---|
| `tr` (Türkçe) | 10 | -7,4938 | -7,6895 | **+0,1956** | 7/10 | PASS |
| `la` (Latince) | 10 | -8,1880 | -8,3884 | **+0,2004** | 7/10 | PASS |
| `it` (İtalyanca) | 10 | -7,8878 | -7,9314 | **+0,0436** | 5/10 | PASS |

Üç doğal dilde de gerçek kelime sırası ortalama olarak karıştırılmış sıranın üstünde puanlandı (`3/3` kalibrasyon geçti).

## 2. Voynich `ZL3b` Validation Sonuçları (40 Satır × 5 Dondurulmuş Eşleme)

11 Prospective Hold-out grubu (`1.126` `ZL3b` konumu) ve `f116v` gövde çözümlenmeden dışlandı (`holdout_access = []`).

| Aday Eşleme (V8.1 dondurulmuş) | `PLL_real` | `PLL_shuf` | Ort. `Δ_order` | Pozitif Satır | `order` p / BH q | `vs_null` Ort. / p | Geçti |
|---|---:|---:|---:|---:|---:|---:|---|
| `F2_tur_dict` (V8.1 keşifsel lider) | -6,4533 | -6,4939 | +0,0406 | 26/40 | 0,0968 / 0,7743 | -0,0885 / 0,9867 | Hayır |
| `F1_tur_prose` | -6,5320 | -6,5756 | +0,0436 | 21/40 | 0,1996 / 0,7983 | -0,0854 / 0,9314 | Hayır |
| `F2_hun_dict` | -6,6982 | -6,6846 | -0,0136 | 17/40 | 0,6815 / 0,9999 | -0,1426 / 0,9999 | Hayır |
| `F2_ita_dict` | -6,6162 | -6,6100 | -0,0062 | 22/40 | 0,5784 / 0,9999 | -0,1352 / 0,9997 | Hayır |
| `F2_null_ctrl` (karıştırılmış sıfır kontrolü) | -6,1334 | -6,2625 | **+0,1290** | **31/40** | *(kontrol)* | *(kontrol)* | — |

**Kritik metodolojik bulgu:** `F2_tur_dict` (`+0,0406`, `26/40`, `p = 0,0968`) ve `F1_tur_prose` (`+0,0436`, `21/40`, `p = 0,1996`) küçük pozitif sıra farkları verse de, karıştırılmış Voynich üzerinde eğitilmiş sahte kontrol eşlemesi (`F2_null_ctrl`) **`+0,1290` (`31/40`)** ile dört gerçek dil adayının tamamını geçti. Bu sonuç, yerel Voynich satır tekrarları ve karakter dağılımlarının tek başına küçük pozitif PLL farkı üretebildiğini; dolayısıyla sahte-eşleme kontrolü olmadan yapılacak herhangi bir LLM sözdizimi iddiasının yanıltıcı olacağını kanıtlamaktadır.

## 3. BECDA Deterministik Hakem Katmanı (ADR-003 Katman 3)

Yapısal satır özellikleri + yalnız eğitim grubundan hesaplanan PLL çeyreklik bandı (`ham metin yok`, deterministik rastgele `1`/`2` ordinal ataması, `BlindPrediction` etkin, 5+5 Validation grubu ayrımı) ile 4 kiracıda çevrimdışı `NullReferenceEngine` çalıştırıldı ve tüm defterler Record–Replay ile doğrulandı (`0` hata, `4/4 replay_identical = True`):
- `F2_tur_dict`, `F2_hun_dict`: `40/40` çekimser (`%0` kapsam).
- `F1_tur_prose`, `F2_ita_dict`: `1/40` puanlandı (`1` doğru, `%2,5` kapsam, `39/40` çekimser).

Yüksek çekimserlik oranı, gerçek ve karıştırılmış satırlar arasında tutarlı bir karar sınırı bulunmadığını ve deterministik hakemin sahte güven üretmediğini doğrulamaktadır.

## 4. Yeniden Üretim

```sh
python -B experiments/exp09_v9_0_llada_syntax/run.py --replay-scores results/v9_0_llada_syntax/line_scores.csv
python -B -m unittest discover -s tests -p "test_v9_0_*.py"
```

Ham 230 satır çifti skorları [line_scores.csv](../../results/v9_0_llada_syntax/line_scores.csv), toplu sonuçlar [summary.json](../../results/v9_0_llada_syntax/summary.json) içindedir.
