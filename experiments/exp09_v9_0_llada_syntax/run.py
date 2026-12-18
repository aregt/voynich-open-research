"""Exp09 (V9.0): Blind LLaDA2.1-mini syntax coherence & BECDA deterministic arbiter.

Follows preregistration H9.0 (1b68ff72...) and ADR-003. Prospective Hold-out
(11 groups) remains 100% locked with zero body decoding.
"""
import argparse
import csv
import json
import os
import secrets
import sys
import tempfile
import time
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from voynich.evaluation.becda import BecdaHttpV2Engine
from voynich.evaluation.engine import Example, NullReferenceEngine, canonical, tenant_id
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.ledger import RecordingEngine, ReplayEngine, dumps, metrics, sha
from voynich.mapping import optimizer as opt
from voynich.syntax.llada_scorer import (
    SEED,
    LladaBlindScorer,
    adjust_multiple,
    deterministic_derangement,
    paired_sign_flip,
)
from voynich.transcription import ivtff

PROTOCOL_PATH = ROOT / "hypotheses" / "H9.0-llada-blind-syntax.md"
PROTOCOL_SHA = "1b68ff722548be0d0ed45c04c2332e911cd5f20638d628be223e6809039a2003"
V81_MAPPINGS_PATH = ROOT / "results" / "v8_1_mapping" / "learned_mappings.json"
V81_FREEZE_SHA = "473e34c0362d00c83699207f1325c983ef3029cc22e27817b467dde792c6be8e"
ZL3B_MANIFEST = ROOT / "data" / "manifests" / "green_transcriptions.json"
ZL3B_CACHE = ROOT.parent / "workspace" / "cache" / "ZL3b-n.txt"
OUT_DIR = ROOT / "results" / "v9_0_llada_syntax"

CANDIDATES = (
    ("F2_tur_dict", "ZL3b-00-F2-dictionary-tur", "Turkish F2 dict-model (V8.1 top lead)"),
    ("F1_tur_prose", "ZL3b-00-F1-prose-tur", "Turkish F1 prose-model"),
    ("F2_ita_dict", "ZL3b-00-F2-dictionary-ita", "Italian F2 dict-model (Romance control)"),
    ("F2_hun_dict", "ZL3b-00-F2-dictionary-hun", "Hungarian F2 dict-model (Uralic control)"),
    ("F2_null_ctrl", "ZL3b-01-F2-dictionary-tur", "Shuffled-Voynich null F2 control"),
)
REAL_CANDIDATES = tuple(c[0] for c in CANDIDATES[:4])
SANITY_LANGS = ("tr", "la", "it")


