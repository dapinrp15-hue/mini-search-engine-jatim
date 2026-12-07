"""Bantu relevance judgement untuk korpus besar (1000+ dokumen).

Menilai semua dokumen per kueri tidak mungkin, jadi pakai POOLING: ambil top-N dari
sistem-sistem yang dibandingkan, nilai hanya dokumen di pool itu.

  python src/pooling.py make      -> eval/judgement_sheet.csv (isi kolom `relevance`: 0/1/2)
  python src/pooling.py qrels     -> eval/qrels.csv dari lembar yang sudah diisi

Hemat tenaga: dokumen sepasang ID-EN (entity_group sama) otomatis mewarisi nilai
dokumen pasangannya (--propagate, aktif default), jadi cukup menilai satu bahasa per entitas.
Dokumen yang tidak ada di pool dianggap 0 (asumsi standar pooling).
"""
import csv
import json
import sys
from collections import defaultdict

sys.path.insert(0, "src")
from bm25_baseline import BM25, load  # noqa: E402

SHEET, QRELS, QUERIES = "eval/judgement_sheet.csv", "eval/qrels.csv", "eval/queries.csv"


def make(top_n=20):
    docs = load()
    by_id = {d["doc_id"]: d for d in docs}
    systems = [BM25(docs, stem=False)]
    try:
        systems.append(BM25(docs, stem=True))  # varian stemming menambah keragaman pool
    except Exception:
        pass
    rows = []
    for q in csv.DictReader(open(QUERIES, encoding="utf-8")):
        pool = {}
        for bm in systems:
            for did, sc in bm.search(q["query"], top_n):
                if sc > 0:
                    pool[did] = pool.get(did, 0) + 1
        # tambahkan pasangan lintas bahasa dari dokumen di pool agar ikut dinilai
        for did in list(pool):
            g = by_id[did]["entity_group"]
            if g:
                for o in docs:
                    if o["entity_group"] == g:
                        pool.setdefault(o["doc_id"], 0)
        for did in sorted(pool):
            d = by_id[did]
            rows.append({"query_id": q["query_id"], "query": q["query"], "doc_id": did,
                         "lang": d["lang"], "title": d["title"], "snippet": d["text"][:200],
                         "relevance": ""})
    with open(SHEET, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} pasangan (kueri, dokumen) ditulis ke {SHEET}")


def qrels(propagate=True):
    docs = {d["doc_id"]: d for d in load()}
    grade = defaultdict(dict)
    for r in csv.DictReader(open(SHEET, encoding="utf-8")):
        if r["relevance"].strip() != "":
            grade[r["query_id"]][r["doc_id"]] = int(r["relevance"])
    out = []
    for qid, g in grade.items():
        final = dict(g)
        if propagate:
            by_group = {}
            for did, v in g.items():
                grp = docs[did]["entity_group"]
                if grp:
                    by_group[grp] = max(by_group.get(grp, 0), v)
            for did, d in docs.items():
                if d["entity_group"] in by_group and did not in final:
                    final[did] = by_group[d["entity_group"]]
        out += [(qid, did, v) for did, v in sorted(final.items()) if v > 0]
    with open(QRELS, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["query_id", "doc_id", "relevance"]); w.writerows(out)
    print(f"{len(out)} baris qrels (relevansi > 0) ditulis ke {QRELS}")


if __name__ == "__main__":
    {"make": make, "qrels": qrels}[sys.argv[1]]()
