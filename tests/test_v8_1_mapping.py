"""Exp08 lock, exact scoring, split isolation, deterministic replay and hygiene."""
from collections import Counter
from hashlib import sha256
from http.server import ThreadingHTTPServer
import csv
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"src"),str(ROOT/"tests")]
from experiments.exp08_v8_1_mapping import run
from test_v6_0_core import MockBecda, banned_patterns
from voynich.mapping import optimizer as opt
from voynich.evaluation.holdout import HOLDOUT, HoldoutAccessError
import numpy as np


class Mapping(unittest.TestCase):
    def setUp(self):
        self.words=list(map(tuple, ("aba","ab","abc","abc","caba","baa","aaa")))
        self.model=opt.Model("abc",["abc","aba","baa"],["abc","aba"])

    def test_preregistration(self):
        run.protocol_check()
        self.assertEqual((opt.SEED,opt.RESTARTS,opt.STEPS,opt.N_NULL),(20261218,8,200,50))
        if (ROOT/".git").exists():
            git=lambda *args: subprocess.check_output(["git",*args],cwd=ROOT)
            name=run.H8.relative_to(ROOT).as_posix()
            commit="a2f81d2f12589774bfec3781e79b3c333e2811a8"
            self.assertEqual(sha256(git("show",commit+":"+name)).hexdigest(),run.PROTOCOL)
            self.assertEqual(git("diff","--name-only",commit+"^",commit).decode().splitlines(),[name])
            self.assertFalse(git("ls-tree","-r",commit,"src/voynich/mapping",
                                 "experiments/exp08_v8_1_mapping","results/v8_1_mapping"))

    def test_exact_prefix_and_entropy(self):
        words=self.words
        slots=opt.slots(words,"F1")
        prep=opt.Prepared(words,slots)
        vals=np.array([0,1,2])
        got=prep.evaluate(vals,self.model)
        expected=[any("".join(w).startswith(r) for r in ("abc","aba")) for w in words]
        self.assertEqual(got["x"],sum(expected)/len(words))
        types=set(words)
        self.assertEqual(got["y"],sum(any("".join(w).startswith(r) for r in ("abc","aba"))
                                      for w in types)/len(types))
        for n,name in ((2,"ce2"),(3,"ce3")):
            grams=[tuple("abc".index(c) for c in w[i:i+n]) for w in words for i in range(len(w)-n+1)]
            self.assertAlmostEqual(got[name],sum(self.model.loss[n-2][g] for g in grams)/len(grams))
        self.assertEqual(got["utility"],2*(got["x"]+got["y"])-(got["ce2"]+got["ce3"])/2)

    def test_determinism_and_loss(self):
        for family in run.FAMILIES:
            prep=opt.Prepared(self.words,opt.slots(self.words,family))
            trace=BytesIO()
            a=opt.fit(prep,self.model,"fixture",0,family,trace,restarts=2,steps=12)
            self.assertEqual(sha256(trace.getvalue()).hexdigest(),a["trace_sha256"])
            self.assertEqual(len(trace.getvalue().splitlines()),26)
            b=opt.fit(prep,self.model,"fixture",0,family,restarts=2,steps=12)
            self.assertEqual(opt.canonical(a),opt.canonical(b))
            self.assertEqual(a["evaluations"],26)
            self.assertEqual(len(a["mapping"]),len(a["slots"]))
            self.assertEqual(len(a["slots"]),3+24*(family=="F2"))
            for w in self.words+[("a","@123;","Z")]:
                result=opt.transform(w,a["mapping"],a["slots"])
                self.assertEqual(len(result),len(w))
            self.assertIn(opt.UNKNOWN,opt.transform(("Z",),a["mapping"],a["slots"]))
            flags=prep.root_flags(np.array(a["values"]),self.model)
            for word,hit in flags.items():
                mapped=opt.transform(word,a["mapping"],a["slots"])
                self.assertEqual(hit,any(mapped.startswith(r) for r in ("abc","aba")))
            v=opt.score([("Z","a")],a,self.model)
            self.assertEqual(v["unseen"],1)
        for draw in (1,2):
            s=opt.shuffled(self.words,"fixture",draw,"Development")
            self.assertEqual(list(map(Counter,s)),list(map(Counter,self.words)))
            self.assertEqual(s,opt.shuffled(self.words,"fixture",draw,"Development"))

    def test_hash_seed(self):
        script=("from experiments.exp08_v8_1_mapping import run;"
                "o=run.opt;w=list(map(tuple,['aba','abc','cba','aba','ba']));"
                "m=o.Model('abc',['abc','aba'],['abc']);"
                "p=o.Prepared(w,o.slots(w,'F2'));"
                "import sys;sys.stdout.buffer.write(o.canonical(o.fit(p,m,'fixture',0,'F2',restarts=2,steps=10)))")
        results=[subprocess.check_output([sys.executable,"-B","-c",script],cwd=ROOT,
                                         env=dict(os.environ,PYTHONHASHSEED=s)) for s in ("17","901")]
        self.assertEqual(*results)

    def test_holdout_and_validation_poisoning(self):
        guard=run.HoldoutGuard()
        closed=[p for p,s in guard.status.items() if s==HOLDOUT]
        d="1r"
        v=next(p for p,s in guard.status.items() if s=="Validation")
        self.assertEqual(len({guard.groups[p] for p in closed}),11)
        for source in run.SOURCES:
            def line(page,body):
                if source=="v101":
                    return b"<"+page.encode()+b".1>"+body+b"\n"
                return b"<f"+page.encode()+b">\n<f"+page.encode()+b".1,@P0>"+body+b"\n"
            raw=b"".join(line(p,b"\xff") for p in closed)+line(d,b"abc.aba")+line(v,b"\xff")
            if source=="ZL3b":
                raw+=b"<f116v>\xff\n<f116v.1,@Lx>\xff\n"
            rows,counts=run.read_split(raw,guard,source,"Development")
            other,_=run.read_split(raw.replace(line(v,b"\xff"),line(v,b"cba.aaa")),
                                   guard,source,"Development")
            self.assertEqual(rows,other)
            self.assertEqual([r[-1] for r in rows],[tuple("abc"),tuple("aba")])
            def train(records):
                w=[r[-1] for r in records]
                return opt.canonical(opt.fit(opt.Prepared(w,opt.slots(w,"F2")),self.model,source,
                                             0,"F2",restarts=2,steps=10))
            self.assertEqual(train(rows),train(other))
            if source=="ZL3b":
                self.assertEqual(counts["closed_loci"],len(closed))
                self.assertEqual(counts["outside_loci"],1)
            with self.assertRaises(HoldoutAccessError):
                run.read_split(raw+line("999r",b"\xff"),guard,source,"Development")
        self.assertEqual(guard.log,[])

    def test_sign_flip(self):
        self.assertEqual(run.sign_test([1]*10)["p"],1/1024)
        self.assertEqual(run.sign_test([-1]*10)["p"],1)
        self.assertEqual(run.sign_test([0]*10)["p"],1)


