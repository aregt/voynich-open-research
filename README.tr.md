# Voynich Open Research

Voynich El Yazmasında Türk Dilleri Hipotezinin Hesaplamalı Yöntemlerle Araştırılması

[English](README.md) · [Araştırma ilkeleri ve veri ayrımı](docs/decisions/ADR-001-scientific-governance-and-data-splits.md)

**Durum:** Faz 0, V5.1 geliştirme aşamasında. El yazmasının dili ve çözümü belirsizliğini koruyor. Önceki V5, seçilmiş üç folyodaki 111 satırın 915 kelime konumunda 446 sözlük eşleşmesi üretti. Bunlar aday eşleşmelerdir. Okumalar doğrulanmış değildir. Keşifsel kontrol deneyleri ve sözlük kirlenmesi bağımsız değerlendirme gerektiriyor. WP-0.3 tarihsel referansı yeniden üretecek ve önceki iddiaları denetleyecek.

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

İlk çalışma ortamı Python 3.12 olarak planlandı. Bu başlangıç deposunda V5 çalıştırma girişi henüz yok. Özgün kod ve veriler doğrulanmış özel arşivde korunuyor. Manifestlerde tarihsel göreli yollar ve özetler bulunuyor. Temiz klondan şu anda meta veri incelenebilir. WP-0.3 yeniden üretim komutunu ve referans sonuçlarını ekleyecek. Model, el yazması taraması ve paylaşım izni belirsiz sözlükler burada yoktur. Manifestler kaynakların otomatik indirileceği anlamına gelmez.

## Kanıt ve yayın

Her deneyin kaynağını, ayarlarını, kod sürümünü, ölçütlerini, bütün sonuçlarını ve sınırlamalarını saklayacağız. Başarısız deneyler de iki dilde raporlanacak. Geçmiş çıktılar metnin büyük bölümünü kapsadığı için ayrım ileriye dönüktür. Ayrım onaylandıktan sonra V10 doğrulamasına kadar kapalı test verilerine erişilmeyecek. ADR-001'e bakın.

Özgün kod MIT, özgün belgeler ve makaleler CC BY 4.0 lisanslıdır. Üçüncü taraf materyaller hariçtir. CITATION.cff ile proje ve kesin revizyona, ayrıca özgün kaynaklara atıf yapın.
