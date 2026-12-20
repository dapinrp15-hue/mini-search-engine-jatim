"""Dense retrieval multibahasa (sentence-transformers) dengan cache embedding.

Perbaikan dibanding versi lama:
- tidak langsung jalan saat di-import (bisa dipakai search.py / run_compare.py)
- pesan error jelas bila sentence-transformers / torch tidak terpasang
- embedding disimpan ke disk (data/cache_emb) -> encode 1000+ dokumen cukup sekali
- prefix 'query:'/'passage:' otomatis untuk model E5, tanpa prefix untuk model lain
"""
import hashlib
import re
import sys
from pathlib import Path

import numpy as np

DEFAULT_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"  # tanpa prefix, stabil
ALT_MODEL = "intfloat/multilingual-e5-small"              # lebih kecil, butuh prefix

INSTALL_HELP = """
[DENSE TIDAK BISA JALAN] Pustaka 'sentence-transformers' belum terpasang / gagal diimpor.
Penyebab paling umum: Python terlalu baru (3.13/3.14) sehingga PyTorch belum tersedia.
Solusi (pilih satu):
  A) Google Colab (paling mudah):  !pip install sentence-transformers  lalu jalankan skrip ini.
  B) Buat venv dengan Python 3.11/3.12:
       py -3.12 -m venv .venv ; .venv\\Scripts\\activate
       pip install sentence-transformers numpy scikit-learn
Detail error: {err}
"""


class HashingEncoder:
    """HANYA untuk uji alur program tanpa model (tidak benar-benar multibahasa!)."""
    name = "hashing-uji-saja"

    def __init__(self, dim=256):
        self.dim = dim

    def encode(self, texts, normalize_embeddings=True, batch_size=32, show_progress_bar=False):
        out = np.zeros((len(texts), self.dim), dtype="float32")
        for i, t in enumerate(texts):
            t = f" {t.lower()} "
            for j in range(len(t) - 2):
                out[i, int(hashlib.md5(t[j:j + 3].encode()).hexdigest(), 16) % self.dim] += 1
        n = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.maximum(n, 1e-9)


def load_encoder(model_name):
    if model_name == "hashing":
        print("PERINGATAN: encoder 'hashing' hanya untuk uji program, JANGAN dipakai di laporan.",
              file=sys.stderr)
        return HashingEncoder()
    try:
        from sentence_transformers import SentenceTransformer
    except Exception as e:  # ImportError, OSError (DLL torch), dll.
        raise SystemExit(INSTALL_HELP.format(err=repr(e)))
    return SentenceTransformer(model_name)


class DenseRetriever:
    def __init__(self, docs, model_name=DEFAULT_MODEL, cache_dir="data/cache_emb",
                 batch_size=32, encoder=None):
        self.docs = docs
        self.ids = [d["doc_id"] for d in docs]
        self.model_name = model_name
        self.enc = encoder or load_encoder(model_name)
        e5 = "e5" in model_name.lower()
        self.qp, self.dp = ("query: ", "passage: ") if e5 else ("", "")
        sig = hashlib.md5(("|".join(self.ids) + str(len(docs)) + "".join(
            d["index_text"][:50] for d in docs)).encode()).hexdigest()[:10]
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", model_name)
        cache = Path(cache_dir) / f"{slug}_{sig}.npy"
        if cache.exists():
            self.D = np.load(cache)
            print(f"[dense] embedding dimuat dari cache: {cache}", file=sys.stderr)
        else:
            print(f"[dense] meng-encode {len(docs)} dokumen (sekali saja, bisa beberapa menit)...",
                  file=sys.stderr)
            self.D = np.asarray(self.enc.encode(
                [self.dp + d["index_text"] for d in docs], normalize_embeddings=True,
                batch_size=batch_size, show_progress_bar=True), dtype="float32")
            cache.parent.mkdir(parents=True, exist_ok=True)
            np.save(cache, self.D)

    def search(self, query, k=10):
        v = np.asarray(self.enc.encode([self.qp + query], normalize_embeddings=True),
                       dtype="float32")[0]
        s = self.D @ v
        top = np.argsort(-s)[:k]
        return [(self.ids[i], float(s[i])) for i in top]


def rrf(*rankings, k=60, top=10):
    """Reciprocal Rank Fusion: gabung beberapa daftar peringkat tanpa normalisasi skor."""
    score = {}
    for r in rankings:
        for rank, (d, _) in enumerate(r, 1):
            score[d] = score.get(d, 0) + 1 / (k + rank)
    return sorted(score.items(), key=lambda x: -x[1])[:top]
