"""Exp05 (H6.2). Cross-language comparison on equal-budget GREEN lexicons.

Run from research/ with CPython 3.12 and the private sibling archive:

    python -B experiments/exp05_v6_2_cross_language/run.py                 # NullReferenceEngine
    python -B experiments/exp05_v6_2_cross_language/run.py --engine becda --becda-url http://127.0.0.1:8085

Every transcription read passes HoldoutGuard.permitted_lines. Ledgers (.jsonl)
stay local; manifests and aggregates go to results/v6_2_cross_language/.
"""
import argparse
import csv
import gzip
import io
import json
import os
import secrets
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from experiments.exp04_v6_1_controls.scoring import Scorer as ReferenceScorer
from experiments.exp05_v6_2_cross_language.scoring import PrefixIndex, Scorer
from voynich.alphabets.lossless import ARDIC_ORIGINAL, V5_LEGACY
from voynich.evaluation.engine import Example, NullReferenceEngine, tenant_id
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.ledger import (RecordingEngine, ReplayEngine, manifest_path,
                                       replay_metrics, verify)
from voynich.lexicon import multilingual as ml
from voynich.lexicon.clean_az import ATA, lexicon_sha256
from voynich.lexicon.match import BUDGET, Matcher
from voynich.statistics.corrections import adjust, compare
from voynich.statistics.null_models import NO_WHOLE_WORDS, random_alphabet
from voynich.transcription.schema import Record, parse

OUT = ROOT / "results/v6_2_cross_language"
RAW = ROOT.parent / "archive/legacy-v1-v5/data/voynich_raw.txt"
LOCAL_LEXICON = ROOT / "data/dictionaries/clean_az_v6.json"
PANEL_FILE = ROOT / "data/lexicons/green_v6_2.json"
MANIFEST = ROOT / "data/manifests/green_lexicons.json"
SOURCE = "0a96fbcf38e298689589dd8d4d4ba97d4856c2370a94602b83bb1cfd88dbaaae"
LEXICON = "21ec0f4c1f0d79ee057f42dc54f410fe8e829b4c076a5eaf2ab9ffd9538407a6"
PANELS_SHA = "f62cf06ec5a65856010cc3d1d4d0983cf78ab8771b6d64ea90146f04d6715e1d"
PROTOCOL = "fda405416abfdfec4cccff0c691fd7bb641a9bd11ca5730d7c2bfe8477c7d66b"
PROFILES = (V5_LEGACY, ARDIC_ORIGINAL, NO_WHOLE_WORDS)
SPLITS = ("Development", "Validation")
SEED = 20261215
N = 10_000
LEDGER_PROFILE = V5_LEGACY
RUN = "v62"


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def stream(draw, profile_id):
    from random import Random
    key = f"{SEED}|A|{draw}|{profile_id}".encode()
    return Random(int.from_bytes(sha256(key).digest(), "big"))


# ---------------------------------------------------------------- inputs

def protocol_sha():
    data = (ROOT / "hypotheses/H6.2-cross-language.md").read_bytes()
    return sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def transcription(guard, raw):
    """Split -> records, read only through permitted_lines. Never decodes a closed body."""
    require(sha256(raw).hexdigest() == SOURCE, "Source drift")
    rows, excluded = [], 0
    for i, line in enumerate(guard.permitted_lines(raw), 1):
        if line == b"\n":
            excluded += 1
            continue
        r, = parse(line)
        rows.append(Record(SOURCE, i, r.label, r.body, r.ending))
    guard.check(r.page for r in rows)
    out = {}
    for split in SPLITS:
        out[split] = sorted((r for r in rows if guard.status[r.page] == split),
                            key=lambda r: (r.page, r.raw_line))
    return out, excluded


def load_panels():
    doc = json.loads(PANEL_FILE.read_text("utf8"))
    require(ml.canonical_sha256(doc) == PANELS_SHA, "GREEN panel drift")
    manifest = json.loads(MANIFEST.read_text("utf8"))
    require(manifest["derived"]["canonical_sha256"] == PANELS_SHA, "Manifest drift")
    require(all(d["license"] == "CC-BY-4.0" for d in manifest["datasets"]), "Licence drift")
    return doc, manifest


