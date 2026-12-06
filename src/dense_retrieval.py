"""Dense retrieval multibahasa + hybrid (RRF). BELUM dijalankan di sini (butuh unduh model).
Jalankan di Colab / lokal dengan internet:
    pip install sentence-transformers faiss-cpu
    PYTHONPATH=src python src/dense_retrieval.py
"""
import numpy as np
from sentence_transformers import SentenceTransformer

from bm25_baseline import BM25, load
from evaluate import load_qrels, load_queries, evaluate, mean

MODEL = "intfloat/multilingual-e5-small"  # alternatif: paraphrase-multilingual-MiniLM-L12-v2
docs = load()
ids = [d["doc_id"] for d in docs]
model = SentenceTransformer(MODEL)

# e5 butuh prefix "passage: " / "query: " (hapus prefix bila memakai model paraphrase-*)
D = model.encode(["passage: " + d["index_text"] for d in docs], normalize_embeddings=True)
np.save("data/clean/doc_embeddings.npy", D)


def dense_search(q, k=10):
    v = model.encode(["query: " + q], normalize_embeddings=True)[0]
    s = D @ v                       # cosine (vektor ternormalisasi)
    top = np.argsort(-s)[:k]
    return [(ids[i], float(s[i])) for i in top]


def rrf(*rankings, k=60, top=10):
    score = {}
    for r in rankings:
        for rank, (d, _) in enumerate(r, 1):
            score[d] = score.get(d, 0) + 1 / (k + rank)
    return sorted(score.items(), key=lambda x: -x[1])[:top]


bm = BM25(docs)
queries, qrels = load_queries(), load_qrels()
systems = {
    "BM25": lambda q: bm.search(q, 10),
    "Dense": lambda q: dense_search(q, 10),
    "Hybrid-RRF": lambda q: rrf(bm.search(q, 10), dense_search(q, 10)),
}
for name, fn in systems.items():
    run = {q["query_id"]: [d for d, _ in fn(q["query"])] for q in queries}
    rows = evaluate(run, qrels, queries, k=5)
    print(f"{name:12} P@5={mean(rows,'P@5'):.3f} R@5={mean(rows,'R@5'):.3f} "
          f"MRR={mean(rows,'MRR'):.3f} MAP={mean(rows,'AP'):.3f} nDCG@5={mean(rows,'nDCG@5'):.3f}")
