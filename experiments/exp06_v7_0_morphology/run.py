"""Exp06. Python 3.12, numpy 2.2.6, scipy 1.16.2. See H7.0 for the protocol."""
import argparse
import csv
import hashlib
import json
import secrets
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from experiments.exp03_v6_0_lossless import run as exp03
from scripts import fetch_green_transcriptions as green
from voynich.evaluation.holdout import HoldoutGuard
from voynich.lexicon.multilingual import canonical_sha256
from voynich.morphology import structure as st
from voynich.transcription import ivtff

OUT = ROOT / "results/v7_0_morphology"
H7 = ROOT / "hypotheses/H7.0-structural-morphology.md"
PROTOCOL = "016d67eca0b270676eb1498894d9253f1c48b295484b504022b05f362226b6d8"
SOURCE = "0a96fbcf38e298689589dd8d4d4ba97d4856c2370a94602b83bb1cfd88dbaaae"
PANELS = "f62cf06ec5a65856010cc3d1d4d0983cf78ab8771b6d64ea90146f04d6715e1d"
SPLITS = ("Development", "Validation")
SLICES = ("all", "P", "L", "A", "B")


@dataclass
class Line:
    page: str
    number: int
    layer: str
    currier: str
    words: list


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def inputs(guard):
    if digest(H7.read_bytes().replace(b"\r\n", b"\n")) != PROTOCOL:
        raise ValueError("Protocol drift")
    panels = json.loads((ROOT / "data/lexicons/green_v6_2.json").read_text("utf8"))
    if canonical_sha256(panels) != PANELS:
        raise ValueError("Panel drift")
    v = (exp03.ARCHIVE / exp03.RAW).read_bytes()
    if digest(v) != SOURCE:
        raise ValueError("Source drift")
    z = green.checked(green.FILE.read_bytes())
    pages, loci, counts = ivtff.parse(z, guard)
    expected = {p for p, s in guard.status.items() if s in SPLITS}
    if (set(pages) != expected or counts["closed_pages"] != len(guard.status)-len(expected)
            or len(guard.holdout_groups) != 11 or counts["outside_loci"] != 1):
        raise ValueError("IVTFF page coverage drift")
    kept, excluded = exp03.records(guard, v)
    if excluded != 962 or Counter(s for s, _ in kept) != {"Development": 2838, "Validation": 686}:
        raise ValueError("v101 scope drift")
    data = {"v101": [], "ZL3b": []}
    v_lines = list(guard.permitted_lines(v))
    for _, r in kept:
        if r.encode() != v_lines[r.raw_line-1]:
            raise ValueError("v101 reconstruction")
        data["v101"].append(Line(r.page, r.raw_line, r.layer, pages[r.page].currier,
                                 [tuple(t.text) for t in r.tokens()]))
    for r in loci:
        data["ZL3b"].append(Line(r.page, r.raw_line, r.layer, r.meta.currier,
                                  ivtff.project(r.body, counts)))
    scope = {}
    for source, rows in data.items():
        guard.check(r.page for r in rows)
        scope[source] = {}
        for split, size in zip(SPLITS, (31, 10)):
            subset = [r for r in rows if guard.status[r.page] == split]
            groups = {guard.groups[r.page] for r in subset}
            if len(groups) != size:
                raise ValueError("Physical group drift")
            scope[source][split] = dict(groups=size, records=len(subset),
                                        tokens=sum(len(r.words) for r in subset),
                                        layer_records=Counter(r.layer for r in subset),
                                        currier_records=Counter(r.currier for r in subset),
                                        hands=Counter(pages[r.page].hand for r in subset),
                                        sections=Counter(pages[r.page].section for r in subset))
    return data, panels["panels"], dict(scope=scope, projection=counts, v101_excluded=excluded)


def cells(data, panels, guard):
    for source, rows in data.items():
        for split in SPLITS:
            for tag in SLICES:
                lines = [(r.page, r.words) for r in rows if guard.status[r.page] == split
                         and tag in ("all", r.layer, r.currier)]
                yield dict(source=source, split=split, slice=tag, unit="text"), lines
    for panel, doc in sorted(panels.items()):
        for name, types in sorted(doc["lexicons"].items()):
            if len(set(types)) != doc["k"]:
                raise ValueError("Panel budget drift")
            yield dict(source=name, split=panel, slice="types", unit="lexicon"), [
                ("", [tuple(t) for t in types])]


