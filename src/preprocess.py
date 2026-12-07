"""Praproses korpus wisata & kuliner Jawa Timur (ID + EN).

Prinsip desain:
- Korpus bersih hanya NORMALISASI ringan (teks tetap alami),
  supaya bisa dipakai untuk lexical maupun embedding.
- Tokenisasi, stopword, dan stemming dilakukan saat indexing (analyzer),
  bukan disimpan permanen, agar mudah diganti saat eksperimen.
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

REQUIRED = [
    "doc_id", "title", "category", "region", "lang", "text",
    "source_name", "source_url", "license_or_access",
]
VALID_LANG = {"id", "en"}
VALID_CAT = {"wisata", "kuliner"}

STOP_ID = set(
    """yang dan di ke dari dengan untuk pada adalah merupakan atau ini itu
serta sebagai dalam oleh karena juga yaitu seperti ada dapat akan telah sudah para
sebuah suatu antara bagi hingga saat sekitar lengkap""".split()
)
STOP_EN = set(
    """the a an and of in on at to for with is are was were be by as or its
it this that from which can who has have into one few where than due such also their
typically world""".split()
)
STOPWORDS = STOP_ID | STOP_EN

_URL = re.compile(r"https?://\S+")
_WS = re.compile(r"\s+")
_TOKEN = re.compile(r"[a-z0-9]+")


def normalize_text(s: str) -> str:
    """NFKC, samakan tanda kutip/dash, buang URL & whitespace berlebih."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = _URL.sub(" ", s)
    return _WS.sub(" ", s).strip()


def tokenize(text: str, remove_stopwords: bool = True, stemmer=None):
    """Analyzer leksikal: lowercase -> token alfanumerik -> stopword -> (stem)."""
    toks = _TOKEN.findall(text.lower())
    if remove_stopwords:
        toks = [t for t in toks if t not in STOPWORDS]
    if stemmer is not None:
        toks = [stemmer(t) for t in toks]
    return toks


def get_indonesian_stemmer():
    """Stemmer Sastrawi bila terpasang (pip install PySastrawi); else None."""
    try:
        from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
        return StemmerFactory().create_stemmer().stem
    except ImportError:
        return None


def guess_lang(text: str) -> str:
    toks = _TOKEN.findall(text.lower())
    a = sum(t in STOP_ID for t in toks)
    b = sum(t in STOP_EN for t in toks)
    return "id" if a >= b else "en"


def validate_and_clean(docs, groups=None, min_words=10):
    """Return (clean_docs, issues). Dokumen bermasalah dicatat di issues."""
    groups = groups or {}
    clean, issues, seen_id, seen_hash = [], [], set(), set()
    for d in docs:
        did = d.get("doc_id", "?")
        miss = [k for k in REQUIRED if not str(d.get(k, "")).strip()]
        if miss:
            issues.append((did, f"field kosong: {miss}"))
            continue
        if did in seen_id:
            issues.append((did, "doc_id duplikat"))
            continue
        if d["lang"] not in VALID_LANG:
            issues.append((did, f"lang tidak valid: {d['lang']}"))
            continue
        if d["category"] not in VALID_CAT:
            issues.append((did, f"kategori tidak valid: {d['category']}"))
            continue
        text = normalize_text(d["text"])
        title = normalize_text(d["title"])
        if len(text.split()) < min_words:
            issues.append((did, "teks terlalu pendek"))
            continue
        h = hashlib.md5(text.lower().encode()).hexdigest()
        if h in seen_hash:
            issues.append((did, "teks duplikat"))
            continue
        if guess_lang(text) != d["lang"]:
            issues.append((did, f"label lang={d['lang']} tapi teks tampak {guess_lang(text)}"))
        seen_id.add(did)
        seen_hash.add(h)
        clean.append({
            "doc_id": did,
            "title": title,
            "category": d["category"],
            "region": normalize_text(d["region"]),
            "lang": d["lang"],
            "text": text,
            "index_text": f"{title}. {text}",
            "entity_group": groups.get(did),
            "source_name": d["source_name"],
            "source_url": d["source_url"],
            "license_or_access": d["license_or_access"],
        })
    return clean, issues


def load_raw_docs(raw_dir: str = "data/raw") -> list[dict]:
    docs = []
    for p in sorted(Path(raw_dir).glob("*.json")):
        with open(p, "r", encoding="utf-8") as f:
            docs.extend(json.load(f))
    return docs


def save_processed(clean_docs: list[dict], out_path: str) -> None:
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(clean_docs, f, ensure_ascii=False, indent=2)


def main(
    raw_dir: str = "data/raw",
    out: str = "data/clean/corpus_clean.json",
    processed_out: str = "data/processed/corpus_processed.json",
    groups: str = "data/entity_groups.json",
):
    docs = load_raw_docs(raw_dir)
    g = {}
    if Path(groups).exists():
        with open(groups, "r", encoding="utf-8") as f:
            g = json.load(f)
    clean, issues = validate_and_clean(docs, g)
    save_processed(clean, out)
    save_processed(clean, processed_out)
    print(f"{len(docs)} dokumen mentah -> {len(clean)} bersih; {len(issues)} isu")
    for i in issues:
        print("  -", *i)


if __name__ == "__main__":
    main()