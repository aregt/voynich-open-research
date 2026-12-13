"""Reconstruct lock from draft metadata only. Layfield & Davis, Table 5."""
import csv
import hashlib
from collections import Counter, defaultdict

D, V, H, X = "Development", "Validation", "Prospective Hold-out", "External Validation"
DRAFT = "1f2bec7bcda1b3ddc4a3bf081d45f4da8ddf5b18e669a1eabbb64ce90164085a"


def sheets():
    for q in range(1, 8):
        for offset in range(4):
            pair = (8*q - 7 + offset, 8*q - offset)
            yield q, [str(f) for f in pair if f != 12]
    yield 8, ["57", "66"]
    yield 8, ["58", "65"]
    for q, first, last in [(9, 67, 68), (10, 69, 70), (11, 71, 72), (12, 73, 73),
                           (13, 75, 84), (14, 85, 86), (15, 87, 90), (17, 93, 96),
                           (19, 99, 102), (20, 103, 116)]:
        for i in range((last-first)//2 + 1):
            if first+i == 109:
                continue
            yield q, (["85-86-rose"] if q == 14 else
                      sorted({str(first+i), str(last-i)}, key=int))


def build(path):
    canonical = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(canonical).hexdigest() != DRAFT:
        raise ValueError("Unexpected split draft")
    with path.open(encoding="utf8") as f:
        draft = {r["group"]: r for r in csv.DictReader(f)}
    rows, free = [], defaultdict(list)
    for q, ids in sheets():
        parts = [draft.pop(i) for i in ids]
        section = ("Herbal" if q <= 8 or q == 17 or ids[0] == "87" else
                   "Astronomical" if q <= 12 else
                   "Biological" if q == 13 else "Cosmological/Rosettes" if q == 14 else
                   "Pharmaceutical" if q < 20 else "Recipes")
        forced = [r["group"] for r in parts if not r["reason"].startswith("Deterministic")]
        row = dict(group="-".join(ids), quire=q, section=section,
                   pages="|".join(r["pages"] for r in parts),
                   physical_records=sum(int(r["physical_records"]) for r in parts),
                   status=D, forced_by="|".join(forced),
                   draft_status="|".join(r["status"] for r in parts))
        rows.append(row)
        if not forced:
            free[section].append(row)
    if draft:
        raise ValueError("Unassigned leaves")
    for section, pool in free.items():
        pool.sort(key=lambda r: hashlib.sha256(
            ("voynich-v5.1-wp02-20261213|" + r["group"]).encode()).digest())
        quota = 7 if section == "Herbal" else 1
        # Only one eligible biological sheet. Reserve for prospective evaluation.
        for r, status in zip(pool, ([H] if section == "Biological" else [V, H]*quota)):
            r["status"] = status
    return rows


def balance(rows, pages):
    totals = defaultdict(Counter)
    seen = set()
    for r in rows:
        names = r["pages"].split("|")
        if any(p not in pages or p in seen for p in names) or len(set(names)) != len(names):
            raise ValueError("Missing or duplicated panel")
        seen.update(names)
        if sum(pages[p] for p in names) != r["physical_records"]:
            raise ValueError(r["group"])
        for key in ("All", r["section"]):
            totals[key][r["status"]] += r["physical_records"]
    if seen != set(pages):
        raise ValueError("Incomplete coverage")
    return {k: {s: v[s] for s in (D,V,H,X)} for k,v in totals.items()}