def load_old_turkic():
    if LOCAL_LEXICON.exists():
        entries = json.loads(LOCAL_LEXICON.read_text("utf8"))
    else:  # rebuild in memory from the private dictionaries only
        from types import SimpleNamespace
        from experiments.exp03_v6_0_lossless.run import lexicon
        entries, _ = lexicon(SimpleNamespace(ATA_SPECIFIC_WORDS={}))
    require(len(entries) == 7638 and lexicon_sha256(entries) == LEXICON and
            all(ATA not in e["sources"] for e in entries.values()), "Lexicon drift")
    return tuple(entries)


def lexicons(doc, old_turkic):
    """Ordered lexicons (bit order) and their metadata."""
    out, meta = {}, {}
    for panel in ("A", "B"):
        p = doc["panels"][panel]
        target = {int(b): n for b, n in p["target_by_length"].items()}
        for m in p["members"]:
            keys = p["lexicons"][m["lexicon"]]
            require(len(keys) == p["k"] == len(set(keys)) and
                    Counter(map(ml.length_bin, keys)) == Counter(target),
                    f"Budget drift {m['lexicon']}")
            out[m["lexicon"]] = keys
            meta[m["lexicon"]] = dict(m, panel=panel, k=len(keys), green=True)
        lid, keys = ml.old_turkic_layer(panel, old_turkic, target)
        out[lid] = keys
        meta[lid] = dict(lexicon=lid, dataset="v6.0 clean A-Z (YELLOW, local)",
                         language_id="OldTurkic-V6", family="Turkic",
                         label="Old Turkic V6.0 clean A-Z, subsampled", panel=panel,
                         k=len(keys), green=False)
        require(Counter(map(ml.length_bin, keys)) == Counter(target), "OT budget drift")
    return out, meta


def load_inputs():
    require(protocol_sha() == PROTOCOL, "Protocol drift")
    guard = HoldoutGuard()
    records, excluded = transcription(guard, RAW.read_bytes())
    require(excluded == 962 and len(guard.holdout_groups) == 11 and not guard.log,
            "Hold-out scope drift")
    scope = {}
    for split, groups, n in zip(SPLITS, (31, 10), (2838, 686)):
        rs = records[split]
        require(len(rs) == n and len({guard.groups[r.page] for r in rs}) == groups, "Split drift")
        scope[split] = dict(groups=groups, records=n)
    doc, manifest = load_panels()
    lex, lex_meta = lexicons(doc, load_old_turkic())
    meta = dict(schema="voynich-cross-language/1", seed=SEED, n=N, budget=BUDGET,
                protocol_sha256=PROTOCOL, source_sha256=SOURCE, lexicon_sha256=LEXICON,
                panels_sha256=PANELS_SHA, green_manifest=manifest,
                profiles={p.id: p.sha256 for p in PROFILES}, guard=guard.manifest(),
                holdout_access=guard.log, holdout_records_excluded=excluded, scope=scope,
                lexicons=lex_meta, order=list(lex))
    return records, lex, meta


# ---------------------------------------------------------------- scoring

def words_of(records):
    return {s: Counter(t.text for r in rs for t in r.tokens()) for s, rs in records.items()}


class Simulation:
    def __init__(self, freq, lex):
        self.freq = freq
        self.index = PrefixIndex(lex)
        self.n = len(lex)
        self.types = sorted(set().union(*freq.values()))
        self.alphabet = set("".join(self.types))
        self.items = {s: sorted(f.items()) for s, f in freq.items()}

    def masks(self, profile):
        scorer = Scorer(profile, self.index, self.alphabet)
        return {w: scorer.token(w) for w in self.types}

    def counts(self, masks):
        """Per split: token and type ge3 counts per lexicon (bit order)."""
        out = {}
        for split, items in self.items.items():
            tok, typ = [0] * self.n, [0] * self.n
            for word, count in items:
                m = masks[word][1]
                while m:
                    low = m & -m
                    b = low.bit_length() - 1
                    tok[b] += count
                    typ[b] += 1
                    m ^= low
            out[split] = (tuple(tok), tuple(typ))
        return out

    def draw(self, profile, i):
        return self.counts(self.masks(random_alphabet(profile, stream(i, profile.id))))


