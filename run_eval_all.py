import time
import tracemalloc

from src.evaluate import evaluate, load_qrels, load_queries, mean
from src.search import _get_dense, _get_state, search


def main():
    queries = load_queries("eval/queries.csv")
    qrels = load_qrels("eval/qrels.csv")
    _get_state()

    modes = ["bm25", "tfidf", "dense", "hybrid"]
    print(
        f"{'Mode':10} {'P@5':>7} {'R@5':>7} {'MRR':>7} {'MAP':>7} {'nDCG@5':>8} {'Lat(ms)':>9} {'PeakMB':>8}"
    )
    print("-" * 74)

    for mode in modes:
        tracemalloc.start()
        if mode in ("dense", "hybrid"):
            _get_dense()

        t0 = time.perf_counter()
        run = {q["query_id"]: search(q["query"], mode=mode, k=10) for q in queries}
        elapsed_ms = ((time.perf_counter() - t0) * 1000) / max(len(queries), 1)

        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_mb = peak_bytes / (1024 * 1024)

        rows = evaluate(run, qrels, queries, k=5)
        print(
            f"{mode:10} "
            f"{mean(rows, 'P@5'):7.3f} " #ketepatan
            f"{mean(rows, 'R@5'):7.3f} " #banyak dokumen relevan
            f"{mean(rows, 'MRR'):7.3f} " #kecepatan jawaban
            f"{mean(rows, 'AP'):7.3f} " #ketepatan letak
            f"{mean(rows, 'nDCG@5'):8.3f} " #kualitas
            f"{elapsed_ms:9.2f} "
            f"{peak_mb:8.2f}"
        )


if __name__ == "__main__":
    main()