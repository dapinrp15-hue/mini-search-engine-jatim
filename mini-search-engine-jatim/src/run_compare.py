"""Bandingkan BM25 vs Dense vs Hybrid pada semua kueri uji yang punya qrels.

  python src/run_compare.py                      # BM25 saja bila dense tidak dipasang: pakai --no-dense
  python src/run_compare.py --model intfloat/multilingual-e5-small
"""
import argparse
import csv
import sys

sys.path.insert(0, "src")
from bm25_baseline import BM25, load  # noqa: E402
from evaluate import load_qrels, load_queries, evaluate, mean  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", default=None)
ap.add_argument("--no-dense", action="store_true", help="hanya BM25 (tanpa sentence-transformers)")
ap.add_argument("--k", type=int, default=10)
ap.add_argument("--pop-weight", type=float, default=0.2, help="bobot prior popularitas untuk varian +Pop")
a = ap.parse_args()

docs = load()
lang_of = {d["doc_id"]: d["lang"] for d in docs}
queries, qrels = load_queries(), load_qrels()
queries = [q for q in queries if qrels.get(q["query_id"])]
print(f"{len(docs)} dokumen | {len(queries)} kueri ber-qrels "
      f"({sum(q['query_lang']=='id' for q in queries)} ID, {sum(q['query_lang']=='en' for q in queries)} EN)")
if not queries:
    sys.exit("Belum ada qrels. Jalankan build_qrels_from_categories.py dan/atau pooling.py qrels dulu.")

bm = BM25(docs)
base = {"BM25": lambda q, n: bm.search(q, n)}
if not a.no_dense:
    from dense import DenseRetriever, DEFAULT_MODEL, rrf
    dn = DenseRetriever(docs, a.model or DEFAULT_MODEL)
    base["Dense"] = lambda q, n: dn.search(q, n)
    base["Hybrid-RRF"] = lambda q, n: rrf(bm.search(q, 30), dn.search(q, 30), top=n)
from popularity import load_entity_views, rerank
views = load_entity_views(docs)
systems = {}
for name, f in base.items():
    systems[name] = lambda q, f=f: f(q, a.k)
    if views and a.pop_weight > 0:
        systems[name + "+Pop"] = lambda q, f=f: rerank(f(q, 30), views, a.pop_weight, a.k)
if not views:
    print("(catatan: data/popularity.json belum ada -> varian +Pop dan relevansi berjenjang tidak aktif)")


def xling_hit(run, rel, qlang):
    """Ada dokumen relevan berbahasa BERBEDA dari kueri di top-k? (None bila tidak ada yg relevan lintas bahasa)"""
    if not any(v > 0 and lang_of[d] != qlang for d, v in rel.items()):
        return None
    return float(any(rel.get(d, 0) > 0 and lang_of[d] != qlang for d in run))


summary, per_type = [], []
for name, fn in systems.items():
    run = {q["query_id"]: [d for d, s in fn(q["query"]) if s > 0] for q in queries}
    rows = evaluate(run, qrels, queries, k=5)
    qmap = {q["query_id"]: q for q in queries}
    xs = [xling_hit(run[q["query_id"]], qrels[q["query_id"]], q["query_lang"]) for q in queries]
    xs = [x for x in xs if x is not None]
    summary.append((name, mean(rows, "P@5"), mean(rows, "R@5"), mean(rows, "MRR"),
                    mean(rows, "AP"), mean(rows, "nDCG@5"), sum(xs) / len(xs) if xs else float("nan")))
    for t in sorted({r["type"] for r in rows}):
        sub = [r for r in rows if r["type"] == t]
        per_type.append((name, t, len(sub), mean(sub, "nDCG@5"), mean(sub, "MRR")))

hdr = f"{'Sistem':16}{'P@5':>7}{'R@5':>7}{'MRR':>7}{'MAP':>7}{'nDCG@5':>9}{'XL-hit@10':>11}"
print("\n" + hdr + "\n" + "-" * len(hdr))
for s in summary:
    print(f"{s[0]:16}{s[1]:7.3f}{s[2]:7.3f}{s[3]:7.3f}{s[4]:7.3f}{s[5]:9.3f}{s[6]:11.3f}")
print("\nPer tipe kueri (nDCG@5 | MRR):")
for name, t, n, nd, mr in per_type:
    print(f"  {name:11} {t:28} n={n:3}  nDCG={nd:.3f}  MRR={mr:.3f}")

with open("reports/hasil_perbandingan.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sistem", "P@5", "R@5", "MRR", "MAP", "nDCG@5", "crossling_hit@10"])
    w.writerows(summary)
print("\nTersimpan: reports/hasil_perbandingan.csv")
