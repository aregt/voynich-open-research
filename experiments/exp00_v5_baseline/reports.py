"""Render the same measurements in both languages without reading source texts."""


def render(root, data):
    b = data["baseline"]
    n, m = b["tokens"], b["matches"]
    loss, do = b["dropped_alpha_matches"], b["do_matches"]
    gain = b["gains"][0]
    v4 = b["v4_matches"]
    exp = data["experiments"]
    ref = "DR-001"

    def save(path, text):
        (root / path).write_text(text.strip() + "\n", encoding="utf8", newline="\n")

    for lang in ("tr", "en"):
        tr = lang == "tr"

        def t(turkish, english):
            return turkish if tr else english

        def number(value):
            return str(value).replace(".", ",") if tr else str(value)

        def pct(x, total, places=1):
            value = number(f"{100*x/total:.{places}f}")
            return "%" + value if tr else value + "%"

        ok = t("Doğrulandı", "Verified")
        partial = t("Kısmen", "Partial")
        bad = t("Hatalı veya Kaynaksız", "Incorrect or unsupported")
        unknown = t("Doğrulanmadı", "Unverified")
        rate = f"{m}/{n} ({pct(m,n,2)})"
        drop = f"{loss}/{m} ({pct(loss,m)})"
        do_rate = f"{do}/{m} ({pct(do,m)})"
        location = f"{gain['label']} · raw_line {gain['raw_line']} · #{gain['ordinal']}"
        metrics = f"{b['lines']} / {n} / {m} / {loss}"
        audit = [
            ("V5 " + rate, ok, t("Sözlük eşleşme oranı. Çeviri doğruluğunu ölçmüyor.",
                                  "Dictionary coverage. Translation accuracy is unmeasured."), "baseline.matches / tokens"),
            (t("Sessiz harf kaybı ", "Silent alphabetic loss ") + drop, ok,
             t("Eşleşen ham kelimede en az bir alfabetik karakter tabloda yok. Sayı işaret adedi değildir.",
               "At least one alphabetic character is absent from the mapping in each affected hit. Counts positions, not glyphs."),
             "ata_turkic_engine.py · transcribe / str.isalpha"),
            ("DO " + do_rate, partial,
             t("Seçim sayısı kesin. İngilizce to do, et- açıklamasında. Hatalı ayrıştırma güçlü olasılık. Silme etkisi ölçülmedi.",
               "Count verified. English to do occurs under et-. Extraction error is likely. Removal effect unmeasured."),
             "clauson_edt.csv 11770–11774 · old_turkic_merged.json 606"),
            ("330933 · TDK / Kaşgarlı", bad,
             t("Kapak Gülşen Dirim’in Clauson A/E/É tezine ait. İki türevin üretim geçmişi eksik. Bağımsız TDK kaynağı sayılamaz.",
               "Title page identifies Gülşen Dirim’s Clauson A/E/É thesis. Lineage of the two derivatives is incomplete. No independent TDK evidence."),
             "voynich_v5_comparison.html 30 · 330933.txt 17–25 · src/ata_dictionary_v5.py 76–78"),
            (f"V4 {v4} → V5 {m} (+{m-v4}) · {gain['stem']}", ok,
             t("Arşiv V4 ile konumsal karşılaştırma. Kayıp yok. Okumanın doğruluğu belirsiz.",
               "Position comparison to archived V4. No lost coverage. Reading unverified."), location),
            ("old_turkic_clean.json = old_turkic_clean_v2.json", ok,
             t("SHA-256 aynı. Bağımsız kaynak sayılmaz.", "Identical SHA-256. One source of evidence."),
             "baseline.json · input_sha256"),
            ("108r.58", bad, t("Ham metinde yok. Son numaralı satır 108r.50. Örnek kodda sabit.",
                               "Absent from this transcription. Last numbered line 108r.50. Hard-coded example."),
             "Voynich_Faz1_Raporu.html 237 · generate_html_report_v4.py 23–26 · WP-0.1"),
            ("75v.9 · " + t("Kanal suyu", "Channel water"), bad,
             t("Rapor üreticisinde sabit. Arşiv V4 satırının çıktısıyla uyuşmuyor.",
               "Hard-coded in report generator. The archived V4 output differs."),
             "generate_html_report_v4.py 9–13 · voynich_specific_translation.txt 138–140"),
            (t("%92 morfolojik uyum", "92% morphological agreement"), unknown,
             t("Payda, etiketli referans ve değerlendirme hesabı yok.",
               "No documented denominator, gold annotations or evaluation calculation."),
             "Voynich_Faz1_Raporu.html 155–156"),
            (t("Baskın SOV dizilimi", "Dominant SOV order"), unknown,
             t("Biçimleyici anlamları sırayla birleştiriyor. Özne, nesne ve yüklem dağılımı ölçülmemiş.",
               "Formatter joins glosses in order. No measured subject, object or verb distribution."),
             "Voynich_Faz1_Raporu.html 159–160, 195 · scan_full_manuscript.py 16–48"),
        ]
        header = t("# V5.1 · Geçmiş iddia denetimi", "# V5.1 · Historical claim audit")
        header += "\n\n" + t("Satırlar özel arşivde 1 tabanlıdır. Sayımlar", "Private archive lines are one-based. Counts") + " · [baseline.json](../../results/v5_1_baseline/baseline.json)\n\n"
        header += t("|İddia|Durum|Değerlendirme|Kanıt|", "|Claim|Status|Assessment|Evidence|")
        save(f"docs/{lang}/v5-1-claim-audit.md", header + "\n|---|---|---|---|\n" +
             "\n".join("|" + "|".join(row) + "|" for row in audit))
        table = t("|Deney|Koşu|En az|Ortanca|En çok|≥ gözlem|Düzeltilmiş p|Referans|",
                  "|Experiment|Runs|Min|Median|Max|≥ observed|Corrected p|Reference|")
        table += "\n|---|---:|---:|---:|---:|---:|---:|---|"
        comparison = []
        for key, x in exp.items():
            values = [x[k] for k in ("n","min","median","max","at_least_observed")]
            status = t("Aynı", "Match") if x["reference_equal"] else t("Fark", "Mismatch")
            table += "\n|" + key + "|" + "|".join(map(number, values)) + "|" + number(f"{x['p_corrected']:.8f}") + "|" + status + "|"
            comparison.append(f"|{key}|{list(x['reference'].values())}|{values[1:]}|{status}|")
        title = t("# Faz 0 · V5.1 kapanış raporu", "# Phase 0 · V5.1 closing report")
        phase = t(f"""WP-0.3 teknik çıktısı. PM ve bağımsız denetçi onayı bekleniyor. Sürüm etiketi yok.

## Ne ölçtük?

WP-0.1 kaynakları ve eski iddiaları kayda aldı. WP-0.2 model dışı 89 dosyanın geri yüklemesini doğruladı. WP-0.3 yalnız 22v, 75v ve 108r üzerinde değişmemiş V5'i çalıştırdı. UTF-8 metin satır sonları normalleştirilince arşivle eşleşti.

Satır / kelime konumu / eşleşme / harf kayıplı eşleşme — **{metrics}**. Kapsam {rate}. Harf kaybı {drop}. DO payı {do_rate}. V4 arşivine göre tek ek konum {location} ({gain['stem']}).

## Keşifsel Bulgu

A, aynı sayıda ses alternatifi taşıyan işaretlerin eşlemelerini değiştirir. B, tanınan her farklı diziyi kendi içinde karıştırır. İkisi de tekrar sayılarını korur ve tam kök eşleşmesini sayar. Gözlem {m}. Tohum {data['seed']}. Tek yönlü Monte Carlo hesabı (en az gözlem kadar yüksek skor sayısı + 1) / (koşu sayısı + 1).

{table}

## Sınırlamalar ve olumsuz sonuçlar

A, %5 eşiğini geçmedi. B'de gözlemi yakalayan koşu çıkmadı. Bu sonuç işaret sırasına duyarlılığı gösterir. Karşılaştırmalı dil testi yapılmadı. Üç folyo önceden görülmüş, kontroller keşifseldir. Oranlar çeviri doğruluğu ölçmez. Eski koşuların yalnız özetleri mevcut. Sözlük kusurları ve harf kaybı bilerek korundu. %92 uyum ve SOV sonucu doğrulanamadı.

V5.2 ve V5.3 için yerel {ref} derin araştırma belgesi (dağıtılmaz) mevcut. Doğrulanmamış bu belge analize alınmadı.""",
                  f"""WP-0.3 technical output. PM and independent review pending. No release tag.

## What was measured?

WP-0.1 inventoried sources and prior claims. WP-0.2 verified restoration of 89 non-model files. WP-0.3 ran unchanged V5 only on 22v, 75v and 108r. UTF-8 text matched the archive after newline normalization.

Lines / token positions / matches / matches with alphabetic loss — **{metrics}**. Coverage {rate}. Alphabetic loss {drop}. DO share {do_rate}. The sole gain over archived V4 was {location} ({gain['stem']}).

## Exploratory finding

A permutes mappings within equal sound-option counts. B shuffles within each distinct projected sequence. Both retain multiplicities and count exact stem hits. Observed {m}. Seed {data['seed']}. One-sided Monte Carlo correction (number of scores at least as high as observed + 1) / (runs + 1).

{table}

## Limitations and negative results

A did not meet the 5% threshold. No B run reached the observation. This indicates sensitivity to sign order. No comparative language test was performed. All three folios were previously seen and controls are exploratory. Rates do not measure translation accuracy. Only summaries survive from the historical runs. Dictionary defects and alphabetic loss were deliberately retained. Neither 92% agreement nor SOV dominance was verified.

The local deep-research document {ref} (not distributed) exists for V5.2 and V5.3. This unverified document was excluded from analysis.""")
        save(f"docs/{lang}/phase-0.md", title + "\n\n" + phase +
             "\n\n[JSON](../../results/v5_1_baseline/baseline.json) · [CSV](../../results/v5_1_baseline/runs.csv) · [Audit](v5-1-claim-audit.md)")
        if not tr:
            save("results/v5_1_baseline/comparison.md",
                 "# Keşifsel Bulgu / Exploratory finding\n\nMin, median, max, count ≥ observed / En az, ortanca, en çok, gözleme eşit veya yüksek sayı\n\n"
                 "|Test|Historical / Önceki|Current / Yeni|Status|\n|---|---|---|---|\n" +
                 "\n".join(comparison) + "\n\n" + table +
                 "\n\nOnly historical aggregates exist. / Eski koşuların yalnız özetleri mevcut.")
