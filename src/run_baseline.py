"""Jalankan BM25 pada kueri uji dan cetak ringkasan metrik."""
from bm25_baseline import BM25, load
from evaluate import load_qrels, load_queries, evaluate, mean

docs = load()
bm = BM25(docs)
queries, qrels = load_queries(), load_qrels()
run = {q["query_id"]: [d for d, s in bm.search(q["query"], 10) if s > 0] for q in queries}
rows = evaluate(run, qrels, queries, k=5)
print(f"{'qid':5}{'type':30}{'P@5':>6}{'R@5':>6}{'MRR':>6}{'nDCG@5':>8}")
for r in rows:
    print(f"{r['query_id']:5}{r['type']:30}{r['P@5']:6.2f}{r['R@5']:6.2f}{r['MRR']:6.2f}{r['nDCG@5']:8.2f}")
print("-" * 61)
print(f"MEAN  P@5={mean(rows,'P@5'):.3f} R@5={mean(rows,'R@5'):.3f} "
      f"MRR={mean(rows,'MRR'):.3f} MAP={mean(rows,'AP'):.3f} nDCG@5={mean(rows,'nDCG@5'):.3f}")
print("\nKueri tanpa hasil (skor 0 semua):", [q for q, r in run.items() if not r])
