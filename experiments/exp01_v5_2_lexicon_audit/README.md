# Exp01 · Gate 1.1

From the research root / research dizininden

    python -B experiments/exp01_v5_2_lexicon_audit/run.py
    python -B -m unittest discover -s tests -v

## EN

Reference runtime CPython 3.12.10, standard library. Use the trusted private V5.1 archive plus the archived Starling JSON and extractor. All inputs are checked against the manifest. Seven lexical inputs must match their copies under `../resources/dictionaries` byte for byte. The public checkout skips the private integration test if the archive is absent.

The estimand is position coverage after changing the available lexicon. V5.1 verifies the historical output first. Each arm then reuses the archived scanner, caching identical lookups per arm and observing winners before sentence formatting. Clean arms use nonempty placeholders in place of glosses. Family labels have no score bonus. Only ATA receives its original priority. No model selects readings.

The quarantine ledger is keyed by input SHA-256 and 1-based object member or array order, before key normalization. CSV pages supply provenance for the replayed clean file. They are not independent lexical records. The two Dirim exports are processed in V5 order (unparenthesized first), followed by clean. We reject the twin and derived union as entire redundant layers after tracing every member. The first valid normalized form per family survives. Only the Old Turkic field in Starling can support a pre-existing V5 form, even if its Clauson occurrence failed. No reconstructed proto-forms or new search keys enter the experiment. Family membership is reconstructed in memory. Totals count source records, including copies.

Both clean arms repeat the [baseline control protocol](../exp00_v5_baseline/README.md) from the same seed. Pair by experiment and run. A change of winning source with an unchanged stem does not count as a switch. No unseen folios, confirmatory test or redistribution of source entries.

## TR

Referans ortam CPython 3.12.10 ve standart kütüphane. Özel V5.1 arşivi, arşivdeki Starling JSON dosyası ve ayrıştırıcı gerekir. Girdiler manifestoyla, yedi sözlük girdisi ayrıca `../resources/dictionaries` kopyalarıyla bayt düzeyinde karşılaştırılır. Arşiv yoksa yalnız özel yeniden üretim testi atlanır.

Ölçüt, sözlük değiştiğinde eşleşen konum sayısıdır. V5.1 tarihsel çıktıyı doğrular. Her koşul arşivdeki tarayıcıyı çalıştırır. Aynı sözlük sorguları koşul içinde önbelleğe alınır. Kazananlar cümle biçimlendirmesinden önce gözlenir. Temiz koşullarda tanımların yerine boş olmayan sabit metin konur. Kaynak aileleri puan kazandırmaz. Yalnız ATA özgün önceliğini korur. Okuma seçiminde dil modeli kullanılmaz.

Karantina kayıtları girdi SHA-256 özeti ve normalleştirme öncesi 1 tabanlı nesne üyesi veya dizi sırasıyla bulunur. CSV sayfaları clean dosyasının kökenini gösterir. Ayrı madde olarak sayılmaz. Önce parantezsiz Dirim dökümü, sonra diğer döküm ve clean işlenir. Kopya ve birleşim katmanları her kayıt izlendikten sonra topluca ayrılır. Her ailede ilk geçerli normalleştirilmiş biçim tutulur. Clauson kaydı reddedilse bile Starling’in yalnız Old Turkic alanı aynı V5 biçimini destekleyebilir. Proto-dil biçimleri ve yeni anahtarlar eklenmez. Aile üyelikleri bellekte oluşturulur. Toplamlara kopyalar dahildir.

İki temiz koşul [baz çizgisi kontrol protokolünü](../exp00_v5_baseline/README.md) aynı tohumdan başlatır. Deney ve koşu numarasıyla eşleştirilir. Kök aynı kalırken kaynak değişirse kök değişimi sayılmaz. Yeni folyo veya doğrulayıcı sınama yoktur. Kaynak maddeleri dağıtılmaz.
