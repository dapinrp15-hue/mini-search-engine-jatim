"""Mesin pencari (CLI). Setiap query menghasilkan SATU blok hasil sendiri.

Contoh (dari root repo):
  python src/search.py "air terjun di Malang" "mount bromo sunrise"      # 2 query -> 2 blok hasil
  python src/search.py "rawon" -k 3 --method hybrid                       # 3 hasil teratas
  python src/search.py -i                                                 # mode interaktif
Mode interaktif: ketik beberapa query dipisah titik koma, mis.  rawon ; beef soup ; pantai
"""
import argparse
import json
import sys

sys.path.insert(0, "src")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from bm25_baseline import BM25, load  # noqa: E402

import re

KULINER_WORDS = {"kuliner", "makanan", "masakan", "hidangan", "minuman",
                 "food", "foods", "cuisine", "culinary", "dish", "dishes", "drink", "drinks"}
WISATA_WORDS = {"wisata", "destinasi", "pariwisata", "tourist", "tourism",
                "attraction", "attractions", "destination", "destinations"}
FILLER_WORDS = {"dan", "and", "serta", "tempat", "places", "place"}


def detect_groups(query):
    toks = set(re.findall(r"\w+", query.lower()))
    return bool(toks & KULINER_WORDS), bool(toks & WISATA_WORDS)


def strip_trigger(query):
    drop = KULINER_WORDS | WISATA_WORDS | FILLER_WORDS
    kept = [t for t in re.findall(r"\w+", query) if t.lower() not in drop]
    return " ".join(kept)

class Engine:
    def __init__(self, method="bm25", model=None, corpus="data/clean/corpus_clean.json", pop_weight=None):
        self.docs = load(corpus)
        self.by_id = {d["doc_id"]: d for d in self.docs}
        self.method = method
        from popularity import load_entity_views
        self.views = load_entity_views(self.docs)
        self.pw = (0.2 if self.views else 0.0) if pop_weight is None else pop_weight
        self.bm = BM25(self.docs)
        self.dense = None
        if method in ("dense", "hybrid"):
            from dense import DenseRetriever, DEFAULT_MODEL
            self.dense = DenseRetriever(self.docs, model or DEFAULT_MODEL)
    def search_mixed(self, query, k=6, min_each=2, min_rel=0.25):
        """Top-k campuran: minimal min_each hasil per kelompok (kuliner & wisata),
        asal skornya cukup relevan (>= min_rel x skor terbaik)."""
        res = self.search(query, 200)
        if not res:
            return []
        best = max(s for _, s in res)
        res = [(d, s) for d, s in res if s >= min_rel * best]
        seen_ent, uniq = set(), []
        for d, s in res:
            ent = self.by_id[d].get("entity_group") or d
            if ent in seen_ent:
                continue
            seen_ent.add(ent)
            uniq.append((d, s))
        res = uniq

        chosen = []
        for cat in ("kuliner", "wisata"):
            chosen += [x for x in res if self.by_id[x[0]]["category"] == cat][:min_each]
        ids = {d for d, _ in chosen}
        for x in res:                      # sisa slot: yang terbaik secara umum
            if len(chosen) >= k:
                break
            if x[0] not in ids:
                chosen.append(x)
                ids.add(x[0])
        return chosen
    def search_group(self, query, k, category):
        """Top-k hanya dari satu kelompok (wisata/kuliner), diambil dari pool besar."""
        res = self.search(query, 200)
        out = [(did, s) for did, s in res if self.by_id[did]["category"] == category]
        return out[:k]
    def search(self, query, k=5):
        n = max(k, 30) if self.pw else k      # pool lebih besar agar prior popularitas bisa bekerja
        pool = max(n * 2, 30)
        if self.method == "bm25":
            res = [(d, s) for d, s in self.bm.search(query, n) if s > 0]
        elif self.method == "dense":
            res = self.dense.search(query, n)
        else:
            from dense import rrf
            res = rrf(self.bm.search(query, pool), self.dense.search(query, pool), top=n)
        if self.pw:
            from popularity import rerank
            res = rerank(res, self.views, self.pw, k)
        return res[:k]


def print_results(engine, res, k):
    if not res:
        print("  (tidak ada dokumen yang cocok)")
    for r, (did, sc) in enumerate(res, 1):
        d = engine.by_id[did]
        snippet = d["text"][:110].replace("\n", " ")
        pv = f", ~{engine.views[did]} tayangan/60hr" if engine.views else ""
        print(f"  {r}. [{d['lang']}|{d['category']}] {d['title']}  (skor {sc:.3f}{pv})\n     {snippet}...")
    if 0 < len(res) < k:
        print(f"  (hanya {len(res)} dari {k} hasil yang diminta memiliki kecocokan)")


def show(engine, queries, k):
    n = len(queries)
    for i, q in enumerate(queries, 1):
        print(f"\n=== Query {i}/{n}: {q} ===  [{engine.method}, top-{k}]")
        res = engine.search_mixed(q, k)
        if not res:
            print("  (tidak ada dokumen yang cocok)")
            continue
        for cat, judul in (("kuliner", "KULINER"), ("wisata", "WISATA")):
            grup = [(d, s) for d, s in res if engine.by_id[d]["category"] == cat]
            if grup:
                print(f"\n  --- {judul} ---")
                print_results(engine, grup, 0)
    print(f"\nSelesai: {n} query diproses.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queries", nargs="*", help="satu atau lebih query (beri tanda kutip)")
    ap.add_argument("-k", type=int, default=5, help="jumlah hasil per query")
    ap.add_argument("--method", choices=["bm25", "dense", "hybrid"], default="bm25")
    ap.add_argument("--model", default=None)
    ap.add_argument("--pop-weight", type=float, default=None,
                    help="bobot popularitas 0-1 (default 0.2 bila data/popularity.json ada; 0 = nonaktif)")
    ap.add_argument("-i", "--interactive", action="store_true")
    a = ap.parse_args()
    engine = Engine(a.method, a.model, pop_weight=a.pop_weight)
    if a.interactive or not a.queries:
        print("Mode interaktif. Pisahkan beberapa query dengan ';'. Kosongkan baris untuk keluar.")
        while True:
            line = input("\nQuery> ").strip()
            if not line:
                break
            show(engine, [q.strip() for q in line.split(";") if q.strip()], a.k)
    else:
        show(engine, a.queries, a.k)


if __name__ == "__main__":
    main()
