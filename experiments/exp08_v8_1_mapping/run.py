"""Exp08; no Validation decoding until the complete Development fit is frozen."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import sys
import tempfile

# Avoid nested BLAS parallelism in independent fit workers.
for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT/"src")]
import numpy as np

from experiments.exp05_v6_2_cross_language.run import RAW, SOURCE, load_panels, PANELS_SHA
from experiments.exp06_v7_0_morphology.tasks import BlindPrediction, exercise, assess
from scripts import fetch_green_transcriptions as green, fetch_green_corpora as corpora
from voynich.evaluation.holdout import HoldoutGuard
from voynich.evaluation.engine import Example, canonical, NullReferenceEngine, tenant_id
from voynich.evaluation.becda import BecdaHttpV2Engine
from voynich.evaluation.ledger import RecordingEngine, ReplayEngine, metrics
from voynich.mapping import optimizer as opt
from voynich.statistics.corrections import adjust
from voynich.transcription import ivtff
from voynich.transcription.schema import parse

PROTOCOL = "16ebff424d0c77048cacb9395e39bcf5de8a51be077e1656d795dd38648ed849"
H8 = ROOT/"hypotheses/H8.1-data-driven-mapping.md"
OUT = ROOT/"results/v8_1_mapping"
LANGS = {"tur":"tr","lat":"la","ita":"it","fin":"fi"}
ALL = ("cum","fin","hun","ita","lat","oui","tur")
SOURCES = ("ZL3b","v101")
FAMILIES = ("F1","F2")
SPLITS = ("Development","Validation")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def protocol_check():
    check(sha256(H8.read_bytes().replace(b"\r\n",b"\n")).hexdigest()==PROTOCOL,"Protocol drift")


def read_split(raw, guard, source, split):
    """Byte routing precedes even the first body decode. Preserve physical IDs."""
    rows=[]; counts=Counter()
    if source=="v101":
        selected=[p for p,s in guard.status.items() if s==split]
        for line_no,line in enumerate(guard.permitted_lines(raw, pages=selected),1):
            counts["physical_records"]+=1
            if line==b"\n":
                continue
            record,=parse(line)
            check(record.encode()==line,"v101 round-trip")
            check(guard.status[record.page]==split,"Split leak")
            rows.extend((record.page,line_no,t.ordinal,tuple(t.text)) for t in record.tokens())
            counts["records"]+=1
    elif source=="ZL3b":
        for line_no,page,m,line in ivtff.permitted_lines(raw,guard,counts):
            if guard.status[page]!=split or m[2] is None:
                continue
            body=line[m.end():].decode("ascii").rstrip("\r\n")
            check((m[0].decode("ascii")+body+line[len(m[0])+len(body):].decode("ascii")).encode("ascii")==line,
                  "ZL3b round-trip")
            rows.extend((page,line_no,i,word) for i,word in enumerate(ivtff.project(body,counts),1))
            counts["records"]+=1
    else:
        raise ValueError("Unknown source")
    counts["groups"]=len({guard.groups[r[0]] for r in rows})
    counts["tokens"]=len(rows)
    guard.check(r[0] for r in rows)
    return rows,dict(counts)


def input_split(raw,guard,split):
    data={}; scopes={}
    expected={"v101":(2838,686,24088,6123),"ZL3b":(3332,926,24588,6326)}
    side=SPLITS.index(split)
    for source in SOURCES:
        data[source],scopes[source]=read_split(raw[source],guard,source,split)
        s=scopes[source]; e=expected[source]
        check((s["records"],s["tokens"],s["groups"])==(e[side],e[side+2],(31,10)[side]),"Scope drift")
        if source=="ZL3b":
            check(s["closed_loci"]==1126 and s["outside_loci"]==1 and s["outside_pages"]==1,"ZL3b scope")
        else:
            check(s["physical_records"]==4486,"v101 scope")
    return data, scopes


def models():
    doc,_=load_panels()
    a=doc["panels"]["A"]["lexicons"]; b=doc["panels"]["B"]["lexicons"]
    roots={lang:a["A-"+lang] for lang in ALL}
    text={lang:words[:4000] for lang,words in corpora.load().items()}
    check(all(len(set(keys))==71 for keys in roots.values()),"Panel A budget")
    alphabet=sorted({c for words in [*text.values(),*roots.values()] for w in words for c in w})
    specs={}
    for lang in ALL:
        specs["dictionary",lang]=(roots[lang],roots[lang],b.get("B-"+lang))
        if lang in LANGS:
            specs["prose",lang]=(text[LANGS[lang]],roots[lang],b.get("B-"+lang))
    return alphabet,specs


# Worker globals only contain data belonging to that phase.
_W=None
def initialize(data,alphabet,specs,folder,groups=None):
    global _W
    mods={k:opt.Model(alphabet,c,r) for k,(c,r,b) in specs.items()}
    second={k:opt.Model(alphabet,c,b) for k,(c,r,b) in specs.items() if b is not None}
    _W=(data,alphabet,mods,second,folder,groups)


def fit_job(job):
    source,draw,family=job
    data, alphabet, mods, second, folder, _ = _W
    words=[r[-1] for r in data[source]]
    if draw:
        words=opt.shuffled(words,source,draw,"Development")
    slot_list=opt.slots(words,family)
    prepared=opt.Prepared(words,slot_list)
    result={}
    for (track,lang),model in sorted(mods.items()):
        key=f"{source}-{draw:02d}-{family}-{track}-{lang}"
        with gzip.GzipFile(filename=str(folder/(key+".jsonl.gz")),mode="wb",mtime=0) as trace:
            result[key]=opt.fit(prepared,model,source,draw,family,trace)
        b=prepared.evaluate(np.array(result[key]["values"]),second[track,lang]) if (track,lang) in second else None
        result[key].update(source=source,draw=draw,family=family,track=track,language=lang,
                           B_D=None if b is None else {"x":b["x"],"y":b["y"]})
    return result


def score_job(item):
    (source,draw,family), fitted=item
    data,alphabet,mods,second,_,groups=_W
    rows=data[source]
    words=[r[-1] for r in rows]
    if draw:
        words=opt.shuffled(words,source,draw,"Validation")
    profile=next(iter(fitted.values()))
    prepared=opt.Prepared(words,profile["slots"])
    indices=defaultdict(list)
    for row,word in zip(rows,words,strict=True):
        indices[groups[row[0]]].append(word)
    by_group={k:opt.Prepared(w,profile["slots"]) for k,w in sorted(indices.items())}
    result={}
    for key,learned in sorted(fitted.items()):
        k=(learned["track"],learned["language"])
        v=np.array(learned["values"],dtype=np.int32)
        check(learned["slots"]==profile["slots"],"Inconsistent slots")
        m=prepared.evaluate(v,mods[k])
        groupscores={g:p.evaluate(v,mods[k])["utility"] for g,p in by_group.items()}
        b=prepared.evaluate(v,second[k]) if k in second else None
        result[key]=dict(V=m,groups=groupscores,B_V=None if b is None else {"x":b["x"],"y":b["y"]})
    return result


def phase(function,jobs,init_args,workers,label):
    result={}
    # Executor.map yields deterministic order regardless of execution order.
    with ProcessPoolExecutor(max_workers=workers,initializer=initialize,initargs=init_args) as pool:
        for i,part in enumerate(pool.map(function,jobs,chunksize=1),1):
            check(not (set(result)&set(part)),"Duplicate fit")
            result.update(part)
            if i%10==0 or i==len(jobs):
                print(f"{label}: {i}/{len(jobs)}",flush=True)
    return result


def sign_test(diffs):
    observed=sum(diffs)
    # Include equality; integer signs, deterministic lexicographic enumeration.
    p=sum(sum(s*d for s,d in zip(signs,diffs))>=observed-1e-12
          for signs in product((-1,1),repeat=len(diffs)))/(2**len(diffs))
    return dict(mean=observed/len(diffs),p=p)


def mean(xs):
    xs=list(xs)
    return sum(xs)/len(xs)


def primary(fitted,scored):
    tests=[]
    for family in FAMILIES:
        def get(lang,draw):
            return scored[f"ZL3b-{draw:02d}-{family}-prose-{lang}"]
        for lang in sorted(LANGS):
            real=get(lang,0)
            others=[get(l,0) for l in sorted(LANGS) if l!=lang]
            null=[get(lang,d) for d in range(1,opt.N_NULL+1)]
            g=sorted(real["groups"])
            for contrast,comp in (("null",null),("other",others)):
                diffs=[real["groups"][k]-mean(x["groups"][k] for x in comp) for k in g]
                r=real["V"]
                directional=(all(r[x]>mean(c["V"][x] for c in comp) for x in ("x","y"))
                             and r["ce2"]<mean(c["V"]["ce2"] for c in comp))
                tests.append(dict(family=family,language=lang,contrast=contrast,**sign_test(diffs),
                                  direction=directional,groups=g,differences=diffs,
                                  monte_carlo_p=(1+sum(c["V"]["utility"]>=r["utility"] for c in comp))/
                                  (len(comp)+1) if contrast=="null" else None))
    for row,(q,b) in zip(tests,adjust([r["p"] for r in tests]),strict=True):
        row.update(q=q,bonferroni=b,passed=row["mean"]>0 and q<=.05 and b<=.05 and row["direction"])
    winners=[f"{f}/{l}" for f in FAMILIES for l in sorted(LANGS)
             if all(r["passed"] for r in tests if r["family"]==f and r["language"]==l)]
    return tests,winners


def features(word):
    ids={}
    pattern=[ids.setdefault(c,len(ids)) for c in word]
    return dict(length=len(word),distinct=len(ids),shape="-".join(map(str,pattern)),
                edge=int(word[0]==word[-1]),runs=sum(a==b for a,b in zip(word,word[1:])))


def examples(rows,learned,model):
    flags=opt.Prepared([r[-1] for r in rows],learned["slots"]).root_flags(
        np.array(learned["values"]),model)
    return canonical([Example(page,line,idx,features(w),"match" if flags[w] else "no-match")
                      for page,line,idx,w in rows])


def engine(args):
    if args.engine=="null":
        return NullReferenceEngine()
    return BecdaHttpV2Engine(args.becda_url,api_key=os.environ[args.becda_key_env],
                            semantic_env=args.semantic_env)


def stability(args,guard,folder,source,key,learned,model,D,V):
    family=f"v81-{source}-{learned['family']}-{learned['language']}"
    tenant=tenant_id(family,args.run_id)
    train,test=examples(D,learned,model),examples(V,learned,model)
    path=folder/(tenant+".jsonl")
    run=dict(task="Exp08",protocol_sha256=PROTOCOL,source=source,mapping=key,
             learn=SPLITS[0],predict=SPLITS[1])
    with RecordingEngine(BlindPrediction(engine(args)),path,guard,run,date=opt.SEED) as rec:
        decisions=exercise(rec,tenant,family,train,test)
    replay=ReplayEngine(path)
    again=exercise(replay,tenant,family,train,test)
    check(again==decisions and replay.pos==len(replay.entries),"Replay mismatch")
    result=assess(train,test,again,metrics(replay.entries)["tenants"][tenant])
    return dict(mapping=key,tenant=tenant,replay_identical=True,manifest=replay.doc,assessment=result)


def write_json(path,obj):
    path.write_bytes(opt.canonical(obj))


def table(path,rows):
    with path.open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader();w.writerows(rows)


def run(args,folder):
    protocol_check()
    guard=HoldoutGuard()
    check(len(guard.holdout_groups)==11 and not guard.log,"Lock drift")
    raw={"v101":RAW.read_bytes(),"ZL3b":green.checked(green.FILE.read_bytes())}
    check(sha256(raw["v101"]).hexdigest()==SOURCE,"v101 drift")
    alphabet,specs=models()
    D,scopeD=input_split(raw,guard,"Development")
    jobs=list(product(SOURCES,range(opt.N_NULL+1),FAMILIES))
    fitted=phase(fit_job,jobs,(D,alphabet,specs,folder),args.workers,"Development")
    check(len(fitted)==44*(opt.N_NULL+1) and
          all(x["evaluations"]==opt.RESTARTS*(opt.STEPS+1) for x in fitted.values()),"Budget drift")
    freeze=sha256(opt.canonical(fitted)).hexdigest()
    print("All Development fits frozen:",freeze,flush=True)
    # This is the only point where Validation body decoding starts.
    V,scopeV=input_split(raw,guard,"Validation")
    grouped=defaultdict(dict)
    for key,f in fitted.items():
        grouped[f["source"],f["draw"],f["family"]][key]=f
    scored=phase(score_job,[(j,grouped[j]) for j in jobs],
                 (V,alphabet,specs,folder,guard.groups),args.workers,"Validation")
    check(freeze==sha256(opt.canonical(fitted)).hexdigest(),"Frozen mapping drift")
    tests,winners=primary(fitted,scored)
    rows=[];controls=[]
    for key,f in sorted(fitted.items()):
        v=scored[key]
        r={k:f[k] for k in ("source","draw","family","track","language")}
        r.update({f"{s}_{k}":val for s,m in (("D",f["D"]),("V",v["V"])) for k,val in m.items()})
        r.update(B_D_x=None if f["B_D"] is None else f["B_D"]["x"],
                 B_D_y=None if f["B_D"] is None else f["B_D"]["y"],
                 B_V_x=None if v["B_V"] is None else v["B_V"]["x"],
                 B_V_y=None if v["B_V"] is None else v["B_V"]["y"])
        r["V_group_utility"]=json.dumps(v["groups"],sort_keys=True,separators=(",",":"))
        (controls if f["draw"] else rows).append(r)
    tasks={}
    for source in SOURCES:
        key=min((k for k,f in fitted.items() if f["source"]==source and f["draw"]==0 and f["track"]=="prose"),
                key=lambda k:(-scored[k]["V"]["utility"],fitted[k]["family"],fitted[k]["language"]))
        f=fitted[key];c,r,_=specs[f["track"],f["language"]]
        tasks[source]=stability(args,guard,folder,source,key,f,opt.Model(alphabet,c,r),D[source],V[source])
    check(not guard.log,"Holdout access")
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    table(out/"mapping_comparison.csv",rows)
    table(out/"generalization_controls.csv",controls)
    slot_catalog={}
    compact={}
    for key,f in sorted(fitted.items()):
        slot_id=f"{f['source']}-{f['draw']:02d}-{f['family']}"
        slot_catalog.setdefault(slot_id,f["slots"])
        check(slot_catalog[slot_id]==f["slots"],"Slot catalog drift")
        compact[key]=dict({k:v for k,v in f.items() if k not in ("slots","values")},slot_id=slot_id)
    write_json(out/"learned_mappings.json",dict(alphabet=alphabet,freeze_sha256=freeze,
                                                slot_catalog=slot_catalog,fits=compact))
    files={n:sha256((out/n).read_bytes()).hexdigest() for n in
           ("mapping_comparison.csv","generalization_controls.csv","learned_mappings.json")}
    summary=dict(protocol_sha256=PROTOCOL,seed=opt.SEED,restarts=opt.RESTARTS,steps=opt.STEPS,
                 null_draws=opt.N_NULL,evaluations=sum(f["evaluations"] for f in fitted.values()),
                 sources=dict(v101=SOURCE,ZL3b=green.PIN,panels=PANELS_SHA,corpora=corpora.PIN),
                 freeze_sha256=freeze,guard=guard.manifest(),holdout_access=guard.log,
                 exclusions=dict(v101=962,ZL3b=1126,f116v=1),scope=dict(D=scopeD,V=scopeV),
                 primary=tests,winners=winners,H0_retained=not winners,tasks=tasks,files=files,
                 engine=args.engine)
    write_json(out/"summary.json",summary)
    check(all(p.stat().st_size<5*1024**2 for p in out.iterdir() if p.is_file()),"Public size limit")
    print("Exp08 complete:",winners,flush=True)


def arguments(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine",choices=("null","becda"),default="null")
    p.add_argument("--becda-url",default="http://127.0.0.1:8085")
    p.add_argument("--becda-key-env",default="BECDA_API_KEY")
    p.add_argument("--semantic-env")
    p.add_argument("--run-id")
    p.add_argument("--workers",type=int,default=20)
    p.add_argument("--out",type=Path)
    p.add_argument("--ledgers",type=Path)
    args=p.parse_args(argv)
    check(1<=args.workers<=24,"Worker count must be 1-24")
    if args.engine=="becda":
        check(args.run_id and args.run_id!="null" and args.semantic_env,"Fresh run ID and semantic env required")
        tenant_id("v81-ZL3b-F2-tur",args.run_id)
        check(args.out is not None and not args.out.resolve().is_relative_to(ROOT) and not args.out.exists(),
              "Live output requires fresh external folder")
        check(args.becda_key_env in os.environ and os.environ[args.semantic_env]=="0","Missing live configuration")
    else:
        args.run_id="null"
        args.out=args.out or OUT
    if args.ledgers:
        check(not args.ledgers.resolve().is_relative_to(ROOT),"Private ledgers outside repo")
    return args


def main(argv=None):
    args=arguments(argv)
    if args.ledgers:
        args.ledgers.mkdir(parents=True,exist_ok=False)
        run(args,args.ledgers)
    else:
        with tempfile.TemporaryDirectory(prefix="exp08-") as tmp:
            run(args,Path(tmp))


if __name__=="__main__":
    main()
