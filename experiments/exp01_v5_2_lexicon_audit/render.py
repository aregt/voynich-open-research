"""Paired reports generated exclusively from published metrics and counts."""
import json
from voynich.lexicon.audit import CLAUSON, STAR


def render(project, root):
    doc = json.loads((root/"metrics.json").read_text("utf8"))
    q = json.loads((root/"quarantine_summary.json").read_text("utf8"))
    scenarios = doc["scenarios"]
    sources = q["sources"]
    counts = sources["old_turkic_clean.json"]["reason_counts"]
    layers = q["independent_layers"]
    winners = scenarios["S3"]["winner_origins"]
    both = CLAUSON + "+" + STAR
    for lang in ("tr", "en"):
        def t(tr, en):
            return tr if lang == "tr" else en

        def num(n):
            return str(n).replace(".", ",") if lang == "tr" else str(n)

        def table(header, rows):
            return "\n".join(["|"+header+"|", "|"+"---|"*(header.count("|")+1),
                              *("|"+"|".join(map(str, row))+"|" for row in rows)])

        rows, tests = [], []
        for name, s in scenarios.items():
            delta = s.get("transition", {})
            rows.append([name, s["keys"], s["matches"], num(round(100*s["matches"]/doc["tokens"], 2)),
                         delta.get("lost", "–"), delta.get("switched", "–"), delta.get("gained", "–"),
                         s["manual_winners"], s["dropped_alpha_matches"], s["fuzzy_winners"]])
            for mode, c in s.get("controls", {}).items():
                tests.append([name, mode, c["n"], c["min"], num(c["median"]), c["max"],
                              c["at_least_observed"], num(format(c["p_corrected"], ".8f"))])
        change = scenarios["S1"]["transition"]
        n = scenarios["S0"]["do_matches"]
        lost = change["lost"]
        switch = change["switched"]
        overlap = q["manual_overlap"]
        pages = q["csv_pages"]
        replay = q["csv_replayed"]
        shared = q["dirim_shared_raw_keys"]
        fragments = counts["regex_prefix_loss"]
        infinitives = counts["english_infinitive"]
        tail = scenarios["S3"]["matches"]
        lines = [
            t("# V5.2 · Sözlük denetimi", "# V5.2 · Lexicon audit"),
            t(f"**Keşifsel bulgu.** DO seçilen {n} konumdan {lost} eşleşme düştü, {switch} konum başka köke geçti. ATA katmanı kapatılınca {tail} eşleşme kaldı. Bu durumda iki kontrol de %5 düzeyinde anlamlı değil.",
              f"**Exploratory finding.** Of {n} DO winners, {lost} lost coverage and {switch} switched stems. With the manual ATA layer disabled, {tail} matches remained. Neither control was significant at 5% in that condition."),
            t(f"22v, 75v ve 108r üzerinde {doc['lines']} satır, {doc['tokens']} konum. S0 arşiv V5, S1 yalnız DO hariç, S2 sıkı filtre ve ATA, S3 aynı filtreyle yalnız bağımsız kaynaklar. Transkripsiyon, alfabe ve morfoloji sabit. Önceki aşamaya göre kayıp, eşleşen kök değişimi ve kazanım ayrı sayıldı.",
              f"{doc['lines']} lines and {doc['tokens']} positions on 22v, 75v and 108r. S0 archived V5, S1 excludes only DO, S2 strict filter plus ATA, S3 same filter with independent sources only. Transcription, alphabet and morphology fixed. Losses, stem switches and gains compare adjacent stages."),
            table(t("Koşul|Anahtar|Eşleşme|%|Kayıp|Kök değişti|Yeni|ATA|Atım|Yaklaşık",
                    "Arm|Keys|Hits|%|Lost|Switched|New|ATA|Drop|Fuzzy"), rows),
            t("Atım sütunu, bildirim yapılmadan atılan alfabetik karakterler içeren eşleşmiş konumları sayar. V5 önce ATA’ya 20, diğer sözlük adaylarına 10 puan verir. Ek 3 puan getirir. Eşitlikte ilk aday kalır. Yaklaşık arama açık. ATA kapatıldığında bağımsız kaydı da olan biçimler sözlükte kalır.",
              "Drop counts matched positions with alphabetic characters discarded without notice. V5 awards 20 points for ATA and 10 for other lexical candidates, plus 3 for a suffix. First candidate wins ties. Fuzzy lookup enabled. Disabling ATA preserves independently supported forms."),
            t("## Kaynak zinciri ve karantina", "## Provenance and quarantine"),
            t(f"CSV’deki {pages} sayfadan {replay} anahtar ve tanım birebir üretildi. İlk tanımı sağlayan satır esas alındı. {infinitives} İngilizce mastar kalıbı (DO dahil) ve {fragments} ön eki kesilmiş kayıt ayrıldı. Ön bölüm, bölünmüş parçalar, kayıplı normalleştirme ve belirsiz düz metin dışlandı. Yalnız anahtarı tam koruyan, sonunda iki nokta veya tire bulunan biçimler geçti.",
              f"Replayed {replay} keys and glosses exactly from {pages} CSV pages. The first definition-bearing line determined provenance. Isolated {infinitives} English infinitive patterns including DO and {fragments} prefix truncations. Excluded front matter, fragments, lossy normalization and ambiguous prose. Only intact keys marked by a final colon or hyphen passed."),
            t(f"Gülşen Dirim’in Clauson A/E/É aktarımının iki dökümü {shared} ham anahtarı paylaşıyor. İlk dosya öncelikli. Yalnız beklenen baş harf, harf dizisi, düzenli uzunluk işareti ve isteğe bağlı sıra öneki kabul edildi. v2 bayt kopyası, merged türetilmiş birleşim. Starling’de yalnız tek biçimli Old Turkic alanı kabul edildi. V5 dışı anahtar eklenmedi.",
              f"The two exports of Gülşen Dirim’s Clauson A/E/É adaptation share {shared} raw keys. First export takes priority. Required expected initial and letters, allowing structured length marks and an optional sense prefix. v2 is a byte copy and merged a derived union. Starling required a single Old Turkic form. No key outside V5 was added."),
            table(t("Kaynak|Kayıt|Kabul|Karantina", "Source|Records|Accepted|Quarantine"),
                  [[k,v["total"],v["accepted"],v["total"]-v["accepted"]] for k,v in sources.items()]),
            t(f"S3’te yalnız Clauson, yalnız Starling ve ortak kayıtlar sırasıyla {layers[CLAUSON]}, {layers[STAR]}, {layers[both]} anahtar ve {winners[CLAUSON]}, {winners[STAR]}, {winners[both]} eşleşme verdi. ATA ile örtüşen anahtar sayısı {overlap}. Karantina anahtarı dosya özeti ve 1’den başlayan JSON kayıt sırasıdır. Her redde tek öncelikli neden verildi.",
              f"S3 Clauson-only, Starling-only and shared forms account for {layers[CLAUSON]}, {layers[STAR]}, {layers[both]} keys and {winners[CLAUSON]}, {winners[STAR]}, {winners[both]} hits respectively. ATA overlaps {overlap} keys. Quarantine keys combine file digest and one-based JSON record order. One primary reason per rejection."),
            t("## Eşli kontroller", "## Paired controls"),
            t(f"Her koşulda aynı tohum ({doc['seed']}) ve V5.1 sırası kullanıldı. A aynı sayıda ses seçeneği olan işaretleri değiştirir. B tanınan her farklı dizinin iç sırasını karıştırır. Tekrarlar ağırlıklarını korur. Tam kök kapsamı gözlemle eşit. Tek yönlü p = (≥ gözlem + 1) / (koşu + 1). Çoklu sınama düzeltmesi yok.",
              f"Each arm uses seed {doc['seed']} and V5.1 draw order. A permutes signs of equal sound multiplicity. B shuffles within each distinct projected sequence. Repetition weights preserved. Exact stem coverage equals observation. Upper-tail p = (≥ observed + 1) / (runs + 1). No multiplicity correction."),
            table(t("Koşul|Deney|Koşu|Min|Ortanca|Maks|≥ gözlem|p", "Arm|Test|Runs|Min|Median|Max|≥ observed|p"), tests),
            t("S2’de yalnız B %5 eşiğini geçti. S3’te bu sonuç korunmadı. Filtre geçerli sözcükleri de eleyebilir ve homografları ayıramaz. Kaynak bağımsızlığı ATA listesine göredir. Alfabe hâlâ ATA’ya dayanır. Önceden görülmüş üç folyoda azalan kapsam, hatalı çeviri sayısını veya el yazmasının dilini göstermez.",
              "Only B crossed 5% in S2. This did not persist in S3. Filtering can discard genuine words and cannot resolve homographs. Independence is relative to the ATA list. The alphabet still relies on ATA. Coverage loss on three previously seen folios identifies neither translation errors nor manuscript language."),
            "[JSON](../../results/v5_2_lexicon/metrics.json) · [CSV](../../results/v5_2_lexicon/runs.csv) · [Quarantine](../../results/v5_2_lexicon/quarantine_summary.json)"
        ]
        path = project/f"docs/{lang}/v5-2-lexicon-audit.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n\n".join(lines)+"\n", "utf8", newline="\n")
