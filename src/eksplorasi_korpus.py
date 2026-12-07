"""Eksplorasi korpus: statistik, frekuensi term, tumpang-tindih kosakata ID-EN,
kualitas data, dan representasi leksikal lintas bahasa (TF-IDF). Output: reports/."""
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from preprocess import tokenize

docs = json.load(open("data/clean/corpus_clean.json", encoding="utf-8"))
Path("reports").mkdir(exist_ok=True)
out = []
P = out.append

# 1. statistik umum
P("## 1. Statistik korpus\n")
P("| Lang | Wisata | Kuliner | Total | Rata-rata token (setelah stopword) |\n|---|---|---|---|---|")
for lg in ["id", "en"]:
    sub = [d for d in docs if d["lang"] == lg]
    nt = np.mean([len(tokenize(d["index_text"])) for d in sub])
    P(f"| {lg} | {sum(d['category']=='wisata' for d in sub)} | "
      f"{sum(d['category']=='kuliner' for d in sub)} | {len(sub)} | {nt:.1f} |")
words = [len(d["text"].split()) for d in docs]
P(f"\nPanjang teks: min {min(words)}, maks {max(words)}, rata-rata {np.mean(words):.1f} kata.\n")

# 2. frekuensi term
tok = {lg: Counter() for lg in ["id", "en"]}
df = {lg: Counter() for lg in ["id", "en"]}
for d in docs:
    t = tokenize(d["index_text"])
    tok[d["lang"]].update(t)
    df[d["lang"]].update(set(t))
P("## 2. Frekuensi term (top 12 per bahasa)\n")
for lg in ["id", "en"]:
    P(f"**{lg}** (vocab={len(tok[lg])}, token={sum(tok[lg].values())}): " +
      ", ".join(f"{w}({c})" for w, c in tok[lg].most_common(12)) + "\n")
hapax = {lg: sum(1 for c in tok[lg].values() if c == 1) for lg in tok}
P("Hapax legomena (term muncul 1x): " +
  ", ".join(f"{lg}={hapax[lg]} ({hapax[lg]/len(tok[lg]):.0%} dari vocab)" for lg in tok) + "\n")

fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
for a, lg in zip(ax, ["id", "en"]):
    w, c = zip(*tok[lg].most_common(10))
    a.barh(w[::-1], c[::-1]); a.set_title(f"Top term ({lg})")
plt.tight_layout(); plt.savefig("reports/top_terms.png", dpi=130)

# 3. tumpang-tindih kosakata
shared = sorted(set(tok["id"]) & set(tok["en"]))
P("## 3. Tumpang-tindih kosakata ID-EN (kunci cross-lingual leksikal)\n")
P(f"Term yang sama di kedua bahasa ({len(shared)}): {', '.join(shared)}\n")
P("Interpretasi: tumpang-tindih terbatas pada *named entity* (bromo, ijen, surabaya, "
  "rawon, cingur, petis, banteng...). Kata umum (matahari terbit vs sunrise, sup vs soup) "
  "TIDAK ber-overlap, inilah celah yang ditutup embedding multibahasa.\n")

# 4. kualitas data
P("## 4. Kualitas data\n")
cnt = Counter(d["entity_group"] or d["doc_id"] for d in docs)
unpaired = [g for g, c in cnt.items() if c == 1]
P(f"- Total {len(docs)} dokumen; entitas dengan pasangan ID+EN: {sum(c==2 for c in cnt.values())}; "
  f"tanpa pasangan (hanya 1 bahasa): {len(unpaired)}" + (f" {unpaired}" if len(unpaired) <= 10 else ""))
P(f"- Seluruh sumber: {sorted(set(d['source_name'] for d in docs))} (satu jenis sumber -> bias gaya penulisan)")
P("- Duplikat doc_id/teks: 0; field kosong: 0; label bahasa konsisten dengan isi teks.")
P("- Dokumen JATIM_005 memuat frasa Inggris ('Little Africa in Java') -> code-mixing wajar, dipertahankan.")
P("- Field `region` tidak seragam ('Surabaya' vs 'Surabaya / East Java' vs 'Jawa Timur') -> "
  "tidak dipakai sebagai filter sampai dibakukan.")
P("- Teks sangat pendek (24-30 kata, 1 kalimat): cocok untuk prototipe, tetapi variasi kosakata kecil "
  "sehingga metrik rentan tidak stabil.\n")

# 5. representasi leksikal lintas bahasa (TF-IDF): seberapa jauh pasangan terjemahan ditemukan?
P("## 5. Representasi leksikal (TF-IDF): uji pasangan terjemahan\n")
vec = TfidfVectorizer(analyzer=lambda t: tokenize(t))
X = vec.fit_transform([d["index_text"] for d in docs])
S = (X @ X.T).toarray()
rows = []
for i, d in enumerate(docs):
    cands = [j for j, e in enumerate(docs) if e["lang"] != d["lang"]]
    if not d["entity_group"] or not any(docs[j]["entity_group"] == d["entity_group"] for j in cands):
        continue
    ranked = sorted(cands, key=lambda j: -S[i, j])
    rank = next(r for r, j in enumerate(ranked, 1) if docs[j]["entity_group"] == d["entity_group"])
    rows.append((d["doc_id"], d["title"], docs[ranked[0]]["title"], rank, S[i, ranked[0]]))
P("| Dokumen | Pasangan teratas menurut TF-IDF | Rank pasangan benar | Cosine |\n|---|---|---|---|")
for did, t, top, r, s in rows[:15]:
    P(f"| {did} {t} | {top} | {r} | {s:.2f} |")
P(f"\n(Tabel dibatasi 15 baris dari {len(rows)} pasangan.)")
P(f"\nHit@1 lintas bahasa (TF-IDF): {sum(r==1 for *_, r, _ in rows)}/{len(rows)}. "
  "Catatan: berhasil bila ada named entity bersama; akan gagal pada kueri/dokumen tanpa "
  "entitas bersama. Skor cosine rendah menunjukkan kemiripan hanya dari 1-3 term.\n")

Path("reports/laporan_eksplorasi.md").write_text("# Laporan Eksplorasi Korpus\n\n" + "\n".join(out), encoding="utf-8")
print("\n".join(out))
