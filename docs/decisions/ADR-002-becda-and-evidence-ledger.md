# ADR-002 — Open decision protocol, BECDA adapter and Evidence Ledger / Açık karar protokolü, BECDA adaptörü ve Kanıt Defteri

Date / Tarih: 2026-12-14  
Status / Durum — Gate 2.1 PASS WITH NOTES (05fc535); WP-6.2 closes the notes, Gate 2.2 pending / Gate 2.1 notlu geçti (05fc535); WP-6.2 notları kapatır, Gate 2.2 bekleniyor.  
Supersedes / Yerine geçtiği: none / yok. Extends / Genişlettiği: [ADR-001](ADR-001-scientific-governance-and-data-splits.md).

Code / Kod: [lossless.py](../../src/voynich/alphabets/lossless.py) · [candidates.py](../../src/voynich/phonetics/candidates.py) · [engine.py](../../src/voynich/evaluation/engine.py) · [becda.py](../../src/voynich/evaluation/becda.py) · [ledger.py](../../src/voynich/evaluation/ledger.py) · [holdout.py](../../src/voynich/evaluation/holdout.py) · [tests](../../tests/test_v6_0_core.py)

## EN

### Context

V5.3 measured that the V5 engine silently drops unmapped codes: 32.71 % of token characters in the full source, 36.17 % on the three development folios, with 437 words collapsing to an empty sequence. The rule origin, the rule profile and the generated candidates were also not separated (finding P1-02). From V6.0 the project adds BECDA, a proprietary deterministic decision-memory engine. BECDA is reached only through its documented HTTP API v2. External reviewers have no BECDA access and must still be able to verify every result.

### Decision

1. **Lossless sign engine.** Segmentation keeps every code point. A code that the active profile does not map becomes the explicit option `UNMAPPED(<glyph>)`. The invariant `join(glyphs) == word` is checked on every word. A non-empty word never becomes an empty sequence.
2. **Three provenance layers.** (1) the raw v101/EVA code sequence with its immutable key, (2) an explicit, SHA-256-hashed rule profile, (3) the generated candidates with search freedom. Four profiles are declared: `v5-legacy` (inherited engine mapping), `ardic-original` (only the comparators printed in the source document, no project alias for `d`, no truncation of the p5 word examples), `neutral-identity` (phonetics-free baseline) and `control-rotated` (V5 option sets rotated by one sign: one rotation sample with the same option sets, not the same path count).
3. **Top-K and search freedom (Rule 6).** Per word: Top-K candidates in declared preference order (rank is never a score), total path count, distinct candidates, mapped and unmapped glyph counts, coverage and unmapped ratio. All of it is deterministic.
4. **Open `DecisionEngine` protocol.** The calls are `manifest`, `health`, `learn`, `predict` and `status`. `NullReferenceEngine` is the open reference implementation: exact field-signature memory and majority code, with ties going to the code learned first. It is a baseline for the machinery, not a model of BECDA.
5. **BECDA HTTP /v2 adapter.** The adapter uses the Python standard library only and imports no BECDA code. Endpoints: `GET /v2/health`, `POST /v2/tenants/{id}/learn-batch`, `POST /v2/tenants/{id}/predict-batch`, `GET /v2/tenants/{id}/status`. Batches carry 500–1,000 records and stay strictly below 1 MiB. The adapter rejects any decision that lacks `code`, `confidence`, `auto_approved`, `route`, `reason` or `audit`, and it keeps the full response. A per-record error is kept as an error, not as a decision. Writes carry a deterministic `Idempotency-Key` (SHA-256 of tenant and body). On `409`/`503` the adapter waits `Retry-After` and retries.
6. **Determinism rules.**
   - Learning and prediction order is canonical: `(folio_id, line_id, token_idx)`. Here `line_id` is the 1-based physical line of ADR-001, so the two duplicated labels stay distinct. A duplicate key is an error.
   - `date` is a fixed integer run constant (default `20260101`), recorded in the manifest. It is never the wall clock.
   - Each language or hypothesis family and each run uses its own tenant: `vy6-<family>-<run>`. The recorder refuses to reuse one tenant across families.
   - Pure deterministic mode is required for V6.0–V8.0. The operator starts BECDA with its semantic (neural) layer switched off. No service-internal configuration name is written in this public repository. The caller may pass the name of a local flag as `semantic_env`; the adapter then refuses to start unless the flag is `0`. The manifest records `semantic_flag_checked`, `semantic_expected` and `neural_allowed` (true only with `allow_semantic=True`). The adapter fails if a response reports a `semantic` candidate source.