def observe(sim, lex):
    """Observed counts, checked lexicon by lexicon against the Exp04 reference scorer."""
    observed, all_masks = {}, {}
    for p in PROFILES:
        masks = all_masks[p.id] = sim.masks(p)
        for bit, (lid, keys) in enumerate(lex.items()):
            ref = ReferenceScorer(p, Matcher(keys), sim.alphabet)
            for w in sim.types:
                unknown, paths, searched, _, any_root, ge3 = ref.token(w)
                a, g, P, S, U = masks[w]
                require((any_root, ge3, paths, searched, unknown) ==
                        ((a >> bit) & 1, (g >> bit) & 1, P, S, U), f"Scorer mismatch {lid} {w}")
        for split, items in sim.items.items():
            T = sum(c for _, c in items)
            base = dict(tokens=T, types=len(items),
                        paths=sum(c * masks[w][2] for w, c in items),
                        searched=sum(c * masks[w][3] for w, c in items),
                        unmapped=sum(c * masks[w][4] for w, c in items))
            for bit, lid in enumerate(lex):
                observed[p.id, split, lid] = dict(
                    base,
                    ge3=sum(c for w, c in items if masks[w][1] >> bit & 1),
                    ge3_types=sum(1 for w, _ in items if masks[w][1] >> bit & 1),
                    any=sum(c for w, c in items if masks[w][0] >> bit & 1),
                    any_types=sum(1 for w, _ in items if masks[w][0] >> bit & 1))
    return observed, all_masks


def init_worker(freq, lex):
    global simulation
    simulation = Simulation(freq, lex)


def simulate(task):
    pid, i = task
    return simulation.draw(next(p for p in PROFILES if p.id == pid), i)


# ---------------------------------------------------------------- statistics

STATS = (("x", 0, "tokens"), ("y", 1, "types"))


def specificity(values, member_bits, bit):
    """D as an exact Fraction of counts: own count minus the mean of the others."""
    others = [values[b] for b in member_bits if b != bit]
    return Fraction(values[bit]) - Fraction(sum(others), len(others))


