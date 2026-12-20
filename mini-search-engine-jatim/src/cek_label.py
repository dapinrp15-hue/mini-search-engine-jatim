import json

with open("data/clean/corpus_clean.json", encoding="utf-8") as f:
    docs = json.load(f)

kata_kuliner = ["ayam", "soto", "rawon", "nasi", "sate", "bakso", "rujak",
                "pecel", "mie", "mi ", "tahu", "tempe", "kopi", "kue", "es ",
                "sambal", "lontong", "rujak", "pepes", "bebek", "kuliner", "makanan"]

print("Dokumen berlabel wisata tapi judulnya mirip makanan:\n")
for d in docs:
    if d["category"] == "wisata":
        judul = d["title"].lower()
        if any(k in judul for k in kata_kuliner):
            print(f'{d["doc_id"]} | {d["title"]} | {d["categories"]}')

print("\nDokumen berlabel wisata yang kategori Wikipedia-nya mengandung kata kuliner/makanan:\n")
for d in docs:
    if d["category"] == "wisata":
        kats = " ".join(d.get("categories", [])).lower()
        if any(k in kats for k in ["kuliner", "makanan", "masakan", "hidangan", "minuman"]):
            print(f'{d["doc_id"]} | {d["title"]} | {d["categories"]}')