7. **Explicit abstention accounting.** The routes `ask_human` and `no_suggestion` count as abstentions. They are never counted as wrong and never dropped. Metrics per tenant: records, each route, abstentions, abstention rate, auto-approved, audit, errors, scored, correct and accuracy on scored records. The metrics JSON carries its own SHA-256.
8. **Record–Replay Evidence Ledger.** `RecordingEngine` wraps any engine. Each call becomes one canonical JSONL line: sequence number, operation, tenant, request, request SHA-256, response and the hash of the previous line. On close, a manifest stores the file SHA-256, the entry count, the head hash and the run configuration (engine manifest, guard manifest, date, order rule). `ReplayEngine` answers the same call sequence from the ledger alone and fails on any difference. `replay_metrics` recomputes all metrics with BECDA offline. A changed byte breaks the hash check.
9. **`HoldoutGuard`.** The guard reads `split_locked.csv` and stops if its SHA-256 differs from the ADR-001 pin. It fails closed on unknown pages. Development and calibration calls that touch any of the 11 Prospective Hold-out groups (962 records) raise `HoldoutAccessError` before the engine is called. Access requires an explicit `HoldoutOverride` (actor, purpose, authorization), and the override is logged in the ledger manifest. `RecordingEngine` cannot be built without a guard.

### Open-science boundary

The public MIT repository contains only this protocol, the thin HTTP adapter, the ledger schema, the replay verifier, the official name and URL, the Methods text and the citation. BECDA source code, internal architecture, local installation paths and core imports stay outside this repository. Ledgers that contain only GREEN-cleared data may be published, so that reviewers can replay results byte for byte. Ledgers derived from YELLOW/RED sources stay local; only aggregate metrics and their hashes are published.

### Verification (WP-6.1)

- `tests/test_v6_0_core.py` passes 20 tests: lossless invariants on four profiles, guard blocking, the adapter on a local mock `/v2` server (3 batches of 1,000/1,000/500; byte-limited batches below 1 MiB; retry; complete fields), and replay with the server stopped. It also shows that the ledger is byte-identical whatever the input order, that tampering is detected, and that the public tree contains no private path and no file over 5 MB.
- Development smoke check on 22v, 75v and 108r (915 tokens, 4,194 characters, behind the guard): 0 undeclared losses and 0 empty sequences on all four profiles. The 1,517 characters that V5 dropped are now explicit `UNMAPPED` elements in `v5-legacy`, `neutral-identity` and `control-rotated`. `ardic-original` has 1,519 `UNMAPPED` characters, because it gives no value to the 2 occurrences of `d` (no project alias). `v5-legacy` gives 8,562 paths, the same as the V5.3 audit. `ardic-original` gives 7,138 paths, `control-rotated` 8,306 and `neutral-identity` 915. These figures are not stored as results.
- No live BECDA run is part of WP-6.1. The micro-benchmark and the first real ledger belong to a later work package.

### Methods text (draft)

