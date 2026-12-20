"""Ambil jumlah tayangan halaman (60 hari terakhir) dari Wikipedia API -> data/popularity.json

  py src/fetch_popularity.py --email emailanda@gmail.com
Butuh internet. Hasil di-cache (data/cache_wiki), aman diulang.
"""
import argparse
import json
import sys

sys.path.insert(0, "src")
import scrape_wikipedia as sw  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/clean/corpus_clean.json")
    ap.add_argument("--out", default="data/popularity.json")
    ap.add_argument("--email", default=None)
    a = ap.parse_args()
    if a.email:
        sw.UA = f"mini-search-engine-jatim/1.0 (tugas kuliah IR; kontak: {a.email})"
    docs = json.load(open(a.corpus, encoding="utf-8"))
    views = {}
    for lang in ("id", "en"):
        sub = [d for d in docs if d["lang"] == lang]
        by_title = {}
        for d in sub:
            by_title.setdefault(d["title"], []).append(d["doc_id"])
        titles = list(by_title)
        for i in range(0, len(titles), 50):
            batch = titles[i:i + 50]
            norm, red, total, cont = {}, {}, {}, {}
            while True:   # API pageviews mengembalikan hasil bertahap -> ikuti 'continue'
                d = sw.api(lang, action="query", prop="pageviews", pvipdays=60, redirects=1,
                           titles="|".join(batch), **cont)
                q = d["query"]
                norm.update({n["from"]: n["to"] for n in q.get("normalized", [])})
                red.update({r["from"]: r["to"] for r in q.get("redirects", [])})
                for p in q.get("pages", []):
                    pv = p.get("pageviews")
                    if pv:
                        total[p["title"]] = sum(v for v in pv.values() if v)
                    else:
                        total.setdefault(p["title"], 0)
                if "continue" not in d:
                    break
                cont = d["continue"]
            for t in batch:
                final = red.get(norm.get(t, t), norm.get(t, t))
                for did in by_title[t]:
                    views[did] = total.get(final, 0)
            print(f"  {lang}: {min(i + 50, len(titles))}/{len(titles)}", end="\r")
        print()
    json.dump(views, open(a.out, "w", encoding="utf-8"))
    nz = sum(1 for v in views.values() if v > 0)
    top = sorted(views, key=lambda d: -views[d])[:5]
    by_id = {d["doc_id"]: d for d in docs}
    print(f"{len(views)} dokumen, {nz} punya data tayangan -> {a.out}")
    print("Paling banyak dilihat:", ", ".join(f"{by_id[d]['title']} ({views[d]})" for d in top))
    if nz < len(views) * 0.5:
        print("PERINGATAN: kurang dari 50% dokumen punya data; cek koneksi / User-Agent.")


if __name__ == "__main__":
    main()
