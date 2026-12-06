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
