# Voynich Elyazması (Beinecke MS 408) Üzerinde Ön-Kayıtlı, Sızıntısız Yapısal ve Çok-Dilli Sınırlar

**Sürüm:** Makale I Final Sentezi (19 Bağımsız Denetimli Sürümün Bütünleşik Sentezi: `v5.1.0` – `v15.0.0` / `Exp00` – `Exp19`)  
**Kod ve Kanıt Deposu:** `https://github.com/aregt/voynich-open-research`  
**Canlı Paleografik Atlas:** `https://aregt.github.io/voynich-living-studio/`  
**Tarih:** 21 Aralık 2026  

---

## Özet

15. yüzyıla tarihlenen Voynich Elyazması (Beinecke MS 408) üzerine öne sürülen okuma ve çözümleme iddialarının büyük bölümü; kayıpsız harf muhasebesi, dengeli çok-dilli kontroller, kalibreli pozitif kontrol eşikleri ve görülmemiş veri (`Validation`) sınaması uygulandığında çökmektedir. Bu çalışmada, kilitli `52` fiziksel folyo grubu (`31` Development, `10` Validation ve tüm sürümler boyunca **sıfır gövde erişimiyle** gelecek araştırmacılara bilimsel emanet olarak kapalı tutulan `11` Prospective Hold-out grubu — `1.126` `ZL3b` / `962` `v101` lokusu + `f116v`), iki aşamalı bayt-düzeyinde ayrıştırma izolasyonu, çapraz model ailesi bağımsız denetimleri ve deterministik seçici-çekimserlik karar belleği motoru (**BECDA**, kamusal HTTP `/v2` sözleşmesi + Record–Replay kanıt defterleri) altında tamamlanan `19` mühürlü sürümü (`v5.1.0`–`v15.0.0`) sunuyoruz.

Bulgular iki ana eksende özetlenir:
1. **Yaygın Çözümleme ve Üretim Ailelerinin Sıkı Kontrollerle Elenmesi (Tüm okuma iddialarında `H0` korundu):** Adli denetimler (`V5.1`–`V5.3`) sessiz harf kaybının benzersiz kelime biçimlerinin `%74,42`'sini çökerttiğini ve `33` elle eklenmiş sözlük kaydının çıkarılmasıyla anlamlılığın kaybolduğunu gösterdi. Bütçe-eşli `11` dilli sözlük testlerinde (`V6.2`), `14` tek-aşamalı (`V8.0`) ve `2`-aşamalı bileşik (`V8.2`) tarihsel kodlamada, sağ-marj satır-sonu kısaltmasında (`V8.3`), 15. yy Milano `VC`+nomenklatör şifresi ile Cappelli tıp stenosunda (`V11.1`), kör `LLaDA2.1-mini` çift yönlü dil modeli sözdizimi testinde (`V9.0` — karıştırılmış Voynich null eşlemesi 4 gerçek dil eşlemesinin tamamını `31/40` ile yendi), 7 dilde ünlü/ünsüz kutup kilitli yeniden bölümlenmiş hizalamada (`V12.0`) ve gerçek-şifre pozitif kontrollü `16` dilli "1-to-1 ötesi" laboratuvarında (abjad, BPE sıkıştırma, bölüm şablonu, CV/VC hece — gerçek homofonik şifreler `%20–29` tür düzeyinde çözülürken Voynich `%1–2`'de kaldı) **hiçbir tarihsel dil veya okunabilir çözümleme doğrulanmadı**. Aynı zamanda dil-dışı üreticiler (`Timm–Schinner` `0/4`; `Cardan` ızgaraları `G02`/`S03`) Voynich'in bitişik kelime kenar bağı (`ΔI_edge = +0,1887` bit Dev / `+0,1511` bit Val, `p = 0,005`) karşısında tamamen çöktü (`-0,004` bit, `p ≈ 0,995`), ve basit tekdüze verbose şifre (`1 harf → 2–3 glif`) düşük `H2` ile kısa kelime uzunluğunu birlikte açıklayamadı (`V12.2`).
2. **Doğrulanan Dil-Bağımsız Yapısal Yasalar:** Sızıntısız `Validation` ve aynı-kâtip kontrolleri şu altı kalıcı bulguyu tescilledi: (i) katı kelime-içi yuva grameri (`~%16` sıra ihlali vs. `%48–49` karışık) ve `4/4` uzun menzilli karşılıklı bilgi (`p_bonf = 0,020`) (`V7.0`); (ii) kâtip-karışık `-edy ↔ -eey` farkından (`$H=2` vs. `$H=3`) ayrıştırılan gerçek **aynı-kâtip (`$H=2`) konu farkı** (Biyolojik `-edy` `314,1‰` vs. Bitkisel `-dy/-ky` `165,1‰`, `p = 0,0010`, `V11.0`) ve Development El 2 içinde `prefix2`'nin `25/25` eşleşmiş-dağarcıklı rastgele kelime bölümlemesini aşması (`5,36x` vs. `4,51x`, `p = 0,001`, `V12.2`); (iii) satır-sonu `m`/`g` asimetrisinin çizimsiz `Recipes` sayfalarında (`+21,17` puan) çizimli sayfalardan (`+7,92` puan) çok daha güçlü olmasıyla saf çizim-sıkışmasının yanlışlanması (`V11.1`); (iv) **ilk doğrulayıcı `Validation` yapısal geçişi (`S1_PASS`, `V12.0`):** yalnız `Development`'tan dondurulan `17` kenar-PMI birleştirme kuralının görülmemiş Validation `ΔI_edge` değerini **`%43,21`** düşürmesi (`p = 0,005`), buna karşın `qo-` bölmesinin `-%102,55` bozması; ve (v) **bağlamsal kelime-sınırı hakemi (`V12.1`):** hem açık referans motorunun (`-%52,32..-%56,40`) hem de **canlı saf-deterministik Rust BECDA**'nın (`B_full`'de **`-%62,77`** `ΔI_edge` düşüşü, `p = 0,005`; yerel `known_pattern` rotasında `%96,47` çekimserlikle **`3,58x`** gerçek/karıştırılmış seçicilik) Voynich boşluklarının rastgele kelime-içi kesimlerden ayrıldığını (`~%96` `SEPARATE`) ama statik kuralların ötesinde güçlü bağlamsal kenar bağı taşıdığını doğrulaması.

