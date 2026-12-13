# Voynich Open Research

Voynich El Yazmasında Türk Dilleri Hipotezinin Hesaplamalı Yöntemlerle Araştırılması

[English](README.md) · [Araştırma ilkeleri ve veri ayrımı](docs/decisions/ADR-001-scientific-governance-and-data-splits.md)

**Durum** · V5.1.0 onaylandı (VO-Audit-V5.1-Sol, PASS WITH NOTES). [V5.2 sözlük denetimi](docs/tr/v5-2-lexicon-audit.md) Gate 1.1 incelemesinde. Üç folyodaki tarihsel 446/915 aday eşleşmesi el yazmasının dilini veya çeviri doğruluğunu belirlemiyor.

## Araştırma hatları

- A — ATA alfabesi ve Türk dilleri hipotezlerini kaynaklarına bağlayarak sınama.
- B — Dilden bağımsız işaret, kelime, morfoloji ve dağılım analizi.
- C — Tarihsel dilleri eşit arama bütçeleri ve kontrol metinleriyle karşılaştırma.

## Dizinler

- `src/voynich` Python araştırma paketi.
- `data/manifests` temiz kaynak kayıtları, maruziyet denetimi ve veri ayrımı taslağı. Asıl veriler Git dışında.
- `experiments`, `results`, `tests` yeniden üretilebilir çalışmalar.
- `docs/en`, `docs/tr`, `docs/decisions`, `docs/references` çift dilli belgeler ve kararlar.
- `hypotheses`, `notebooks`, `publications` araştırma ürünleri.

## Yerel çalışma ve yeniden üretim

Tam yeniden üretim için özel arşiv gerekir. Tutarlılık testi yalnız depo ile çalışır.

    python -B experiments/exp00_v5_baseline/run.py
    python -B tests/test_v5_baseline.py -v

V5.2 için ayrıca özel `../resources/dictionaries` kopyası gerekir.

    python -B experiments/exp01_v5_2_lexicon_audit/run.py
    python -B -m unittest discover -s tests -v

## BECDA yol haritası

V5.2 ve V5.3 boyunca ADR-002 hazırlanacak. V6.0’dan itibaren deterministik BECDA kanıt kaydı ve puanlaması planlanıyor. V10.0 makalesinde Yöntem ve Kaynaklar bölümlerinde BECDA’ya atıf yapılacak. V5.2 puanlaması değişmedi. V9 öncesi dil modeli kısıtı sürüyor.

[WP-0.3](experiments/exp00_v5_baseline/README.md) · [V5.1](docs/tr/phase-0.md)

## Kanıt ve yayın

Her deneyin kaynağını, ayarlarını, kod sürümünü, ölçütlerini, bütün sonuçlarını ve sınırlamalarını saklayacağız. Başarısız deneyler de iki dilde raporlanacak. Geçmiş çıktılar metnin büyük bölümünü kapsadığı için ayrım ileriye dönüktür. Ayrım onaylandıktan sonra V10 doğrulamasına kadar kapalı test verilerine erişilmeyecek. ADR-001'e bakın.

Özgün kod MIT, özgün belgeler ve makaleler CC BY 4.0 lisanslıdır. Üçüncü taraf materyaller hariçtir. CITATION.cff ile proje ve kesin revizyona, ayrıca özgün kaynaklara atıf yapın.
