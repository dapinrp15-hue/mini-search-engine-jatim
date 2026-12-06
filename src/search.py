import argparse
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from src.dense_index import DenseIndex
from src.lexical_index import BM25Index, TfidfIndex
from src.retrieval_utils import doc_text, load_docs, preprocess

INDEX_DIR = Path ("data/index")
_state: dict = {}

def _get_state() -> dict:
    if not _state:
        docs = load_docs()
        ids = [d["doc_id"] for d in docs]
        texts = [doc_text(d) for d in docs]
        bm25 = BM25Index(k1=1.5, b=0.75).fit(ids,[preprocess(t) for t in texts])
        tfidf = TfidfIndex().fit(texts)
        _state.update(docs=docs, ids=ids, texts=texts, bm25=bm25, tfidf=tfidf, dense=None)
    return _state

def _get_dense() -> DenseIndex:
    s = _get_state()
    if s["dense"] is None:
        s["dense"] = DenseIndex.load_or_build(s["ids"], s["texts"], INDEX_DIR)
    return s["dense"]


def rrf(rank_lists: list[list[int]], k: int = 60) -> dict[int, float]:
    fused = defaultdict(float)
    for rl in rank_lists:
        for r, i in enumerate(rl, 1):
            fused[i] += 1 / (k + r)
    return fused

def get_scores(query: str, mode: str) -> np.ndarray:
    s = _get_state()
    if mode == "bm25":
        return s["bm25"].score(preprocess(query))
    if mode == "tfidf":
        return s["tfidf"].score(query)
    if mode == "dense":
        return _get_dense().score(query)
    if mode == "hybrid":
        r1 = np.argsort(-s["bm25"].score(preprocess(query))).tolist()
        r2 = np.argsort(-_get_dense().score(query)).tolist()
        fused = rrf([r1, r2])
        out = np.zeros(len(s["ids"]))
        for i, v in fused.items():
            out[i] = v
        return out
    raise ValueError(f"mode tidak dikenal: {mode}")

def search_with_scores(query: str, mode: str = "bm25", k: int = 5):
    scores = get_scores(query, mode)
    top = np.argsort(-scores)[:k]
    if mode in ("bm25", "tfidf"):
        top = [i for i in top if scores[i] > 0]
    return [(int(i), float(scores[i])) for i in top]

def search(query: str, mode: str = "bm25", k: int = 5) -> list[str]:
    """Antarmuka untuk Tahap D: kembalikan daftar doc_id berurutan."""
    ids = _get_state()["ids"]
    return [ids[i] for i, _ in search_with_scores(query, mode, k)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--mode", default="bm25", choices=["bm25", "tfidf", "dense", "hybrid"])
    ap.add_argument("--k", type=int, default=5)
    args = ap.parse_args()

    docs = _get_state()["docs"]
    if args.mode in ("dense", "hybrid"):
        _get_dense()
    t = time.perf_counter()
    results = search_with_scores(args.query, args.mode, args.k)
    ms = (time.perf_counter() - t) * 1000

    print(f'\nKueri: "{args.query}" | mode={args.mode} | {ms:.1f} ms')
    if not results:
        print(" (tidak ada dokumen yang cocok)")
    for rank, (i, sc) in enumerate(results, 1):
        d = docs[i]
        print(f"{rank}. [{d['doc_id']}] {d['title']} ({d['lang']}, {d['category']}, {d['region']}) skor={sc:.4f}")

if __name__ == "__main__":
    main()