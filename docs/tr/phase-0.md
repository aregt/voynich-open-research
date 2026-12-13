# Faz 0 · V5.1 kapanış raporu

WP-0.3 teknik çıktısı. PM ve bağımsız denetçi onayı bekleniyor. Sürüm etiketi yok.

## Ne ölçtük?

WP-0.1 kaynakları ve eski iddiaları kayda aldı. WP-0.2 model dışı 89 dosyanın geri yüklemesini doğruladı. WP-0.3 yalnız 22v, 75v ve 108r üzerinde değişmemiş V5'i çalıştırdı. UTF-8 metin satır sonları normalleştirilince arşivle eşleşti.

Satır / kelime konumu / eşleşme / harf kayıplı eşleşme — **111 / 915 / 446 / 358**. Kapsam 446/915 (%48,74). Harf kaybı 358/446 (%80,3). DO payı 63/446 (%14,1). V4 arşivine göre tek ek konum 108r.37 · raw_line 3897 · #10 (AŞU).

## Keşifsel Bulgu

A, aynı sayıda ses alternatifi taşıyan işaretlerin eşlemelerini değiştirir. B, tanınan her farklı diziyi kendi içinde karıştırır. İkisi de tekrar sayılarını korur ve tam kök eşleşmesini sayar. Gözlem 446. Tohum 20261213. Tek yönlü Monte Carlo hesabı (en az gözlem kadar yüksek skor sayısı + 1) / (koşu sayısı + 1).

|Deney|Koşu|En az|Ortanca|En çok|≥ gözlem|Düzeltilmiş p|Referans|
|---|---:|---:|---:|---:|---:|---:|---|
|A|500|128|305,5|553|35|0,07185629|Aynı|
|B|500|224|300,0|400|0|0,00199601|Aynı|

## Sınırlamalar ve olumsuz sonuçlar

A, %5 eşiğini geçmedi. B'de gözlemi yakalayan koşu çıkmadı. Bu sonuç işaret sırasına duyarlılığı gösterir. Karşılaştırmalı dil testi yapılmadı. Üç folyo önceden görülmüş, kontroller keşifseldir. Oranlar çeviri doğruluğu ölçmez. Eski koşuların yalnız özetleri mevcut. Sözlük kusurları ve harf kaybı bilerek korundu. %92 uyum ve SOV sonucu doğrulanamadı.

V5.2 ve V5.3 için workspace/deep_research/DR-001-green-sources-and-voynich-transcriptions.md mevcut. Doğrulanmamış bu belge analize alınmadı.

[JSON](../../results/v5_1_baseline/baseline.json) · [CSV](../../results/v5_1_baseline/runs.csv) · [Audit](v5-1-claim-audit.md)
