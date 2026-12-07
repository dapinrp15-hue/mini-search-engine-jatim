import json
import re
from pathlib import Path

def preprocess(text: str) -> list[str]:
    """Case folding, hapus tanda baca, normalisasi spasi, lalu tokenisasi."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text.split()

def load_docs (raw_dir: str = "data/raw") -> list [dict]:
    """Baca semua JSON di data/raw/. Nanti bisa diganti ke data/prepocessed/."""
    docs = []
    for p in sorted(Path(raw_dir).glob("*.json")):
        with open(p, "r", encoding="utf-8") as f:
            docs.extend(json.load(f))
    return docs

def doc_text(doc: dict) -> str:
    """Teks yang diindeks: judul + isi."""
    return f"{doc['title']}. {doc['text']}"

_PAIRS = [
    # kuliner: jenis masakan dan bahan
    ("bakso", "meatball"), ("sup", "soup"), ("sate", "satay"),
    ("ayam", "chicken"), ("sapi", "beef"), ("bebek", "duck"),
    ("ikan", "fish"), ("udang", "shrimp"), ("nasi", "rice"),
    ("mie", "noodle"), ("tahu", "tofu"), ("telur", "egg"),
    ("kuah", "broth"), ("goreng", "fried"), ("pedas", "spicy"),
    ("makanan", "food"), ("kuliner", "culinary"),
    # wisata: jenis tempat
    ("gunung", "mount"), ("pantai", "beach"), ("danau", "lake"),
    ("kawah", "crater"), ("pulau", "island"), ("candi", "temple"),
    ("wisata", "tourism"), ("matahari", "sun"), ("terbit", "sunrise"),
    ("savana", "savanna"), ("hutan", "forest"),
]

GLOSSARY: dict[str, list[str]] = {}
for _id, _en in _PAIRS:
    GLOSSARY.setdefault(_id, []).append(_en)
    GLOSSARY.setdefault(_en, []).append(_id)


def expand_query(query: str) -> str:
    """Tambahkan padanan kata lintas bahasa ke kueri (query expansion)."""
    words = query.lower().split()
    extra = []
    for w in words:
        for t in GLOSSARY.get(w.strip(".,!?"), []):
            if t not in words and t not in extra:
                extra.append(t)
    return " ".join([query] + extra)