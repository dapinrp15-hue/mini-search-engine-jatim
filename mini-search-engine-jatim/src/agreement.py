"""Hitung kesepakatan dua penilai (Cohen's kappa) dari eval/judgement_sheet.csv.
Kolom: relevance_a, relevance_b (diisi dua anggota secara terpisah), relevance_final (diisi
setelah diskusi bila a != b)."""
import csv
from collections import Counter

rows = [r for r in csv.DictReader(open("eval/judgement_sheet.csv", encoding="utf-8"))
        if r["relevance_a"].strip() != "" and r["relevance_b"].strip() != ""]
n = len(rows)
if n == 0:
    raise SystemExit("Belum ada baris yang dinilai oleh KEDUA penilai.")
a = [int(r["relevance_a"]) for r in rows]
b = [int(r["relevance_b"]) for r in rows]
po = sum(x == y for x, y in zip(a, b)) / n
ca, cb = Counter(a), Counter(b)
pe = sum(ca[k] / n * cb[k] / n for k in set(a) | set(b))
kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
print(f"Baris dinilai keduanya: {n}\nKesepakatan mentah: {po:.3f}\nCohen's kappa: {kappa:.3f}")
print("Tafsir: <0.4 rendah | 0.4-0.6 sedang | 0.6-0.8 baik | >0.8 sangat baik")
print("Perlu didiskusikan (a != b):", sum(x != y for x, y in zip(a, b)), "baris")
