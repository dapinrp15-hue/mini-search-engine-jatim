import argparse
import json
import math
import time
import tracemalloc
from pathlib import Path

from src.search import _get_dense, search_documents

DEFAULT_QRELS = Path("eval/qrels_jatim.json")
OUT_JSON = Path("reports/eval_summary.json")
OUT_MD = Path("reports/eval_results.md")


def precision_at_k(ranked_ids: list[str], relevant: dict[str, int], k: int) -> float:
    top_k = ranked_ids[:k]
    if not top_k:
        return 0.0
    hits = sum(1 for doc_id in top_k if relevant.get(doc_id, 0) > 0)
    return hits / k


def recall_at_k(ranked_ids: list[str], relevant: dict[str, int], k: int) -> float:
    rel_docs = {doc_id for doc_id, rel in relevant.items() if rel > 0}
    if not rel_docs:
        return 0.0
    hits = sum(1 for doc_id in ranked_ids[:k] if doc_id in rel_docs)
    return hits / len(rel_docs)


def map_at_k(ranked_ids: list[str], relevant: dict[str, int], k: int) -> float:
    rel_docs = {doc_id for doc_id, rel in relevant.items() if rel > 0}
    if not rel_docs:
        return 0.0
    hits = 0
    sum_prec = 0.0
    for rank, doc_id in enumerate(ranked_ids[:k], start=1):
        if doc_id in rel_docs:
            hits += 1
            sum_prec += hits / rank
    return sum_prec / len(rel_docs)


def mrr_at_k(ranked_ids: list[str], relevant: dict[str, int], k: int) -> float:
    for rank, doc_id in enumerate(ranked_ids[:k], start=1):
        if relevant.get(doc_id, 0) > 0:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(ranked_ids: list[str], relevant: dict[str, int], k: int) -> float:
    dcg = 0.0
    for idx, doc_id in enumerate(ranked_ids[:k], start=1):
        rel = relevant.get(doc_id, 0)
        if rel > 0:
            gain = (2**rel) - 1
            dcg += gain / math.log2(idx + 1)

    ideal_rels = sorted([r for r in relevant.values() if r > 0], reverse=True)[:k]
    idcg = 0.0
    for idx, rel in enumerate(ideal_rels, start=1):
        gain = (2**rel) - 1
        idcg += gain / math.log2(idx + 1)

    return (dcg / idcg) if idcg > 0 else 0.0


def evaluate_mode(qrels: list[dict], mode: str, k: int = 5) -> dict:
    if mode in ("dense", "hybrid"):
        _get_dense()

    tracemalloc.start()
    p_scores, r_scores, map_scores, mrr_scores, ndcg_scores, latencies_ms = (
        [],
        [],
        [],
        [],
        [],
        [],
    )
    error_cases = []

    for item in qrels:
        query = item["query"]
        relevant = item["relevant"]

        t0 = time.perf_counter()
        docs = search_documents(query=query, mode=mode, k=k)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        latencies_ms.append(elapsed_ms)

        ranked_ids = [d["doc_id"] for d in docs]
        p_val = precision_at_k(ranked_ids, relevant, k)
        r_val = recall_at_k(ranked_ids, relevant, k)
        map_val = map_at_k(ranked_ids, relevant, k)
        mrr_val = mrr_at_k(ranked_ids, relevant, k)
        ndcg_val = ndcg_at_k(ranked_ids, relevant, k)

        p_scores.append(p_val)
        r_scores.append(r_val)
        map_scores.append(map_val)
        mrr_scores.append(mrr_val)
        ndcg_scores.append(ndcg_val)

        if ndcg_val < 0.5:
            error_cases.append({
                "query_id": item["query_id"],
                "query": query,
                "lang": item.get("lang", ""),
                "ranked_ids": ranked_ids,
                "expected_relevant": list(relevant.keys()),
                "ndcg": round(ndcg_val, 4),
            })

    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    n = len(qrels)
    return {
        "mode": mode,
        "k": k,
        "num_queries": n,
        "p_at_k": round(sum(p_scores) / n, 4) if n else 0.0,
        "recall_at_k": round(sum(r_scores) / n, 4) if n else 0.0,
        "map_at_k": round(sum(map_scores) / n, 4) if n else 0.0,
        "mrr_at_k": round(sum(mrr_scores) / n, 4) if n else 0.0,
        "ndcg_at_k": round(sum(ndcg_scores) / n, 4) if n else 0.0,
        "avg_latency_ms": round(sum(latencies_ms) / n, 2) if n else 0.0,
        "peak_memory_mb": round(peak_bytes / (1024 * 1024), 2),
        "error_cases": error_cases,
    }


def write_markdown_report(summary: list[dict], out_path: Path) -> None:
    lines = [
        "# Hasil Evaluasi Retrieval — Mini Search Engine Jatim",
        "",
        "| Mode | K | P@K | Recall@K | MAP@K | MRR@K | nDCG@K | Avg Latency (ms) | Peak Mem (MB) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary:
        lines.append(
            f"| `{row['mode']}` | {row['k']} | {row['p_at_k']:.4f} | "
            f"{row['recall_at_k']:.4f} | {row['map_at_k']:.4f} | "
            f"{row['mrr_at_k']:.4f} | {row['ndcg_at_k']:.4f} | "
            f"{row['avg_latency_ms']:.2f} | {row['peak_memory_mb']:.2f} |"
        )

    lines.append("\n## Analisis Error (nDCG < 0.5)")
    for row in summary:
        lines.append(f"\n### Mode `{row['mode']}`")
        if not row["error_cases"]:
            lines.append("- Tidak ada kasus error dengan nDCG < 0.5.")
        else:
            for err in row["error_cases"]:
                lines.append(
                    f"- **{err['query_id']}** (`{err['lang']}`) *\"{err['query']}\"* "
                    f"— nDCG={err['ndcg']}, top hasil={err['ranked_ids']}, "
                    f"target relevan={err['expected_relevant']}"
                )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Jalankan evaluasi retrieval pada korpus Jatim")
    parser.add_argument("--qrels", default=str(DEFAULT_QRELS), help="Path file qrels JSON")
    parser.add_argument(
        "--modes",
        nargs="+",
        default=["bm25", "tfidf", "dense", "hybrid"],
        choices=["bm25", "tfidf", "dense", "hybrid"],
    )
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()

    qrels = json.loads(Path(args.qrels).read_text(encoding="utf-8"))
    summary = [evaluate_mode(qrels, mode=m, k=args.k) for m in args.modes]

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_markdown_report(summary, OUT_MD)

    print(f"\nEvaluasi selesai (K={args.k}, jumlah kueri={len(qrels)}):")
    for r in summary:
        print(
            f" - {r['mode']:6s} | P@{r['k']}={r['p_at_k']:.4f} | "
            f"R@{r['k']}={r['recall_at_k']:.4f} | MAP@{r['k']}={r['map_at_k']:.4f} | "
            f"MRR@{r['k']}={r['mrr_at_k']:.4f} | nDCG@{r['k']}={r['ndcg_at_k']:.4f} | "
            f"lat={r['avg_latency_ms']:.2f} ms | mem={r['peak_memory_mb']:.2f} MB"
        )
    print(f"\nLaporan tersimpan di: {OUT_JSON} dan {OUT_MD}")


if __name__ == "__main__":
    main()