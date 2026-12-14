"""Fetch the byte-pinned CC0 release. Never decode the manuscript here."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "data/transcriptions/ZL3b-n.txt"
MANIFEST = ROOT / "data/manifests/green_transcriptions.json"
URL = "https://www.voynich.nu/data/ZL3b-n.txt"
MIRROR = ("https://raw.githubusercontent.com/matthewdgreen/cipher_benchmark/main/"
          "benchmark/unsolved/sources/voynich/transcriptions/ZL3b-n.txt")
PIN = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
RIGHTS = "https://voynich.nu/roadmap.html#cop"


def verify(data):
    if hashlib.sha256(data).hexdigest() != PIN or not data.startswith(b"#=IVTFF Eva- 2.0 "):
        raise ValueError("ZL3b release mismatch")
    return dict(schema="voynich-green-transcriptions/1", id="ZL3b", release="2025-05-13",
                authors=["René Zandbergen", "Gabriel Landini"], format="IVTFF Eva- 2.0",
                file=FILE.name, sha256=PIN, bytes=len(data), url=URL, mirror=MIRROR,
                retrieved_from="mirror", mirror_git_blob="2a4533ab9bdfa85db9bad602d590978953055df1",
                digest_reference="https://depot.quantumlynxresearch.com/releases/"
                                 "88e258d1-cccb-4ad1-ae2a-e91c3d31b9bf",
                accessed="2026-12-14", license="CC0-1.0", classification="GREEN",
                rights=RIGHTS, scope="Transliterations listed by voynich.nu, not fonts or images",
                verification="Publisher CC0 statement and exact native release digest checked")


def checked(data):
    if verify(data) != json.loads(MANIFEST.read_text("utf8")):
        raise ValueError("Unexpected transcription manifest")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--offline", action="store_true")
    group.add_argument("--mirror", action="store_true")
    group.add_argument("--source", type=Path, help="Already downloaded binary release")
    args = parser.parse_args()
    if args.source:
        data = args.source.read_bytes()
    elif args.offline:
        data = FILE.read_bytes()
    else:
        with urllib.request.urlopen(MIRROR if args.mirror else URL, timeout=60) as response:
            data = response.read()
    doc = verify(data)
    if MANIFEST.exists():
        checked(data)
    elif args.offline:
        raise FileNotFoundError(MANIFEST)
    else:
        MANIFEST.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", "utf8", newline="\n")
    if not args.offline:
        FILE.parent.mkdir(parents=True, exist_ok=True)
        FILE.write_bytes(data)
    print(FILE.name, PIN)


if __name__ == "__main__":
    main()
