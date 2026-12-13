"""Reproduce WP-0.3 with the unmodified, private legacy archive."""
import contextlib
import csv
import hashlib
import io
import json
import platform
import random
import re
import statistics
import sys
from collections import Counter
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from voynich.evaluation.holdout import HoldoutGuard

ARCHIVE = ROOT.parent / "archive/legacy-v1-v5"
OUT = ROOT / "results/v5_1_baseline"
SEED = 20261213
REF = {"A": [128, 305.5, 553, 35], "B": [224, 300, 400, 0]}
FIELDS = ["min", "median", "max", "at_least_observed"]
RAW = "data/voynich_raw.txt"
D = "data/EtymologicalDictionary/"
SPEC = "outputs/voynich_specific_translation"
INPUTS = [
    "src/scan_v5.py", "ata_turkic_engine.py", "ata_morphology.py",
    "src/ata_dictionary_v5.py", RAW, "data/330933_entries.json",
    "data/330933 (1)_entries.json", "data/old_turkic_merged.json",
    SPEC + ".txt", SPEC + "_v5.txt", D + "clauson_edt.csv",
    D + "old_turkic_clean.json", D + "old_turkic_clean_v2.json",
    "data/330933.txt", "generate_html_report_v4.py", "scan_full_manuscript.py",
    "Voynich_Faz1_Raporu.html", "voynich_raporu_v4.html", "voynich_v5_comparison.html",
]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(name):
    return (ARCHIVE / name).read_text(encoding="utf8")


def inputs():
    lines = (ROOT / "data/manifests/manifest.sha256").read_text("utf8").splitlines()
    hashes = {s[66:]: s[:64] for s in lines}
    for name in INPUTS:
        path = ARCHIVE / name
        require(path.is_file(), f"Missing private input: {name}")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == hashes[name], name)
    return {name: hashes[name] for name in INPUTS}


@contextlib.contextmanager
def development_input():
    """Restrict legacy readlines() to the three Development pages after ADR-001."""
    guard = HoldoutGuard()
    pages = guard.check(["22v", "75v", "108r"])
    require(all(guard.status[p] == "Development" for p in pages), "Legacy scope")
    raw = (ARCHIVE / RAW).read_bytes()
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "development.txt"
        source.write_bytes(b"".join(guard.permitted_lines(raw, pages)))
        yield source


def scan():
    sys.path[:0] = [str(ARCHIVE), str(ARCHIVE / "src")]
    import scan_v5 as v
    import ata_dictionary_v5 as d

    for name in ("scan_v5", "ata_dictionary_v5", "ata_morphology", "ata_turkic_engine"):
        require(Path(sys.modules[name].__file__).resolve().is_relative_to(ARCHIVE), name)
    rows = []
    original = v.construct_sentence_hypothesis

    def observe(items):
        rows.extend(items)
        return original(items)

    # Only change I/O destinations and observe the unchanged sentence formatter.
    v.construct_sentence_hypothesis = observe
    with TemporaryDirectory(dir=OUT) as tmp, development_input() as source:
        v.INPUT_FILE = str(source)
        lines = source.read_text("utf8").splitlines()
        v.OUTPUT_FILE = str(Path(tmp) / "scan.txt")
        with contextlib.redirect_stdout(io.StringIO()):
            v.scan_v5()
        actual = Path(v.OUTPUT_FILE).read_text("utf8")
    require(actual == read(SPEC + "_v5.txt"), "Archived V5 text differs")
    selected = []
    positions = []
    for line_no, line in enumerate(lines, 1):
        match = re.match(r"<(22v|75v|108r)\.([^>]+)>", line)
        if match:
            selected.append(match[0][1:-1])
            body = re.sub(r"<.*?>", "", line).strip()
            for n, word in enumerate(re.split(r"[.\s]+", body), 1):
                if word:
                    positions.append((selected[-1], line_no, n, word))
    words = [p[-1] for p in positions]
    require([r.get("original", r["stem"]) for r in rows] == words, "Token alignment")
    hits = [r for r in rows if "source" in r]
    engine = v.ATATurkicEngine()
    lost = sum(any(c.isalpha() and c not in engine.mapping for c in r["original"])
               for r in hits)
    before = read(SPEC + ".txt")
    require(re.findall(r"--- FOLIO (.*?) ---", before) ==
            [x.split(".")[0] for x in selected], "V4 page alignment")
    old = [s for line in before.splitlines() if line.startswith("KEL")
           for s in line.split(": ", 1)[1].split(" | ")]
    require(len(old) == len(words), "V4 width")
    gains = []
    for pos, prior, row in zip(positions, old, rows):
        if prior.startswith("["):
            require(prior == "[" + pos[-1] + "]", "V4 raw mismatch")
            if "source" in row:
                gains.append(dict(label=pos[0], raw_line=pos[1], ordinal=pos[2],
                                  stem=row["stem"].upper()))
        else:
            require("source" in row, "V4 coverage lost")
    metrics = dict(lines=len(selected), tokens=len(words), matches=len(hits),
                   dropped_alpha_matches=lost, do_matches=sum(r["stem"] == "do" for r in hits),
                   v4_matches=sum(not s.startswith("[") for s in old), gains=gains,
                   archived_text_equal=True)
    require([metrics[k] for k in ("lines", "tokens", "matches", "dropped_alpha_matches",
                                 "do_matches", "v4_matches")] == [111,915,446,358,63,445], metrics)
    require(len(gains) == 1 and gains[0]["stem"] == "AŞU", gains)
    return metrics, words, engine, v.ATAMorphology(), d


