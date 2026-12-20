# Changelog / Değişiklik günlüğü

## v8.3.0 — branch `v8.3-line-end-abbreviation` (Exp11)

- [Exp11](docs/en/v8-3-line-end-abbreviation.md) follows [H8.3](hypotheses/H8.3-line-end-abbreviation.md) at `04788e1` (seed `20261221`, two-stage byte-level parsing, single-pass `1x` placement, zero Hold-out access: `1,126` `ZL3b` + `1` `f116v` skipped undecoded). Tests deterministic right-margin line-end suspension (`S01`: `M12+LineEnd`, `S02`: `S01+BoundaryTransition` on GREEN `tr/la/it/fi`) and a non-linguistic control (`S03`: `G02_cardan_grille+LineEnd`) on the unchanged 4-axis `boundary_battery.py` suite. No candidate reached `4/4` axes (`H0_RETAINED`). Both `S01` (`1/4`) and `S02` (`2/4`) cleared Axis 1 (`+32.41 pp`) and `S02` cleared Axis 2 (`+18.33 pp`), yet missed Axis 3 (`OrdViol = 0.322–0.326`) and Axis 4 (`V8.0 = 2.199–2.205`). `S03` cleared Axes 1 and 3 (`2/4`, `V8.0 = 1.688`), winning the tie-break as `FamilyN_Control`, while failing Axis 2 (`-0.63 pp`), Zipf (`-0.467`), `SD_L` (`0.889`), and 3-line repetition (`0.0027`).
- [Exp11 Türkçe rapor](docs/tr/v8-3-line-end-abbreviation.md). `04788e1` ön kaydını izler (tohum `20261221`, iki aşamalı ayrıştırma, tekrarsız tek-geçişli `1×` yerleştirme, `0` Hold-out erişimi). Sağ-marj satır-sonu kısaltması (`S01`), kelime-sınırı benzeşmesi (`S02`) ve dil-dışı `G02+LineEnd` kontrolünü (`S03`) `boundary_battery.py` 4-eksenli bataryasında sınadı. Hiçbir aday `4/4` eksene ulaşamadı (`H0` korundu); `S03` (`2/4`, `V8.0 = 1.688`) eşitlik bozucuda `S02/la`'nın (`2/4`, `2.089`) önüne geçti (`FamilyN_Control`).

## v8.2.0 — branch `v8.2-compound-and-boundary` (Exp10)

- [Exp10](docs/en/v8-2-compound-and-boundary.md) follows [H8.2](hypotheses/H8.2-compound-and-boundary.md) at `b839457` (seed `20261220`, zero Hold-out access: `1,126` `ZL3b` + `1` `f116v` skipped undecoded). Combines Round 7 structural boundary checks (Currier B `P`-layer `m`/`g` line-end vs. paragraph-end and `n -> o/qo` vs. `l -> o/qo` word-boundary transition) with `V7.0` (`OrdViol` + stratified distant MI) and `V8.0` (7-metric distance) across two-stage compound encodings (`C01`/`C02`/`C03` on GREEN `tr/la/it/fi`) and non-linguistic generators (`G01_timm_schinner`, `G02_cardan_grille`). Real `ZL3b` reproduced the Round 7 direction (`+12.44 pp` Dev / `+8.87 pp` Val for `m`/`g`; `+10.40 pp` Dev / `+8.84 pp` Val for `n -> o/qo`). No candidate reached `4/4` axes (`H0_RETAINED`, `ABSTAIN_BELOW_2_AXES`): `G02` achieved the lowest `V8.0` Validation distance (`1.714`) and passed Axis 3 (`OrdViol = 0.176`), while missing Axes 1, 2, and 4; `G01` passed `0/4` (`OrdViol = 0.447`, `V8.0 = 4.039`).
- [Exp10 Türkçe rapor](docs/tr/v8-2-compound-and-boundary.md). `b839457` ön kaydını izler (tohum `20261220`, `0` Hold-out erişimi: `1.126` `ZL3b` + `1` `f116v` gövdesi çözülmeden atlandı). Round 7 sınır ölçütlerini `V7.0` (`OrdViol` + katmanlı uzak MI) ve `V8.0` (7-ölçütlü mesafe) bataryasıyla birleştirerek bileşik iki aşamalı kodlamaları (`C01`/`C02`/`C03`) ve dil-dışı üreticileri (`G01`/`G02`) sınadı. Hiçbir aday `4/4` eksene ulaşamadı (`H0` korundu, `ABSTAIN_BELOW_2_AXES`).

## v9.0.0 — Gate 4.1 pending / bekleniyor

