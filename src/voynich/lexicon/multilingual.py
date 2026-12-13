"""GREEN multilingual lexicons for H6.2 (V6.2, Research C).

Sources are CC-BY-4.0 CLDF releases (DR-002 Tier 1, balanced core). They are
fetched by scripts/fetch_green_lexicons.py, pinned by SHA-256 in
data/manifests/green_lexicons.json and never edited by hand.

Every form is read from the CLDF ``Segments`` column (IPA, one segment per
space) and mapped by one declared table to the Latin comparison alphabet that
the Voynich rule profiles produce after ``voynich.lexicon.match.norm``. The
same table applies to every language. An unknown segment stops the build.

Budget (ADR-001 Rule 6): every language of a panel gets the same concept set,
one key per concept (first form in file order), and then exactly the same
number of keys per key length (1..7, 8+). The target count per length is the
minimum over the panel languages; keys are drawn by SHA-256 rank. The V6.0
Old Turkic A-Z layer is subsampled to the same targets and labelled apart.
"""
import csv
import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

SEED = 20261215
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
MAX_BIN = 8

DATASETS = {
    "northeuralex": dict(
        repository="lexibank/northeuralex", tag="v4.1", license="CC-BY-4.0",
        citation="Dellert, J., Daneyko, T., Münch, A. et al. (2020). NorthEuraLex "
                 "(Version 0.9). Language Resources and Evaluation 54, 273-301. "
                 "https://doi.org/10.1007/s10579-019-09480-6"),
    "savelyevturkic": dict(
        repository="lexibank/savelyevturkic", tag="v2.1", license="CC-BY-4.0",
        citation="Savelyev, A. and Robbeets, M. (2020). Bayesian phylolinguistics infers "
                 "the internal structure and the time-depth of the Turkic language "
                 "family. Journal of Language Evolution 5(1), 39-53."),
}
FILES = ("cldf/cldf-metadata.json", "cldf/forms.csv", "cldf/languages.csv",
         "cldf/parameters.csv", "LICENSE")

# (lexicon id, dataset, CLDF Language_ID, family, label)
NEL = [("tur", "Turkic", "Turkish"), ("fin", "Uralic", "Finnish"),
       ("hun", "Uralic", "Hungarian"), ("khk", "Mongolic", "Khalkha Mongolian"),
       ("lat", "Italic", "Latin"), ("ita", "Italic", "Italian"),
       ("deu", "Germanic", "German"), ("pes", "Iranian", "Western Farsi"),
       ("arb", "Semitic", "Standard Arabic")]
PANELS = {
    "A": [(f"A-{i}", "northeuralex", i, fam, name) for i, fam, name in NEL] + [
        ("A-oui", "savelyevturkic", "OldUyghur", "Turkic", "Old Turkic (Clauson 1972)"),
        ("A-cum", "savelyevturkic", "CodexCumanicus", "Turkic", "Cuman (Codex Cumanicus)")],
    "B": [(f"B-{i}", "northeuralex", i, fam, name) for i, fam, name in NEL],
}
OLD_TURKIC_V6 = "oldturkic-v6"  # separately labelled YELLOW layer, never in a panel mean

# Declared IPA -> comparison alphabet. Multi-character segments first.
SEGMENTS = {"tʃ": "ç", "dʒ": "c", "tɕ": "ç", "ts": "ts", "pf": "pf"}
CHARS = {
    # vowels
    "a": "a", "ɐ": "a", "ɑ": "a", "ɒ": "a", "ã": "a",
    "e": "e", "ɛ": "e", "æ": "e", "ə": "e",
    "i": "i", "ɪ": "i", "ɨ": "ı", "ɯ": "ı",
    "o": "o", "ɔ": "o", "ø": "ö", "œ": "ö", "ɵ": "ö",
    "u": "u", "ʊ": "u", "y": "ü", "ʏ": "ü", "ɥ": "ü",
    # consonants
    "b": "b", "d": "d", "f": "f", "g": "g", "h": "h", "k": "k", "l": "l", "m": "m",
    "n": "n", "p": "p", "r": "r", "s": "s", "t": "t", "v": "v", "z": "z",
    "c": "k", "ɟ": "g", "q": "k", "ɢ": "g", "ɣ": "ğ", "ʁ": "r", "ɾ": "r",
    "x": "h", "χ": "h", "ħ": "h", "ç": "h", "ʕ": "", "ʔ": "",
    "ð": "d", "θ": "t", "ʃ": "ş", "ʒ": "j", "j": "y", "w": "v", "ʋ": "v",
    "ɮ": "l", "ʎ": "l", "ɲ": "n", "ɱ": "m", "ŋ": "n",
}
MODIFIERS = set("ːˑʰʲʷˠˤ")  # length, aspiration and secondary articulation
BOUNDARY = {"+", "_", "#"}
ALPHABET = set("abcçdefgğhıijklmnoöprsştuüvyz")
V6_MAP = str.maketrans({"ŋ": "n", "x": "h", "w": "v"})  # as CHARS maps IPA ŋ, x, w


class NormalizationError(ValueError):
    pass