---

## 1. Yönetişim, İki Aşamalı İzolasyon ve BECDA Mimarisi

- **Kilitli Veri Ayrımı (`data/manifests/split_locked.csv`):** `52` fiziksel yaprak grubu `31` Development, `10` Validation (`622` `P`-satırı, `4.705` bitişik çift) ve `11` kapalı Prospective Hold-out (`1.126` `ZL3b` + `f116v`) olarak mühürlenmiştir.
- **İki Aşamalı Bayt İzolasyonu:** Aşama 1 yalnızca `Development` gövdelerini çözer ve tüm kural/model/eşikleri SHA-256 ile dondurur; Validation, Hold-out ve `f116v` gövdeleri ham bayt düzeyinde çözülmeden atlanır. Kalıcı zehirleme testleri, kapalı ve ertelenmiş lokusların tamamını geçersiz baytlarla bozarak dondurma özetlerinin değişmediğini doğrular (`holdout_access = []`).
- **Canlı Deterministik Karar Belleği (BECDA):** Yalnızca kamusal HTTP `/v2` sözleşmesiyle (`allow_semantic=False`, sinir ağı kapalı, saf deterministik Rust çekirdeği) kullanılmıştır. `V6.2`, `V7.0`, `V8.0`, `V9.0` ve `V12.1` boyunca **`589.000`'i aşkın canlı BECDA karar kaydı** sıfır hatayla ve `%100` Record–Replay bayt özdeşliğiyle doğrulanmıştır.

---

## 2. Özet Sonuç Tablosu (`V5.1` – `V15.0`)

