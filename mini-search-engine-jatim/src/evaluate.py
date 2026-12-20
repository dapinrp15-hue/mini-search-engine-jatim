"""Metrik evaluasi: P@k, Recall@k, MRR, AP (MAP), nDCG@k, + cross-lingual hit rate."""
import csv
import math
from collections import defaultdict


import os

QUERY_FILES = ["eval/queries_manual.csv", "eval/queries_auto.csv"]
QRELS_FILES = ["eval/qrels_manual.csv", "eval/qrels_auto.csv"]


def load_qrels(paths=QRELS_FILES):
    q = defaultdict(dict)
    for path in paths:
        if os.path.exists(path):
            for r in csv.DictReader(open(path, encoding="utf-8")):
                q[r["query_id"]][r["doc_id"]] = int(r["relevance"])
    return q


def load_queries(paths=QUERY_FILES):
    rows = []
    for path in paths:
        if os.path.exists(path):
            rows += list(csv.DictReader(open(path, encoding="utf-8")))
    return rows


def precision_at_k(ranked, rel, k):
    return sum(1 for d in ranked[:k] if rel.get(d, 0) > 0) / k


def recall_at_k(ranked, rel, k):
    total = sum(1 for v in rel.values() if v > 0)
    return sum(1 for d in ranked[:k] if rel.get(d, 0) > 0) / total if total else 0.0


def reciprocal_rank(ranked, rel):
    for i, d in enumerate(ranked, 1):
        if rel.get(d, 0) > 0:
            return 1 / i
    return 0.0


def average_precision(ranked, rel):
    hits, s = 0, 0.0
    for i, d in enumerate(ranked, 1):
        if rel.get(d, 0) > 0:
            hits += 1
            s += hits / i
    total = sum(1 for v in rel.values() if v > 0)
    return s / total if total else 0.0


def ndcg_at_k(ranked, rel, k):
    dcg = sum((2 ** rel.get(d, 0) - 1) / math.log2(i + 1) for i, d in enumerate(ranked[:k], 1))
    ideal = sorted(rel.values(), reverse=True)[:k]
    idcg = sum((2 ** g - 1) / math.log2(i + 1) for i, g in enumerate(ideal, 1))
    return dcg / idcg if idcg else 0.0


def evaluate(run, qrels, queries, k=5):
    """run: {query_id: [doc_id ranked]}. Query tanpa qrels (di luar cakupan) dilewati."""
    rows = []
    for q in queries:
        qid = q["query_id"]
        rel = qrels.get(qid)
        if not rel:
            continue
        r = run[qid]
        rows.append({"query_id": qid, "type": q["type"],
                     f"P@{k}": precision_at_k(r, rel, k), f"R@{k}": recall_at_k(r, rel, k),
                     "MRR": reciprocal_rank(r, rel), "AP": average_precision(r, rel),
                     f"nDCG@{k}": ndcg_at_k(r, rel, k)})
    return rows


def mean(rows, key):
    return sum(r[key] for r in rows) / len(rows)
