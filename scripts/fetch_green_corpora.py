"""Offline load() or --fetch to rebuild four pinned public prose extracts (curl)."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/manifests/green_corpora.json"
PIN = "73e482f484b2090b425907d025f1b4637936a63f7029d81663e1ac8d9d69de08"
LANGUAGES = ("tr", "la", "it", "fi")


def checked(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Corpus SHA-256 mismatch: stop, do not refresh pins")
    return data


def normalize(text, language):
    text = unicodedata.normalize("NFC", text)
    if language == "tr":
        text = text.translate(str.maketrans("Iİ", "ıi"))
    text = unicodedata.normalize("NFC", text.lower())
    return "".join(c if c.isalpha() else " " for c in text).split()


def extract(data, language, anchor):
    text = data.decode("utf-8-sig")
    if language == "tr":
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        text = "\n".join(line for line in text.splitlines()
                         if not re.match(r"^\s*\(\d+\)", line))
        text = re.sub(r"\([^()]*\)", " ", text)
    else:
        text = text.split("*** END OF THE PROJECT GUTENBERG")[0]
    words = normalize(text[text.index(anchor):], language)[:5000]
    if len(words) != 5000:
        raise ValueError("short source")
    return (" ".join(words) + "\n").encode("utf-8")


def load(fetch=False):
    sources = json.loads(checked(MANIFEST.read_bytes(), PIN))["sources"]
    corpora = {}
    for language in LANGUAGES:
        entry = sources[language]
        path = ROOT / "data/green_corpora" / (language + ".txt")
        if fetch:
            raw = subprocess.check_output([
                "curl", "-fsSL", "--max-time", "90", "--proto", "=https", entry["url"]
            ])
            data = extract(checked(raw, entry["raw_sha256"]), language, entry["anchor"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(checked(data, entry["sha256"]))
        data = checked(path.read_bytes(), entry["sha256"])
        words = data.decode("utf-8").split()
        if len(words) != 5000 or entry["status"] != "GREEN":
            raise ValueError("invalid corpus")
        corpora[language] = words
    return corpora


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="refetch and verify source bytes")
    print({lang: len(words) for lang, words in load(parser.parse_args().fetch).items()})