- [Exp09](docs/en/v9-0-llada-blind-syntax.md) follows [H9.0](hypotheses/H9.0-llada-blind-syntax.md) at `a9e33f9` and [ADR-003](docs/adr/ADR-003-llada-and-becda-separation.md). Controlled non-generative `LLaDA2.1-mini` bidirectional masked PLL scoring on 30 natural-language calibration lines (`tr/la/it`: 3/3 positive order delta) and 40 `ZL3b` Validation lines × 5 frozen V8.1 mappings. No candidate passed; shuffled-Voynich `F2_null_ctrl` (`+0.1290`) exceeded all four real language mappings (`H0_RETAINED`). Layer 3 BECDA arbiter verified via Record–Replay (`0` errors, `0` hold-out access).
- [Exp09 Türkçe rapor](docs/tr/v9-0-llada-blind-syntax.md). `a9e33f9` ön kaydı ve [ADR-003](docs/adr/ADR-003-llada-and-becda-separation.md) uyarınca `LLaDA2.1-mini` kör PLL skorlaması 30 doğal dil (`3/3` geçti) ve 40 `ZL3b` Validation satırı × 5 dondurulmuş V8.1 eşlemesinde çalıştırıldı. Sahte kontrol (`+0,1290`) tüm gerçek adayları geçti (`H0` korundu); BECDA hakem katmanı Record–Replay ile doğrulandı (`0` hata, `0` kapalı erişim).

## v8.1.0 — 47e3a67 · Gate 3.3 closed / kapandı

- [Exp08](docs/en/v8-1-data-driven-mapping.md) follows [H8.1](hypotheses/H8.1-data-driven-mapping.md) at a2f81d2 (base 9cf80d1). Two guarded transcriptions, F1/F2, four prose-backed targets and a separate seven-language dictionary track, 50 independently optimized word-internal shuffled controls. Fixed 8 × 200 schedule, 2,244 fits and 3,608,352 evaluations per run. All D fits freeze before any V body decoding. No primary language met the combined criterion; H0 retained. ZL3b dictionary-model F2 Turkish root rates stand out descriptively (3.494% tokens, 2.541% source types), not a confirmatory winner. The two selected offline structural tasks had only no-match gold labels, so 100% scored accuracy equals the majority benchmark. Private trace and ledger hashes, mock HTTP and bilingual report. No live service or release.
- [Exp08 Türkçe rapor](docs/tr/v8-1-data-driven-mapping.md). a2f81d2 ön kaydı: korumalı iki yazıçevrim, F1/F2, dört düzyazı hedefi ve ayrı yedi dilli sözlük yarışı, 50 bağımsız optimize kelime-içi karıştırma kontrolü. Sabit 8 × 200 çizelge, koşu başına 2.244 eşleme / 3.608.352 değerlendirme. Bütün D eşlemeleri V gövdeleri çözümlenmeden dondurulur. Birincil birleşik koşulu hiçbir dil geçmedi, H0 korunur. ZL3b sözlük-modeli F2 Türkçe kök oranları betimsel olarak önde (%3,494 token, %2,541 kaynak tipi); doğrulayıcı zafer değil. Seçilen iki çevrimdışı yapısal görevde yalnız eşleşmedi etiketi olduğundan %100 puanlanan doğruluk çoğunluk tabanıyla aynıdır. Özel iz/defter özetleri, HTTP mock ve çift dilli rapor; canlı hizmet veya sürüm yok.

## v8.0.0 — Gate 3.2 closed / kapandı

- [Exp07](docs/en/v8-0-encoding-discovery.md) follows [H8.0](hypotheses/H8.0-encoding-discovery.md) at 463afa0. No joint match in 56 cells. Two isolated live BECDA runs agreed on all 24,000 predictions apart from tenant IDs. Coverage precluded a discrimination winner.
- [Exp07](docs/tr/v8-0-encoding-discovery.md) 463afa0 ön kaydını izledi. 56 hücrede ortak uyum yok. İki canlı BECDA koşusunda kiracı kimliği dışında 24.000 tahmin eşleşti. Kapsam, ayırt edilmesi en zor adayı seçmeye yetmedi.

## v7.0.0 — 30be198 · Gate 3.1 closed / kapandı

