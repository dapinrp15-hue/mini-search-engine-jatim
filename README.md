# Mini Search Engine Wisata & Kuliner Jawa Timur (Cross-Lingual ID-EN)

Pencarian destinasi dan kuliner Jawa Timur dengan korpus Bahasa Indonesia dan Inggris.
Membandingkan baseline leksikal (BM25) dengan multilingual embedding (dense) dan hybrid (RRF).

## Struktur
| Path | Isi |
|---|---|
| `data/raw/` | Korpus mentah |
| `data/clean/corpus_clean.json` | Korpus bersih (hasil `src/preprocess.py`) |
| `data/entity_groups.json` | Pengelompokan dok sepasang ID-EN (untuk evaluasi) |
| `src/preprocess.py` | Normalisasi, validasi, analyzer leksikal |
| `src/eksplorasi_korpus.py` | Eksplorasi: statistik, frekuensi term, kualitas data |
| `src/bm25_baseline.py`, `src/run_baseline.py` | Baseline BM25 end-to-end |
| `src/dense_retrieval.py` | Dense + hybrid (jalankan di Colab) |
| `src/evaluate.py` | P@k, Recall@k, MRR, MAP, nDCG |
| `docs/arsitektur.md` | Pemilihan metode + diagram indexing & query pipeline |
| `docs/rencana_evaluasi.md` | Kueri uji, relevance judgement, metrik, protokol |
| `eval/queries.csv`, `eval/qrels.csv` | Kueri uji dan relevance judgement |
| `reports/` | Laporan eksplorasi dan hasil baseline |

## Perluasan korpus ke 1000+ dokumen (Wikipedia ID + EN)
```bash
python src/scrape_wikipedia.py --discover   # 1. lihat nama kategori yang benar (butuh internet)
# 2. edit data/seed_categories.json, dan ganti email di variabel UA pada scrape_wikipedia.py
python src/scrape_wikipedia.py --depth 2    # 3. ambil korpus -> data/raw/corpus_jatim_raw.json
PYTHONPATH=src python src/preprocess.py     # 4. bersihkan -> data/clean/corpus_clean.json
PYTHONPATH=src python src/eksplorasi_korpus.py
python src/pooling.py make                  # 5. buat lembar penilaian (isi kolom relevance 0/1/2)
python src/pooling.py qrels                 # 6. ubah jadi eval/qrels.csv
```
Jika < 1000 dokumen: tambah kategori di `seed_categories.json` atau naikkan `--depth`.

## Cara menjalankan (dari root repo)
```bash
pip install -r requirements.txt
PYTHONPATH=src python src/preprocess.py
PYTHONPATH=src python src/eksplorasi_korpus.py
PYTHONPATH=src python src/run_baseline.py
PYTHONPATH=src python src/dense_retrieval.py   # butuh internet untuk unduh model
```

## Status
- [x] Minggu 2: eksplorasi, korpus bersih, arsitektur, rencana evaluasi
- [x] Minggu 3: baseline BM25 berjalan (sampel 12 dokumen)
- [ ] Perluasan korpus (target >= 1000 dokumen, jalankan `scrape_wikipedia.py`)
- [ ] Dense retrieval + hybrid dijalankan, perbandingan lengkap
