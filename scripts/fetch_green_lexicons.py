"""Fetch the GREEN (CC-BY-4.0) CLDF lexicons for H6.2, pin them, build the panels.

    python -B scripts/fetch_green_lexicons.py            # download (if absent) and verify
    python -B scripts/fetch_green_lexicons.py --offline  # verify the local cache only
    python -B scripts/fetch_green_lexicons.py --pin      # first fetch: write the manifest

Raw releases go to data/lexicons/cache/ (gitignored; forms.csv is >5 MB).
data/manifests/green_lexicons.json pins every file by SHA-256. Any mismatch
stops. The derived, balanced panels go to data/lexicons/green_v6_2.json
(public, CC-BY-4.0 attribution inside). Files are fetched from immutable
release tags; the licence is checked in each release's cldf-metadata.json.
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]

from voynich.lexicon import multilingual as ml

CACHE = ROOT / "data/lexicons/cache"
MANIFEST = ROOT / "data/manifests/green_lexicons.json"
PANELS = ROOT / "data/lexicons/green_v6_2.json"
ACCESSED = "2026-12-14"
USER_AGENT = "voynich-open-research-fetch/1.0"


def url(dataset, path):
    spec = ml.DATASETS[dataset]
    return f"https://raw.githubusercontent.com/{spec['repository']}/{spec['tag']}/{path}"


def download(address, target):
    request = urllib.request.Request(address, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=120) as response:
        data = response.read()
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".part")
    tmp.write_bytes(data)
    tmp.replace(target)


def fetch(offline):
    files = {}
    for dataset in ml.DATASETS:
        for path in ml.FILES:
            target = CACHE / ml.folder_name(dataset) / path
            if not target.exists():
                if offline:
                    raise FileNotFoundError(f"Missing in cache: {target.relative_to(ROOT)}")
                download(url(dataset, path), target)
            data = target.read_bytes()
            files[dataset, path] = dict(path=path, url=url(dataset, path), bytes=len(data),
                                        sha256=hashlib.sha256(data).hexdigest())
    return files


def manifest_doc(files, panels_sha):
    datasets = []
    for dataset, spec in ml.DATASETS.items():
        datasets.append(dict(id=dataset, **spec, accessed=ACCESSED, class_="GREEN",
                             files=[files[dataset, p] for p in ml.FILES]))
    return {"schema": "voynich-green-lexicons/1", "datasets": datasets,
            "derived": dict(path="data/lexicons/green_v6_2.json", canonical_sha256=panels_sha,
                            license="CC-BY-4.0 (derived from the datasets above)")}


def panels_doc():
    panels, meta = ml.build(CACHE)
    doc = dict(schema="voynich-green-panels/1", seed=ml.SEED,
               license="CC-BY-4.0", attribution={k: v["citation"] for k, v in ml.DATASETS.items()},
               normalization=dict(segments=ml.SEGMENTS, chars=ml.CHARS,
                                  modifiers_removed="".join(sorted(ml.MODIFIERS)),
                                  boundaries_removed=sorted(ml.BOUNDARY),
                                  alphabet="".join(sorted(ml.ALPHABET)),
                                  rule="first form per Concepticon concept, file order"),
               panels={p: dict(meta[p], lexicons=panels[p]) for p in panels})
    return doc


def write_json(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                    "utf8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--pin", action="store_true", help="write a new manifest (first fetch only)")
    args = ap.parse_args(argv)
    files = fetch(args.offline)
    doc = panels_doc()
    sha = ml.canonical_sha256(doc)
    new = manifest_doc(files, sha)
    if args.pin:
        if MANIFEST.exists():
            raise FileExistsError("Manifest exists; pins are never rewritten")
        write_json(MANIFEST, new)
    elif json.loads(MANIFEST.read_text("utf8")) != new:
        raise ValueError("Cache or derived panels differ from data/manifests/green_lexicons.json")
    write_json(PANELS, doc)
    print("GREEN lexicons verified", sha)


if __name__ == "__main__":
    main()
