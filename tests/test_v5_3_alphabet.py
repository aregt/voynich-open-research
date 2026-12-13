"""Public invariants, no private corpus needed."""
import csv
import hashlib
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/v5_3_alphabet"
MAN = ROOT / "data/manifests"
sys.path[:0] = [str(ROOT/"src"), str(ROOT)]
from voynich.transcription.schema import parse
from voynich.alphabets.audit import measure, position, stats
from experiments.exp02_v5_3_alphabet_audit.split import build, D, V, H, X

PIN = "fe165b54e2d78581cb1ded2d8fdc8b8a687480995d8b995daff0e719a4da86b2"


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


class Audit(unittest.TestCase):
    doc = json.loads((OUT/"metrics.json").read_text("utf8"))

    def test_identity_and_roundtrip(self):
        raw = "<a.1>é..b \tΩ\r\n<a.1>c\n<rose.label_2>x".encode()
        rows = list(parse(raw))
        self.assertEqual(b"".join(r.encode() for r in rows), raw)
        self.assertEqual([r.key for r in rows],
                         [hashlib.sha256(raw).hexdigest()+f":{n}" for n in (1,2,3)])
        self.assertEqual([r.layer for r in rows], ["P","P","L"])
        self.assertEqual([(t.ordinal,t.start,t.end,t.text) for t in rows[0].tokens()],
                         [(1,0,1,"é"),(2,3,4,"b"),(3,6,7,"Ω")])
        with self.assertRaises(ValueError):
            list(parse(b"<bad>x"))

    def test_layout(self):
        rows = parse(b"<x.radial.1>a\n<rose.outer_ring>b\n<x.spiral_1>c\n<x.center>d")
        self.assertEqual([(r.layout,r.layer) for r in rows],
                         [(k,"U") for k in ("radial","circular","spiral","other")])
        self.assertEqual(self.doc["duplicates"], {"67v2.outer_ring_east_1":[1587,1591],
                                                "67v2.outer_ring_east_2":[1588,1592]})
        self.assertEqual(self.doc["labels"],4484)
        self.assertEqual(sum(self.doc["layouts"].values()),4486)
        self.assertEqual(self.doc["layers"],{"P":3978,"L":138,"U":370})

    def test_loss_fixture(self):
        class Engine:
            mapping = {"x":["a","b"]}

            def transcribe(self, word):
                return ["a","b"] if "x" in word else [""]

        class Morph:
            def analyze(self, sound):
                return sound,"",""

        data, glyphs, _, _ = measure(list(parse(b"<p.1>zxz.z.x")), Engine(), Morph())
        self.assertEqual((data["affected"],data["empty"],data["chars_lost"]),(2,1,3))
        self.assertEqual(data["projected_types"],2)
        self.assertEqual([position(i,3) for i in range(3)],["initial","medial","final"])
        self.assertEqual(next(g for g in glyphs if g["char"]=="z")["single"],1)
        self.assertEqual(stats(range(1,21))["p95"],19)

    def test_rules_and_fingerprint(self):
        rules = read(OUT/"rules.csv")
        self.assertEqual({r["sign"] for r in rules},set("oay8d94217skmnr"))
        self.assertEqual(len(rules),15)
        self.assertTrue(all(r["pdf_page"] and r["project_interpretation"] and
                            r["raw_code_bridge"]=="unverified" for r in rules))
        self.assertEqual(self.doc["v101_check"]["symmetric_difference"],[])
        self.assertEqual(len(self.doc["v101_check"]["observed"]),17)

    def test_accounting(self):
        for scope, reference in [("dev3",(111,915,798,761,9,579,272)),
                                 ("all",(4486,38242,30381,28539,437,12464,3188))]:
            d = self.doc[scope]
            self.assertEqual(tuple(d[k] for k in ("lines","tokens","affected","alpha_affected",
                                                  "empty","raw_types","projected_types")),reference)
            glyphs = read(OUT/f"{scope}_glyphs.csv")
            for g in glyphs:
                self.assertEqual(ord(g["char"]),int(g["codepoint"][2:],16))
                if g["action"]!="separator":
                    self.assertEqual(sum(int(g[p]) for p in ("initial","medial","final","single")),
                                     int(g["body"]))
            self.assertEqual(sum(int(g["body"]) for g in glyphs if g["action"]=="dropped"),
                             d["chars_lost"])
            hist = read(OUT/f"{scope}_paths.csv")
            paths = [int(r["paths"]) for r in hist for _ in range(int(r["tokens"]))]
            self.assertEqual((len(paths),sum(paths),stats(paths)),
                             (d["tokens"],d["paths"],d["legacy_paths"]))
            self.assertEqual(d["nonempty_paths"]["min"],0)
        self.assertEqual(sum(len(chr(int(r["codepoint"][2:],16)).encode())*int(r["count"])
                             for r in read(OUT/"file_inventory.csv")),244430)

    def test_short_roots(self):
        for name in ("dev3_paths","dev3_by_length"):
            rows = read(OUT/f"{name}.csv")
            self.assertEqual([sum(int(r[k]) for r in rows)
                              for k in ("tokens","matched","selected_short")],[915,446,347])
        self.assertEqual(self.doc["dev3"]["selected_two"],332)
        self.assertNotIn("matched",self.doc["all"])

    def test_lock(self):
        path = MAN/"split_locked.csv"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),PIN)
        self.assertEqual((MAN/"split_locked.sha256").read_text().strip(),PIN+"  split_locked.csv")
        self.assertEqual(self.doc["split_sha256"],PIN)
        rows = read(path)
        self.assertEqual(rows,[{k:str(v) for k,v in r.items()} for r in build(MAN/"split_draft.csv")])
        self.assertEqual(Counter(r["status"] for r in rows),{D:31,V:10,H:11})
        self.assertTrue(all(r["status"]==D for r in rows if r["forced_by"]))
        pages = [p for r in rows for p in r["pages"].split("|")]
        self.assertEqual(len(pages),len(set(pages)))
        self.assertEqual(set(pages),{p for r in read(MAN/"split_draft.csv") for p in r["pages"].split("|")})
        groups = {r["group"]:r for r in rows}
        for key in ("67-68","85-86-rose","19-22","75-84","108-111"):
            self.assertEqual(groups[key]["status"],D)
        self.assertEqual(self.doc["section_records"]["All"],{D:2838,V:686,H:962,X:0})
        for section, counts in self.doc["section_records"].items():
            for status, n in counts.items():
                self.assertEqual(sum(int(r["physical_records"]) for r in rows
                                     if r["status"]==status and section in ("All",r["section"])),n)
