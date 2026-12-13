"""V6.0 WP-6.2: clean A-Z lexicon profile and the lossless four-profile experiment.

Run from research/ with Python 3.12 and the private sibling archive:

    python -B experiments/exp03_v6_0_lossless/run.py                 # NullReferenceEngine
    python -B experiments/exp03_v6_0_lossless/run.py --engine becda --becda-url http://127.0.0.1:8085

Each live BECDA run gets its own tenants (a random run id, or --run-id), so a
later run never learns on top of an earlier run's memory.

Only Development and Validation records are analysed. Prospective Hold-out
records are routed out by HoldoutGuard.permitted_lines before decoding, and every
engine call passes the HoldoutGuard again. Ledgers (.jsonl) stay local; their
manifests and aggregate metrics are written to results/v6_0_lossless/.
"""
import argparse
import contextlib
import csv
import hashlib
import io
import json
import os
import runpy
import secrets
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT.parent / "archive/legacy-v1-v5"
RESOURCES = ROOT.parent / "resources/dictionaries"
OUT = ROOT / "results/v6_0_lossless"
LOCAL_LEXICON = ROOT / "data/dictionaries/clean_az_v6.json"  # gitignored, YELLOW
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from voynich.alphabets.lossless import PROFILES
from voynich.evaluation.engine import Example, NullReferenceEngine, tenant_id
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.ledger import (RecordingEngine, ReplayEngine, manifest_path,
                                       replay_metrics, sha, verify)
from voynich.lexicon import clean_az
from voynich.lexicon.match import BUDGET, Matcher, root_bin, tally
from voynich.transcription.schema import Record, parse

RAW = "data/voynich_raw.txt"
CLAUSON = "data/EtymologicalDictionary/clauson_edt.csv"
DIRIM = ["data/330933_entries.json", "data/330933 (1)_entries.json"]
STARLING = "starling_turkic_etymology.json"
LEGACY_PARSER = "src/clean_dictionary.py"
ATA_MODULE = "src/ata_dictionary_v5.py"
INPUTS = [RAW, CLAUSON, *DIRIM, STARLING, LEGACY_PARSER, ATA_MODULE]
SPLITS = ("Development", "Validation")
RUN = "wp62"
V52_SHARE = dict(keys=1426, a_e=1132, share=0.793829)  # recomputed below when possible


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, doc):
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                    "utf8", newline="\n")


def inputs():
    pinned = {s[66:]: s[:64] for s in
              (ROOT / "data/manifests/manifest.sha256").read_text("utf8").splitlines()}
    out = {}
    for name in INPUTS:
        data = (ARCHIVE / name).read_bytes()
        out[name] = digest(data)
        if out[name] != pinned[name]:
            raise ValueError(f"Private input changed: {name}")
    if (RESOURCES / STARLING).read_bytes() != (ARCHIVE / STARLING).read_bytes():
        raise ValueError("Starling copies differ")
    return out


def ata_words():
    sys.path[:0] = [str(ARCHIVE), str(ARCHIVE / "src")]
    import ata_dictionary_v5 as d
    if not Path(d.__file__).resolve().is_relative_to(ARCHIVE):
        raise ValueError("Unexpected module origin")
    return d


def v52_reference(d):
    """Recompute the V5.2 independent-layer A/E/É share from the V5.2 audit."""
    from experiments.exp00_v5_baseline import run as base
    from voynich.lexicon.audit import ATA, audit
    with contextlib.redirect_stdout(io.StringIO()):
        dictionary = d.ATADictionaryV5()
    origins, _ = audit(base, dictionary, d.ATA_SPECIFIC_WORDS)
    keys = [k for k, fam in origins.items() if fam - {ATA}]
    hit = sum(k[:1] in "aeé" for k in keys)
    ref = dict(keys=len(keys), a_e=hit, share=round(hit / len(keys), 6))
    if ref != V52_SHARE:
        raise ValueError(f"V5.2 reference drifted: {ref}")
    return dict(ref, source="results/v5_2_lexicon independent layers, recomputed")


