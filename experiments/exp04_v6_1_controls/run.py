"""Exp04. Run with CPython 3.12 from research/, private inputs required."""
import argparse
import csv
import json
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp04_v6_1_controls.scoring import Counts, Scorer, reference
from voynich.alphabets.lossless import V5_LEGACY, ARDIC_ORIGINAL
from voynich.evaluation.holdout import HoldoutGuard
from voynich.lexicon.clean_az import ATA, lexicon_sha256
from voynich.lexicon.match import BUDGET, Matcher
from voynich.statistics.corrections import adjust, compare
from voynich.statistics.null_models import (Markov2, NO_WHOLE_WORDS, SEED, Slots,
                                            random_alphabet, stream)
from voynich.transcription.schema import Record, parse

OUT = ROOT / "results/v6_1_controls"
SOURCE = "0a96fbcf38e298689589dd8d4d4ba97d4856c2370a94602b83bb1cfd88dbaaae"
LEXICON = "21ec0f4c1f0d79ee057f42dc54f410fe8e829b4c076a5eaf2ab9ffd9538407a6"
PROTOCOL = "12f81c6e86aab8befab7b9f4f8087848e23b1db4356d4f094167a6690288fcdb"
PROFILES = (V5_LEGACY, ARDIC_ORIGINAL, NO_WHOLE_WORDS)
SPLITS = ("Development", "Validation")
LAYERS = ("P", "L", "U")
CELLS = [(s, l) for s in SPLITS for l in LAYERS]
N = 500


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def load_inputs():
    registration = (ROOT / "hypotheses/H6.1-null-controls.md").read_bytes()
    require(sha256(registration.replace(b"\r\n", b"\n")).hexdigest() == PROTOCOL,
            "Protocol drift")
    guard = HoldoutGuard()
    raw = (ROOT.parent / "archive/legacy-v1-v5/data/voynich_raw.txt").read_bytes()
    require(sha256(raw).hexdigest() == SOURCE, "Source drift")
    rows, excluded = [], 0
    for i, line in enumerate(guard.permitted_lines(raw), 1):
        if line == b"\n":
            excluded += 1
            continue
        r, = parse(line)
        rows.append(Record(SOURCE, i, r.label, r.body, r.ending))
    guard.check(r.page for r in rows)
    require(excluded == 962 and len(guard.holdout_groups) == 11 and not guard.log,
            "Hold-out scope drift")
    scope, cells = {}, {cell: [] for cell in CELLS}
    for split, groups, records in zip(SPLITS, (31, 10), (2838, 686)):
        subset = [r for r in rows if guard.status[r.page] == split]
        require(len(subset) == records and len({guard.groups[r.page] for r in subset}) == groups,
                "Split drift")
        scope[split] = dict(groups=groups, records=records)
        for r in sorted(subset, key=lambda r: (r.page, r.raw_line)):
            cells[split, r.layer].extend(t.text for t in r.tokens())
    require([len(cells[c]) for c in CELLS] == [21481, 299, 2308, 5167, 95, 861],
            "Layer drift")
    lex = ROOT / "data/dictionaries/clean_az_v6.json"
    if lex.exists():
        entries = json.loads(lex.read_text("utf8"))
    else:
        # Rebuild in memory from the private dictionaries alone. No manual additions.
        from experiments.exp03_v6_0_lossless.run import lexicon
        from types import SimpleNamespace
        entries, _ = lexicon(SimpleNamespace(ATA_SPECIFIC_WORDS={}))
    require(len(entries) == 7638 and lexicon_sha256(entries) == LEXICON and
            all(ATA not in e["sources"] for e in entries.values()), "Lexicon drift")
    meta = dict(schema="voynich-controls/1", seed=SEED, n=N, budget=BUDGET,
                protocol_sha256=PROTOCOL, source_sha256=SOURCE, lexicon_sha256=LEXICON,
                keys=len(entries), ata_specific_words=False, profiles={p.id: p.sha256 for p in PROFILES},
                guard=guard.manifest(), holdout_access=guard.log, holdout_records_excluded=excluded,
                scope=scope)
    return cells, tuple(entries), meta


def with_totals(scores):
    for p in PROFILES:
        for s in SPLITS:
            scores[p.id, s, "all"] = Counts.combine(scores[p.id, s, l] for l in LAYERS)
    return scores


def observe(cells, keys):
    matcher = Matcher(keys)
    old = json.loads((ROOT / "results/v6_0_lossless/metrics.json").read_text("utf8"))
    scores = {}
    for p in PROFILES:
        for (s, l), words in cells.items():
            value = reference(words, p, matcher)
            fast = Scorer(p, matcher, set("".join(words)))
            require(value == fast.tally(Counter(words)), "Scorer mismatch")
            if p != NO_WHOLE_WORDS:
                legacy = old["profiles"][p.id]
                require(legacy["sha256"] == p.sha256, "Profile drift")
                v = legacy["groups"][f"{s}/{l}"]
                require(value == Counts(*(v[k] for k in (
                    "tokens", "glyphs", "unmapped_chars", "paths", "searched_paths",
                    "budget_capped_tokens", "tokens_matched", "tokens_root_ge3"))),
                    "Exp03 mismatch")
            scores[p.id, s, l] = value
    return with_totals(scores)