- [Exp06](docs/en/v7-0-structural-morphology.md) follows [H7.0](hypotheses/H7.0-structural-morphology.md) at 30f06e8 with one formal preregistration deviation recorded in [H7.0-amendment-f116v.md](hypotheses/H7.0-amendment-f116v.md) (undecoded exclusion of lock-absent `f116v`). Recorded the [V6.2 P1-01 exception](data/manifests/holdout_access_log.json). Added guarded CC0 ZL3b intake, exact order optimization, slot, boundary and ending profiles, 20 type-list references and three isolated tasks per transcription. All four MI tests met the consistency rule. Labels failed the boundary criterion. Offline decisions cover 3.92–23.64% of eligible examples. No language identification or live BECDA estimate.
- [Exp06 Türkçe rapor](docs/tr/v7-0-structural-morphology.md). H7.0 ve V6.2 P1-01 istisnası 30f06e8 ile kaydedildi; kilit dışı `f116v` dışlaması resmi ön kayıt sapma zeyli olarak [H7.0-amendment-f116v.md](hypotheses/H7.0-amendment-f116v.md) dosyasına işlendi. CC0 ZL3b ve v101 için korumalı okuma, en iyi sıra, yuva, sınır ve sonek profilleri, 20 tip listesi ve yazıçevrimi başına üç ayrı görev eklendi. Dört MI ölçütü ortak imza koşulunu geçti. Etiketlerde sınır ölçütü geçmedi. Çevrimdışı karar kapsamı %3,92–23,64. Dil tespiti yapılmadı, canlı BECDA başarısı ölçülmedi.

## v6.2.0 — 22647e2 · Gate 2.4 closed / kapandı

- [Exp05](docs/en/v6-2-cross-language.md) followed [H6.2](hypotheses/H6.2-cross-language.md) at e062abf. GREEN CC-BY-4.0 CLDF lexicons (NorthEuraLex v4.1, savelyevturkic v2.1) pinned by SHA-256, one IPA table, equal concepts, K and key-length histogram. Panel A: 11 lexicons, K = 71; Panel B: 9, K = 482; V6.0 Old Turkic subsampled and labelled apart. 10,000 random alphabets, paired specificity tests, BH and Bonferroni. No language was preferred under any profile; H0 retained. Smallest primary p: Hungarian under v5-legacy (k = 15 and 14, Bonferroni 0.106 and 0.099).
- Exp03 reads through `HoldoutGuard.permitted_lines` (V6.1 P1-3), with a permanent invalid-byte hold-out test. One tenant and ledger per Panel A lexicon; ledgers local, manifests public.
- [Exp05](docs/tr/v6-2-cross-language.md) ön kaydı [H6.2](hypotheses/H6.2-cross-language.md) ile e062abf'te sabitlendi. GREEN CC-BY-4.0 CLDF sözlükleri (NorthEuraLex v4.1, savelyevturkic v2.1) SHA-256 ile sabit, tek IPA tablosu, eşit kavram, K ve anahtar uzunluğu dağılımı. Panel A: 11 sözlük, K = 71; Panel B: 9, K = 482; V6.0 Eski Türkçe alt-örneklendi ve ayrı etiketlendi. 10.000 rastgele alfabe, eşleşik özgüllük testleri, BH ve Bonferroni. Hiçbir profilde hiçbir dil öne çıkmadı; H0 korunur. En küçük birincil p: v5-legacy altında Macarca (k = 15 ve 14, Bonferroni 0,106 ve 0,099).
- Exp03 `HoldoutGuard.permitted_lines` üzerinden okur (V6.1 P1-3); bozuk baytlı kalıcı kapalı test sınaması eklendi. Panel A'nın her sözlüğü için ayrı kiracı ve defter; defterler yerel, manifestler depoda.

## v6.1.0 — 7fbbc65 · Gate 2.3 closed / kapandı

- [Exp04](docs/en/v6-1-statistical-controls.md) followed [H6.1](hypotheses/H6.1-null-controls.md) at d949ae4. Three controls × 500 draws with BH and Bonferroni adjustments. All profiles exceeded the slot shuffle. None passed the random alphabet test or the full criterion. With 1/2/7 off, the 3+ rate fell from 29.53% to 5.32% in Development and from 32.34% to 6.45% in Validation.
- Replay counts failed calls. Exp03 checks existing ledgers and manifests before writing the lexicon. Exp04 and legacy regression inputs exclude closed bodies before decoding.
- [Exp04](docs/tr/v6-1-statistical-controls.md) ön kaydı [H6.1](hypotheses/H6.1-null-controls.md) ile d949ae4'te sabitlendi. Üç kontrolün her birinde 500 çekim yapıldı, BH ve Bonferroni uygulandı. Tüm profiller konum karıştırmasını geçti. Hiçbiri rastgele alfabe sınamasını veya birleşik başarı koşulunu geçmedi. 1/2/7 kapalıyken 3+ oranı geliştirmede %29,53'ten %5,32'ye, doğrulamada %32,34'ten %6,45'e düştü.
- Yeniden oynatma başarısız çağrıları sayar. Exp03 eski defter ve manifestleri sözlük yazımından önce denetler. Exp04 ve eski regresyon koşuları kapalı kayıt gövdelerini metne çevirmeden dışlar.

## v6.0.0 — 3845081 · Gate 2.2