| Sürüm | Deney | Temel Soru | Bağımsız Denetimli Sonuç |
|---|---|---|---|
| `v5.1.0`–`v5.3.0` | `Exp00`–`Exp02` | Miras `446/915` iddiasının adli denetimi | Sessiz kayıp `%74,42` biçim daralması yarattı; 33 manuel kayıt çıkınca anlamlılık sıfırlandı (`p = 0,327 / 0,259`) |
| `v6.0.0`–`v6.2.0` | `Exp03`–`Exp05` | Kayıpsız motor + 1.500 kontrol + 11 dil | `0` beyansız kayıp; `0/66` birincil 11-dil testi geçti (`H0`); canlı BECDA `362.532` kayıt (`12/12` replay) |
| `v7.0.0` | `Exp06` | Dil-bağımsız yapısal morfoloji (`ZL3b`, `v101`) | Katı yuva grameri (`~%16` vs `%48–49`), `4/4` uzak MI (`p_bonf = 0,020`), paragraf vs. etiket boşluk ayrımı; BECDA `%87,15` @ `%12,22` kapsama |
| `v8.0.0`–`v8.1.0` | `Exp07`–`Exp08` | 14 tarihsel kodlama + otomatik F1/F2 eşleme | En yakınlar: `M03`, `M12`, `M05` (`0/56` tüm `7/7` bant); `3,6M` değerlendirme/koşu düzyazıda `H0` |
| `v8.2.0`–`v8.3.0` | `Exp10`–`Exp11` | Bileşik kodlamalar vs. `Timm–Schinner`/`Cardan` + satır-sonu | Round 7 `m`/`g` ve `n→o/qo` doğrulandı; `0` aday `4/4`; satır-sonu kısaltması dil ve `G02`'de Eksen 1'i mekanik üretiyor |
| `V9.0` (`main`) | `Exp09` | Kör `LLaDA2.1-mini` PLL + BECDA hakemi | Doğal dil `3/3` geçti; karıştırılmış Voynich null (`+0,1290`, `31/40`) 4 gerçek dil eşlemesini yendi (`H0`); BECDA `39/40–40/40` çekimser |
| `v11.0.0` | `Exp12` | Currier B içi kök–sonek kayması & `$H` kontrolü | `-edy ↔ -eey` kâtip sınırıyla karışık (`$H=2` içi `Δ_MH = -0,0073`, `p = 0,5375`); gerçek `$H=2` konu farkı `-edy` vs `-dy/-ky` (`p = 0,0010`) |
| `v11.1.0` | `Exp13` | `DR-005` Milano `VC`, Cappelli, çizim kontrolü, `I_edge` | `D01` `0/4`, `D02` `1/4` (`H0`); çizimsiz Tarif `m`/`g` (`+21,17` puan) çizim sıkışmasını yanlışladı; `ΔI_edge` `G02`/`S03`'ü çökertti |
| `v12.0.0` | `Exp14` | Gözetimsiz yeniden bölümleme + V/C kutuplu hizalama (7 dil) | **`S1_PASS`:** `17` Dev kuralı Val `ΔI_edge`'yi **`%43,21`** düşürdü (`p = 0,005`), `qo-` bölmesi `-%102,55` bozdu; `0/22` V/C kutup okuması |
| `v12.1.0` | `Exp15` | Bağlamsal sınır hakemi (**Canlı BECDA** vs. Açık Referans) | `T1`: `~%96` boşluk rastgele iç-kesim değil; Açık Ref `PARTIAL_CONTEXTUAL_PASS` (`-%52,3..-%56,4`); **Canlı BECDA** **`-%62,77`** (`B_full`, `p = 0,005`) & **`3,58x`** tanısal yerel-rota seçiciliği (`%96,47` çekimserlik) |
| `v12.2.0` | `Exp16` | Uzunluk–entropi çelişkisi, eşleşmiş-K ek sinyali, tekrar bastırması | Dondurulmuş `BPE-14` Val `H2`'yi `3,095` bite çıkarıp uzunluğu `3,20` birime indirdi (`H12_2A_PARTIAL`); Dev `$H=2` `prefix2` `25/25` eşleşmiş-K rastgele bölmesini yendi (`H12_2B_PASS`); Val tekrar oranı `0,800–0,815` (`H12_2C_FAIL`) |
| `v13.0.0` | `Exp17` | Kalibreli Cappelli (`Model A`) ve `scriptio continua` (`Model B`) — 4 tarihsel tıp derlemi | `PC-A 4/4` (`%79,0–%96,8`, `%23,3–%43,2` tip) ve `PC-B 3/3` (`%74,5–%80,7`); Voynich Val `0/6` (`%2,1–%8,5` Model A doğrulayıcı, `%1,2–%6,1` Model B keşifsel) — tüm `6/6` dil boş-modeli `BH q <= 0,015` ile geçmesine rağmen |
| `v14.0.0` | `Exp18` | Kalibreli 3-konumlu çok-alfabeli (`Model P`) & `BPE-14` hece yazısı (`Model S`) | Ayrık `[%75..%100]` `PC-P 3/4` (`%99,95–%99,96`, `%41,8–%48,1` tip) ve `PC-S 4/4` (`%99,97–%100,0`, `%32,2–%48,1` tip); Voynich Val `0/4` kalibreli tıp dili (`%0,77–%2,90` Model P, `%0,73–%3,97` Model S) + `2` kalibresiz kontrol |
| `v15.0.0` | `Exp19` | **Resmî Son Perde:** Durum-bağımlı dil-dışı / Naibbe 6-eksen bataryası & Semitik abjad | **İz 1:** Gerçek Val `ZL3b` `6/6`; 5 Dev üreteci en fazla `5/6` (`N04` yalnız `raw_H2 = 2,81`; `N01` `4/6` `H2 = 1,55`; Naibbe `N03` `4/6` düz Zipf `-0,672`). **İz 2:** İbranice (`K=22`) ve Arapça (`K=28`) `PC-H 2/2` (`%100,0` doğruluk, `%33,2–%38,8` tip); Voynich Val `0/4` (`%1,24–%2,30`) |

