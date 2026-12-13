# WP-0.3 · V5 baseline / V5 baz çizgisi

From the research repository root / research kök dizininden

    python -B experiments/exp00_v5_baseline/run.py

Quick consistency test without private files / Özel dosyasız hızlı tutarlılık testi

    python -B tests/test_v5_baseline.py -v

## EN

Reference runtime is CPython 3.12.10, Windows AMD64, standard library only. The private sibling directory ../archive/legacy-v1-v5 must contain the 19 inputs identified by relative path and SHA-256 in results/v5_1_baseline/baseline.json. Use only a trusted local archive. The script checks hashes against data/manifests/manifest.sha256 before importing the historical modules. A public checkout alone can run the quick test. Environment metadata is included in JSON, so a different runtime can change file bytes.

The original scanner is used with redirected file paths and an observation hook that delegates unchanged to its sentence formatter. Transient output goes under results and is removed automatically. All three selected folios must match the historical UTF-8 output with normalized newlines. V4 coverage is read from its archived output. No V4 rerun is implied.

The separate historical controls use exact normalized dictionary lookup on candidate stems, including the ATA list. Full V5 retains its original fuzzy lookup and scoring. Exact coverage is checked against the observed total before controls. Words are projected onto recognized signs. A Counter preserves first occurrence of 272 projected sequences and their frequencies, including the empty sequence. One random.Random(20261213) stream runs A then B. Each trial samples without replacement in mapping insertion order within groups of 1, 2, 3 sound options. A applies this substitution. B discards those draws for historical stream compatibility, then samples each projected sequence without replacement once per type, weighting all occurrences equally. The score counts positions admitting any exact stem hit. Ties count toward the upper tail. Summary statistics are per experiment. The corrected p is (exceedances + 1) / 501.

Both findings are exploratory. The old run-level vectors were unavailable. The comparison checks only historical extrema, medians and exceedance counts. The new full score vectors are saved in both JSON and CSV. The two reports per language and comparison.md are rendered from the saved JSON. Reproduction rewrites these generated files. Historical claim classifications reflect a manual source audit.

## TR

Referans ortamı Windows AMD64 üzerinde CPython 3.12.10 ve standart kütüphanedir. Özel ../archive/legacy-v1-v5 dizininde baseline.json içinde listelenen 19 kaynak bulunmalı. Yalnız güvenilir arşivi kullanın. Özetler kod yüklenmeden denetlenir. Açık depo tek başına hızlı testi çalıştırabilir. Ortam bilgisi JSON'a girdiği için farklı ortamlarda dosya özeti değişebilir.

V5 tarayıcısında yollar yönlendirilir. Gözlem işlevi özgün cümle kurucusunu çağırır. Geçici tarama dosyası silinir. Seçili üç folyonun çıktısı satır sonları normalleştirilerek karşılaştırılır. V4 kapsamı arşivden okunur.

V5 özgün yaklaşık aramayı ve puanlamayı korur. Kontroller ATA listesi dahil tam kök eşleşmesi kullanır. Tanınan işaretlerden oluşan 272 farklı dizi ilk görülme sırasıyla ve tekrar sayılarıyla korunur. Boş dizi dahildir. Tek üreteç 20261213 tohumu ile önce A sonra B için çalışır. Her koşuda 1, 2 ve 3 ses seçeneği olan işaretler tablo sırasıyla kendi gruplarında karıştırılır. A bu eşlemeyi uygular. B aynı rastgele sayı akışını korumak için bu çekilişleri yapıp sonucu atar. Sonra her farklı diziyi bir kez karıştırır ve tüm tekrarları aynı sonuçla sayar. En az bir tam eşleşme bulunan konumlar skoru oluşturur. Eşitlikler üst kuyruğa dahildir.

İki deney de keşifseldir. Eski koşuların yalnız en düşük, ortanca, en yüksek ve eşik sayıları biliniyor. Yeni 1.000 skor JSON ve CSV dosyalarına yazılır. İki dilde raporlar ve karşılaştırma tablosu her çalıştırmada kayıtlı JSON'dan üretilir. İddia sınıfları elle yapılan kaynak incelemesine dayanır.
