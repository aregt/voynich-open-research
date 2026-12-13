# Keşifsel Bulgu / Exploratory finding

Min, median, max, count ≥ observed / En az, ortanca, en çok, gözleme eşit veya yüksek sayı

|Test|Historical / Önceki|Current / Yeni|Status|
|---|---|---|---|
|A|[128, 305.5, 553, 35]|[128, 305.5, 553, 35]|Match|
|B|[224, 300, 400, 0]|[224, 300.0, 400, 0]|Match|

|Experiment|Runs|Min|Median|Max|≥ observed|Corrected p|Reference|
|---|---:|---:|---:|---:|---:|---:|---|
|A|500|128|305.5|553|35|0.07185629|Match|
|B|500|224|300.0|400|0|0.00199601|Match|

Only historical aggregates exist. / Eski koşuların yalnız özetleri mevcut.
