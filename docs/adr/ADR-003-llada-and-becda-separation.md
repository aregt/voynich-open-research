# ADR-003 · Controlled LLaDA2.1-mini Unlock and Strict LLM / BECDA Separation
# ADR-003 · LLaDA2.1-mini Kontrollü Kilit Açma ve Sıkı LLM / BECDA Ayrımı

- **Status / Durum:** Accepted (V9.0, base `v8.1.0` / `47e3a67`)
- **Date / Tarih:** 2026-12-14
- **Supersedes / Modifies:** Lifts the ADR-001 V6.0–V8.x freeze on `LLaDA2.1-mini` strictly under the blind, non-generative scoring rules below.

## 1. Context (EN)

Per ADR-001, the local `LLaDA2.1-mini` (`LLaDA2MoeModelLM`, 14,813 tensors, bfloat16) weights were frozen through V8.x so that no neural hallucination or opaque scoring could contaminate lexical, morphological, or encoding baselines. Having sealed V5.1–V8.1, we now evaluate whether candidate decipherment mappings produced by V8.1 carry genuine **syntactic/contextual coherence** across Voynich lines.

## 2. Three-Layer Separation Rule (EN)

1. **Layer 1 — Deterministic Candidate Generation (Zero LLM):** Mapped word sequences come solely from frozen, hashed V8.1 mappings (`learned_mappings.json`). `LLaDA2.1-mini` never invents words, edits mappings, or generates free-text translations.
2. **Layer 2 — Blind Bidirectional Masked Pseudo-Log-Likelihood (PLL):** `LLaDA2.1-mini` is used strictly in `eval()` mode (`torch.no_grad()`, full 4D bidirectional float attention mask, deterministic single-token masking) to compute mean masked log-probability per token. Every real Voynich line is paired against a **word-order-shuffled control** of the exact same mapped tokens, plus a **null-mapping control** and **positive natural-language sanity checks** (`tr`, `la`, `it`).
3. **Layer 3 — BECDA Deterministic Arbiter (Zero Neural Contamination):** `BECDA` (`/v2`, pure deterministic mode, semantic layer disabled) never learns free-text LLM outputs as ground truth. It operates on structural line features + discretized blind score bins to classify real vs. shuffled line stability with explicit abstention (`ask_human` / `no_suggestion`) and hash-chained JSONL Record–Replay ledgers.

## 3. Hard Boundaries (EN / TR)

- **Prospective Hold-out (11 groups):** Remains 100% locked (`0` body decodes) through V9.0.
- **No generative translation claims:** A positive PLL syntax signal tests word-order structure only; it does not constitute a semantic translation.
- **Public repository hygiene:** Local model weights (configured via `--model-dir` or `VOYNICH_LLADA_DIR`) and private `.jsonl` ledgers stay strictly outside `research/`.

## 4. Türkçe Özet

ADR-001 uyarınca V8.x sonuna kadar dondurulan yerel `LLaDA2.1-mini` ağırlıklarının kilidi, V9.0'da yalnızca **serbest metin üretmeyen, kör ve deterministik çift-yönlü maske olasılığı (PLL)** skorlaması için açılır:
1. Aday diziler yalnız V8.1'de dondurulmuş eşlemelerden gelir; LLM kelime veya çeviri uydurmaz.
2. Her gerçek Voynich satırı, aynı kelimelerin satır içi karıştırılmış haliyle (`PLL_real - PLL_shuf`), sahte eşleme kontrolüyle ve doğal dil pozitif kontrolleriyle (`tr`, `la`, `it`) eşli olarak sınanır.
3. **BECDA**, LLM çıktısını "gerçek etiket" diye öğrenmez; saf deterministik modda yapısal satır özellikleri + ayrık PLL bandıyla karar/çekimserlik üretir ve hash-zincirli Record–Replay defterine kaydeder. Prospective Hold-out (11 grup) kilitli kalır.