def controls(words, engine, morph, d, observed):
    dictionary = d.ATADictionaryV5()
    mapping = engine.mapping
    counts = Counter("".join(c for c in w if c in mapping) for w in words)

    @cache
    def hit(w):
        return any(dictionary.lookup(morph.analyze(t)[0], fuzzy=False)[0]
                   for t in engine.transcribe(w))

    require(sum(n * hit(w) for w, n in counts.items()) == observed, "Exact control base")
    rng = random.Random(SEED)
    all_runs = []
    summary = {}
    for mode in ("A", "B"):
        scores = []
        for run in range(1, 501):
            table = {}
            # Historical B consumes and discards these draws too.
            for size in (1, 2, 3):
                group = [k for k, values in mapping.items() if len(values) == size]
                table.update(zip(group, rng.sample(group, len(group))))
            score = 0
            for w, n in counts.items():
                seq = [table[c] for c in w] if mode == "A" else rng.sample(w, len(w))
                score += n * hit("".join(seq))
            scores.append(score)
            all_runs.append(dict(experiment=mode, run=run, score=score))
        exceed = sum(s >= observed for s in scores)
        measures = [min(scores), statistics.median(scores), max(scores), exceed]
        summary[mode] = dict(zip(FIELDS, measures))
        summary[mode].update(n=len(scores), mean=statistics.mean(scores),
                             p_corrected=(exceed + 1) / (len(scores) + 1),
                             reference=dict(zip(FIELDS, REF[mode])),
                             reference_equal=measures == REF[mode])
    return all_runs, summary, len(counts)


def main():
    checked = inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    metrics, words, engine, morph, d = scan()
    require(checked[D+"old_turkic_clean.json"] == checked[D+"old_turkic_clean_v2.json"],
            "Dictionary copies differ")
    require("GÜLŞEN DİRİM" in read("data/330933.txt")[:1000], "Thesis")
    require(read(D+"clauson_edt.csv").splitlines()[11771].strip() == "to do", "DO trace")
    runs, stats, types = controls(words, engine, morph, d, metrics["matches"])
    doc = dict(schema=1, classification="Keşifsel Bulgu / Exploratory finding",
               environment=dict(implementation=platform.python_implementation(),
                                python=platform.python_version(), system=platform.system(),
                                machine=platform.machine(), dependencies="stdlib only"),
               seed=SEED, input_sha256=checked, baseline=metrics, projected_types=types,
               experiments=stats, runs=runs)
    target = OUT/"baseline.json"
    target.write_text(json.dumps(doc, ensure_ascii=False, indent=2)+"\n", "utf8", newline="\n")
    with (OUT/"runs.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=["experiment","run","score"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(runs)
    print(json.dumps([metrics, stats]))
    from reports import render
    render(ROOT, json.loads(target.read_text("utf8")))


if __name__ == "__main__":
    main()
