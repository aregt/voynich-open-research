"""Run from research/ with Python 3.12 and the private sibling directories."""
import contextlib
import csv
import io
import json
import sys
from collections import Counter
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT/"src")]
from experiments.exp00_v5_baseline import run as base
from voynich.lexicon.audit import audit, ATA
from experiments.exp01_v5_2_lexicon_audit.render import render

OUT = ROOT/"results/v5_2_lexicon"


def observe(scan, dictionary, words):
    rows = []
    approximate = set()
    original = dictionary.lookup

    @cache
    def lookup(word, fuzzy=False):
        ok, info = original(word, fuzzy=fuzzy)
        if ok and info.get("fuzzy"):
            approximate.add(word)
        return ok, info

    with base.development_input() as source, patch.object(scan, "INPUT_FILE", str(source)), \
            TemporaryDirectory() as tmp, patch.object(scan, "OUTPUT_FILE", str(Path(tmp)/"v5.txt")), \
            patch.object(scan, "ATADictionaryV5", return_value=dictionary), \
            patch.object(dictionary, "lookup", lookup), \
            patch.object(scan, "construct_sentence_hypothesis", side_effect=lambda line: rows.extend(line) or ""), \
            contextlib.redirect_stdout(io.StringIO()):
        scan.scan_v5()
    base.require([r.get("original", r["stem"]) for r in rows] == words, "alignment")
    winners = [r["stem"] if "source" in r else None for r in rows]
    return winners, sum(k in approximate for k in winners)


def compare(before, after):
    return dict(lost=sum(bool(a) and not b for a, b in zip(before, after)),
                switched=sum(bool(a and b and a != b) for a, b in zip(before, after)),
                gained=sum(not a and bool(b) for a, b in zip(before, after)))


def experiment(root):
    root.mkdir(parents=True, exist_ok=True)
    base.inputs()
    with TemporaryDirectory() as temp, patch.object(base, "OUT", Path(temp)):
        reference, words, engine, morph, d = base.scan()
    scan = sys.modules["scan_v5"]
    with contextlib.redirect_stdout(io.StringIO()):
        dictionary = d.ATADictionaryV5()
    manual = d.ATA_SPECIFIC_WORDS
    origins, ledger = audit(base, dictionary, manual)
    legacy = dictionary.merged_entries
    allowed = {k for k, families in origins.items() if families - {ATA}}
    metrics, trials = {}, []
    previous = None
    for name in ("S0", "S1", "S2", "S3"):
        keys = {"S0": set(legacy), "S1": set(legacy) - {"do"}}.get(name, allowed)
        active = manual if name != "S3" else {}
        # Never attach a contaminated legacy gloss to an independently attested key.
        dictionary.merged_entries = {
            k: v if name in ("S0", "S1") else
            dict(source="+".join(sorted(origins[k] - {ATA})), meaning="[attested form]")
            for k, v in legacy.items() if k in keys
        }
        with patch.object(d, "ATA_SPECIFIC_WORDS", active):
            winners, fuzzy = observe(scan, dictionary, words)
            hits = sum(map(bool, winners))
            stats = metrics[name] = dict(matches=hits, keys=len(keys | active.keys()),
                dropped_alpha_matches=sum(bool(k) and any(c.isalpha() and c not in engine.mapping
                                                          for c in w) for k, w in zip(winners, words)),
                manual_winners=sum(k in active for k in winners), fuzzy_winners=fuzzy,
                do_matches=winners.count("do"))
            if previous is None:
                base.require(all(stats[k] == reference[k] for k in
                                 ("matches", "do_matches", "dropped_alpha_matches")), "baseline")
            else:
                stats["transition"] = compare(previous, winners)
                if name == "S1":
                    base.require(all(a == b for a, b in zip(previous, winners) if a != "do"),
                                 "non-DO changed")
                    base.require(not stats["do_matches"], "DO retained")
            previous = winners
            if name in ("S2", "S3"):
                stats["winner_origins"] = Counter(
                    ATA if k in active else "+".join(sorted(origins[k] - {ATA}))
                    for k in winners if k)
                with patch.object(d, "ATADictionaryV5", return_value=dictionary):
                    runs, summary, types = base.controls(words, engine, morph, d, hits)
                base.require(types == 272, "projection")
                for block in summary.values():
                    del block["reference"], block["reference_equal"]
                stats["controls"] = summary
                trials.extend(dict(scenario=name, **r) for r in runs)
            print(name, stats, flush=True)
    return dict(schema=1, seed=base.SEED, exploratory=True, tokens=len(words),
                lines=reference["lines"], scenarios=metrics), ledger, trials


def save(root, project=ROOT):
    doc, ledger, trials = experiment(root)
    for name, value in [("metrics", doc), ("quarantine_summary", ledger)]:
        (root/f"{name}.json").write_text(json.dumps(value, indent=2, sort_keys=True)+"\n",
                                         "utf8", newline="\n")
    with (root/"runs.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(trials[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(trials)
    render(project, root)


if __name__ == "__main__":
    save(OUT)
