"""Sinyal popularitas dari jumlah tayangan halaman Wikipedia (pageviews 60 hari terakhir).

Dipakai untuk (1) relevansi berjenjang pada qrels otomatis, (2) prior peringkat opsional
agar tempat/kuliner yang terkenal tampil lebih atas di antara dokumen yang sama-sama cocok.
Popularitas dihitung per ENTITAS (ID Wikidata): views artikel ID + EN dijumlahkan,
sehingga pasangan terjemahan mendapat nilai yang sama.
"""
import json
import math
from pathlib import Path

POP_PATH = "data/popularity.json"


def load_entity_views(docs, path=POP_PATH):
    """Return {doc_id: views gabungan entitas} atau None bila popularity.json belum ada."""
    if not Path(path).exists():
        return None
    raw = json.load(open(path, encoding="utf-8"))
    ent = {}
    for d in docs:
        key = d["entity_group"] or d["doc_id"]
        ent[key] = ent.get(key, 0) + raw.get(d["doc_id"], 0)
    return {d["doc_id"]: ent[d["entity_group"] or d["doc_id"]] for d in docs}


def rerank(results, views, w, k):
    """Gabungkan skor relevansi (min-max dalam pool) dengan log-popularitas (min-max dalam pool).
    final = (1-w)*relevansi + w*popularitas. w=0 -> urutan asli."""
    if not results or not w or views is None:
        return results[:k]
    ss = [s for _, s in results]
    lv = [math.log1p(views.get(d, 0)) for d, _ in results]

    def nz(x, lo, hi):
        return (x - lo) / (hi - lo) if hi > lo else 0.0
    out = [(d, (1 - w) * nz(s, min(ss), max(ss)) + w * nz(l, min(lv), max(lv)) + 1e-6)
           for (d, s), l in zip(results, lv)]
    out.sort(key=lambda x: -x[1])
    return out[:k]