def summarize(observed, runs, lex, meta):
    order = list(lex)
    bits = {lid: i for i, lid in enumerate(order)}
    panels = {p: [bits[l] for l, m in meta["lexicons"].items() if m["panel"] == p and m["green"]]
              for p in ("A", "B")}
    require(set(runs) == {(p.id, i) for p in PROFILES for i in range(1, N + 1)},
            "Incomplete simulation schedule")
    tests = []
    for p in PROFILES:
        for split in SPLITS:
            draws = [runs[p.id, i][split] for i in range(1, N + 1)]
            for lid in order:
                m, bit = meta["lexicons"][lid], bits[lid]
                members = panels[m["panel"]]
                obs = observed[p.id, split, lid]
                obs_vals = ([observed[p.id, split, order[b]]["ge3"] for b in range(len(order))],
                            [observed[p.id, split, order[b]]["ge3_types"] for b in range(len(order))])
                for stat, idx, denom_key in STATS:
                    denom = obs[denom_key]
                    kinds = (("specificity",
                              specificity(obs_vals[idx], members, bit),
                              [specificity(d[idx], members, bit) for d in draws]),
                             ("absolute", Fraction(obs_vals[idx][bit]),
                              [Fraction(d[idx][bit]) for d in draws]))
                    for kind, o, null in kinds:
                        if m["green"]:
                            family = (f"{m['panel']}-{kind}" if not (m["panel"] == "A" and
                                      kind == "specificity") else "primary")
                        else:
                            family = "oldturkic-v6"
                        row = dict(profile=p.id, split=split, lexicon=lid, panel=m["panel"],
                                   label=m["label"], family_name=family, kind=kind,
                                   statistic=stat, primary=family == "primary",
                                   **compare(o / denom, [v / denom for v in null]))
                        tests.append(row)
    families = {}
    for r in tests:
        families.setdefault((r["split"], r["family_name"]), []).append(r)
    sizes = {"primary": 66, "A-absolute": 66, "B-specificity": 54, "B-absolute": 54,
             "oldturkic-v6": 24}
    for (_, name), rows in families.items():
        require(len(rows) == sizes[name], f"Incomplete family {name}")
        for r, (q, bonf) in zip(rows, adjust([r["p"] for r in rows])):
            r.update(family_size=len(rows), q=q, bonferroni=bonf,
                     passes=r["difference"] > 0 and max(q, bonf) <= 0.05)
    decision = {}
    for p in PROFILES:
        for lid in order:
            if meta["lexicons"][lid]["panel"] != "A" or not meta["lexicons"][lid]["green"]:
                continue
            rows = [r for r in tests if r["primary"] and r["profile"] == p.id and r["lexicon"] == lid]
            require(len(rows) == 4, "Incomplete primary tests")
            decision.setdefault(p.id, {})[lid] = all(r["passes"] for r in rows)
    preferred = {p: sorted(l for l, ok in d.items() if ok) for p, d in decision.items()}
    turkic = {"A-tur", "A-oui", "A-cum"}
    verdict = dict(
        preferred=preferred,
        h0_retained=not any(preferred.values()),
        turkic_specific={p: bool(set(v) & turkic) and not (set(v) - turkic)
                         for p, v in preferred.items()})
    return tests, decision, verdict


def ranks(observed, meta, order):
    out = {}
    for p in PROFILES:
        for split in SPLITS:
            for panel in ("A", "B"):
                members = [l for l in order if meta["lexicons"][l]["panel"] == panel
                           and meta["lexicons"][l]["green"]]
                for stat, key in (("x", "ge3"), ("y", "ge3_types")):
                    for lid in members:
                        value = observed[p.id, split, lid][key]
                        out[p.id, split, lid, stat] = 1 + sum(
                            observed[p.id, split, o][key] > value for o in members)
    return out


# ---------------------------------------------------------------- ledgers

def bin_code(any_mask, ge3_mask, bit):
    if ge3_mask >> bit & 1:
        return "r3+"
    return "r1-2" if any_mask >> bit & 1 else "r0"


def examples(records, masks, bit):
    out = {}
    for split, rs in records.items():
        out[split] = [Example(r.page, r.raw_line, t.ordinal,
                              dict(layer=r.layer, first=t.text[0], last=t.text[-1],
                                   glyphs=str(min(len(t.text), 8))),
                              code=bin_code(masks[t.text][0], masks[t.text][1], bit))
                      for r in rs for t in r.tokens()]
    return out


def make_engine(args):
    if args.engine == "null":
        return NullReferenceEngine()
    from voynich.evaluation.becda import BecdaHttpV2Engine
    return BecdaHttpV2Engine(args.becda_url, api_key=os.environ.get(args.becda_key_env, ""),
                             semantic_env=args.semantic_env)


def run_label(args):
    label = f"{RUN}-{args.engine}"
    return label if args.engine == "null" else f"{label}-{args.run_id}"


def ledger_targets(args, meta, folder):
    lids = [l for l, m in meta["lexicons"].items() if m["panel"] == "A"]
    out = []
    for lid in lids:
        path = folder / f"ledger_{args.engine}_{lid}.jsonl"
        out.append((lid, path))
    return out