class Simulation:
    def __init__(self, cells, keys):
        self.matcher = Matcher(keys)
        self.alphabet = set(ch for words in cells.values() for word in words for ch in word)
        self.fixed = {p.id: Scorer(p, self.matcher, self.alphabet) for p in PROFILES}
        self.freq = {c: Counter(w) for c, w in cells.items()}
        self.models = {name: {c: cls(w) for c, w in cells.items()}
                       for name, cls in (("B", Slots), ("C", Markov2))}

    def draw(self, control, i):
        scores = {}
        if control == "A":
            for p in PROFILES:
                new = random_alphabet(p, stream(control, i, p.id))
                scorer = Scorer(new, self.matcher, self.alphabet)
                for s, l in CELLS:
                    scores[p.id, s, l] = scorer.tally(self.freq[s, l])
                scorer.token.cache_clear()
                scorer.hit.cache_clear()
        else:
            for (s, l), model in self.models[control].items():
                words = model.sample(stream(control, i, s, l))
                require(tuple(map(len, words)) == model.lengths, "Length drift")
                freq = Counter(words)
                for pid, scorer in self.fixed.items():
                    scores[pid, s, l] = scorer.tally(freq)
        return with_totals(scores)


def init_worker(cells, keys):
    global simulation
    simulation = Simulation(cells, keys)


def simulate(task):
    return simulation.draw(*task)


def ratios(c):
    return dict(ge3_rate=Fraction(c.ge3, c.tokens), ge3_per_path=Fraction(c.ge3, c.searched),
                any_rate=Fraction(c.any_root, c.tokens))


def summarize(observed, runs):
    expected = {(p.id, s, l) for p in PROFILES for s in SPLITS for l in (*LAYERS, "all")}
    require(set(runs) == {(a, i) for a in "ABC" for i in range(1, N+1)}
            and observed.keys() == expected and all(r.keys() == expected for r in runs.values()),
            "Incomplete simulation schedule")
    tests, families = [], defaultdict(list)
    for key, obs in sorted(observed.items()):
        pid, split, layer = key
        for control in "ABC":
            draws = [runs[control, i][key] for i in range(1, N+1)]
            require(all(v[:2] == obs[:2] and 0 <= v.ge3 <= v.any_root <= v.tokens
                        and v.tokens <= v.searched <= min(v.paths, BUDGET*v.tokens)
                        for v in draws), "Count drift")
            if control == "A":
                require(all(v[:6] == obs[:6] for v in draws), "A changed search budget")
            values = [ratios(c) for c in draws]
            for metric, x in ratios(obs).items():
                family = "any" if metric == "any_rate" else "ge3"
                row = dict(profile=pid, split=split, layer=layer, control=control,
                           metric=metric, primary=layer == "all" and family == "ge3",
                           **compare(x, [v[metric] for v in values]))
                families[split, layer, family].append(row)
                tests.append(row)
    for (_, _, kind), rows in families.items():
        require(len(rows) == (9 if kind == "any" else 18), "Incomplete family")
        for r, (q, bonf) in zip(rows, adjust([r["p"] for r in rows])):
            r.update(family_size=len(rows), q=q, bonferroni=bonf,
                     passes=r["difference"] > 0 and max(q, bonf) <= 0.05)
    decision = {}
    for p in PROFILES:
        primary = [r["passes"] for r in tests if r["primary"] and r["profile"] == p.id]
        require(len(primary) == 12, "Incomplete primary tests")
        decision[p.id] = all(primary)
    return tests, decision


def output(folder, meta, observed, runs):
    tests, decision = summarize(observed, runs)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "runs.csv"
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["control", "draw", "profile", "split", "layer", *Counts._fields,
                         "ge3_rate", "ge3_per_path", "any_rate"])
        for task, scores in sorted(runs.items()):
            for key, c in sorted(scores.items()):
                writer.writerow([*task, *key, *c, *map(float, ratios(c).values())])
    doc = dict(meta, runs_sha256=sha256(path.read_bytes()).hexdigest(),
               observed=[dict(profile=p, split=s, layer=l, **c._asdict())
                         for (p, s, l), c in sorted(observed.items())],
               tests=tests, passes_all_primary=decision)
    data = (json.dumps(doc, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    (folder / "summary.json").write_bytes(data)
    print("Exp04", sha256(data).hexdigest(), decision)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    args = parser.parse_args()
    cells, keys, meta = load_inputs()
    observed = observe(cells, keys)
    print("Scope, pins and reference counts verified", flush=True)
    tasks = [(a, i) for a in "ABC" for i in range(1, N+1)]
    runs = {}
    with ProcessPoolExecutor(args.workers, initializer=init_worker, initargs=(cells, keys)) as pool:
        for task, result in zip(tasks, pool.map(simulate, tasks, chunksize=5), strict=True):
            runs[task] = result
            if task[1] == N:
                print(task[0], "complete", flush=True)
    output(args.out, meta, observed, runs)


if __name__ == "__main__":
    main()
