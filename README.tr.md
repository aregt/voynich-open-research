# Voynich Open Research

**Voynich Elyazması (Beinecke MS 408) Üzerine Ön-Kayıtlı, Deterministik ve Bağımsız Denetimli Hesaplamalı Araştırma**

[English](README.md) · [**Yapay Zekâ Ajanları ve Araştırma Ekipleri İçin Rehber (`FOR_AI_AGENTS.md`)**](FOR_AI_AGENTS.md) · [Yönetişim ve Veri Ayrımı (ADR-001)](docs/decisions/ADR-001-scientific-governance-and-data-splits.md) · [BECDA Entegrasyonu (ADR-002)](docs/decisions/ADR-002-becda-integration.md) · [Kör LLM ve Hakem Ayrımı (ADR-003)](docs/adr/ADR-003-llada-and-becda-separation.md)

---

## Proje Durumu

- **Evre 0 (Miras V1–V5):** İlk makine öğrenmesi, fonetik eşleme ve sözlük denemeleri (3 folyoda `446/915` aday eşleşme); `V5.1–V5.3` sürümlerinde adli denetime tabi tutularak yeniden üretildi.
- **Evre 1 (`V5.1 – V15.0`, Resmî Seri Tamamlandı):**
  - **19 mühürlü ve bağımsız denetimli sürüm (`v5.1.0` → `v15.0.0`):** bayt-düzeyinde deterministik yeniden üretim, iki aşamalı `Development → Validation` bayt izolasyonu, çapraz model ailesi denetimleri ve `11` kapalı fiziksel **Prospective Hold-out** grubunda (`1.126` `ZL3b` + `f116v`) **sıfır gövde erişimi** (gelecek araştırmacılara bilimsel emanet olarak dokunulmadan bırakıldı).
  - **Makale I Final Sentezi (TR & EN):** [PAPER1_TR.md](docs/paper1/PAPER1_TR.md) · [PAPER1_EN.md](docs/paper1/PAPER1_EN.md)
