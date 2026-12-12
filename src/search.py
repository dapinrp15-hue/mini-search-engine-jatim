import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from src.dense_index import DEFAULT_MODEL, DenseIndex
from src.lexical_index import BM25Index, TfidfIndex
from src.retrieval_utils import doc_text, expand_query, preprocess

PROCESSED_CORPUS = Path("data/processed/corpus_processed.json")
CLEAN_CORPUS = Path("data/clean/corpus_clean.json")
RAW_CORPUS = Path("data/raw/sample_jatim.json")
INDEX_DIR = Path("data/index")
_state: dict = {}


def _load_corpus() -> list[dict]:
    for path in (PROCESSED_CORPUS, CLEAN_CORPUS, RAW_CORPUS):
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError("Tidak ada file korpus yang ditemukan.")


def _get_state() -> dict:
    if not _state:
        docs = _load_corpus()
        ids = [d["doc_id"] for d in docs]
        texts = [doc_text(d) for d in docs]
        bm25 = BM25Index(k1=1.5, b=0.75).fit(ids, [preprocess(t) for t in texts])
        tfidf = TfidfIndex().fit(texts)
        _state.update(docs=docs, ids=ids, texts=texts, bm25=bm25, tfidf=tfidf, dense=None)
    return _state


def _get_dense(model_name: str = DEFAULT_MODEL) -> DenseIndex:
    s = _get_state()
    if s["dense"] is None or s["dense"].model_name != model_name:
        s["dense"] = DenseIndex.load_or_build(
            s["ids"], s["texts"], INDEX_DIR, model_name=model_name
        )
    return s["dense"]


def rrf(rank_lists: list[list[int]], k: int = 60) -> dict[int, float]:
    fused = defaultdict(float)
    for rl in rank_lists:
        for r, i in enumerate(rl, 1):
            fused[i] += 1.0 / (k + r)
    return fused


def get_scores(
    query: str,
    mode: str = "bm25",
    model_name: str = DEFAULT_MODEL,
    use_expansion: bool = False,
) -> np.ndarray:
    q_proc = expand_query(query) if use_expansion else query
    s = _get_state()
    if mode == "bm25":
        return s["bm25"].score(preprocess(q_proc))
    if mode == "tfidf":
        return s["tfidf"].score(q_proc)
    if mode == "dense":
        return _get_dense(model_name).score(q_proc)
    if mode == "hybrid":
        bm = s["bm25"].score(preprocess(q_proc))
        r1 = [int(i) for i in np.argsort(-bm) if bm[i] > 0]
        dense_scores = _get_dense(model_name).score(q_proc)
        r2 = [int(i) for i in np.argsort(-dense_scores)]
        rank_lists = [rl for rl in (r1, r2) if rl]
        fused = rrf(rank_lists) if rank_lists else {}
        out = np.zeros(len(s["ids"]), dtype=np.float64)
        for i, v in fused.items():
            out[i] = v
        return out
    raise ValueError(f"Mode tidak dikenal: {mode}")


def search_documents(
    query: str,
    mode: str = "bm25",
    k: int = 5,
    lang: str | None = None,
    category: str | None = None,
    model_name: str = DEFAULT_MODEL,
    use_expansion: bool = False,
) -> list[dict]:
    s = _get_state()
    docs = s["docs"]
    scores = get_scores(
        query, mode=mode, model_name=model_name, use_expansion=use_expansion
    )
    order = np.argsort(-scores)
    results = []
    for idx in order:
        i = int(idx)
        sc = float(scores[i])
        if mode in ("bm25", "tfidf") and sc <= 0:
            continue
        d = docs[i]
        if lang and d.get("lang") != lang:
            continue
        if category and d.get("category") != category:
            continue
        results.append({
            "rank": len(results) + 1,
            "doc_id": d["doc_id"],
            "title": d["title"],
            "lang": d["lang"],
            "category": d["category"],
            "region": d["region"],
            "score": sc,
            "source_name": d.get("source_name", ""),
            "source_url": d.get("source_url", ""),
            "snippet": d["text"][:180] + ("..." if len(d["text"]) > 180 else ""),
        })
        if len(results) >= k:
            break
    return results


def search_with_scores(query: str, mode: str = "bm25", k: int = 5):
    docs = _get_state()["docs"]
    id_to_idx = {d["doc_id"]: idx for idx, d in enumerate(docs)}
    items = search_documents(query, mode=mode, k=k)
    return [(id_to_idx[item["doc_id"]], item["score"]) for item in items]


def search(query: str, mode: str = "bm25", k: int = 5) -> list[str]:
    return [item["doc_id"] for item in search_documents(query, mode=mode, k=k)]


def main():
    ap = argparse.ArgumentParser(description="Pencarian wisata & kuliner Jawa Timur")
    ap.add_argument("query", help="Kueri pencarian (ID atau EN)")
    ap.add_argument("--mode", default="bm25", choices=["bm25", "tfidf", "dense", "hybrid"])
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--lang", default=None, choices=["id", "en"])
    ap.add_argument("--category", default=None, choices=["wisata", "kuliner"])
    ap.add_argument("--expand", action="store_true", help="Aktifkan query expansion lintas bahasa")
    args = ap.parse_args()

    if args.mode in ("dense", "hybrid"):
        _get_dense()
    t0 = time.perf_counter()
    results = search_documents(
        args.query,
        mode=args.mode,
        k=args.k,
        lang=args.lang,
        category=args.category,
        use_expansion=args.expand,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000

    print(f'\nKueri: "{args.query}" | mode={args.mode} | {elapsed_ms:.1f} ms')
    if not results:
        print("  (tidak ada dokumen yang cocok)")
        return
    for r in results:
        print(
            f"{r['rank']}. [{r['doc_id']}] {r['title']} "
            f"({r['lang']}, {r['category']}, {r['region']}) skor={r['score']:.4f} | "
            f"Sumber: {r['source_name']} ({r['source_url']})"
        )


if __name__ == "__main__":
    main()