> Decision recording used BECDA (https://becda.com), a deterministic, inspectable decision-memory engine. It learns structured decision mappings from labelled evidence, produces traceable candidate rankings, signals explicit abstention when evidence is insufficient, and uses no opaque neural scoring. We accessed it only through its documented HTTP API v2. The semantic (neural) layer was disabled. Each hypothesis family used an isolated tenant. Records were learned in canonical (folio, line, token) order with a fixed date. Every request and response was written to a hash-chained JSONL Evidence Ledger. All reported metrics can be recomputed from the published ledgers without BECDA access.

```bibtex
@software{becda2026,
  author = {{BECDA}},
  title  = {{BECDA}: Deterministic Decision-Memory Engine (HTTP API v2)},
  year   = {2026},
  url    = {https://becda.com},
  note   = {Proprietary deterministic decision engine accessed via documented HTTP API v2}
}
```

### Amendment WP-6.2 (Gate 2.1 notes)

- The ledger file is opened with mode `"x"` and is never overwritten; a stale manifest also blocks a new ledger.
- `EvidenceLedger` and `RecordingEngine` are context managers. An exception adds an `abort` entry and seals the ledger with `status: "aborted"`. A failing engine call becomes an `error` entry. Verification and replay accept only `status: "complete"`, unless `allow_partial=True` is set.
- `rule_human_review` and `rule_reject` count as abstentions, as `ask_human` and `no_suggestion` do.
- `ReplayEngine.learn` and `RecordingEngine.learn` take `date`, as in the protocol.
- Publication: the WP-6.2 ledgers come from YELLOW sources, so the `*.jsonl` files stay local. Their manifests (SHA-256, head, entry count, run configuration) and the aggregate metrics are committed.

### Consequences

- The lossless engine changes no V5 result and no dictionary. It makes loss visible.
- A Top-K list is a hypothesis space, not a reading. Neither BECDA nor the reference engine scores readings or selects them with an LLM (ADR-001 §3).
- Replays are exact only for the recorded call sequence. A new experiment needs a new ledger.
- An override of the hold-out gate is an exceptional, logged act. It does not make a compromised set blind again.

## TR

### Bağlam

V5.3 denetimi, V5 motorunun eşlenmeyen kodları sessizce attığını ölçtü. Tam kaynakta token karakterlerinin %32,71'i, üç geliştirme folyosunda %36,17'si kayboluyor ve 437 kelime boş diziye çöküyor. Kural kökeni, kural profili ve üretilen adaylar da birbirinden ayrılmamıştı (P1-02 bulgusu). V6.0 ile birlikte BECDA kullanılıyor. BECDA, özel (proprietary) ve deterministik bir karar belleği motorudur. Ona yalnız belgelenmiş HTTP API v2 üzerinden erişilir. Dış hakemlerin BECDA erişimi yok, yine de her sonucu doğrulayabilmeleri gerekir.

### Karar

1. **Kayıpsız işaret motoru.** Bölütleme her kod noktasını korur. Etkin profilin eşlemediği kod, açık `UNMAPPED(<glif>)` seçeneği olur. Her kelimede `birleştir(glifler) == kelime` değişmezi denetlenir. Dolu bir kelime asla boş diziye dönmez.
2. **Üç köken katmanı.** (1) Değişmez anahtarıyla ham v101/EVA kod dizisi, (2) SHA-256 özetli açık kural profili, (3) üretilen adaylar ve arama serbestliği. Dört profil tanımlıdır:
   - `v5-legacy`: miras motor eşlemesi.
   - `ardic-original`: yalnız kaynak belgede basılı karşılıklar. `d` için proje takma adı yok, s. 5 kelime örnekleri kırpılmıyor.
   - `neutral-identity`: fonetiksiz taban çizgisi.
   - `control-rotated`: V5 seçenek kümeleri bir işaret kaydırılmış: aynı seçenek kümeleriyle tek bir kaydırma örneği, yol sayısı aynı değildir.
3. **Top-K ve arama serbestliği (Kural 6).** Her kelime için şunlar deterministik olarak üretilir: bildirilen tercih sırasıyla Top-K adaylar (sıra bir puan değildir), toplam yol sayısı, benzersiz aday sayısı, eşlenen ve eşlenmeyen glif sayıları, kapsama ve eşlenmeyen oranı.
4. **Açık `DecisionEngine` protokolü.** Çağrılar: `manifest`, `health`, `learn`, `predict`, `status`. `NullReferenceEngine` açık referans uygulamasıdır. Alan imzalarını birebir hatırlar ve çoğunluk kodunu verir. Eşitlikte ilk öğrenilen kod kazanır. Bu motor düzeneğin taban çizgisidir, BECDA'nın bir modeli değildir.
5. **BECDA HTTP /v2 adaptörü.** Adaptör yalnız Python standart kitaplığını kullanır ve BECDA kodu içe aktarmaz. Uçlar: `GET /v2/health`, `POST /v2/tenants/{id}/learn-batch`, `POST /v2/tenants/{id}/predict-batch`, `GET /v2/tenants/{id}/status`. Her toplu çağrı 500–1.000 kayıt taşır ve 1 MiB'ın kesin olarak altında kalır. `code`, `confidence`, `auto_approved`, `route`, `reason` veya `audit` alanlarından biri eksik olan kararı reddeder ve yanıtın tamamını saklar. Kayıt düzeyindeki hata karar sayılmaz, hata olarak tutulur. Yazma çağrıları deterministik bir `Idempotency-Key` taşır (kiracı ve gövdenin SHA-256 özeti). `409`/`503` yanıtında adaptör `Retry-After` kadar bekleyip yeniden dener.
6. **Determinizm kuralları.**
   - Öğrenme ve tahmin sırası kanoniktir: `(folio_id, line_id, token_idx)`. Burada `line_id`, ADR-001'deki 1 tabanlı fiziksel satırdır. Bu yüzden yinelenen iki etiket ayrı kalır. Yinelenen anahtar hatadır.
   - `date`, manifeste yazılan sabit bir tamsayı koşu sabitidir (varsayılan `20260101`). Hiçbir zaman sistem saatinden alınmaz.
   - Her dil veya hipotez ailesi ve her koşu kendi kiracısını kullanır: `vy6-<aile>-<koşu>`. Kaydedici aynı kiracının iki ailede kullanılmasını reddeder.
   - V6.0–V8.0 için saf deterministik mod zorunludur. Operatör BECDA'yı semantik (sinir ağı) katmanı kapalı olarak başlatır. Bu kamusal depoya hiçbir servis içi yapılandırma adı yazılmaz. Çağıran, yerel bir bayrağın adını `semantic_env` olarak verebilir; bayrak `0` değilse adaptör başlamaz. Manifest `semantic_flag_checked`, `semantic_expected` ve `neural_allowed` alanlarını kaydeder (`neural_allowed` yalnız `allow_semantic=True` ile doğrudur). Bir yanıtta `semantic` aday kaynağı görülürse hata verir.
7. **Açık çekimserlik muhasebesi.** `ask_human` ve `no_suggestion` yolları çekimserlik sayılır. Bunlar yanlış sayılmaz ve atılmaz. Kiracı başına ölçütler: kayıt, her yol, çekimserlik sayısı ve oranı, otomatik onay, denetim, hata, puanlanan, doğru ve puanlananlarda doğruluk. Ölçüt JSON'u kendi SHA-256 özetini taşır.
8. **Kayıt–Yeniden Oynatma Kanıt Defteri.** `RecordingEngine` her motoru sarar. Her çağrı tek bir kanonik JSONL satırı olur: sıra numarası, işlem, kiracı, istek, istek özeti, yanıt ve önceki satırın özeti. Kapanışta manifest; dosya özetini, kayıt sayısını, son özeti ve koşu ayarlarını (motor manifesti, koruma manifesti, tarih, sıra kuralı) saklar. `ReplayEngine` aynı çağrı dizisini yalnız defterden yanıtlar ve her sapmada hata verir. `replay_metrics`, BECDA kapalıyken tüm ölçütleri yeniden hesaplar. Tek baytlık bir değişiklik bile özet denetiminden geçmez.
9. **`HoldoutGuard`.** Koruma `split_locked.csv` dosyasını okur. SHA-256 özeti ADR-001'deki sabit değerle uyuşmazsa koşu durur. Bilinmeyen sayfada erişimi kapalı tutar. Geliştirme veya kalibrasyon çağrısı 11 kapalı test grubundan (962 kayıt) birine dokunursa, motor çağrılmadan önce `HoldoutAccessError` fırlatılır. Erişim için açık bir `HoldoutOverride` gerekir (kişi, amaç, yetki). Bu izin defter manifestine yazılır. `RecordingEngine` korumasız kurulamaz.

### Açık bilim sınırı

Kamusal MIT deposunda yalnız şunlar bulunur: bu protokol, ince HTTP adaptörü, defter şeması, yeniden oynatma doğrulayıcısı, resmi ad ve URL, Methods metni ve atıf. BECDA kaynak kodu, iç mimarisi, yerel kurulum yolları ve çekirdek içe aktarmaları bu deponun dışında kalır. Yalnız GREEN onaylı veri içeren defterler yayımlanabilir; böylece hakemler sonuçları bayt düzeyinde yeniden oynatabilir. YELLOW/RED kaynaklardan türeyen defterler yerelde kalır; yalnız toplu ölçütler ve özetleri yayımlanır.

### Doğrulama (WP-6.1)

- `tests/test_v6_0_core.py` 20 testten geçer:
  - Dört profilde kayıpsızlık değişmezleri.
  - Korumanın erişimi engellemesi.
  - Yerel sahte `/v2` sunucusunda adaptör: 1.000/1.000/500 kayıtlık üç parti, 1 MiB altında bayt sınırlı partiler, yeniden deneme ve eksiksiz alanlar.
  - Sunucu durdurulmuşken yeniden oynatma.
  - Girdi sırası ne olursa olsun bayt düzeyinde aynı defter ve değişiklik tespiti.
  - Kamusal ağaçta özel yol ve 5 MB'tan büyük dosya olmaması.
- Geliştirme duman testi (22v, 75v, 108r; 915 token, 4.194 karakter, koruma arkasında): dört profilde 0 bildirim dışı kayıp ve 0 boş dizi. V5'in attığı 1.517 karakter `v5-legacy`, `neutral-identity` ve `control-rotated` profillerinde artık açık `UNMAPPED` öğesidir. `ardic-original` profilinde `UNMAPPED` karakter sayısı 1.519'dur; çünkü bu profil `d` işaretinin 2 geçişine değer vermez (proje takma adı yok). `v5-legacy` 8.562 yol verir; bu, V5.3 denetimiyle aynıdır. `ardic-original` 7.138, `control-rotated` 8.306, `neutral-identity` 915 yol verir. Bu sayılar sonuç dosyası olarak saklanmadı.
- WP-6.1 canlı BECDA koşusu içermez. Mikro ölçüm ve ilk gerçek defter sonraki iş paketine aittir.

### Methods metni (taslak)

> Karar kaydı için BECDA (https://becda.com) kullanıldı. BECDA, etiketli kanıtlardan yapılandırılmış karar eşlemelerini öğrenen, her karar için izlenebilir aday sıralaması ve kanıt yetersizliğinde açık çekimserlik sinyali üreten, kara kutu olmayan deterministik bir karar belleği motorudur. Motora yalnız belgelenmiş HTTP API v2 üzerinden erişildi. Semantik (sinir ağı) katmanı kapalıydı. Her hipotez ailesi ayrı bir kiracı kullandı. Kayıtlar kanonik (folyo, satır, token) sırasıyla ve sabit tarihle öğretildi. Her istek ve yanıt, özet zincirli bir JSONL Kanıt Defterine yazıldı. Raporlanan tüm ölçütler, yayımlanan defterlerden BECDA erişimi olmadan yeniden hesaplanabilir.

Atıf için yukarıdaki BibTeX kaydı kullanılır.

### Ek WP-6.2 (Gate 2.1 notları)

- Defter dosyası `"x"` kipiyle açılır ve hiçbir zaman üzerine yazılmaz; eski bir manifest de yeni defteri engeller.
- `EvidenceLedger` ve `RecordingEngine` bağlam yöneticisidir. İstisna bir `abort` kaydı ekler ve defteri `status: "aborted"` ile mühürler. Başarısız motor çağrısı bir `error` kaydı olur. Doğrulama ve yeniden oynatma yalnız `status: "complete"` kabul eder; `allow_partial=True` verilirse yarım defter de okunur.
- `rule_human_review` ve `rule_reject`, `ask_human` ve `no_suggestion` gibi çekimserlik sayılır.
- `ReplayEngine.learn` ve `RecordingEngine.learn` protokoldeki gibi `date` alır.
- Yayım: WP-6.2 defterleri YELLOW kaynaklardan türediği için `*.jsonl` dosyaları yerelde kalır. Manifestleri (SHA-256, son özet, kayıt sayısı, koşu ayarları) ve toplu ölçütler depoya girer.

### Sonuçlar

- Kayıpsız motor hiçbir V5 sonucunu ve sözlüğü değiştirmez. Kaybı görünür kılar.
- Top-K listesi bir okuma değil, hipotez uzayıdır. Ne BECDA ne referans motor okumaları puanlar; okuma seçiminde LLM kullanılmaz (ADR-001 §3).
- Yeniden oynatma yalnız kaydedilen çağrı dizisi için birebirdir. Yeni deney yeni defter gerektirir.
- Kapalı test kapısını aşmak istisnai ve kayıtlı bir işlemdir. Etkilenen küme yeniden kör sayılmaz.