def lexicon(d):
    limit = csv.field_size_limit(10**8)
    try:
        with (ARCHIVE / CLAUSON).open(encoding="utf8", newline="") as f:
            pages = list(csv.DictReader(f))
    finally:
        csv.field_size_limit(limit)
    parser = runpy.run_path(str(ARCHIVE / LEGACY_PARSER))

    def legacy(line):
        return {parser["normalize_word"](h) for h in parser["parse_headwords"](line)}

    exports = [(Path(p).name, list(json.loads((ARCHIVE / p).read_text("utf8")))) for p in DIRIM]
    rows = json.loads((ARCHIVE / STARLING).read_text("utf8"))
    entries, ledger = clean_az.build(pages, exports, rows, d.ATA_SPECIFIC_WORDS, legacy)
    # Starling rows that V5.2 set aside as multi-form or annotated.
    from voynich.lexicon.audit import SINGLE
    import re
    ambiguous = [r for r in rows if r.get("Old Turkic") is not None
                 and not re.fullmatch(SINGLE, r["Old Turkic"])]
    got, _ = clean_az.starling(ambiguous)
    ledger[clean_az.STARLING]["v5_2_ambiguous_rows"] = len(ambiguous)
    ledger[clean_az.STARLING]["v5_2_ambiguous_rows_recovered"] = len({o["ordinal"] for *_, o in got})
    return entries, ledger


def records(guard, raw=None):
    """Development and Validation records, read only through permitted_lines.

    Closed records are routed on their page bytes and never decoded (V6.1 P1-3).
    Physical line numbers are kept: permitted_lines yields a blank line for each
    excluded row.
    """
    raw = (ARCHIVE / RAW).read_bytes() if raw is None else raw
    source = hashlib.sha256(raw).hexdigest()
    kept, excluded = [], 0
    for n, line in enumerate(guard.permitted_lines(raw), 1):
        if line == b"\n":
            excluded += 1
            continue
        r, = parse(line)
        r = Record(source, n, r.label, r.body, r.ending)
        status = guard.status[r.page]
        if status not in SPLITS:
            raise ValueError(f"Unexpected status {status}")
        kept.append((status, r))
    guard.check(r.page for _, r in kept)
    return kept, excluded


def features(result, word_glyphs, layer):
    first, last = word_glyphs[0], word_glyphs[-1]
    return dict(layer=layer, first=first, last=last, glyphs=str(min(result["glyphs"], 8)))


def analyse(kept, matcher):
    """Per profile: per token results and grouped tallies. Canonical order."""
    from voynich.alphabets.lossless import segment
    out = {}
    for pid, profile in PROFILES.items():
        groups = defaultdict(list)
        examples = defaultdict(list)
        for split, r in kept:
            for t in r.tokens():
                res = matcher.token(t.text, profile)
                glyphs = [s.glyph for s in segment(t.text, profile)]
                for g in (f"{split}/all", f"{split}/{r.layer}", f"all/{r.layer}", "all/all"):
                    groups[g].append(res)
                examples[split].append(Example(r.page, r.raw_line, t.ordinal,
                                               features(res, glyphs, r.layer),
                                               code=root_bin(res["root"])))
        out[pid] = ({g: tally(v) for g, v in sorted(groups.items())}, examples)
    return out


def make_engine(args):
    if args.engine == "null":
        return NullReferenceEngine()
    from voynich.evaluation.becda import BecdaHttpV2Engine
    return BecdaHttpV2Engine(args.becda_url, api_key=os.environ.get(args.becda_key_env, ""),
                             semantic_env=args.semantic_env)


def run_label(args):
    """Tenant and ledger run name. Fixed for the offline engine, unique for live runs."""
    label = f"{RUN}-{args.engine}"
    return label if args.engine == "null" else f"{label}-{args.run_id}"


def record(args, analysed, guard_factory, folder):
    """One ledger per profile. Learn Development, predict Validation, then replay."""
    summary = {}
    for pid, (_, examples) in analysed.items():
        path = folder / f"ledger_{args.engine}_{pid}.jsonl"
        tenant = tenant_id(pid, run_label(args))
        run = dict(run=RUN if args.engine == "null" else run_label(args), work_package="WP-6.2", profile=pid,
                   profile_sha256=PROFILES[pid].sha256, task="root-length bin from glyph features",
                   learn="Development", predict="Validation", budget=BUDGET)
        with RecordingEngine(make_engine(args), path, guard_factory(), run) as rec:
            rec.health()
            rec.learn(tenant, examples["Development"], family=pid)
            live = rec.predict(tenant, examples["Validation"], family=pid)
            rec.status(tenant)
        replay = ReplayEngine(path)
        replay.health()
        replay.learn(tenant, examples["Development"], family=pid)
        again = replay.predict(tenant, examples["Validation"], family=pid)
        replay.status(tenant)
        if [d.as_dict() for d in again] != [d.as_dict() for d in live]:
            raise ValueError(f"Replay differs for {pid}")
        doc, entries = verify(path)
        metrics = replay_metrics(path)["tenants"][tenant]
        summary[pid] = dict(tenant=tenant, ledger=path.name, ledger_sha256=doc["sha256"],
                            entries=doc["entries"], head=doc["head"], status=doc["status"],
                            holdout_access=doc["run"]["holdout_access"],
                            replay_identical=True, decisions=metrics)
    return summary


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--engine", choices=("null", "becda"), default="null")
    ap.add_argument("--becda-url", default="http://127.0.0.1:8085")
    ap.add_argument("--becda-key-env", default="BECDA_API_KEY",
                    help="name of the environment variable that holds the API key")
    ap.add_argument("--semantic-env", default=None,
                    help="name of a local flag that must be '0' (semantic layer off)")
    ap.add_argument("--replace", action="store_true",
                    help="delete this engine's earlier ledgers first (never implicit)")
    ap.add_argument("--run-id", default=None,
                    help="live engine only: tenant suffix (default: random). "
                         "Reusing an id reuses that engine memory.")
    args = ap.parse_args(argv)
    args.run_id = args.run_id or secrets.token_hex(4)
    for pid in PROFILES:  # refuse a bad id before any file is touched
        tenant_id(pid, run_label(args))
    return args