def record(args, records, masks, lex, meta, folder):
    """One tenant and ledger per Panel A lexicon. Learn Development, predict Validation."""
    folder.mkdir(parents=True, exist_ok=True)
    order = list(lex)
    summary = {}
    for lid, path in ledger_targets(args, meta, folder):
        ex = examples(records, masks, order.index(lid))
        tenant = tenant_id(lid, run_label(args))
        run = dict(run=run_label(args), work_package="V6.2", lexicon=lid,
                   family=meta["lexicons"][lid]["family"], profile=LEDGER_PROFILE.id,
                   profile_sha256=LEDGER_PROFILE.sha256, panels_sha256=PANELS_SHA,
                   task="root-length bin (r0, r1-2, r3+) from glyph features",
                   learn="Development", predict="Validation", budget=BUDGET)
        with RecordingEngine(make_engine(args), path, HoldoutGuard(), run) as rec:
            rec.health()
            rec.learn(tenant, ex["Development"], family=lid)
            live = rec.predict(tenant, ex["Validation"], family=lid)
            rec.status(tenant)
        replay = ReplayEngine(path)
        replay.health()
        replay.learn(tenant, ex["Development"], family=lid)
        again = replay.predict(tenant, ex["Validation"], family=lid)
        replay.status(tenant)
        require([d.as_dict() for d in again] == [d.as_dict() for d in live], f"Replay differs {lid}")
        doc, _ = verify(path)
        summary[lid] = dict(tenant=tenant, ledger=path.name, ledger_sha256=doc["sha256"],
                            entries=doc["entries"], head=doc["head"], status=doc["status"],
                            holdout_access=doc["run"]["holdout_access"], replay_identical=True,
                            decisions=replay_metrics(path)["tenants"][tenant])
    return summary


# ---------------------------------------------------------------- output

def write_json(path, doc):
    data = (json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False)
            + "\n").encode("utf8")
    path.write_bytes(data)
    return sha256(data).hexdigest()