- Gate 2.1 P1: fail-closed ledger (`"x"`), context managers with `aborted` status and `error`/`abort` entries; neutral `semantic_env` in the BECDA adapter and an honest `neural_allowed` manifest field. P2: `ReplayEngine.learn(date)`, rule routes counted as abstentions, wider hygiene test, ADR-002 figure 1,519, AGENTS.md status, no local workspace paths.
- Clean A–Z Old Turkic lexicon from Clauson, Dirim and Starling (7,638 keys). The A/E share falls from 79.38 % to 16.95 %. The ATA words stay in a separate layer. Lexicon profile in `results/v6_0_lossless/`.
- Exp03: lossless four-profile comparison on Development and Validation, with hash-chained ledgers, replay and a byte-identical rerun. v5-legacy reaches 3+ letter roots in 10.01 % of tokens; the single rotation sample control-rotated reaches them in 22.25 % (not fully budget-matched; no evidence for V5, random-assignment test deferred to V6.1). BECDA CLI flag ready. EN/TR report.
- Gate 2.1 P1: üzerine yazmayan defter (`"x"`), `aborted` durumu ve `error`/`abort` kayıtlarıyla bağlam yöneticileri; BECDA adaptöründe nötr `semantic_env` ve doğru `neural_allowed` alanı. P2: `ReplayEngine.learn(date)`, kural yollarının çekimserlik sayılması, genişletilmiş hijyen testi, ADR-002'de 1.519, AGENTS.md durumu, yerel çalışma yolları temizlendi.
- Clauson, Dirim ve Starling'den temiz A–Z Eski Türkçe sözlük (7.638 anahtar). A/E payı %79,38'den %16,95'e indi. ATA kelimeleri ayrı katmanda kalır. Sözlük profili `results/v6_0_lossless/` içinde.
- Exp03: Development ve Validation üzerinde kayıpsız dört profil karşılaştırması; özet zincirli defterler, yeniden oynatma ve bayt düzeyinde aynı yeniden koşu. v5-legacy tokenların %10,01'inde 3+ harfli köke ulaşır; tek kaydırma örneği control-rotated %22,25'inde ulaşır (tam bütçe eşli değil; V5 için kanıt yok, rastgele atama sınaması V6.1'e bırakıldı). BECDA CLI bayrağı hazır. EN/TR rapor.

## V6.0 WP-6.1 — 05fc535 · Gate 2.1 PASS WITH NOTES / notlu geçti

- ADR-002: lossless sign engine with three provenance layers, Top-K and search freedom, open DecisionEngine protocol, BECDA HTTP /v2 adapter, hash-chained JSONL Evidence Ledger with Record–Replay, HoldoutGuard. DR-002 EN/TR summary.
- ADR-002: üç köken katmanlı kayıpsız işaret motoru, Top-K ve arama serbestliği, açık DecisionEngine protokolü, BECDA HTTP /v2 adaptörü, özet zincirli JSONL Kanıt Defteri ve Kayıt–Yeniden Oynatma, HoldoutGuard. DR-002 EN/TR özeti.

## v5.3.0 — 0654a51 · Gate 1.2

- Reversible transcription records, rule provenance, loss and branching audit, bifolio lock and English DR-001 summary. Independent review pending.
- Kayıpsız kayıt şeması, kural kökeni, kayıp ve dallanma denetimi, bifolio kilidi ve İngilizce DR-001 özeti. Bağımsız inceleme bekleniyor.

## v5.2.0 — abdcf73 · Gate 1.1

- Traced legacy extraction, isolated ATA and replayed S0–S3 with paired controls.
- Miras ayrıştırma izlendi, ATA ayrıldı. S0–S3 ve eşli kontroller çalıştırıldı.
- BECDA roadmap / yol haritası — V5.2–V5.3 ADR-002 preparation / hazırlığı. V6.0+ deterministic evidence recording and scoring / deterministik kanıt kaydı ve puanlama. V10.0 citation in Methods and References / Yöntem ve Kaynaklar atfı.

## v5.1.0 — PM approved / PM onaylı · VO-Audit-V5.1-Sol PASS WITH NOTES

- WP-0.1: inventoried 142 files; historical exposure and provenance reviewed.
- WP-0.2: verified non-model archive/restore and model integrity in place; initialized publication skeleton and draft split.
- WP-0.3: reproduced V5 and 1,000 exploratory A/B trials. Added JSON, CSV, bilingual claim audits, phase reports and tests.
- WP-0.3: V5 ve 1.000 keşifsel A/B koşusu yeniden üretildi. Çift dilli iddia denetimi, kapanış raporları ve testler eklendi.
- No algorithm, dictionary, or legacy source was modified.