class Evidence(unittest.TestCase):
    def test_mock_cli_and_blind_prediction(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),MockBecda)
        MockBecda.memory.clear();MockBecda.log.clear()
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{"EXP08_TEST_KEY":MockBecda.key,
                                                                              "EXP08_TEST_SEMANTIC":"0"}):
                folder=Path(tmp)
                args=run.arguments(["--engine","becda","--becda-url",f"http://127.0.0.1:{server.server_port}",
                                    "--becda-key-env","EXP08_TEST_KEY","--semantic-env","EXP08_TEST_SEMANTIC",
                                    "--run-id","mock","--out",str(folder/"out")])
                guard=run.HoldoutGuard()
                d=next(p for p,s in guard.status.items() if s=="Development")
                v=next(p for p,s in guard.status.items() if s=="Validation")
                D=[(d,i,1,tuple("abc")) for i in range(1,7)]
                V=[(v,i,1,tuple("abc")) for i in range(1,4)]
                model=opt.Model("abc",["abc"],["abc"])
                learned=dict(family="F1",language="tur",slots=opt.slots([tuple("abc")],"F1"),
                             values=[0,1,2])
                result=run.stability(args,guard,folder,"ZL3b","fixture",learned,model,D,V)
                self.assertTrue(result["replay_identical"])
                self.assertEqual(result["assessment"]["metrics"]["records"],3)
                self.assertEqual(result["assessment"]["learned"],6)
                self.assertTrue(result["manifest"]["run"]["engine"]["semantic_flag_checked"])
                self.assertFalse(result["manifest"]["run"]["holdout_access"])
        finally:
            server.shutdown();server.server_close();thread.join()

    def test_private_paths(self):
        with self.assertRaises(ValueError):
            run.arguments(["--ledgers",str(ROOT)])
        with self.assertRaises(ValueError):
            run.arguments(["--engine","becda"])


