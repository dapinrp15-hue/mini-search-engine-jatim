from src.evaluate import evaluate, load_qrels, load_queries
from src.search import _get_dense, _get_state, search


def main():
    queries = load_queries("eval/queries.csv")
    qrels = load_qrels("eval/qrels.csv")
    _get_state()
    _get_dense()

    modes = ["bm25", "tfidf", "dense", "hybrid"]
    per_mode = {}
    for m in modes:
        run = {q["query_id"]: search(q["query"], mode=m, k=10) for q in queries}
        rows = evaluate(run, qrels, queries, k=5)
        per_mode[m] = {r["query_id"]: r for r in rows}

    print(
        f"{'QID':4} {'Type':16} {'BM25':>7} {'TFIDF':>7} {'Dense':>7} {'Hyb':>7}  {'Query'}"
    )
    print("-" * 86)
    for q in queries:
        qid = q["query_id"]
        b = per_mode["bm25"][qid]["nDCG@5"]
        t = per_mode["tfidf"][qid]["nDCG@5"]
        d = per_mode["dense"][qid]["nDCG@5"]
        h = per_mode["hybrid"][qid]["nDCG@5"]
        print(
            f"{qid:4} {q['type']:16} {b:7.3f} {t:7.3f} {d:7.3f} {h:7.3f}  {q['query'][:36]}"
        )

    print("\n--- Kueri dengan BM25 nDCG@5 < 0.60 (perlu perhatian) ---")
    weak_bm25 = [q for q in queries if per_mode["bm25"][q["query_id"]]["nDCG@5"] < 0.60]
    if not weak_bm25:
        print("Tidak ada kueri dengan BM25 nDCG@5 < 0.60.")
    for q in weak_bm25:
        qid = q["query_id"]
        top5 = search(q["query"], mode="bm25", k=5)
        rel_map = qrels.get(qid, {})
        print(
            f"{qid} ({q['query']}): nDCG@5={per_mode['bm25'][qid]['nDCG@5']:.3f} | "
            f"top5={[(d, rel_map.get(d, 0)) for d in top5]}"
        )


if __name__ == "__main__":
    main()