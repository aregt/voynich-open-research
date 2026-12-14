"""Exp07. Offline by default. See docs/en/v8-0-encoding-discovery.md."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from experiments.exp05_v6_2_cross_language.run import RAW, SOURCE, SPLITS, transcription
from experiments.exp07_v8_0_encodings.metrics import measure, distance, decoding, GROUPS
from scripts.fetch_green_corpora import load, PIN
from voynich.encodings.catalog import encode, MECHANISMS, SEED
from voynich.evaluation.becda import BecdaHttpV2Engine
from voynich.evaluation.engine import ABSTAIN, Example, NullReferenceEngine, tenant_id, canonical
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.ledger import RecordingEngine, ReplayEngine, verify, metrics

OUT = ROOT / "results/v8_0_encodings"
PROTOCOL = "299a056acc639c6745d075934e56fb6c7502fb7a12d9ff23dde8784402a13772"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def targets(guard):
    data = (ROOT / "hypotheses/H8.0-encoding-discovery.md").read_bytes()
    check(sha256(data.replace(b"\r\n", b"\n")).hexdigest() == PROTOCOL, "H8 drift")
    rows, excluded = transcription(guard, RAW.read_bytes())
    check(excluded == 962 and len(guard.holdout_groups) == 11 and
          [len(rows[s]) for s in SPLITS] == [2838, 686] and not guard.log, "scope")
    return [[(r.page, r.raw_line, t.ordinal, t.text)
             for r in sorted(rows[s], key=lambda r: r.raw_line) for t in r.tokens()]
            for s in SPLITS]


def fields(word):
    ids = {}
    pattern = [ids.setdefault(c, len(ids)) for c in word]
    return dict(length=len(word), distinct=len(ids), shape="-".join(map(str, pattern)),
                edge=int(word[0] == word[-1]), runs=sum(a == b for a,b in zip(word, word[1:])),
                initial_count=word.count(word[0]), final_count=word.count(word[-1]))


def examples(real, synthetic, limit):
    # Synthetic partners borrow only the matching open coordinate for routing.
    # Even and odd slots separate the two IDs. No target is sent at inference.
    result = []
    for (page, line, ordinal, token), cipher in zip(real[:limit], synthetic):
        pair = [(token, "V"), (cipher, "S")]
        if sha256(f"{SEED}|{line}|{ordinal}".encode()).digest()[0] & 1:
            pair.reverse()
        for offset, (word, label) in enumerate(pair):
            result.append(Example(page, line, 2*ordinal+offset, fields(word), label))
    return canonical(result)


def task(args, guard, folder, family, batches):
    engine = (NullReferenceEngine() if args.engine == "null" else
              BecdaHttpV2Engine(args.becda_url, semantic_env=args.semantic_env))
    tenant = tenant_id(family, args.run_id)
    path = folder / (tenant + ".jsonl")
    run = dict(protocol=PROTOCOL, corpus=PIN, source=SOURCE, task="Exp07", family=family,
               learn=SPLITS[0], predict=SPLITS[1], paired_coordinates=True)
    train, test = batches
    def calls(e):
        health = e.health()
        learned = e.learn(tenant, train, family=family)
        check(not learned.get("errors") and learned.get("succeeded", len(train)) == len(train),
              "training failed")
        decisions = e.predict(tenant, test, family=family)
        return health, learned, [d.as_dict() for d in decisions], e.status(tenant)
    with RecordingEngine(engine, path, guard, run, date=SEED) as rec:
        original = calls(rec)
    check(original == calls(ReplayEngine(path)), "replay mismatch")
    doc, entries = verify(path)
    stats = metrics(entries)["tenants"][tenant]
    check(not doc["run"]["holdout_access"] and stats["records"] == len(test), "ledger scope")
    counts = {}
    for code in ("V", "S"):
        rows = [d for e, d in zip(test, original[2]) if e.code == code]
        scored = [d for d in rows if d["error"] is None and d["route"] not in ABSTAIN]
        counts[code] = dict(records=len(rows), scored=len(scored), coverage=len(scored)/len(rows),
                            correct=sum(d["code"] == code for d in scored))
    eligible = not stats["errors"] and min(c["coverage"] for c in counts.values()) >= .8
    return dict(tenant=tenant, engine=engine.manifest(), ledger_sha256=doc["sha256"], head=doc["head"],
                entries=doc["entries"], replay_identical=True, train=len(train),
                classes=counts, eligible=eligible, decisions=stats)


def write_csv(out, name, rows):
    with (out / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def experiment(args, folder):
    guard = HoldoutGuard()
    real = targets(guard)
    controls = load()
    refs = [measure(x[-1] for x in split) for split in real]
    def row(lang, m, values):
        return dict(language=lang, mechanism=m,
                    **{prefix+"_"+k:v for prefix, part in zip("DV",values) for k,v in part.items()})
    matrix = [row("v101", "target", refs)]
    losses, ranks, outputs = [], [], {}
    for lang, words in controls.items():
        train = words[:4000]
        for m in MECHANISMS:
            units = [encode(m, train, w) for w in (train, words[4000:])]
            blocks = [[b for _, seq in part for b in seq] for part in units]
            values = list(map(measure, blocks))
            matrix.append(row(lang, m, values))
            losses.append(dict(language=lang, mechanism=m, **decoding(units[0]+units[1])))
            (d, a), (v, b) = map(distance, values, refs)
            ranks.append(dict(language=lang, mechanism=m, D=d, V=v, D_inside=a,
                              V_inside=b, joint=a and b))
            outputs[m, lang] = [blocks[0][:4000], blocks[1][:1000]]
    profile = {}
    for m in MECHANISMS:
        cells = [r for r in ranks if r["mechanism"] == m]
        profile[m] = {}
        for split in "DV":
            xs = [r[split] for r in cells]
            profile[m][split] = dict(mean=sum(xs)/4, low=min(xs), high=max(xs))
    order = sorted(profile, key=lambda m:(profile[m]["D"]["mean"], m))
    for r in ranks:
        r["mechanism_rank"] = order.index(r["mechanism"])+1
    ranks.sort(key=lambda r:(r["D"], r["mechanism"], r["language"]))
    print("Development:", order, flush=True)
    tasks = {}
    for m in order[:3]:
        for lang in controls:
            family = "v80-"+lang+"-"+m
            batches = [examples(*parts) for parts in zip(real, outputs[m,lang], (4000,1000))]
            tasks[family] = task(args, guard, folder, family, batches)
            print(family, flush=True)
    eligible = [k for k,t in tasks.items() if t["eligible"]]
    hardest = min(eligible, key=lambda k:(abs(tasks[k]["decisions"]["accuracy_on_scored"]-.5),k),
                  default=None)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out, "encoding_matrix.csv", matrix)
    write_csv(out, "decodability.csv", losses)
    write_csv(out, "joint_criteria_ranking.csv", ranks)
    summary = dict(seed=SEED, protocol_sha256=PROTOCOL, corpus_sha256=PIN, source=SOURCE,
                   guard=guard.manifest(), holdout_access=guard.log, excluded=962,
                   targets=refs, groups=GROUPS, engine=args.engine, order=order, profiles=profile,
                   joint=[r for r in ranks if r["joint"]], tasks=tasks, hardest=hardest,
                   files={p.name:sha256(p.read_bytes()).hexdigest() for p in out.glob("*.csv")})
    (out/"summary.json").write_bytes((json.dumps(summary, sort_keys=True, indent=2,
                                                allow_nan=False)+"\n").encode())


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--engine", choices=["null","becda"], default="null")
    p.add_argument("--becda-url", default="http://127.0.0.1:8085")
    p.add_argument("--semantic-env")
    p.add_argument("--run-id")
    p.add_argument("--out", type=Path)
    p.add_argument("--ledgers", type=Path)
    args = p.parse_args(argv)
    if args.engine == "becda":
        check(args.run_id and args.run_id != "null", "supply fresh --run-id")
        tenant_id("v80-tr-M06B_hom", args.run_id)
        args.out = args.out or OUT.with_name("v8_0_live_"+args.run_id)
        check(not args.out.exists(), "fresh output required")
    else:
        args.run_id = "null"
        args.out = args.out or OUT
    if args.ledgers:
        check(not args.ledgers.resolve().is_relative_to(ROOT), "private ledgers outside repo")
        args.ledgers.mkdir(parents=True, exist_ok=False)
        experiment(args, args.ledgers)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            experiment(args, Path(tmp))


if __name__ == "__main__":
    main()
