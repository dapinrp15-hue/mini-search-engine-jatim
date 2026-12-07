# Cross-Lingual Information Retrieval System: East Java Tourism & Culinary (ID–EN)

Sistem temu balik informasi lintas bahasa (**Bahasa Indonesia & Bahasa Inggris**) untuk domain destinasi wisata dan kuliner khas Jawa Timur. Repositori ini membandingkan pencarian leksikal (**BM25** dan **TF-IDF**), pencarian semantik berbasis **multilingual dense embeddings**, serta fusi peringkat (**Hybrid RRF**), dilengkapi antarmuka interaktif berbasis Streamlit dan evaluasi kuantitatif lintas bahasa.

**Repositori:** [https://github.com/dapinrp15-hue/mini-search-engine-jatim](https://github.com/dapinrp15-hue/mini-search-engine-jatim)

## Ringkasan Sistem & Korpus

- **Korpus Tervalidasi (`data/processed/corpus_processed.json`):** Berisi **98 dokumen** wisata dan kuliner Jawa Timur (`49 id / 49 en`; `50 wisata / 48 kuliner`) dengan skema wajib 9 atribut (`doc_id`, `title`, `category`, `region`, `lang`, `text`, `source_name`, `source_url`, `license_or_access`).
- **Pipeline Pencarian (`src/search.py`):** Mendukung mode `bm25`, `tfidf`, `dense`, dan `hybrid` (Reciprocal Rank Fusion) lengkap dengan filter bahasa (`id` / `en`), kategori (`wisata` / `kuliner`), serta pengaturan `top-k`.
- **Antarmuka Web (`app.py`):** Antarmuka Streamlit untuk menguji kueri lintas bahasa secara langsung, membandingkan mode *retrieval*, serta meninjau skor, ringkasan teks, dan sumber dokumen.
- **Evaluasi Lintas Bahasa (`eval/run_eval.py`):** Menguji **20 kueri lintas bahasa** terhadap *relevance judgement* (`eval/qrels_jatim.json`) menggunakan metrik `P@K`, `Recall@K`, `MAP@K`, `MRR@K`, dan `nDCG@K`, disertai pengukuran latensi, konsumsi memori, serta analisis error dan *trade-off* di folder `reports/`.

## Struktur Repositori

| Direktori / Berkas | Fungsi |
| :--- | :--- |
| `app.py` | Antarmuka aplikasi web interaktif berbasis Streamlit |
| `data/raw/` | Data mentah dan sumber tambahan korpus wisata serta kuliner Jawa Timur |
| `data/processed/corpus_processed.json` | Korpus bersih dan tervalidasi (98 dokumen ID–EN) |
| `data/index/` | *Cache* indeks dan representasi vektor *dense embeddings* |
| `src/preprocess.py` | Normalisasi, validasi, dan pemrosesan awal teks |
| `src/lexical_index.py` | Implementasi indeks dan skoring leksikal (`BM25` & `TF-IDF`) |
| `src/dense_index.py` | *Indexing* dan pencarian semantik berbasis *multilingual embeddings* |
| `src/retrieval_utils.py` | Utilitas ekstraksi teks dokumen dan bantuan *retrieval* |
| `src/search.py` | Pipeline pencarian terpadu (CLI & modul aplikasi) dengan fusi `RRF` |
| `eval/qrels_jatim.json` | *Relevance judgement* untuk pengujian lintas bahasa |
| `eval/run_eval.py` | Skrip evaluasi metrik relevansi, latensi, memori, serta analisis error |
| `reports/` | Laporan evaluasi, ringkasan performa model, dan analisis *trade-off* |

## Cara Menjalankan

Aktifkan *virtual environment* terlebih dahulu, lalu jalankan perintah dari direktori *root* repositori:

```powershell
$env:PYTHONPATH="."

# Uji pencarian via CLI
python -m src.search "bakso" --mode bm25 --k 5
python -m src.search "meatball" --mode hybrid --k 5

# Jalankan evaluasi lintas bahasa (20 kueri)
python -m eval.run_eval --modes bm25 tfidf dense hybrid --k 5

# Jalankan antarmuka web Streamlit
streamlit run app.py
```

## Status Progres (Minggu 1–6)

- [x] **Minggu 1 (Pertemuan ke-9):** Pembentukan kelompok, pemilihan topik & korpus wisata/kuliner Jawa Timur, penyusunan proposal PjBL, serta pengumpulan data awal.
- [x] **Minggu 2 (Pertemuan ke-10):** Eksplorasi korpus, praproses teks, perluasan & pembersihan korpus menjadi **98 dokumen** tervalidasi (`data/processed/corpus_processed.json`), arsitektur sistem, serta rencana & *relevance judgement* evaluasi.
- [x] **Minggu 3 (Pertemuan ke-11):** Implementasi baseline leksikal (`BM25` & `TF-IDF`) secara end-to-end serta pembuatan *multilingual dense embeddings* dan indeks vektor.
- [x] **Minggu 4 (Pertemuan ke-12):** Integrasi *hybrid fusion* (`RRF`) di `src/search.py` dan sinkronisasi hasil pengerjaan tugas kelompok.
- [x] **Minggu 5 (Pertemuan ke-13):** Penyelesaian *relevance judgement* dan eksperimen evaluasi lintas bahasa **20 kueri** (`P@K`, `Recall@K`, `MAP@K`, `MRR@K`, `nDCG@K`, latensi, memori, serta analisis error & *trade-off*).
- [ ] **Minggu 6 (Pertemuan ke-14):** Penyelesaian antarmuka pencarian (`app.py` sudah berjalan), finalisasi laporan & PPT presentasi (maks. 7 slide), serta *dry-run* demo dan presentasi progres.

## Pembagian Peran & Status Tahap

| Nama Anggota | Peran / Tahap | Rincian Tugas | Status |
| :--- | :--- | :--- | :--- |
| **Davin Ridho Pratama** | Tahap A (Fondasi & Data Awal) | Perancangan struktur repositori GitHub, penyusunan 12 dokumen sampel korpus JSON (id & en), pembuatan skrip `sample_data.py` dan `validate_corpus.py`, serta dokumentasi `README.md`. | Selesai |
| **Farhan Firmansyah** | Tahap B (Korpus & Praproses) | Perluasan korpus penuh wisata & kuliner Jatim, implementasi praproses teks (`data/processed/`), dan penyusunan kueri uji serta *relevance judgement*. | Selesai |
| **Dio Afrizal Yona Saputra** | Tahap C (Indexing & Retrieval) | Pembangunan *inverted index* (`TF-IDF`/`BM25`), implementasi model *multilingual embeddings*, dan skrip pencarian lintas bahasa. | Selesai |
| **Alfi Siti Dwianti** | Tahap D (Evaluasi & Laporan) | Pembuatan antarmuka pencarian, perluasan & pembersihan korpus ke `data/processed/corpus_processed.json` (98 dokumen), evaluasi lintas bahasa (20 kueri, metrik evaluasi termasuk `P@K`, `Recall@K`, `MRR`, `MAP`, `nDCG`, latensi, memori), analisis error & *trade-off*, pembaruan draf laporan akhir, dan persiapan demo. | Siap Finalisasi |