# Jawaban Singkat untuk Pertanyaan "Relevansinya dari mana?"

> Relevansi **tidak ditentukan oleh sistem yang diuji** dan **tidak diacak**. Ada dua sumber independen:
> (1) keanggotaan artikel pada **kategori Wikipedia** yang dibuat editor manusia (otomatis, reproduksibel),
> (2) **penilaian manual dua anggota kelompok** (skala 0/1/2) pada kueri konseptual, dengan kesepakatan
> diukur memakai Cohen's kappa. Untuk kueri topikal, nilai relevansi dijenjangkan memakai **jumlah
> tayangan halaman Wikipedia** (popularitas): 2 = anggota kategori yang termasuk entitas paling populer,
> 1 = anggota kategori lainnya.

## Mengapa tempat terkenal sebaiknya muncul lebih atas
BM25 dan dense hanya menilai kecocokan teks, padahal korpus memuat banyak artikel desa/tempat kecil.
Karena itu ditambahkan **prior popularitas** (`--pop-weight`, default 0,2): skor akhir =
(1-w) x skor relevansi + w x log-popularitas, dihitung hanya di antara 30 kandidat teratas, sehingga
dokumen yang tidak cocok dengan kueri tidak bisa naik hanya karena populer.

Popularitas dihitung per entitas (ID Wikidata): tayangan artikel ID + EN dijumlahkan, sehingga
pasangan terjemahan mendapat nilai sama. Data diambil dengan `src/fetch_popularity.py`.

## Peringatan metodologis (wajib ditulis di laporan)
- Menjenjangkan qrels dengan popularitas **lalu** memakai popularitas sebagai prior peringkat bersifat
  **sirkular**: kenaikan nDCG varian "+Pop" sebagian terjadi karena keduanya memakai sinyal yang sama.
- Karena itu bandingkan juga **P@5, MRR, dan MAP** (relevansi biner/topikal, tidak dipengaruhi popularitas):
  varian "+Pop" yang baik tidak menurunkan metrik ini secara berarti.
- Popularitas adalah asumsi tentang preferensi pengguna ("tempat yang bagus = yang banyak dikunjungi/dibaca"),
  bukan kebenaran mutlak. Tayangan Wikipedia juga dipengaruhi berita dan bahasa pengguna.

# Sumber dan Skema Penilaian Relevansi (Relevance Judgement)

## 1. Dua sumber penilaian

| Sumber | Dipakai untuk | Siapa yang menilai | File |
|---|---|---|---|
| **A. Silver standard dari kategori Wikipedia** | Kueri topikal: "air terjun di Kabupaten Malang", "makanan khas Surabaya", dst. (otomatis, ~60 kueri ID+EN) | Editor Wikipedia (artikel dimasukkan ke kategori oleh manusia) | `eval/queries_auto.csv`, `eval/qrels_auto.csv` |
| **B. Penilaian manual + pooling** | Kueri konseptual lintas bahasa: "tempat melihat matahari terbit", "electric blue flames", "sup daging sapi kuah hitam" | 2 anggota kelompok, independen | `eval/queries_manual.csv`, `eval/qrels_manual.csv` |

### Mengapa kategori Wikipedia sah dipakai sebagai kebenaran dasar
- Penilai **bukan sistem yang diuji**, jadi tidak bias ke BM25 maupun dense.
- **Reproduksibel**: siapa pun yang menjalankan `build_qrels_from_categories.py` mendapat qrels sama (seed tetap).
- **Pasangan lintas bahasa otomatis relevan**: artikel EN dengan ID Wikidata yang sama dengan artikel ID anggota kategori ikut relevan. Karena itu kueri EN harus menemukan artikel ID, dan sebaliknya.
- **Keterbatasan** (wajib ditulis di laporan): artikel yang relevan tetapi tidak berada di kategori itu dianggap tidak relevan, jadi skor cenderung *lebih rendah* dari yang sebenarnya (recall pada qrels bersifat konservatif).

## 2. Aturan relevansi
Skala berjenjang (dipakai sumber B):

| Skor | Arti |
|---|---|
| 2 | Dokumen langsung menjawab kebutuhan kueri |
| 1 | Topik terkait, tidak spesifik (mis. kueri "sup daging sapi" -> bakso) |
| 0 | Tidak relevan |

Bahasa dokumen **tidak memengaruhi** nilai: dokumen EN yang menjawab kueri ID tetap bernilai 2. Sumber A memakai nilai 2 untuk semua dokumen relevan.

## 3. Prosedur sumber B (pooling)
1. Kelompok menulis kueri konseptual di `eval/queries_manual.csv` **sebelum** melihat hasil sistem.
2. `python src/pooling.py make --dense` mengambil top-20 BM25 (+ varian stemming) dan top-20 dense per kueri, lalu menambahkan pasangan lintas bahasanya. Gabungan inilah yang dinilai. Dense wajib ikut agar dokumen yang hanya ditemukan lintas bahasa tidak terlewat (kalau hanya BM25, penilaian bias ke BM25).
3. Penilai A mengisi `relevance_a`, penilai B mengisi `relevance_b`, **tanpa saling melihat**.
4. `python src/agreement.py` menghitung Cohen's kappa (target >= 0,6).
5. Baris yang a != b didiskusikan, hasil disepakati ditulis di `relevance_final`.
6. `python src/pooling.py qrels` -> `eval/qrels_manual.csv`. Dokumen di luar pool dianggap 0 (asumsi standar pooling).

## 4. Validasi silver standard (disarankan)
Ambil 5 kueri otomatis, nilai pool top-10 BM25 + dense secara manual dengan prosedur di atas, lalu laporkan berapa persen penilaian manual sependapat dengan qrels otomatis. Angka ini menjadi bukti kualitas qrels otomatis di laporan.

## 5. Cara menjalankan
```
python src/build_qrels_from_categories.py --list        # lihat kategori + jumlah dokumen
python src/build_qrels_from_categories.py --max-cats 30 # buat kueri + qrels otomatis
python src/run_compare.py                               # BM25 vs Dense vs Hybrid
```
