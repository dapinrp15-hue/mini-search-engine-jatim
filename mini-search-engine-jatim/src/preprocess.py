"""Praproses korpus wisata & kuliner Jawa Timur (ID + EN).

Prinsip desain:
- Korpus bersih (data/clean) hanya NORMALISASI ringan (teks tetap alami),
  supaya bisa dipakai untuk lexical maupun embedding.
- Tokenisasi, stopword, dan stemming dilakukan saat indexing (analyzer),
  bukan disimpan permanen, agar mudah diganti saat eksperimen.
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

REQUIRED = ["doc_id", "title", "category", "region", "lang", "text",
            "source_name", "source_url", "license_or_access"]
VALID_LANG = {"id", "en"}
VALID_CAT = {"wisata", "kuliner"}

STOP_ID = set("""yang dan di ke dari dengan untuk pada adalah merupakan atau ini itu
serta sebagai dalam oleh karena juga yaitu seperti ada dapat akan telah sudah para
sebuah suatu antara bagi hingga saat sekitar lengkap""".split())
STOP_EN = set("""the a an and of in on at to for with is are was were be by as or its
it this that from which can who has have into one few where than due such also their
typically world""".split())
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
            issues.append((did, f"field kosong: {miss}")); continue
        if did in seen_id:
            issues.append((did, "doc_id duplikat")); continue
        if d["lang"] not in VALID_LANG:
            issues.append((did, f"lang tidak valid: {d['lang']}")); continue
        if d["category"] not in VALID_CAT:
            issues.append((did, f"kategori tidak valid: {d['category']}")); continue
        text = normalize_text(d["text"])
        title = normalize_text(d["title"])
        if len(text.split()) < min_words:
            issues.append((did, "teks terlalu pendek")); continue
        h = hashlib.md5(text.lower().encode()).hexdigest()
        if h in seen_hash:
            issues.append((did, "teks duplikat")); continue
        if guess_lang(text) != d["lang"]:
            issues.append((did, f"label lang={d['lang']} tapi teks tampak {guess_lang(text)}"))
        seen_id.add(did); seen_hash.add(h)
        clean.append({
            "doc_id": did, "title": title, "category": d["category"],
            "region": normalize_text(d["region"]), "lang": d["lang"],
            "text": text,
            "index_text": f"{title}. {text}",   # field yang di-index/di-embed
            "entity_group": groups.get(did) or d.get("entity_group"),
            "categories": [c.split(":", 1)[-1] for c in d.get("categories", [])],
            "source_name": d["source_name"], "source_url": d["source_url"],
            "license_or_access": d["license_or_access"],
        })
    return clean, issues


def drop_by_category(clean, pattern):
    """Buang dokumen yang salah satu kategorinya cocok pola regex + pasangan bahasa lainnya."""
    rx = re.compile(pattern, re.I)
    bad_groups = {d["entity_group"] for d in clean
                  if d["entity_group"] and any(rx.search(c) for c in d.get("categories", []))}
    keep, dropped = [], []
    for d in clean:
        bad = any(rx.search(c) for c in d.get("categories", [])) or d["entity_group"] in bad_groups
        (dropped if bad else keep).append(d)
    return keep, dropped


def drop_by_title(clean, titles_file):
    """Buang dokumen berdasarkan daftar judul (satu per baris, abaikan huruf besar/kecil, # = komentar)
    beserta pasangan bahasa lainnya (entity_group sama)."""
    bad = {l.strip().lower() for l in open(titles_file, encoding="utf-8")
           if l.strip() and not l.startswith("#")}
    bad_groups = {d["entity_group"] for d in clean if d["title"].lower() in bad and d["entity_group"]}
    keep, dropped = [], []
    for d in clean:
        is_bad = d["title"].lower() in bad or d["entity_group"] in bad_groups
        (dropped if is_bad else keep).append(d)
    return keep, dropped


def main(raw=None, out="data/clean/corpus_clean.json",
         groups="data/entity_groups.json", exclude=None, titles_file="data/exclude_titles.txt"):
    # pakai korpus hasil scraping bila ada, kalau tidak pakai sampel
    raw = raw or ("data/raw/corpus_jatim_raw.json"
                  if Path("data/raw/corpus_jatim_raw.json").exists()
                  else "data/raw/sample_jatim.json")
    print("Membaca:", raw)
    docs = json.load(open(raw, encoding="utf-8"))
    g = json.load(open(groups, encoding="utf-8")) if Path(groups).exists() else {}
    clean, issues = validate_and_clean(docs, g)
    rx_file = Path("data/exclude_category_regex.txt")
    if not exclude and rx_file.exists():   # regex tersimpan: tidak perlu mengetik ulang
        lines = [l.strip() for l in open(rx_file, encoding="utf-8") if l.strip() and not l.startswith("#")]
        exclude = lines[0] if lines else None
        print(f"Memakai regex pembersihan dari {rx_file}")
    if exclude:
        clean, dropped = drop_by_category(clean, exclude)
        print(f"Dibuang karena kategori cocok /{exclude}/: {len(dropped)} dokumen. Contoh:",
              ", ".join(d["title"] for d in dropped[:8]))
    print(f"{len(docs)} dokumen mentah -> {len(clean)} bersih; {len(issues)} isu")
    if Path(titles_file).exists():
        clean, dropped = drop_by_title(clean, titles_file)
        print(f"Dibuang via {titles_file}: {len(dropped)} dokumen:",
              ", ".join(f"{d['title']} [{d['lang']}]" for d in dropped[:12]))

    # --- koreksi label kategori (kuliner salah berlabel wisata) ---
    OVERRIDE_KULINER = {
        "JATIM_0560", "JATIM_0569", "JATIM_0877", "JATIM_0878", "JATIM_0889",
        "JATIM_0891", "JATIM_0894", "JATIM_0570", "JATIM_0631",
    }
    for d in clean:
        cats = " ".join(d.get("categories", [])).lower()
        if d["doc_id"] in OVERRIDE_KULINER or "hidangan" in cats:
            d["category"] = "kuliner"

       # buang duplikat judul (mis. Kue putu muncul dua kali)
    seen, uniq = set(), []
    for d in clean:
        key = (d["title"].strip().lower(), d["lang"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(d)
    clean = uniq

        
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(clean, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"Korpus akhir: {len(clean)} dokumen "
          f"(ID={sum(d['lang']=='id' for d in clean)}, EN={sum(d['lang']=='en' for d in clean)})")
    for i in issues[:20]:
        print("  -", *i)
    if len(issues) > 20:
        print(f"  ... dan {len(issues) - 20} isu lain")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--exclude-category-regex", default=None,
                    help="regex nama kategori yang dibuang, mis. 'Tokoh|Penyanyi|Pemain'")
    main(exclude=ap.parse_args().exclude_category_regex)