class Results(unittest.TestCase):
    def test_published_evidence(self):
        summary=json.loads((run.OUT/"summary.json").read_bytes())
        self.assertEqual(summary["evaluations"],44*51*1608)
        self.assertEqual(summary["exclusions"],dict(v101=962,ZL3b=1126,f116v=1))
        self.assertFalse(summary["holdout_access"])
        for n,d in summary["files"].items():
            self.assertEqual(sha256((run.OUT/n).read_bytes()).hexdigest(),d)
        learned=json.loads((run.OUT/"learned_mappings.json").read_bytes())
        fit={}
        for key,row in learned["fits"].items():
            r=dict(row)
            r["slots"]=learned["slot_catalog"][r.pop("slot_id")]
            r["values"]=[learned["alphabet"].index(c) for c in r["mapping"]]
            self.assertEqual(len(r["slots"]),len(r["values"]))
            base_count={"ZL3b":96,"v101":156}[r["source"]]
            self.assertEqual(len(r["slots"]),base_count+24*(r["family"]=="F2"))
            self.assertEqual(len({tuple(x) for x in r["slots"]}),len(r["slots"]))
            self.assertEqual(r["evaluations"],1608)
            fit[key]=r
        self.assertEqual(sha256(opt.canonical(fit)).hexdigest(),summary["freeze_sha256"])
        self.assertEqual(len(fit),2244)
        self.assertEqual(len(learned["slot_catalog"]),204)
        for source in run.SOURCES:
            for family in run.FAMILIES:
                for draw in range(51):
                    cell=[f for f in fit.values() if (f["source"],f["family"],f["draw"])==(source,family,draw)]
                    self.assertEqual({f["language"] for f in cell if f["track"]=="prose"},set(run.LANGS))
                    self.assertEqual({f["language"] for f in cell if f["track"]=="dictionary"},set(run.ALL))
        self.assertEqual(len(summary["primary"]),16)
        self.assertEqual(summary["H0_retained"],not summary["winners"])
        for task in summary["tasks"].values():
            self.assertTrue(task["replay_identical"])
            self.assertFalse(task["manifest"]["run"]["holdout_access"])
        scored={}
        for file,n in (("mapping_comparison.csv",44),("generalization_controls.csv",2200)):
            with (run.OUT/file).open(encoding="utf8") as f:
                rows=list(csv.DictReader(f))
                self.assertEqual(len(rows),n)
                self.assertTrue(all(int(r["V_tokens"])>0 for r in rows))
                for r in rows:
                    key=f"{r['source']}-{int(r['draw']):02d}-{r['family']}-{r['track']}-{r['language']}"
                    scored[key]=dict(V={k:float(r["V_"+k]) for k in ("x","y","ce2","utility")},
                                     groups=json.loads(r["V_group_utility"]))
        tests,winners=run.primary(fit,scored)
        self.assertEqual(tests,summary["primary"])
        self.assertEqual(winners,summary["winners"])
        for p in run.OUT.iterdir():
            self.assertLess(p.stat().st_size,5*1024**2)
            self.assertNotIn(".jsonl",p.name)
            self.assertIsNone(banned_patterns().search(p.read_bytes()),p.name)


if __name__=="__main__":
    unittest.main()