def main(argv=None):
    args = parse_args(argv)
    targets = []
    for pid in PROFILES:
        path = OUT / f"ledger_{args.engine}_{pid}.jsonl"
        targets.extend((path, manifest_path(path)))
    if not args.replace:
        for target in targets:
            if os.path.lexists(target):
                raise FileExistsError(f"Existing ledger or manifest: {target.name}")
    hashes = inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    d = ata_words()
    entries, ledger = lexicon(d)
    LOCAL_LEXICON.parent.mkdir(parents=True, exist_ok=True)
    LOCAL_LEXICON.write_text(json.dumps(entries, ensure_ascii=False, sort_keys=True) + "\n",
                             "utf8", newline="\n")
    reference = v52_reference(d)
    profile = clean_az.profile(entries, ledger, reference)
    profile["input_sha256"] = {k: hashes[k] for k in (CLAUSON, *DIRIM, STARLING, ATA_MODULE)}
    write_json(OUT / "lexicon_profile.json", profile)

    guard = HoldoutGuard()
    kept, excluded = records(guard)
    matcher = Matcher(entries)
    analysed = analyse(kept, matcher)

    if args.replace:
        for f in targets:
            f.unlink(missing_ok=True)
    ledgers = record(args, analysed, HoldoutGuard, OUT)
    if args.engine == "null":  # byte-identical rerun in a scratch folder
        with tempfile.TemporaryDirectory() as tmp:
            again = record(args, analyse(kept, Matcher(entries)), HoldoutGuard, Path(tmp))
            for pid in PROFILES:
                name = f"ledger_null_{pid}.jsonl"
                if (Path(tmp) / name).read_bytes() != (OUT / name).read_bytes():
                    raise ValueError(f"Rerun not byte-identical: {pid}")
                if again[pid]["decisions"] != ledgers[pid]["decisions"]:
                    raise ValueError(f"Rerun metrics differ: {pid}")
    profiles = {pid: dict(sha256=PROFILES[pid].sha256, version=PROFILES[pid].version,
                          groups=tallies, ledger=ledgers[pid])
                for pid, (tallies, _) in analysed.items()}
    control = profiles["control-rotated"]["groups"]
    for pid, p in profiles.items():
        p["vs_control_rotated"] = {
            g: dict(match_rate_root_ge3=round(t["match_rate_root_ge3"]
                                              - control[g]["match_rate_root_ge3"], 6),
                    mean_root_letters=round(t["mean_root_letters"]
                                            - control[g]["mean_root_letters"], 6))
            for g, t in p["groups"].items() if g.endswith("/all") or g.startswith("all/")}
    doc = dict(schema="voynich-v6-lossless/1", work_package="WP-6.2", run=RUN,
               engine=args.engine, classification="Keşifsel Bulgu / Exploratory finding",
               input_sha256=hashes, split_sha256=guard.sha256, splits=list(SPLITS),
               holdout_records_excluded=excluded, holdout_access=list(guard.log),
               records={s: sum(1 for x, _ in kept if x == s) for s in SPLITS},
               lexicon=dict(entries=len(entries), sha256=profile["lexicon_sha256"],
                            a_e_share=profile["a_e_share"]["share"]),
               budget=BUDGET, profiles=profiles,
               byte_identical_rerun=args.engine == "null")
    name = "metrics.json" if args.engine == "null" else f"metrics_{args.engine}.json"
    write_json(OUT / name, doc)
    print("V6.0 WP-6.2", args.engine, sha((OUT / name).read_bytes()))


if __name__ == "__main__":
    main()