def write_runs(path, runs, order):
    text = io.StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerow(["profile", "draw", "split", *(f"ge3:{l}" for l in order),
                *(f"ge3_types:{l}" for l in order)])
    for (pid, i), splits in sorted(runs.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        for split in SPLITS:
            tok, typ = splits[split]
            w.writerow([pid, i, split, *tok, *typ])
    raw = text.getvalue().encode("utf8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as g:
        g.write(raw)
    path.write_bytes(buf.getvalue())
    return sha256(raw).hexdigest()


def read_runs(path, order):
    runs = {}
    with gzip.open(path, "rt", encoding="utf8", newline="") as f:
        rows = csv.reader(f)
        header = next(rows)
        require(header[3:3 + len(order)] == [f"ge3:{l}" for l in order], "Run header drift")
        n = len(order)
        for row in rows:
            vals = list(map(int, row[3:]))
            runs.setdefault((row[0], int(row[1])), {})[row[2]] = (tuple(vals[:n]), tuple(vals[n:]))
    return runs


def comparison_rows(observed, tests, rank, meta, order):
    index = {(t["profile"], t["split"], t["lexicon"], t["kind"], t["statistic"]): t for t in tests}
    rows = []
    for p in PROFILES:
        for split in SPLITS:
            for lid in order:
                m, o = meta["lexicons"][lid], observed[p.id, split, lid]
                row = dict(split=split, profile=p.id, panel=m["panel"], lexicon=lid,
                           label=m["label"], family=m["family"], green=m["green"], k=m["k"],
                           tokens=o["tokens"], ge3=o["ge3"], x=o["ge3"] / o["tokens"],
                           ge3_per_path=o["ge3"] / o["searched"], types=o["types"],
                           ge3_types=o["ge3_types"], y=o["ge3_types"] / o["types"],
                           any_rate=o["any"] / o["tokens"])
                for stat in ("x", "y"):
                    row[f"rank_{stat}"] = rank.get((p.id, split, lid, stat), "")
                    for kind in ("specificity", "absolute"):
                        t = index[p.id, split, lid, kind, stat]
                        tag = "spec" if kind == "specificity" else "abs"
                        row.update({f"{tag}_{stat}_null_mean": t["null_mean"],
                                    f"{tag}_{stat}_observed": t["observed"],
                                    f"{tag}_{stat}_k": t["k"], f"{tag}_{stat}_p": t["p"],
                                    f"{tag}_{stat}_q": t["q"],
                                    f"{tag}_{stat}_bonferroni": t["bonferroni"],
                                    f"{tag}_{stat}_passes": t["passes"]})
                rows.append(row)
    return rows


def output(folder, meta, observed, runs, lex, ledgers):
    folder.mkdir(parents=True, exist_ok=True)
    order = list(lex)
    runs_sha = write_runs(folder / "null_draws.csv.gz", runs, order)
    tests, decision, verdict = summarize(observed, runs, lex, meta)
    rank = ranks(observed, meta, order)
    rows = comparison_rows(observed, tests, rank, meta, order)
    with (folder / "language_comparison.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (repr(v) if isinstance(v, float) else v) for k, v in r.items()})
    profiles = {lid: dict(meta["lexicons"][lid], **ml.profile(keys)) for lid, keys in lex.items()}
    doc_panels = json.loads(PANEL_FILE.read_text("utf8"))
    write_json(folder / "lexicon_profiles.json", dict(
        schema="voynich-lexicon-profiles/1", panels_sha256=PANELS_SHA,
        panels={p: {k: v for k, v in doc_panels["panels"][p].items() if k != "lexicons"}
                for p in ("A", "B")},
        lexicons=profiles))
    observed_rows = [dict(profile=p, split=s, lexicon=l, **v)
                     for (p, s, l), v in sorted(observed.items())]
    doc = dict(meta, runs_sha256=runs_sha, observed=observed_rows, tests=tests,
               preferred=decision, verdict=verdict, ledgers=ledgers,
               classification="Ön-kayıtlı doğrulayıcı test / Preregistered confirmatory test")
    digest = write_json(folder / "summary.json", doc)
    print("Exp05", digest, verdict, flush=True)
    return doc


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--workers", type=int, default=min(24, os.cpu_count() or 1))
    ap.add_argument("--engine", choices=("null", "becda"), default="null")
    ap.add_argument("--becda-url", default="http://127.0.0.1:8085")
    ap.add_argument("--becda-key-env", default="BECDA_API_KEY")
    ap.add_argument("--semantic-env", default=None)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--replace", action="store_true",
                    help="delete this engine's earlier ledgers first (never implicit)")
    args = ap.parse_args(argv)
    args.run_id = args.run_id or secrets.token_hex(4)
    return args


def main(argv=None):
    args = parse_args(argv)
    ledger_dir = args.out / "ledgers"
    records, lex, meta = load_inputs()
    targets = ledger_targets(args, meta, ledger_dir)
    for lid, path in targets:  # fail closed before any scoring
        tenant_id(lid, run_label(args))
        for f in (path, manifest_path(path)):
            if os.path.lexists(f):
                if not args.replace:
                    raise FileExistsError(f"Existing ledger or manifest: {f.name}")
    if args.replace:
        for _, path in targets:
            path.unlink(missing_ok=True)
            manifest_path(path).unlink(missing_ok=True)
    freq = words_of(records)
    sim = Simulation(freq, lex)
    observed, masks = observe(sim, lex)
    print("Scope, pins, budgets and reference counts verified", flush=True)
    ledgers = record(args, records, masks[LEDGER_PROFILE.id], lex, meta, ledger_dir)
    print("Ledgers recorded and replayed", flush=True)
    tasks = [(p.id, i) for p in PROFILES for i in range(1, N + 1)]
    runs = {}
    with ProcessPoolExecutor(args.workers, initializer=init_worker, initargs=(freq, lex)) as pool:
        for task, result in zip(tasks, pool.map(simulate, tasks, chunksize=50), strict=True):
            runs[task] = result
            if task[1] % 2500 == 0:
                print(*task, flush=True)
    output(args.out, meta, observed, runs, lex, ledgers)


if __name__ == "__main__":
    main()
