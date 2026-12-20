# Rancangan Arsitektur Sistem

## 1. Pemilihan metode

| Komponen | Pilihan | Alasan |
|---|---|---|
| **Baseline leksikal** | BM25 (k1=1,5; b=0,75) | Standar kuat untuk teks pendek; lebih baik dari TF-IDF mentah karena normalisasi panjang dokumen. TF-IDF cosine dipakai sebagai pembanding kedua. |
| **Praproses leksikal** | lowercase, tokenisasi alfanumerik, stopword ID+EN, stemming Sastrawi (ID, opsional) | Bahasa campuran -> satu analyzer gabungan; stemming dievaluasi sebagai ablation. |
| **Komponen modern** | Multilingual embedding `multilingual-e5-small` (alt: `paraphrase-multilingual-MiniLM-L12-v2`) | Ruang vektor bersama ID-EN, sehingga "matahari terbit" dekat dengan "sunrise". Ukuran kecil, bisa jalan di CPU/Colab. |
| **Indeks vektor** | Matriks NumPy (korpus < 1.000 dok); FAISS `IndexFlatIP` bila lebih besar | Pencarian eksak sudah cukup cepat; FAISS hanya untuk skala. |
| **Fusi** | Reciprocal Rank Fusion (k=60) BM25 + dense | Tidak perlu normalisasi skor antar-sistem yang skalanya berbeda. |
| **(Opsional)** Re-ranking | Cross-encoder multibahasa pada top-10 | Hanya bila waktu tersisa; bukan syarat. |

Sistem yang dibandingkan: **S1 BM25**, **S2 Dense**, **S3 Hybrid-RRF** (+ S0 TF-IDF sebagai referensi).

## 2. Indexing pipeline

```mermaid
flowchart LR
    A[Korpus mentah<br/>JSON ID + EN] --> B[Validasi & pembersihan<br/>field wajib, duplikat,<br/>cek bahasa, NFKC]
    B --> C[Korpus bersih<br/>corpus_clean.json<br/>index_text = judul + teks]
    C --> D1[Analyzer leksikal<br/>lowercase, tokenisasi,<br/>stopword, stem]
    C --> D2[Encoder multibahasa<br/>prefix 'passage: ',<br/>normalisasi L2]
    D1 --> E1[(Inverted index<br/>+ statistik BM25)]
    D2 --> E2[(Indeks vektor<br/>NumPy / FAISS)]
    C --> E3[(Metadata store<br/>doc_id, judul, lang,<br/>kategori, sumber)]
```

## 3. Query pipeline

```mermaid
flowchart LR
    Q[Kueri pengguna<br/>ID atau EN] --> N[Normalisasi kueri<br/>+ deteksi bahasa]
    N --> L[Analyzer leksikal]
    N --> V[Encoder multibahasa<br/>prefix 'query: ']
    L --> R1[BM25 search<br/>top-k]
    V --> R2[Vector search<br/>cosine top-k]
    E1[(Inverted index)] --> R1
    E2[(Indeks vektor)] --> R2
    R1 --> F[Fusi RRF]
    R2 --> F
    F --> T[Ambang skor<br/>kueri di luar cakupan]
    T --> O[Hasil: judul, bahasa,<br/>kategori, cuplikan, skor, sumber]
    M[(Metadata store)] --> O
```

Catatan desain:
- Kueri **tidak diterjemahkan**; pencocokan lintas bahasa ditangani ruang embedding bersama.
- Filter opsional berdasarkan `category` dan `lang` pada tahap output.
- `entity_group` hanya dipakai untuk evaluasi, bukan untuk ranking.

## 4. Struktur data dokumen

`doc_id, title, category, region, lang, text, index_text, entity_group, source_name, source_url, license_or_access`