def check_protocol():
    digest = sha256(PROTOCOL_PATH.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != PROTOCOL_SHA:
        raise ValueError(f"H9.0 protocol hash drift: {digest}")
    return digest


def find_zl3b_path():
    candidates = [
        ROOT / "data" / "transcriptions" / "ZL3b-n.txt",
        ROOT / "data" / "cache" / "ZL3b-n.txt",
        ROOT.parent / "workspace" / "cache" / "ZL3b-n.txt",
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError("ZL3b-n.txt not found in local cache")


def select_validation_lines(guard):
    """Select exactly 40 ZL3b Validation P lines (5..10 tokens), 0 hold-out decode."""
    zl_path = find_zl3b_path()
    manifest = json.loads(ZL3B_MANIFEST.read_text("utf-8"))
    raw = zl_path.read_bytes()
    if sha256(raw).hexdigest() != manifest["sha256"]:
        raise ValueError("ZL3b SHA-256 mismatch")

    pages, loci, excluded = ivtff.parse(raw, guard)
    if guard.log:
        raise ValueError("Hold-out guard triggered during ZL3b parse")

    by_group = defaultdict(list)
    proj_counts = Counter()
    for loc in loci:
        if guard.status[loc.page] != "Validation":
            continue
        if loc.layer != "P":
            continue
        words = ivtff.project(loc.body, proj_counts)
        if 5 <= len(words) <= 10:
            grp = guard.groups[loc.page]
            by_group[grp].append(
                dict(
                    line_id=f"{loc.page}:{loc.raw_line}",
                    page=loc.page,
                    number=loc.raw_line,
                    group=grp,
                    words=words,
                )
            )

    selected = []
    overflow = []
    for grp in sorted(by_group):
        items = by_group[grp]
        selected.extend(items[:4])
        overflow.extend(items[4:])
    if len(selected) < 40:
        overflow.sort(key=lambda x: x["number"])
        selected.extend(overflow[: 40 - len(selected)])
    selected.sort(key=lambda x: x["number"])
    selected = selected[:40]
    if len(selected) != 40:
        raise ValueError(f"Expected 40 Validation lines, got {len(selected)}")
    return selected, excluded


def load_sanity_lines():
    """Load 10 consecutive 7-word lines from tr/la/it Validation tails (tokens 4000..4070)."""
    out = []
    for lang in SANITY_LANGS:
        p = ROOT / "data" / "green_corpora" / f"{lang}.txt"
        toks = p.read_text("utf-8").split()[4000:4070]
        if len(toks) < 70:
            raise ValueError(f"Corpus {lang} too short for sanity tail")
        for i in range(10):
            words = toks[i * 7 : (i + 1) * 7]
            out.append(dict(lang=lang, line_id=f"sanity:{lang}:{i+1:02d}", words=words))
    return out


def load_v81_mappings():
    doc = json.loads(V81_MAPPINGS_PATH.read_text("utf-8"))
    if doc.get("freeze_sha256") != V81_FREEZE_SHA:
        raise ValueError("V8.1 learned_mappings.json freeze_sha256 mismatch")
    out = {}
    for cid, fit_key, desc in CANDIDATES:
        fit = doc["fits"][fit_key]
        slot_list = doc["slot_catalog"][fit["slot_id"]]
        out[cid] = dict(fit_key=fit_key, desc=desc, mapping=fit["mapping"], slot_list=slot_list)
    return out


def score_all(model_dir, val_lines, sanity_lines, mappings):
    scorer = LladaBlindScorer(model_dir)
    rows = []
    t0 = time.perf_counter()

    # 1. Positive natural-language sanity calibration (30 lines)
    for item in sanity_lines:
        real_words = item["words"]
        shuf_words = deterministic_derangement(real_words, f"sanity|{item['line_id']}")
        pll_r, nr = scorer.score_line(" ".join(real_words))
        pll_s, ns = scorer.score_line(" ".join(shuf_words))
        rows.append(
            dict(
                track="sanity",
                candidate=f"sanity_{item['lang']}",
                line_id=item["line_id"],
                page=item["lang"],
                number=int(item["line_id"].split(":")[-1]),
                group=item["lang"],
                n_words=len(real_words),
                n_subwords_real=nr,
                n_subwords_shuf=ns,
                pll_real=pll_r,
                pll_shuf=pll_s,
                delta_order=pll_r - pll_s,
                uniq_ratio=len(set(real_words)) / len(real_words),
                mean_wlen=sum(len(w) for w in real_words) / len(real_words),
                adj_rep=int(any(a == b for a, b in zip(real_words, real_words[1:]))),
            )
        )
    print(f"Sanity 30 lines scored in {time.perf_counter()-t0:.1f}s", flush=True)

    # 2. 5 frozen V8.1 candidate mappings x 40 ZL3b Validation lines (200 pairs)
    for cid, _, _ in CANDIDATES:
        tc = time.perf_counter()
        m = mappings[cid]
        for idx, line in enumerate(val_lines, 1):
            mapped = [opt.transform(w, m["mapping"], m["slot_list"]) for w in line["words"]]
            shuf = deterministic_derangement(mapped, f"{cid}|{line['line_id']}")
            pll_r, nr = scorer.score_line(" ".join(mapped))
            pll_s, ns = scorer.score_line(" ".join(shuf))
            raw_words = ["".join(w) for w in line["words"]]
            rows.append(
                dict(
                    track="voynich",
                    candidate=cid,
                    line_id=line["line_id"],
                    page=line["page"],
                    number=line["number"],
                    group=line["group"],
                    n_words=len(raw_words),
                    n_subwords_real=nr,
                    n_subwords_shuf=ns,
                    pll_real=pll_r,
                    pll_shuf=pll_s,
                    delta_order=pll_r - pll_s,
                    uniq_ratio=len(set(raw_words)) / len(raw_words),
                    mean_wlen=sum(len(w) for w in raw_words) / len(raw_words),
                    adj_rep=int(any(a == b for a, b in zip(raw_words, raw_words[1:]))),
                )
            )
        print(f"Candidate {cid:14s} (40 lines) scored in {time.perf_counter()-tc:.1f}s", flush=True)
    return rows


def read_scores(csv_path):
    rows = []
    with Path(csv_path).open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(
                dict(
                    track=r["track"],
                    candidate=r["candidate"],
                    line_id=r["line_id"],
                    page=r["page"],
                    number=int(r["number"]),
                    group=r["group"],
                    n_words=int(r["n_words"]),
                    n_subwords_real=int(r["n_subwords_real"]),
                    n_subwords_shuf=int(r["n_subwords_shuf"]),
                    pll_real=float(r["pll_real"]),
                    pll_shuf=float(r["pll_shuf"]),
                    delta_order=float(r["delta_order"]),
                    uniq_ratio=float(r["uniq_ratio"]),
                    mean_wlen=float(r["mean_wlen"]),
                    adj_rep=int(r["adj_rep"]),
                )
            )
    return rows


def write_scores(csv_path, rows):
    fields = [
        "track", "candidate", "line_id", "page", "number", "group",
        "n_words", "n_subwords_real", "n_subwords_shuf",
        "pll_real", "pll_shuf", "delta_order",
        "uniq_ratio", "mean_wlen", "adj_rep",
    ]
    with Path(csv_path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            out = dict(r)
            for k in ("pll_real", "pll_shuf", "delta_order", "uniq_ratio", "mean_wlen"):
                out[k] = f"{r[k]:.8f}"
            w.writerow(out)
    return sha256(Path(csv_path).read_bytes()).hexdigest()


def analyze_statistics(rows):
    sanity = {}
    for lang in SANITY_LANGS:
        sub = [r for r in rows if r["track"] == "sanity" and r["candidate"] == f"sanity_{lang}"]
        diffs = [r["delta_order"] for r in sub]
        st = paired_sign_flip(diffs, f"sanity_{lang}", n_flips=10000)
        sanity[lang] = dict(
            n=len(sub),
            mean_real=sum(r["pll_real"] for r in sub) / len(sub),
            mean_shuf=sum(r["pll_shuf"] for r in sub) / len(sub),
            mean_delta=st["mean"],
            sd_delta=st["sd"],
            positive_lines=sum(d > 0 for d in diffs),
            p=st["p"],
            passed_sanity=st["mean"] > 0,
        )

    by_cand = defaultdict(list)
    for r in rows:
        if r["track"] == "voynich":
            by_cand[r["candidate"]].append(r)

    null_rows = by_cand["F2_null_ctrl"]
    null_by_line = {r["line_id"]: r["delta_order"] for r in null_rows}

    cand_stats = {}
    for cid, _, desc in CANDIDATES:
        sub = by_cand[cid]
        diffs = [r["delta_order"] for r in sub]
        cand_stats[cid] = dict(
            desc=desc,
            n=len(sub),
            mean_real=sum(r["pll_real"] for r in sub) / len(sub),
            mean_shuf=sum(r["pll_shuf"] for r in sub) / len(sub),
            mean_delta=sum(diffs) / len(diffs),
            positive_lines=sum(d > 0 for d in diffs),
        )

    # 8 primary tests: 4 real candidates x 2 contrasts (order, vs_null)
    primary = []
    for cid in REAL_CANDIDATES:
        sub = by_cand[cid]
        d_order = [r["delta_order"] for r in sub]
        d_null = [r["delta_order"] - null_by_line[r["line_id"]] for r in sub]
        t_ord = paired_sign_flip(d_order, f"{cid}|order", n_flips=10000)
        t_nul = paired_sign_flip(d_null, f"{cid}|vs_null", n_flips=10000)
        primary.append(dict(candidate=cid, contrast="order", **t_ord))
        primary.append(dict(candidate=cid, contrast="vs_null", **t_nul))

    pvals = [t["p"] for t in primary]
    qs, bonfs = adjust_multiple(pvals)
    for t, q, b in zip(primary, qs, bonfs):
        t["bh_q"] = q
        t["bonferroni_p"] = b
        t["passes_test"] = (t["mean"] > 0) and (q <= 0.05) and (b <= 0.05)

    # Decision rule per H9.0
    winners = []
    for cid in REAL_CANDIDATES:
        t_ord = next(t for t in primary if t["candidate"] == cid and t["contrast"] == "order")
        t_nul = next(t for t in primary if t["candidate"] == cid and t["contrast"] == "vs_null")
        others_mean = sum(cand_stats[o]["mean_delta"] for o in REAL_CANDIDATES if o != cid) / (len(REAL_CANDIDATES) - 1)
        if t_ord["passes_test"] and t_nul["passes_test"] and cand_stats[cid]["mean_delta"] > others_mean:
            winners.append(cid)

    verdict = "H0_RETAINED" if not winners else f"PREFERRED:{','.join(winners)}"
    return dict(
        sanity=sanity,
        candidates=cand_stats,
        primary_tests=primary,
        winners=winners,
        verdict=verdict,
    )


class BlindPrediction:
    """Strip codes, opaque-mask IDs, and cryptographically permute batch order before predict."""
    def __init__(self, engine):
        self.engine = engine

    def __getattr__(self, name):
        return getattr(self.engine, name)

    def predict(self, tenant, examples):
        n = len(examples)
        order = list(range(n))
        secrets.SystemRandom().shuffle(order)
        masked = [
            Example("blind", 0, pos, dict(examples[orig_i].fields), code=None)
            for pos, orig_i in enumerate(order, 1)
        ]
        decisions = self.engine.predict(tenant, masked)
        restored = [None] * n
        for orig_i, d in zip(order, decisions, strict=True):
            restored[orig_i] = replace(d, record_id=examples[orig_i].record_id)
        return restored


def make_engine(args):
    if args.engine == "null":
        return NullReferenceEngine()
    key = os.environ.get(args.becda_key_env, "") if args.becda_key_env else ""
    return BecdaHttpV2Engine(args.becda_url, api_key=key, semantic_env=args.semantic_env)


def run_becda_arbiter(rows, guard, args, ledger_dir, manifest_dir):
    """Layer 3 BECDA arbiter: structural line features + train-only PLL quartiles + randomized ordinals."""
    ledger_dir.mkdir(parents=True, exist_ok=True)
    manifest_dir.mkdir(parents=True, exist_ok=True)
    voy = [r for r in rows if r["track"] == "voynich"]
    # Exact 5 + 5 split across all 10 locked physical Validation groups (per H9.0)
    all_val_groups = sorted({guard.groups[p] for p, s in guard.status.items() if s == "Validation"})
    if len(all_val_groups) != 10:
        raise ValueError(f"Expected 10 Validation groups, got {len(all_val_groups)}")
    train_groups = set(all_val_groups[:5])

    summary = {}
    for cid in REAL_CANDIDATES:
        sub = [r for r in voy if r["candidate"] == cid]
        train_rows = [r for r in sub if r["group"] in train_groups]
        # Fit PLL quartile thresholds strictly on training rows (zero test leakage)
        train_plls = sorted([r["pll_real"] for r in train_rows] + [r["pll_shuf"] for r in train_rows])
        q1 = train_plls[len(train_plls) // 4]
        q2 = train_plls[len(train_plls) // 2]
        q3 = train_plls[(3 * len(train_plls)) // 4]

        def qbin(v):
            return "q1" if v <= q1 else "q2" if v <= q2 else "q3" if v <= q3 else "q4"

        train, test = [], []
        for r in sub:
            base_fields = dict(
                len_bin="short" if r["n_words"] <= 6 else "med" if r["n_words"] <= 8 else "long",
                uniq_bin="high" if r["uniq_ratio"] >= 0.95 else "mixed",
                mean_wlen_bin="short" if r["mean_wlen"] < 4.5 else "long",
                adj_rep=str(r["adj_rep"]),
            )
            # Deterministically randomize slot ordinal (1 vs 2) so item_id never leaks real vs shuf
            flip = int.from_bytes(
                sha256(f"{SEED}|arbiter_ord|{cid}|{r['line_id']}".encode("utf-8")).digest()[:4],
                "big",
            ) & 1
            ord_real, ord_shuf = (2, 1) if flip else (1, 2)
            e_real = Example(r["page"], r["number"], ord_real, dict(base_fields, pll_q=qbin(r["pll_real"])), code="real")
            e_shuf = Example(r["page"], r["number"], ord_shuf, dict(base_fields, pll_q=qbin(r["pll_shuf"])), code="shuf")
            target = train if r["group"] in train_groups else test
            target.extend([e_real, e_shuf])

        train, test = canonical(train), canonical(test)
        run_lbl = f"v90-{args.engine}" if args.engine == "null" else f"v90-{args.engine}-{args.run_id}"
        tid = tenant_id(cid.replace("_", "-"), run_lbl)
        lpath = ledger_dir / f"{tid}.jsonl"
        if lpath.exists():
            lpath.unlink()
        mpath = ledger_dir / f"{tid}.jsonl.manifest.json"
        if mpath.exists():
            mpath.unlink()

        run_meta = dict(
            tenant=tid, candidate=cid, work_package="V9.0",
            protocol_sha256=PROTOCOL_SHA, task="real vs shuffled line stability (ADR-003 Layer 3)",
        )
        with RecordingEngine(BlindPrediction(make_engine(args)), lpath, guard, run_meta, date=SEED) as rec:
            rec.health()
            rec.learn(tid, train, family=cid)
            live = rec.predict(tid, test, family=cid)
            rec.status(tid)

        replay = ReplayEngine(lpath)
        replay.health()
        replay.learn(tid, train, family=cid)
        again = replay.predict(tid, test, family=cid)
        replay.status(tid)
        if [d.as_dict() for d in again] != [d.as_dict() for d in live]:
            raise ValueError(f"Replay mismatch on {cid}")

        stats = metrics(replay.entries)["tenants"][tid]
        scored = sum(not d.abstained for d in again)
        correct = sum((not d.abstained) and (d.code == e.code) for e, d in zip(test, again, strict=True))
        pub_manifest = manifest_dir / f"{tid}.manifest.json"
        pub_manifest.write_text(dumps(replay.doc), encoding="utf-8")
        summary[cid] = dict(
            tenant=tid,
            train_records=len(train),
            test_records=len(test),
            scored=scored,
            abstained=len(test) - scored,
            correct=correct,
            accuracy=(correct / scored) if scored else None,
            coverage=scored / len(test),
            errors=stats["errors"],
            replay_identical=True,
            manifest=pub_manifest.name,
        )
    return summary


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model-dir", default=os.environ.get("VOYNICH_LLADA_DIR"))
    ap.add_argument("--replay-scores", type=Path, default=None,
                    help="Skip LLM forward pass and recompute stats + arbiter from existing line_scores.csv")
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--ledgers", type=Path, default=None)
    ap.add_argument("--engine", choices=("null", "becda"), default="null")
    ap.add_argument("--becda-url", default="http://127.0.0.1:8085")
    ap.add_argument("--becda-key-env", default="BECDA_API_KEY")
    ap.add_argument("--semantic-env", default=None)
    ap.add_argument("--run-id", default="offline")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    proto_sha = check_protocol()
    guard = HoldoutGuard()

    if args.replay_scores:
        rows = read_scores(args.replay_scores)
        try:
            _, excluded = select_validation_lines(guard)
        except FileNotFoundError:
            excluded = dict(note="replayed without local ZL3b file")
    else:
        if not args.model_dir:
            raise ValueError("Provide --model-dir or set VOYNICH_LLADA_DIR (or use --replay-scores)")
        val_lines, excluded = select_validation_lines(guard)
        sanity_lines = load_sanity_lines()
        mappings = load_v81_mappings()
        rows = score_all(args.model_dir, val_lines, sanity_lines, mappings)

    args.out.mkdir(parents=True, exist_ok=True)
    scores_path = args.out / "line_scores.csv"
    scores_sha = write_scores(scores_path, rows)
    analysis = analyze_statistics(rows)

    with tempfile.TemporaryDirectory(prefix="v90_ledgers_") as tmp:
        ledger_dir = args.ledgers if args.ledgers else Path(tmp)
        if args.ledgers and args.ledgers.resolve().is_relative_to(ROOT):
            raise ValueError("Private ledgers must stay outside repository")
        arbiter = run_becda_arbiter(rows, guard, args, ledger_dir, args.out / "manifests")

    if guard.log:
        raise ValueError("Hold-out guard triggered")

    doc = dict(
        schema="voynich-exp09-llada-syntax/1",
        protocol_sha256=proto_sha,
        v81_freeze_sha256=V81_FREEZE_SHA,
        scores_sha256=scores_sha,
        seed=SEED,
        n_validation_lines=40,
        n_sanity_lines=30,
        holdout_groups_locked=11,
        holdout_access=guard.log,
        excluded_zl3b=excluded,
        engine=args.engine,
        **analysis,
        arbiter=arbiter,
    )
    summary_path = args.out / "summary.json"
    summary_bytes = (json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    summary_path.write_bytes(summary_bytes)
    print(f"Exp09 complete | verdict={doc['verdict']} | summary_sha256={sha256(summary_bytes).hexdigest()[:16]}", flush=True)


if __name__ == "__main__":
    main()
