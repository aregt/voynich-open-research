"""Python 3.12, stdlib plus the checked private archive."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from split import build, balance

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT.parent / "archive/legacy-v1-v5"
MAN = ROOT / "data/manifests"
OUT = ROOT / "results/v5_3_alphabet"
sys.path.insert(0, str(ROOT / "src"))
from voynich.transcription.schema import parse
from voynich.alphabets.audit import measure, rules

RAW = "data/voynich_raw.txt"
FILES = [RAW, "data/AhmetArdic.pdf", "ata_morphology.py", "ata_turkic_engine.py",
         "src/ata_dictionary_v5.py", "data/330933_entries.json",
         "data/330933 (1)_entries.json", "data/old_turkic_merged.json"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def csv_bytes(rows):
    rows = list(rows)
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def main():
    expected = {s[66:]: s[:64] for s in (MAN/"manifest.sha256").read_text("utf8").splitlines()}
    hashes = {f:digest((ARCHIVE/f).read_bytes()) for f in FILES}
    if any(hashes[f] != expected[f] for f in FILES):
        raise ValueError("Archive changed")
    sys.path[:0] = [str(ARCHIVE), str(ARCHIVE/"src")]
    import ata_turkic_engine as engine
    import ata_morphology as morph
    import ata_dictionary_v5 as lex
    for module in (engine, morph, lex):
        if not Path(module.__file__).resolve().is_relative_to(ARCHIVE):
            raise ValueError("Unexpected module origin")
    raw = (ARCHIVE/RAW).read_bytes()
    records = list(parse(raw))
    if b"".join(r.encode() for r in records) != raw:
        raise ValueError("Round trip failed")
    labels, layouts, layers = defaultdict(list), Counter(), Counter()
    for r in records:
        labels[r.label].append(r.raw_line)
        layouts[("rose/" if r.page == "rose" else "folio/") + r.layout] += 1
        layers[r.layer] += 1
    lock = build(MAN/"split_draft.csv")
    sections = balance(lock, Counter(r.page for r in records))
    frozen = csv_bytes(lock)
    pin = "fe165b54e2d78581cb1ded2d8fdc8b8a687480995d8b995daff0e719a4da86b2"
    if (digest(frozen) != pin or frozen != (MAN/"split_locked.csv").read_bytes()
            or (MAN/"split_locked.sha256").read_bytes() != (pin+"  split_locked.csv\n").encode()):
        raise ValueError("Lock mismatch, do not reassign or overwrite")
    doc = dict(schema=1, inputs=hashes, labels=len(labels), layouts=layouts, layers=layers,
               duplicates={k:v for k,v in labels.items() if len(v)>1},
               split_sha256=digest(frozen), section_records=sections,
               groups=Counter(r["status"] for r in lock))
    ata, morphology = engine.ATATurkicEngine(), morph.ATAMorphology()
    dev = [r for r in records if r.page in {"22v","75v","108r"}]
    outputs = {"rules.csv":csv_bytes(rules(ata.mapping))}
    for scope, rows, dictionary in [("dev3",dev,lex.ATADictionaryV5()), ("all",records,None)]:
        doc[scope], glyphs, hist, conditional = measure(rows, ata, morphology, dictionary)
        if conditional:
            outputs["dev3_by_length.csv"] = csv_bytes(conditional)
        if scope == "all":
            common = {g["char"] for g in glyphs if g["char"] not in ".,-="
                      and 100*g["body"] >= doc[scope]["token_chars"]}
            reference = set("yc8sao9e4hk712nmC")
            doc["v101_check"] = dict(observed=sorted(common), reference=sorted(reference),
                                     symmetric_difference=sorted(common ^ reference))
        outputs[scope+"_glyphs.csv"] = csv_bytes(glyphs)
        outputs[scope+"_paths.csv"] = csv_bytes(hist)
    outputs["file_inventory.csv"] = csv_bytes(
        dict(codepoint=f"U+{ord(c):04X}", count=n)
        for c,n in sorted(Counter(raw.decode()).items()))
    outputs["metrics.json"] = (json.dumps(doc, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in outputs.items():
        (OUT/name).write_bytes(data)
    print("V5.3", digest(outputs["metrics.json"]))


if __name__ == "__main__":
    main()