def analyze(data, panels, guard):
    metrics, harmony, affixes = [], [], {}
    for ids, lines in cells(data, panels, guard):
        key = "/".join(ids[k] for k in ("source", "split", "slice"))
        print(key, flush=True)
        words = [w for _, line in lines for w in line]
        stats = dict(ids, **st.profile(words), **st.ordering(words, key))
        choice, info = st.segment(words)
        if ids["unit"] == "text":
            stats.update(st.boundaries(lines, key))
            affixes[key] = info
        metrics.append(stats)
        harmony.extend(dict(ids, **m) for m in st.harmony(words, choice, key))
    if (len(metrics), len(harmony), len(affixes)) != (40, 160, 20):
        raise ValueError("Incomplete design")
    consistent = {}
    for test in ("d2", "d3", "d4", "stem_suffix"):
        primary = [m for m in harmony if m["slice"] == "all" and m["test"] == test]
        consistent[test] = len(primary) == 4 and all(
            m["excess"] is not None and m["excess"] > 0 and m["p_bonferroni"] <= .05
            for m in primary)
    return metrics, harmony, affixes, consistent


def write_csv(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 12) if isinstance(v, float) else v for k, v in row.items()})


def run(args):
    from experiments.exp06_v7_0_morphology.tasks import evaluate
    guard = HoldoutGuard()
    data, panels, summary = inputs(guard)
    run_id = "offline" if args.engine == "null" else secrets.token_hex(8)
    out = args.out if args.engine == "null" else args.out / ("live-" + run_id)
    if args.ledgers is not None and args.ledgers.resolve().is_relative_to(ROOT):
        raise ValueError("Ledgers must be outside the repository")
    if args.engine == "becda" and out.resolve().is_relative_to(ROOT):
        raise ValueError("Use external --out for live results")
    metrics, harmony, affixes, consistent = analyze(data, panels, guard)
    summary.update(protocol_sha256=PROTOCOL, seed=st.SEED, permutations=st.DRAWS,
                   sources=dict(v101=SOURCE, ZL3b=green.PIN, panels=PANELS),
                   guard=guard.manifest(), consistent=consistent, engine=args.engine)
    with tempfile.TemporaryDirectory(prefix="exp06-") as temp:
        folder = args.ledgers if args.ledgers is not None else Path(temp)
        if folder.resolve().is_relative_to(ROOT):
            raise ValueError("Private temporary directory required")
        folder.mkdir(parents=True, exist_ok=True)
        tasks, manifests = evaluate(data, guard, args, run_id, folder, summary["sources"], PROTOCOL)
    if guard.log:
        raise ValueError("Unexpected override")
    summary.update(tasks=tasks, holdout_access=guard.log)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "layer_metrics.csv", metrics)
    write_csv(out / "harmony_mi.csv", harmony)
    exp03.write_json(out / "affix_paradigms.json", affixes)
    for name, doc in manifests.items():
        exp03.write_json(out / name, doc)
    summary["sha256"] = {name: digest((out/name).read_bytes()) for name in
                         [*manifests, "layer_metrics.csv", "harmony_mi.csv", "affix_paradigms.json"]}
    exp03.write_json(out / "summary.json", summary)
    print("Exp06 complete", summary["consistent"])


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine", choices=("null", "becda"), default="null")
    p.add_argument("--becda-url", default="http://127.0.0.1:8085")
    p.add_argument("--semantic-env")
    p.add_argument("--becda-key-env")
    p.add_argument("--out", type=Path)
    p.add_argument("--ledgers", type=Path, help="Empty external folder to retain private ledgers")
    args = p.parse_args()
    if args.out is None:
        args.out = OUT if args.engine == "null" else ROOT.parent / "exp06-live"
    return args


if __name__ == "__main__":
    run(arguments())
