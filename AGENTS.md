# Voynich Open Research — working agreement / çalışma anayasası

## Roles / Roller

- Bayram — principal investigator and sponsor; priorities, phase approvals / baş araştırmacı, öncelik ve faz onayı.
- Neon — PM; work packages, acceptance criteria, scope, risk and gate review / iş paketleri, kapsam, risk ve kabul.
- Astra — technical researcher; implementation, datasets, experiments and reporting / teknik geliştirme, veri, deney ve raporlama.
- Independent reviewer — rerun and challenge critical evidence; expert review when necessary / kritik kanıtın bağımsız yeniden üretimi ve eleştirisi, gerektiğinde alan uzmanı.

No phase transition without recorded gate approval. One version tag and paired EN/TR results upon release; WP-0.2 creates only the initial commit. No automatic publish or remote push. / Faz geçişinde kayıtlı onay gerekir. Sürümde tek etiket ve çift dilli sonuç. Bu paket yalnız ilk commit. Otomatik yayın veya push yok.

## Eight scientific governance principles / Sekiz bilimsel yönetişim ilkesi

1. Preregister questions, controls, metrics and prospective split. Keep hold-out inaccessible to method tuning; do not claim historical blindness. / Sorular, kontroller, ölçütler ve ileriye dönük ayrım önceden kaydedilir. Kapalı test yöntem ayarı için açılmaz; tarihsel körlük iddia edilmez.
2. Provenance and IP gate: GREEN requires verified redistribution rights. YELLOW/RED stay local. / Köken ve lisans kapısı; GREEN belgeli izin gerektirir. YELLOW ve RED yerelde kalır.
3. LLM freeze until V9: auxiliary research and coding permitted, no scoring or selection of readings. / V9'a kadar LLM yalnız yardımcı araştırma ve kodlama; puanlamaya ve okuma seçimine girmez.
4. Zero-destructive migration: verify archive and restoration before any approved cleanup; models stay untouched. / Kayıpsız göç, arşiv ve geri yükleme doğrulaması ile; temizlik ayrıca onaylanır, modellere dokunulmaz.
5. Separate hypothesis generation from independent evidence; trace every dictionary and rule to sources. / Hipotez üretimi bağımsız kanıttan ayrılır, kaynak zinciri kayıtlı tutulur.
6. Measure search flexibility, discarded glyphs, alternatives and selection rules; comparable budgets across languages. / Arama serbestliği, atılan işaretler, alternatifler ve seçim gerekçeleri ölçülür; dillerde karşılaştırılabilir bütçe.
7. Independent reproduction of critical results, with expert review where needed. / Kritik sonuçlar bağımsız yeniden üretilir, gerektiğinde uzman incelemesi yapılır.
8. Retain negative outcomes and uncertainty; publish failed hypotheses and limitations. / Negatif sonuçlar ve belirsizlikler korunur, başarısız hipotezler ve sınırlamalar yayımlanır.

Gate status: v5.3.0 / V6.0. Gate 0.2 approved at c27ec3e. v5.1.0, v5.2.0 (abdcf73) and v5.3.0 (0654a51, Gate 1.2) released. V6.0 runs on branch `v6.0-lossless-engine-and-becda`: Gate 2.1 PASS WITH NOTES at 05fc535; WP-6.2 closes the notes and awaits Gate 2.2 independent review. No merge to `main` and no `v6.0.0` tag before Gate 2.2. See ADR-001 for the pinned split and access limits, ADR-002 for the engine and ledger.

Kapı durumu: v5.3.0 / V6.0. Gate 0.2 c27ec3e ile onaylandı. v5.1.0, v5.2.0 (abdcf73) ve v5.3.0 (0654a51, Gate 1.2) yayımlandı. V6.0 `v6.0-lossless-engine-and-becda` dalında sürüyor: Gate 2.1 05fc535'te notlu geçti; WP-6.2 notları kapatır ve Gate 2.2 bağımsız denetimini bekler. Gate 2.2'den önce `main` birleştirmesi ve `v6.0.0` etiketi yok. Ayrım kilidi ve erişim sınırları ADR-001'de, motor ve defter ADR-002'de.