- **Evre 2 (Canlı — Görsel-Paleografik Stüdyo):** Orijinal yüksek çözünürlüklü Beinecke MS 408 taramaları üzerinde **5 El 2 yaprağı** (`f33v`, `f34r`, `f75v`, `f77r`, `f81v`) ve **70 piksel-doğrulamalı gözlem** (`verified = 0`) ile canlı çift dilli [Voynich Living Manuscript Studio](https://aregt.github.io/voynich-living-studio/).

> **Bilimsel Dürüstlük ve Ustalığa Saygı (`V5.1–V15.0`):** `v5.1.0–v15.0.0` boyunca yayımlanan 19 bağımsız denetimli sürümde **hiçbir tarihsel dil veya okunabilir çözümleme kanıtlanmamıştır (`H0` korunmuştur)**. Araştırma serimizi `v15.0.0` ile kapatırken, 15. yüzyıldaki ustanın olağanüstü yapısal zekâsına saygı duyuyor ve 11 grupluk `Prospective Hold-out` kümesini **sıfır erişimle** gelecek araştırmacılara temiz bir bilimsel emanet olarak bırakıyoruz. Diğer araştırmacıların ve yapay zekâ ajan ekiplerinin aynı çıkmazları tekrarlamaması için tüm kalibreli yanlışlamaları, metodolojik tuzakları ve dil-bağımsız gerçek yapısal bulguları şeffaf biçimde yayımlıyoruz.

---

## Sürümlere Göre Temel Bulgular (`V5.1 – V15.0`)

| Sürüm | Odak | Öne Çıkan Bulgu | Rapor |
|---|---|---|---|
| **V5.1** | Miras V5 baz çizgisi + 1.000 kontrol | `446/915` birebir yeniden üretildi; Kontrol A `p = 0,0719` (anlamsız), Kontrol B `p = 0,0020` | [V5.1 Raporu](docs/tr/v5-1-claim-audit.md) |
| **V5.2** | Sözlük adli denetimi | 33 manuel `ATA` kaydı çıkarılınca eşleşme `446 → 97` (`%10,60`) düştü; anlamlılık kayboldu (`p = 0,327 / 0,259`) | [V5.2 Raporu](docs/tr/v5-2-lexicon-audit.md) |
| **V5.3** | Transkripsiyon ve alfabe denetimi | Miras motor benzersiz kelime biçimlerinin **%74,42**'sini sessizce daraltıyor; eşleşmelerin `%77,8`'i 1–2 harfli kökler; `52` fiziksel folyo grubu kilitlendi | [V5.3 Raporu](docs/tr/v5-3-transcription-alphabet-audit.md) |
| **V6.0** | Kayıpsız motor + A–Z sözlük + BECDA | `0` beyan edilmemiş karakter kaybı; `7.638` dengeli A–Z anahtar; deterministik `Record–Replay` kanıt defteri | [V6.0 Raporu](docs/tr/v6-0-lossless-engine.md) |
| **V6.1** | 1.500 istatistiksel kontrol (A/B/C) | `0/3` profil Rastgele Alfabe (A) ve Markov-2 (C) kontrollerini geçemedi | [V6.1 Raporu](docs/tr/v6-1-statistical-controls.md) |
| **V6.2** | 11 dilli bütçe-eşli karşılaştırma | CC-BY-4.0 CLDF sözlüklerde `10.000` çekim × `3` profil: `H0` korundu (`0/66` birincil test geçti); canlı BECDA `362.532` kayıt doğrulandı | [V6.2 Raporu](docs/tr/v6-2-cross-language.md) |
| **V7.0** | Dil-bağımsız yapısal morfoloji (`ZL3b` CC0) | Güçlü yuva grameri (`~%16` ihlal vs `%48–49` karışık), `4/4` uzak bağımlılık MI geçti (`p_bonf = 0,020`), boşluklar paragraflarda kelime sınırı davranışı gösteriyor (etiketlerde değil); canlı BECDA `171.347` kayıt | [V7.0 Raporu](docs/tr/v7-0-structural-morphology.md) |
| **V8.0** | 14 tarihsel gizleme/kodlama × 4 dil | Voynich'e en yakın 3 mekanizma: **M03 Ünsüz iskeleti**, **M12 Siyâkat/Uygur birleşmesi**, **M05 Göktürk tipi ayrım** (`0/56` tüm 7/7 banda giremedi); canlı BECDA `24.000/24.000` | [V8.0 Raporu](docs/tr/v8-0-encoding-discovery.md) |
| **V8.1** | Veri güdümlü F1/F2 otomatik eşleme | Düzyazı kulvarında `H0` korundu; keşifsel 7-dilli `ZL3b` sözlük-modeli yarışında `F2 Türkçe` `%3,494` token (`%2,541` tip) ile 50 kontrol ortalamasını (`%0,054`, maks `%0,648`) belirgin biçimde aştı | [V8.1 Raporu](docs/tr/v8-1-data-driven-mapping.md) |
| **V8.2** | 2-aşamalı bileşik kodlamalar vs Timm–Schinner & Cardan ızgarası (`Exp10`, `v8.2.0` PASS) | Round 7 `m`/`g` (`+12,44` puan D) ve `n→o/qo` (`25/31` D) `ZL3b`'de bağımsız doğrulandı; ne bileşik kodlamalar (`<=1/4`), ne Timm–Schinner (`0/4`), ne de Cardan ızgarası (`1/4`) 1/4 ekseni geçebildi (`H0` korundu) | [V8.2 Raporu](docs/tr/v8-2-compound-and-boundary.md) |
| **V8.3** | Kâtip satır-sonu kısaltması & sınır geçişi (`Exp11`, `v8.3.0` PASS) | Sağ-marj kısaltması hem dillerde (`S01/S02`) hem dil-dışı `S03`'te (`G02+LineEnd`, `2/4`, `V8.0=1,688`) Eksen 1'i tetikledi (`+31..32` puan); `0` aday `4/4` geçti (`H0` korundu) | [V8.3 Raporu](docs/tr/v8-3-line-end-abbreviation.md) |
| **V9.0** | Kör `LLaDA2.1-mini` PLL + BECDA hakemi | Doğal dil kalibrasyonu `3/3` geçti (`tr/la/it`), ancak karıştırılmış Voynich'ten öğrenilen null-kontrol (`F2_null_ctrl = +0,1290`, `31/40`) 4 gerçek dil eşlemesini de geçti — LLM sözdizimi testlerinde eşlenmiş null kontrolün zorunlu olduğunu kanıtladı | [V9.0 Raporu](docs/tr/v9-0-llada-blind-syntax.md) |
| **V11.0** | Currier B içi kök–sonek kayması & kâtip kontrolü (`Exp12`, `v11.0.0` PASS WITH NOTES) | `-edy ↔ -eey` farkı `$H=2` vs `$H=3` kâtip sınırıyla iç içe (aynı kâtip `$H=2` içinde `Δ_MH = -0,0073`, `p = 0,5375`); aynı kâtip içindeki gerçek konu farkı `-edy` (`314,1‰`) vs `-dy/-ky` (`165,1‰`, `p = 0,0010`); `H0` korundu | [V11.0 Raporu](docs/tr/v11-0-register-suffix-shift.md) |
| **V11.1** | `DR-005` Milano `VC` şifresi, Cappelli steno, çizimli/çizimsiz kontrol & `I_edge` (`Exp13`, `v11.1.0` PASS) | `D01` (`0/4`) ve `D02` (`1/4`) 4 ekseni geçemedi (`H0` korundu); satır-sonu `m`/`g` çizimsiz Tarif sayfalarında çok daha güçlü (`+21,17` vs `+7,92` puan Dev); gerçek `ZL3b` `ΔI_edge = +0,1887/+0,1511` bit (`p=0,005`) delikli tabloları (`G02`/`S03`: `-0,004`) tamamen çökertti | [V11.1 Raporu](docs/tr/v11-1-dr005-vc-and-tachygraphy.md) |
| **V12.0** | Ortografik yeniden bölümleme & V/C kutuplu hizalama (`Exp14`, `v12.0.0` PASS WITH NOTES) | **`S1_PASS`:** `17` Dev-dondurulmuş kenar-PMI kuralı Validation `ΔI_edge`'yi **`%43,21`** düşürdü (`p = 0,005`), `qo-` bölmesi `-%102,55` bozdu; `0/22` V/C kutup ve `0/11` `R1_free` hücresinde sözlüksel okuma çıkmadı | [V12.0 Raporu](docs/tr/v12-0-resegment-polarity.md) |
| **V12.1** | Bağlamsal kelime-sınırı hakemi: **Canlı BECDA** vs. Açık Referans (`Exp15`, `v12.1.0` PASS WITH NOTES) | İki motor da Voynich boşluklarının rastgele iç-kesim olmadığını doğruladı (`T1`, `~%96` `SEPARATE`); açık referans `PARTIAL_CONTEXTUAL_PASS` (`-%52,3..-%56,4`); **Canlı BECDA** (`%100` Record–Replay) `B_full`'de **`-%62,77`** `ΔI_edge` düşüşüne ve yerel `known_pattern` rotasında **`3,58x`** seçiciliğe (`%96,47` çekimserlik) ulaştı | [V12.1 Raporu](docs/tr/v12-1-becda-boundary-arbiter.md) |
| **V12.2** | Uzunluk–entropi çelişkisi, eşleşmiş-K ek sinyali & tekrar bastırması (`Exp16`, `v12.2.0` PASS WITH NOTES) | Dondurulmuş `BPE-14` Validation `H2`'yi `3,095` bite çıkarırken kelime uzunluğunu `3,20` birime indirdi (4 doğal dil `4,7–6,7`; tekdüze verbose şifre çok düşük olasılıklı); Dev El 2 `prefix2` `25/25` eşleşmiş-K rastgele bölmesini yendi (`5,36x` vs `4,51x`, `H12_2B_PASS`); Val tekrar oranı `0,800–0,815` (`H12_2C_FAIL`) | [V12.2 Raporu](docs/tr/v12-2-structural-contradictions.md) |
| **V13.0** | Kalibreli klasik/Orta Çağ tıp Cappelli & `scriptio continua` (`Exp17`, `v13.0.0` Claude Denetimi `PASS WITH NOTES`) | Celsus, 14. yy İtalyanca, Orta Yüksek Almanca ve Salerno derlemlerinde `PC-A 4/4` (`%79,0–%96,8`, `%23,3–%43,2` tip) ve `PC-B 3/3` (`%74,5–%80,7`) geçti; Voynich Val `0/6` (`%2,1–%8,5` Model A doğrulayıcı, `%1,2–%6,1` Model B keşifsel) — rastgele boş-modeli `BH q <= 0,015` ile geçmesine rağmen | [V13.0 Raporu](docs/tr/v13-0-calibrated-medieval-medical.md) |
| **V14.0** | Kalibreli 3-konumlu çok-alfabeli (`Model P`) & `BPE-14` hece yazısı (`Model S`) (`Exp18`, `v14.0.0` Claude Denetimi `PASS WITH NOTES`) | Ayrık `[%75..%100]` pozitif kontrollerde `PC-P 3/4` (`%99,95–%99,96`, `%41,8–%48,1` tip) ve `PC-S 4/4` (`%99,97–%100,0`, `%32,2–%48,1` tip) geçti; Voynich Val `0/4` kalibreli tıp dili (`%0,77–%2,90` Model P, `%0,73–%3,97` Model S) + `2` kalibresiz kontrol | [V14.0 Raporu](docs/tr/v14-0-polyalphabetic-and-syllabary.md) |
| **V15.0** | **Resmî Son Perde:** Durum-bağımlı dil-dışı / Naibbe 6-eksen bataryası & Semitik abjad (`Exp19`, `v15.0.0` Claude Denetimi `PASS WITH NOTES`) | **İz 1:** Gerçek Val `ZL3b` `6/6`; 5 Dev üreteci en fazla `5/6` (`N04_productive_stateful` yalnız `raw_H2 = 2,81 > 2,35` başarısız; kapalı tablo `N01` `4/6` `H2 = 1,55`; Naibbe `N03` `4/6` düz Zipf `-0,672`). **İz 2:** İbranice (`K=22`) ve Klasik Arapça (`K=28`) `PC-H 2/2` (`%100,0` doğruluk, `%33,2–%38,8` tip); Voynich Val `0/4` (`%1,24–%2,30`) | [V15.0 Raporu](docs/tr/v15-0-nonlinguistic-and-semitic.md) |

---

## Hızlı Doğrulama

```bash
python -B -m unittest discover -s tests -p "test_v6_0_core.py" -v
python -B experiments/exp09_v9_0_llada_syntax/run.py --replay-scores results/v9_0_llada_syntax/line_scores.csv
python -B -m unittest discover -s tests -p "test_v9_0_*.py" -v
```

Özgün yazılım: MIT (`LICENSE`). Özgün belge ve raporlar: CC BY 4.0 (`LICENSE-DOCS`). Telifli üçüncü taraf kaynaklar Git dışında tutulur. Deterministik karar-belleği motoru **BECDA** (`https://becda.com`) kamusal HTTP `/v2` sözleşmesi üzerinden kullanılır.