def segment_key(segment):
    if segment in BOUNDARY:
        return ""
    if "/" in segment:  # CLDF source/target notation: keep the target
        segment = segment.split("/", 1)[1]
    base = "".join(ch for ch in unicodedata.normalize("NFD", segment)
                   if not unicodedata.combining(ch) and ch not in MODIFIERS)
    base = unicodedata.normalize("NFC", base)
    if base in SEGMENTS:
        return SEGMENTS[base]
    try:
        return "".join(CHARS[ch] for ch in base)
    except KeyError as e:
        raise NormalizationError(f"Undeclared segment {segment!r}") from e


def normalize(segments):
    """IPA segments (space-separated) -> comparison key. Length marks drop."""
    key = "".join(segment_key(s) for s in segments.split())
    if not set(key) <= ALPHABET:
        raise NormalizationError(f"Outside alphabet: {key!r}")
    return key


def canonical_v6(key):
    out = key.translate(V6_MAP)
    if not out or not set(out) <= ALPHABET:
        raise NormalizationError(f"V6.0 key outside alphabet: {key!r}")
    return out


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_dataset(folder):
    """Ordered (Language_ID, Concepticon_ID, key, form_id) from one CLDF release."""
    folder = Path(folder)
    meta = json.loads((folder / "cldf/cldf-metadata.json").read_text("utf8"))
    if meta.get("dc:license") != LICENSE:
        raise ValueError(f"Not CC-BY-4.0: {folder}")
    with (folder / "cldf/parameters.csv").open(encoding="utf8", newline="") as f:
        concept = {r["ID"]: r["Concepticon_ID"] for r in csv.DictReader(f)}
    with (folder / "cldf/forms.csv").open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            cid = concept.get(r["Parameter_ID"])
            if cid:
                yield r["Language_ID"], cid, r["Segments"], r["ID"]


def concept_keys(rows, wanted):
    """First form per (language, concept) in file order -> normalized key."""
    out = {lang: {} for lang in wanted}
    unknown = Counter()
    for lang, cid, segments, _ in rows:
        if lang not in out or cid in out[lang]:
            continue
        try:
            key = normalize(segments)
        except NormalizationError:
            unknown[lang] += 1
            continue
        if key:
            out[lang][cid] = key
    return out, unknown


def length_bin(key):
    return min(len(key), MAX_BIN)


def rank(panel, lexicon, key):
    data = f"{SEED}|{panel}|{lexicon}|{key}".encode("utf8")
    return hashlib.sha256(data).hexdigest()


def targets(keysets):
    """Minimum count per key-length bin over the panel languages (zero bins dropped)."""
    hist = [Counter(map(length_bin, keys)) for keys in keysets.values()]
    bins = sorted(set().union(*hist))
    return {b: n for b in bins if (n := min(h[b] for h in hist))}


def subsample(panel, lexicon, keys, target):
    """Exactly target[b] keys per length bin, by SHA-256 rank. Sorted output."""
    picked = []
    for b, n in sorted(target.items()):
        pool = sorted((k for k in set(keys) if length_bin(k) == b),
                      key=lambda k: rank(panel, lexicon, k))
        if len(pool) < n:
            raise ValueError(f"{lexicon} has {len(pool)} keys in length bin {b}, needs {n}")
        picked += pool[:n]
    return sorted(picked)


def build(cache):
    """GREEN panels from the pinned cache: equal concepts, K and length histogram."""
    rows = {name: list(read_dataset(Path(cache) / folder_name(name))) for name in DATASETS}
    panels, meta = {}, {}
    for panel, members in PANELS.items():
        langs = {}
        for _, ds, lang, *_ in members:
            langs.setdefault(ds, set()).add(lang)
        concepts, unknown = {}, Counter()
        for ds, wanted in sorted(langs.items()):
            got, bad = concept_keys(rows[ds], wanted)
            unknown.update({f"{ds}:{k}": v for k, v in bad.items()})
            concepts.update({(ds, lang): m for lang, m in got.items()})
        common = set.intersection(*(set(concepts[ds, lang]) for _, ds, lang, *_ in members))
        keysets = {lid: {concepts[ds, lang][c] for c in common}
                   for lid, ds, lang, *_ in members}
        target = targets(keysets)
        panels[panel] = {lid: subsample(panel, lid, keys, target)
                         for lid, keys in keysets.items()}
        meta[panel] = dict(concepts=len(common), concepticon_ids=sorted(common, key=int),
                           target_by_length={str(b): n for b, n in target.items()},
                           k=sum(target.values()), unnormalizable_forms=dict(unknown),
                           distinct_keys_before_balance={k: len(v) for k, v in keysets.items()},
                           members=[dict(lexicon=lid, dataset=ds, language_id=lang,
                                         family=fam, label=label)
                                    for lid, ds, lang, fam, label in members])
    return panels, meta


def old_turkic_layer(panel, keys, target):
    """V6.0 clean A-Z keys on the panel budget. YELLOW: local use only."""
    lid = f"{panel}-{OLD_TURKIC_V6}"
    return lid, subsample(panel, lid, {canonical_v6(k) for k in keys}, target)


def folder_name(dataset):
    return f"{dataset}-{DATASETS[dataset]['tag']}"


def profile(keys):
    """Initial letter distribution, mean key length and count of one lexicon."""
    keys = list(keys)
    return dict(keys=len(keys),
                mean_length=round(sum(map(len, keys)) / len(keys), 6) if keys else None,
                initial=dict(sorted(Counter(k[0] for k in keys).items())),
                length=dict(sorted(Counter(map(length_bin, keys)).items())))


def canonical_sha256(doc):
    data = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf8")).hexdigest()
