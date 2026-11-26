# Pencarian Wisata & Kuliner Jawa Timur Lintas Bahasa

Mini search engine lintas bahasa (Indonesia–Inggris) untuk topik wisata dan kuliner Jawa Timur dengan perbandingan baseline leksikal (TF-IDF/BM25) dan pendekatan modern (multilingual embeddings).

## Struktur Folder
- `data/raw/`: data sampel mentah awal (10–30 dokumen)
- `data/processed/`: data bersih siap proses
- `scripts/`: skrip pengambilan sampel dan utilitas awal
- `src/`: modul praproses, indexing, retrieval, dan evaluasi