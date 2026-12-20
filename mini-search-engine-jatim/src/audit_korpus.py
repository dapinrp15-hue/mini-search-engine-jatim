"""Audit kualitas korpus: temukan dokumen yang bukan wisata/kuliner (mis. tokoh, organisasi).
  py src/audit_korpus.py
Hasil juga disimpan ke reports/audit_korpus.txt -> kirim isinya bila perlu bantuan."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

docs = json.load(open("data/clean/corpus_clean.json", encoding="utf-8"))
pop = json.load(open("data/popularity.json", encoding="utf-8")) if Path("data/popularity.json").exists() else {}
SUSPECT = re.compile(r"Tokoh|Orang|Penyanyi|Pemain|Politik|Aktor|Aktris|Artis|Klub|Alumni|Bupati|"
                     r"Gubernur|Wali kota|Kelahiran|Militer|Jenderal|Pengusaha|Musisi|Atlet|Pesepak|"
                     r"Organisasi|Sekolah|Perguruan|Universitas|Partai|Agama|Islam|Kristen|Pondok", re.I)
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--cat", default=None, help="regex nama kategori; cetak judul dokumen di dalamnya")
args = ap.parse_args()
if args.cat:
    rx = re.compile(args.cat, re.I)
    by_cat = {}
    for d in docs:
        for c in d.get("categories", []):
            if rx.search(c):
                by_cat.setdefault(c, []).append(d["title"])
    for c, t in sorted(by_cat.items()):
        print(f"\n[{len(t)}] {c}\n   " + "; ".join(t[:40]) + (" ..." if len(t) > 40 else ""))
    if not by_cat:
        print("Tidak ada kategori yang cocok.")
    raise SystemExit

out = []
P = out.append

P(f"Total dokumen: {len(docs)} | punya field categories: {sum(1 for d in docs if d.get('categories'))}")
P("\n== 25 dokumen paling banyak dilihat (tampak wajar sebagai wisata/kuliner?) ==")
for d in sorted(docs, key=lambda d: -pop.get(d["doc_id"], 0))[:25]:
    P(f"{pop.get(d['doc_id'], 0):6}  [{d['lang']}] {d['title']}  <- {'; '.join(d.get('categories', [])[:2]) or '(tanpa kategori)'}")

cnt = Counter(c for d in docs for c in d.get("categories", []))
P("\n== Kategori mencurigakan (nama memuat tokoh/organisasi/agama/klub, dst.) ==")
sus = [(c, n) for c, n in cnt.items() if SUSPECT.search(c)]
for c, n in sorted(sus, key=lambda x: -x[1])[:40]:
    P(f"{n:4}  {c}")
P(f"-> {sum(n for _, n in sus)} penugasan kategori mencurigakan dari {len(sus)} kategori")

P("\n== 40 kategori terbesar ==")
for c, n in cnt.most_common(40):
    P(f"{n:4}  {c}")
Path("reports").mkdir(exist_ok=True)
Path("reports/audit_korpus.txt").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
print("\nTersimpan: reports/audit_korpus.txt")
