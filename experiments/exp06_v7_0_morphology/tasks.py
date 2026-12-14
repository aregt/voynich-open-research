"""Three isolated structural tasks per transcription. No cross-source learning."""
import os
from collections import Counter, defaultdict
from dataclasses import replace

from voynich.evaluation.becda import BecdaHttpV2Engine
from voynich.evaluation.engine import Example, NullReferenceEngine, canonical
from voynich.evaluation.ledger import RecordingEngine, ReplayEngine, metrics, sha, dumps
from voynich.morphology.structure import SEED

TASKS = ("v7-currier-ab", "v7-layer-pl", "v7-suffix-paradigm")


def fields(words, i, layer, stem_only=False):
    word = words[i][:-1] if stem_only else words[i]
    pos = ("single" if len(words) == 1 else "first" if i == 0 else
           "last" if i == len(words)-1 else "middle")
    return dict(prefix1=word[0], prefix2="".join(word[:2]),
                suffix1=word[-1], suffix2="".join(word[-2:]), suffix3="".join(word[-3:]),
                core_glyph=word[(len(word)-1)//2], length_bin=str(min(8, len(word))),
                line_pos_bin=pos, prev_suffix=words[i-1][-1] if i else "<START>",
                next_prefix=words[i+1][0] if i+1 < len(words) else "<END>", layer=layer)


def examples(rows, guard, family):
    guard.check(r.page for r in rows)
    if family not in TASKS:
        raise ValueError("Unknown task")
    endings = Counter(w[-1] for r in rows if guard.status[r.page] == "Development"
                      for w in r.words if len(w) >= 2)
    classes = sorted(endings, key=lambda k: (-endings[k], k))[:10]
    groups = {"Development": [], "Validation": []}
    for r in rows:
        for i, w in enumerate(r.words):
            if family == TASKS[0]:
                target = r.currier
                if target not in ("A", "B"):
                    continue
            elif family == TASKS[1]:
                target = r.layer
                if target not in ("P", "L"):
                    continue
            else:
                if len(w) < 2:
                    continue
                target = w[-1] if w[-1] in classes else "OTHER"
            features = fields(r.words, i, r.layer, stem_only=family == TASKS[2])
            if family == TASKS[1]:
                del features["layer"]
            groups[guard.status[r.page]].append(Example(r.page, r.number, i+1, features, target))
    return canonical(groups["Development"]), canonical(groups["Validation"])


class BlindPrediction:
    """Keep gold in the private ledger for replay_metrics, never pass it to predictors."""
    def __init__(self, engine):
        self.engine = engine

    def __getattr__(self, name):
        return getattr(self.engine, name)

    def predict(self, tenant, examples):
        return self.engine.predict(tenant, [replace(e, code=None) for e in examples])


def engine(args):
    if args.engine == "null":
        return NullReferenceEngine()
    key = os.environ[args.becda_key_env] if args.becda_key_env else None
    return BecdaHttpV2Engine(args.becda_url, api_key=key, semantic_env=args.semantic_env)


def exercise(rec, tenant, family, train, test):
    rec.health()
    result = rec.learn(tenant, train, family=family)
    if result.get("errors") or result.get("succeeded", len(train)) != len(train):
        raise ValueError("Incomplete training")
    predictions = rec.predict(tenant, test, family=family)
    rec.status(tenant)
    if len(predictions) != len(test) or any(d.error is not None for d in predictions):
        raise ValueError("Incomplete prediction")
    return predictions


def assess(train, test, predictions, report):
    support = Counter(e.code for e in train)
    majority = min(support, key=lambda k: (-support[k], k))
    by_class = defaultdict(lambda: Counter(records=0, auto_approved=0, ask_human=0,
                                           no_suggestion=0, abstained=0, scored=0, correct=0))
    majority_scored = 0
    for e, d in zip(test, predictions, strict=True):
        if e.record_id != d.record_id:
            raise ValueError("Prediction order changed")
        row = by_class[e.code]
        row["records"] += 1
        row["auto_approved"] += d.auto_approved
        row["abstained"] += d.abstained
        row[d.route] += 1
        if not d.abstained:
            row["scored"] += 1
            row["correct"] += d.code == e.code
            majority_scored += e.code == majority
    if report["records"] != len(test) or report["errors"]:
        raise ValueError("Ledger metric mismatch")
    return dict(metrics=report, learned=len(train), training_support=support, by_target=by_class,
                coverage=report["scored"]/len(test), majority=majority,
                majority_accuracy=sum(e.code == majority for e in test)/len(test),
                majority_on_scored=majority_scored/report["scored"] if report["scored"] else None)


def evaluate(data, guard, args, run_id, folder, sources, protocol):
    summary, manifests = {}, {}
    for source, rows in data.items():
        summary[source] = {}
        for family in TASKS:
            tenant = f"{family}-{source}-{run_id}"
            path = folder / (tenant + ".jsonl")
            train, test = examples(rows, guard, family)
            if not train or not test:
                raise ValueError("Empty task")
            run = dict(tenant=tenant, family=family, source=source, inputs=sources,
                       protocol_sha256=protocol, learn="Development", predict="Validation")
            with RecordingEngine(BlindPrediction(engine(args)), path, guard, run, date=SEED) as rec:
                decisions = exercise(rec, tenant, family, train, test)
            replay = ReplayEngine(path)
            again = exercise(replay, tenant, family, train, test)
            if again != decisions or replay.pos != len(replay.entries):
                raise ValueError("Replay mismatch")
            stats = metrics(replay.entries)
            result = assess(train, test, again, stats["tenants"][tenant])
            result["metrics_sha256"] = stats["sha256"]
            result["assessment_sha256"] = sha(dumps(result))
            name = tenant + ".manifest.json"
            manifests[name] = replay.doc
            summary[source][family] = dict(result, tenant=tenant, manifest=name)
    return summary, manifests
