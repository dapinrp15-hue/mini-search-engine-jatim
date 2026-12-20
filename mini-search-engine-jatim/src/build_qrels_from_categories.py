"""Bangun kueri uji + relevance judgement OTOMATIS dari kategori Wikipedia (silver standard).

Logika: sebuah artikel dinyatakan relevan untuk kueri "air terjun di Kabupaten Malang" bila
editor Wikipedia menaruhnya di kategori "Air terjun di Kabupaten Malang". Penilaian ini:
  - berasal dari manusia (editor Wikipedia), bukan dari sistem pencari  -> tidak bias ke BM25/dense
  - dapat direproduksi
  - artikel padanan bahasa lain (ID Wikidata sama) otomatis relevan -> menguji cross-lingual
Setiap kategori menghasilkan 2 kueri: satu Indonesia, satu Inggris (relevansi sama).

  python src/build_qrels_from_categories.py --list      # lihat kategori & jumlah dokumen
  python src/build_qrels_from_categories.py --max-cats 30
"""
import argparse
import csv
import json
import math
import random
import re
from collections import defaultdict

# (pola nama kategori, templat kueri ID, templat kueri EN, tipe)
TEMPLATES = [
    (r"^Air terjun di (.+)$", "air terjun di {x}", "waterfalls in {x}", "air-terjun"),
    (r"^Pantai di (.+)$", "pantai di {x}", "beaches in {x}", "pantai"),
    (r"^Gunung berapi di (.+)$", "gunung berapi di {x}", "volcanoes in {x}", "gunung-berapi"),
    (r"^Gunung di (.+)$", "gunung di {x}", "mountains in {x}", "gunung"),
    (r"^Museum di (.+)$", "museum di {x}", "museums in {x}", "museum"),
    (r"^Gua di (.+)$", "gua di {x}", "caves in {x}", "gua"),
    (r"^Candi di (.+)$", "candi di {x}", "ancient temples (candi) in {x}", "candi"),
    (r"^Danau di (.+)$", "danau di {x}", "lakes in {x}", "danau"),
    (r"^Pulau di (.+)$", "pulau di {x}", "islands in {x}", "pulau"),
    (r"^Cagar budaya di (.+)$", "cagar budaya di {x}", "heritage sites in {x}", "cagar-budaya"),
    (r"^Tempat wisata di (.+)$", "tempat wisata di {x}", "tourist attractions in {x}", "tempat-wisata"),
    (r"^Wisata alam di (.+)$", "wisata alam di {x}", "nature tourism in {x}", "wisata-alam"),
    (r"^Hidangan (.+)$", "makanan khas {x}", "traditional dishes of {x}", "hidangan"),
    (r"^Minuman (.+)$", "minuman khas {x}", "traditional drinks of {x}", "minuman"),
    (r"^Tarian dari (.+)$", "tarian tradisional {x}", "traditional dances of {x}", "tarian"),
]


def en_place(x):
    x = re.sub(r"^Jawa Timur$", "East Java", x)
    x = re.sub(r"^Kabupaten (.+)$", r"\1 Regency", x)
    x = re.sub(r"^Kota (.+)$", r"\1 City", x)
    x = re.sub(r"^Kepulauan (.+)$", r"\1 Islands", x)
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/clean/corpus_clean.json")
    ap.add_argument("--min-docs", type=int, default=3)
    ap.add_argument("--max-docs", type=int, default=40)
    ap.add_argument("--max-cats", type=int, default=30)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--top-frac", type=float, default=0.4,
                    help="porsi entitas paling populer dalam satu kategori yang diberi nilai 2 (sisanya 1)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    docs = json.load(open(a.corpus, encoding="utf-8"))
    members = defaultdict(set)
    for d in docs:
        if d["lang"] == "id":
            for c in d.get("categories", []):
                members[c].add(d["doc_id"])
    if not members:
        raise SystemExit("Korpus belum punya field 'categories'. Jalankan ulang scrape_wikipedia.py "
                         "(cepat, memakai cache) lalu preprocess.py.")
    if a.list:
        for c, m in sorted(members.items(), key=lambda x: -len(x[1])):
            print(f"{len(m):4}  {c}")
        return

    groups = defaultdict(list)
    for d in docs:
        if d["entity_group"]:
            groups[d["entity_group"]].append(d)
    by_id = {d["doc_id"]: d for d in docs}
    from popularity import load_entity_views
    views = load_entity_views(docs)
    print("Relevansi berjenjang (popularitas):", "AKTIF" if views else "nonaktif (data/popularity.json belum ada)")

    cands = defaultdict(list)   # tipe -> [(kategori, qid_set, kueri_id, kueri_en)]
    for cat, m in sorted(members.items()):
        if not (a.min_docs <= len(m) <= a.max_docs):
            continue
        for pat, tid, ten, typ in TEMPLATES:
            mt = re.match(pat, cat)
            if mt:
                x = mt.group(1)
                cands[typ].append((cat, m, tid.format(x=x), ten.format(x=en_place(x)), typ))
                break
    rnd = random.Random(a.seed)
    for v in cands.values():
        rnd.shuffle(v)
    chosen, types = [], sorted(cands)
    while len(chosen) < a.max_cats and any(cands[t] for t in types):  # round-robin antar tipe
        for t in types:
            if cands[t] and len(chosen) < a.max_cats:
                chosen.append(cands[t].pop())

    qrows, rrows, n = [], [], 0
    for cat, m, qid_id, qen, typ in chosen:
        rel = set(m)
        for did in m:
            g = by_id[did]["entity_group"]
            if g:
                rel.update(o["doc_id"] for o in groups[g])
        grade = {d: 2 for d in rel}
        if views:   # 2 = anggota kategori & termasuk entitas paling populer; 1 = anggota kategori lainnya
            ents = {}
            for d in rel:
                ents[by_id[d]["entity_group"] or d] = views[d]
            order = sorted(ents, key=lambda e: (-ents[e], e))
            top = set(order[:max(1, math.ceil(len(order) * a.top_frac))])
            grade = {d: (2 if (by_id[d]["entity_group"] or d) in top else 1) for d in rel}
        for lang, text in (("id", qid_id), ("en", qen)):
            n += 1
            qid = f"A{n:03d}"
            qrows.append({"query_id": qid, "query": text, "query_lang": lang,
                          "type": f"kategori-{lang}",
                          "keterangan": f"[{typ}] relevan = anggota kategori '{cat}' + padanan bahasa lain ({len(rel)} dok)"})
            rrows += [{"query_id": qid, "doc_id": d, "relevance": grade[d]} for d in sorted(rel)]

    with open("eval/queries_auto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(qrows[0])); w.writeheader(); w.writerows(qrows)
    with open("eval/qrels_auto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["query_id", "doc_id", "relevance"]); w.writeheader(); w.writerows(rrows)
    print(f"{len(chosen)} kategori terpilih -> {len(qrows)} kueri (ID+EN), {len(rrows)} baris qrels")
    print("Tipe:", {t: sum(1 for c in chosen if c[4] == t) for t in sorted({c[4] for c in chosen})})
    print("Contoh:", *[q["query"] for q in qrows[:4]], sep="\n  ")


if __name__ == "__main__":
    main()
