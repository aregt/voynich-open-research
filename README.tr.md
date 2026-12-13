# Voynich Open Research

Voynich El Yazmasında Türk Dilleri Hipotezinin Hesaplamalı Yöntemlerle Araştırılması

[English](README.md) · [Araştırma ilkeleri ve veri ayrımı](docs/decisions/ADR-001-scientific-governance-and-data-splits.md)

**Durum:** Faz 0, V5.1 geliştirme aşamasında. El yazmasının dili ve çözümü belirsizliğini koruyor. Önceki V5, seçilmiş üç folyodaki 111 satırın 915 kelime konumunda 446 sözlük eşleşmesi üretti. Bunlar aday eşleşmelerdir. Okumalar doğrulanmış değildir. Keşifsel kontrol deneyleri ve sözlük kirlenmesi bağımsız değerlendirme gerektiriyor. WP-0.3 denetim bekliyor.

## Araştırma hatları

- A — ATA alfabesi ve Türk dilleri hipotezlerini kaynaklarına bağlayarak sınama.
- B — Dilden bağımsız işaret, kelime, morfoloji ve dağılım analizi.
- C — Tarihsel dilleri eşit arama bütçeleri ve kontrol metinleriyle karşılaştırma.

## Dizinler

- `src/voynich` Python araştırma paketi (başlangıç iskeleti).
- `data/manifests` temiz kaynak kayıtları, maruziyet denetimi ve veri ayrımı taslağı. Asıl veriler Git dışında.
- `experiments`, `results`, `tests` gelecekteki yeniden üretilebilir çalışmalar.
- `docs/en`, `docs/tr`, `docs/decisions`, `docs/references` çift dilli belgeler ve kararlar.
- `hypotheses`, `notebooks`, `publications` araştırma ürünleri.

## Yerel çalışma ve yeniden üretim

Tam yeniden üretim için özel arşiv gerekir. Tutarlılık testi yalnız depo ile çalışır.

    python -B experiments/exp00_v5_baseline/run.py
    python -B tests/test_v5_baseline.py -v

[WP-0.3](experiments/exp00_v5_baseline/README.md) · [V5.1](docs/tr/phase-0.md)

## Kanıt ve yayın

Her deneyin kaynağını, ayarlarını, kod sürümünü, ölçütlerini, bütün sonuçlarını ve sınırlamalarını saklayacağız. Başarısız deneyler de iki dilde raporlanacak. Geçmiş çıktılar metnin büyük bölümünü kapsadığı için ayrım ileriye dönüktür. Ayrım onaylandıktan sonra V10 doğrulamasına kadar kapalı test verilerine erişilmeyecek. ADR-001'e bakın.

Özgün kod MIT, özgün belgeler ve makaleler CC BY 4.0 lisanslıdır. Üçüncü taraf materyaller hariçtir. CITATION.cff ile proje ve kesin revizyona, ayrıca özgün kaynaklara atıf yapın.