---

## 3. Eşlikçi Canlı Görsel Atlas (Voynich Living Manuscript Studio)

Metin istatistiklerini fiziksel el yazmasıyla birleştiren herkese açık çift dilli atlas (`https://aregt.github.io/voynich-living-studio/`), **El 2 (`$H=2`, Currier B, Development)** grubundan **5 yüksek çözünürlüklü Beinecke MS 408 yaprağını** (`f33v`, `f34r` Bitkisel-B; `f75v`, `f77r`, `f81v` Biyolojik-B), **70 piksel-doğrulamalı gözlem kesiti** (`verified = 0`), kayıpsız PNG Deep Zoom piramitleri ve kesit/ortak-biçim ayrımlı Markdown Vikileriyle sunmaktadır.

---

## 4. Gelecek Çözümleme İddiaları İçin Altı Zorunlu Ölçüt

Gelecekte Voynich'i çözdüğünü veya ürettiğini iddia eden her model, kapalı 11 grupluk Hold-out'a dokunmadan önce şu altı koşulu aynı anda karşılamak zorundadır:
1. **Sıfır beyansız harf kaybı** ve **kalibreli pozitif kontrol** (yalnızca rastgele matris null'larını yenmek değil, gerçek şifrelenmiş doğal dil metinlerinde `>= %15` dağılmış kelime türü kurtarma).
2. **Katı yuva grameri (`OrdViol ≈ 0,16`)** ile **sıfırdan büyük uzak MI (`p_bonf = 0,020`)**.
3. **Güçlü bitişik-kelime kenar bağı (`ΔI_edge ≈ +0,15–0,19` bit, `p = 0,005`)** ve bunun bağlamsal sınır birleştirmesiyle `%43–63` düşürülebilirken boşlukların `~%96`'sının rastgele iç-kesimden farklı kalması (`V12.0`–`V12.1`).
4. **Çizimsiz Tarif sayfalarında çizimli sayfalardan daha güçlü satır-sonu `m`/`g` asimetrisi** (`V11.1`).
5. **Düşük `H2` (`~2,04–2,15` bit) ile kısa kelime uzunluğunun (`~5,0` glif) bir aradalığı** — `14` BPE birleştirmesiyle `H2 ≈ 3,09` bit / `3,20` birim/kelimeye sıkışarak hem basit `1-to-1` ikameyi hem tekdüze verbose genişletmeyi çok düşük olasılıklı kılması (`V12.0`, `V12.2`).
6. **Aynı kâtip (`$H=2`) içi konu ayrımının** eşleşmiş sözcük-dağarcığı sıkışmasının ötesinde `prefix2` düzeyinde taşınması (`V11.0`, `V12.2`).

*Lisans: Belgeler CC BY 4.0 (`LICENSE-DOCS`), yazılım MIT (`LICENSE`). 11 Prospective Hold-out grubunun tamamı kapalıdır (`0` erişim).*
