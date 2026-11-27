# Pencarian Wisata & Kuliner Jawa Timur Lintas Bahasa

Mini search engine lintas bahasa (Indonesia–Inggris) untuk topik wisata dan kuliner Jawa Timur dengan perbandingan baseline leksikal (TF-IDF/BM25) dan pendekatan modern (multilingual embeddings).

## Struktur Folder
- `data/raw/`: data korpus mentah format JSON (`sample_jatim.json` + tambahan korpus Tahap B)
- `data/processed/`: data bersih siap proses (output Tahap B)
- `scripts/`: skrip pembuatan sampel (`sample_data.py`) dan validasi skema (`validate_corpus.py`)
- `src/`: modul praproses, indexing, retrieval, dan evaluasi (Tahap B–D)

## Standar Skema Korpus (Wajib untuk Tahap B)
Setiap dokumen JSON di `data/raw/` wajib memiliki 9 field berikut:
- `doc_id`: ID unik dokumen (contoh: `JATIM_001`)
- `title`: judul objek wisata atau kuliner
- `category`: `wisata` atau `kuliner`
- `region`: kabupaten/kota di Jawa Timur
- `lang`: `id` atau `en`
- `text`: deskripsi konten dokumen
- `source_name`: nama sumber terbuka/berizin
- `source_url`: tautan sumber asli
- `license_or_access`: keterangan lisensi atau status akses

## Cara Menjalankan Skrip Tahap A
1. Generate sampel awal: `python scripts/sample_data.py`
2. Validasi seluruh file JSON di `data/raw/`: `python scripts/validate_corpus.py`