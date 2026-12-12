"""Praproses & analyzer korpus wisata & kuliner Jawa Timur (ID + EN).

Prinsip desain:
- Korpus (data/clean -> data/processed/corpus_processed.json) hanya mendapat
  normalisasi ringan agar teks tetap alami untuk lexical maupun embedding.
- Tokenisasi, stopword, dan stemming dilakukan saat indexing (analyzer),
  bukan disimpan permanen, agar mudah diganti saat eksperimen.
"""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

REQUIRED = [
    "doc_id",
    "title",
    "category",
    "region",
    "lang",
    "text",
    "source_name",
    "license_or_access",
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

_URL = re.compile(r"https?://\S+|www\.\S+")
_WS = re.compile(r"\s+")
_TOKEN = re.compile(r"[a-z0-9]+")


def normalize_text(s: str | None) -> str:
  """NFKC, samakan tanda kutip/dash, buang URL & whitespace berlebih."""
  s = unicodedata.normalize("NFKC", s or "")
  s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
  s = s.replace("\u2013", "-").replace("\u2014", "-")
  s = _URL.sub(" ", s)
  return _WS.sub(" ", s).strip()


def tokenize(
    text: str,
    remove_stopwords: bool = True,
    stemmer=None,
    lang: str | None = None,
) -> list[str]:
  """Analyzer leksikal: lowercase -> token alfanumerik -> stopword -> (stem)."""
  toks = _TOKEN.findall((text or "").lower())
  if remove_stopwords:
    if lang == "id":
      stops = STOP_ID
    elif lang == "en":
      stops = STOP_EN
    else:
      stops = STOPWORDS
    toks = [t for t in toks if t not in stops]
  if stemmer is not None:
    toks = [stemmer(t) for t in toks]
  return toks


def get_indonesian_stemmer():
  """Stemmer Sastrawi bila terpasang (pip install PySastrawi); else None."""
  try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

    return StemmerFactory().create_stemmer().stem
  except Exception:
    return None


def guess_lang(text: str) -> str:
  """Perkiraan bahasa sederhana berbasis stopword ID vs EN."""
  toks = _TOKEN.findall((text or "").lower())
  a = sum(t in STOP_ID for t in toks)
  b = sum(t in STOP_EN for t in toks)
  if a == 0 and b == 0:
    return "id"
  return "id" if a >= b else "en"


OPTIONAL = ["source_url", "entity_group"]


def validate_and_clean(
    docs: list[dict], groups: dict | None = None, min_words: int = 10
):
  """Return (clean_docs, issues). Field opsional kosong tetap lolos (dicatat di issues)."""
  groups = groups or {}
  clean, issues, seen_id, seen_hash = [], [], set(), set()

  for idx, d in enumerate(docs):
    did = str(d.get("doc_id") or f"ROW_{idx}")
    miss = [k for k in REQUIRED if not normalize_text(d.get(k))]
    if miss:
      issues.append((did, f"field kosong: {miss}"))
      continue
    if did in seen_id:
      issues.append((did, "doc_id duplikat"))
      continue

    lang = str(d["lang"]).strip().lower()
    cat = str(d["category"]).strip().lower()
    if lang not in VALID_LANG:
      issues.append((did, f"lang tidak valid: {d['lang']}"))
      continue
    if cat not in VALID_CAT:
      issues.append((did, f"kategori tidak valid: {d['category']}"))
      continue

    title = normalize_text(d["title"])
    text = normalize_text(d["text"])
    region = normalize_text(d["region"])

    if len(text.split()) < min_words:
      issues.append((did, f"teks terlalu pendek (<{min_words} kata)"))
      continue

    h = hashlib.md5(text.lower().encode("utf-8")).hexdigest()
    if h in seen_hash:
      issues.append((did, "teks duplikat"))
      continue

    opt_empty = [k for k in OPTIONAL if not normalize_text(d.get(k))]
    if opt_empty:
      issues.append((did, f"field opsional kosong: {opt_empty}"))

    guessed = guess_lang(text)
    if guessed != lang:
      issues.append((did, f"label lang={lang} tapi teks tampak {guessed}"))

    seen_id.add(did)
    seen_hash.add(h)

    clean.append({
        "doc_id": did,
        "title": title,
        "category": cat,
        "region": region,
        "lang": lang,
        "text": text,
        "index_text": f"{title}. {text}",
        "entity_group": groups.get(did) or normalize_text(d.get("entity_group")) or None,
        "source_name": normalize_text(d["source_name"]),
        "source_url": normalize_text(d.get("source_url")),
        "license_or_access": normalize_text(d["license_or_access"]),
    })

  return clean, issues


def main(
    raw: str | None = None,
    out: str = "data/processed/corpus_processed.json",
    groups: str = "data/entity_groups.json",
):
  if raw is None:
    if Path("data/clean/corpus_clean.json").exists():
      raw = "data/clean/corpus_clean.json"
    elif Path("data/raw/corpus_jatim_raw.json").exists():
      raw = "data/raw/corpus_jatim_raw.json"
    else:
      raw = "data/raw/sample_jatim.json"

  print("Membaca:", raw)
  docs = json.loads(Path(raw).read_text(encoding="utf-8"))
  g = json.loads(Path(groups).read_text(encoding="utf-8")) if Path(groups).exists() else {}

  clean, issues = validate_and_clean(docs, g)
  out_path = Path(out)
  out_path.parent.mkdir(parents=True, exist_ok=True)
  out_path.write_text(
      json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8"
  )

  print(f"{len(docs)} dokumen input -> {len(clean)} bersih; {len(issues)} isu")
  print(f"Tersimpan ke: {out_path}")
  for i in issues[:20]:
    print("  -", *i)
  if len(issues) > 20:
    print(f"  ... dan {len(issues) - 20} isu lain")


if __name__ == "__main__":
  main()