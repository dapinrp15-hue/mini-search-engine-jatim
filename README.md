
# Mini Search Engine Wisata & Kuliner Jawa Timur (ID / EN)

Sistem *Information Retrieval* (IR) dwibahasa (Bahasa Indonesia & Inggris) untuk pencarian destinasi wisata dan kuliner khas Jawa Timur. Proyek ini membandingkan baseline leksikal (**BM25** dan **TF-IDF**) dengan pendekatan *dense retrieval* multibahasa serta fusi peringkat **Hybrid (Reciprocal Rank Fusion / RRF)** pada protokol evaluasi yang seragam.

---

## Ringkasan Korpus & Evaluasi

- **Korpus**: 1.341 dokumen wisata dan kuliner Jawa Timur (bahasa Indonesia dan Inggris) yang telah divalidasi dan dinormalisasi di `data/processed/corpus_processed.json` (bersumber dari data publik/CC BY-SA seperti Wikipedia Indonesia & English Wikipedia).
- **Set Evaluasi**: 20 kueri uji (`Q01`–`Q20`, mencakup kueri spesifik entitas maupun kueri deskriptif/luas dalam bahasa ID dan EN) dengan *graded relevance* (`0`, `1`, `2`) sebanyak 240 penilaian relevansi pada `eval/queries.csv` dan `eval/qrels.csv`.

### Hasil Benchmark Utama (`run_eval_all.py`)

| Mode | P@5 | R@5 | MRR | MAP | nDCG@5 | Lat(ms) | PeakMB |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **bm25** | 0.730 | 0.606 | 0.935 | 0.656 | 0.806 | 6.89 | 0.04 |
| **tfidf** | 0.660 | 0.567 | 0.887 | 0.628 | 0.751 | 6.70 | 0.31 |
| **dense** | 0.230 | 0.205 | 0.523 | 0.215 | 0.312 | 57.24 | 714.82 |
| **hybrid** | 0.510 | 0.420 | 0.910 | 0.473 | 0.648 | 61.10 | 0.19 |

- **BM25** mencatat efektivitas terbaik (`nDCG@5: 0.806`, `MRR: 0.935`, `MAP: 0.656`) dengan latensi rendah (`~6.89 ms`) dan jejak memori ringan (`0.04 MB` *peak traced*), karena banyak kueri memuat istilah entitas spesifik (*Bromo*, *Ijen*, *Tumpak Sewu*, *Rawon*, *keluak*, *Rujak Cingur*, *petis*, *Baluran*, *Trowulan*).
- **Dense** (`paraphrase-multilingual-MiniLM-L12-v2`) memiliki beban memori dan latensi jauh lebih tinggi serta skor lebih rendah pada *qrels* berbasis *pooling* leksikal awal, sedangkan **Hybrid (RRF)** mempertahankan `MRR` tinggi (`0.910`) dan membantu pada beberapa kueri luas/campuran (`Q08`, `Q20`) namun dapat menurunkan skor pada kueri entitas yang sudah sangat presisi di BM25.

---

## Instalasi

Pastikan Python 3 terpasang dan aktifkan *virtual environment* di direktori *root* proyek:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Catatan:** Mode `dense` dan `hybrid` menggunakan `sentence-transformers` dan akan mengunduh/memuat model `paraphrase-multilingual-MiniLM-L12-v2` serta menyimpan cache *embedding* di `data/index/`.

---

## Cara Menjalankan

### 1. Pencarian lewat CLI (`src/search.py`)

```powershell
python -m src.search "rawon kuah hitam keluak" --mode bm25 --k 5
python -m src.search "Mount Bromo sunrise" --mode hybrid --lang en --k 5
python -m src.search "pantai pasir putih selatan" --mode tfidf --category wisata --k 5
```

Opsi yang tersedia:

- `--mode`: `bm25`, `tfidf`, `dense`, `hybrid`
- `--k`: jumlah hasil pencarian
- `--lang`: `id`, `en`
- `--category`: `wisata`, `kuliner`
- `--expand`: ekspansi glosarium dwibahasa opsional

### 2. Antarmuka Aplikasi (`app.py`)

```powershell
streamlit run app.py
```

**Catatan:** Jika antarmuka pada `app.py` memakai framework/perintah lain, sesuaikan dengan baris eksekusi di `app.py`.

### 3. Evaluasi & Analisis Error

```powershell
python -m run_eval_all
python -m src.error_analysis
```

---

## Struktur Proyek Utama

- `data/processed/corpus_processed.json` — korpus bersih siap pakai (1.341 dokumen ID & EN).
- `eval/queries.csv` & `eval/qrels.csv` — 20 kueri uji dan 240 penilaian relevansi berjenjang (`0/1/2`).
- `src/preprocess.py` & `src/retrieval_utils.py` — normalisasi teks, tokenisasi, *stopword*, *stemming* opsional, serta utilitas *query expansion*.
- `src/lexical_index.py` — indeks *inverted* **BM25** (`k1=1.5`, `b=0.75`) dan **TF-IDF**.
- `src/dense_index.py` — *dense retrieval* berbasis *multilingual sentence embedding* dan cache `embeddings.npy`.
- `src/search.py` — mesin pencarian multi-mode (`bm25`, `tfidf`, `dense`, `hybrid` via RRF) dan CLI.
- `run_eval_all.py` & `src/error_analysis.py` — skrip *benchmarking* metrik, latensi, memori, serta analisis error per kueri.
- `docs/` & `reports/` — dokumentasi arsitektur, rencana evaluasi, dan laporan eksplorasi/evaluasi.

---

## Sumber Data, Model, Pustaka & Alat Bantu AI

- **Sumber Korpus**: artikel publik/berlisensi terbuka (CC BY-SA) mengenai wisata dan kuliner Jawa Timur dalam bahasa Indonesia dan Inggris (seperti Wikipedia Indonesia & English Wikipedia).
- **Model Embedding**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- **Pustaka Utama**: Python 3, `numpy`, `scikit-learn`, `sentence-transformers`, serta pustaka pendukung sesuai `requirements.txt`.
- **Alat Bantu AI**: asisten AI digunakan selama pengembangan untuk membantu *debugging* skrip, perapian struktur repositori, analisis hasil eksperimen, dan penyusunan dokumentasi; seluruh kode dan hasil evaluasi diperiksa dan dijalankan secara lokal oleh tim.