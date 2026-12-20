# Rencana Evaluasi

## 1. Tujuan
1. Mengukur kualitas baseline leksikal (BM25).
2. Mengukur apakah dense / hybrid retrieval meningkatkan hasil, terutama untuk kueri **lintas bahasa**.

## 2. Kueri uji (`eval/queries.csv`)
19 kueri awal (sampel 12 dokumen), seimbang ID/EN, terbagi dalam tipe:

| Tipe | Tujuan | Contoh |
|---|---|---|
| cross-lingual | Kueri satu bahasa, dok relevan di bahasa lain | `sunrise viewpoint volcano East Java` -> Gunung Bromo (ID) |
| monolingual | Kontrol: seharusnya mudah bagi BM25 | `bakso Malang` |
| multi-relevan | Banyak dokumen relevan | `makanan khas Surabaya` |
| cross-lingual-tanpa-pasangan | Dok relevan hanya ada di satu bahasa | `chicken soup with yellow broth` -> Soto Lamongan (ID) |
| kategori-luas | Kueri umum, relevansi sebagian | `wisata alam Jawa Timur` |
| di-luar-cakupan | Tidak ada jawaban benar | `pantai di Bali` |

**Target saat korpus dikembangkan:** minimal 30 kueri (>= 10 per tipe utama), ditulis oleh anggota kelompok **sebelum** melihat hasil sistem.

## 3. Skema relevance judgement (`eval/qrels.csv`)
Skala berjenjang:

| Skor | Arti |
|---|---|
| 2 | Sangat relevan: dokumen langsung menjawab kebutuhan kueri |
| 1 | Relevan sebagian: topik terkait tetapi tidak spesifik |
| 0 | Tidak relevan (tidak dituliskan di file; default) |

Aturan:
- Relevansi dinilai **tanpa memandang bahasa dokumen**; dokumen EN yang menjawab kueri ID tetap skor 2.
- Penilaian dilakukan oleh **>= 2 anggota secara independen**; selisih didiskusikan. Hitung Cohen's kappa sebagai bukti reliabilitas.
- Pooling: gabungkan top-10 dari BM25, Dense, Hybrid, lalu nilai semua dokumen di pool agar tidak bias ke satu sistem. (Untuk korpus < 100 dok, nilai seluruh dokumen.)
- Format: `query_id,doc_id,relevance`.

## 4. Metrik
| Metrik | Kegunaan |
|---|---|
| Precision@5, Recall@10 | Kualitas halaman pertama & cakupan |
| MRR | Seberapa cepat hasil relevan pertama muncul |
| MAP | Kualitas ranking keseluruhan (biner: rel >= 1) |
| **nDCG@10** | Metrik utama, memakai relevansi berjenjang |
| **Cross-lingual hit rate@k** | Persentase kueri lintas bahasa yang menemukan minimal satu dok relevan berbahasa berbeda di top-k |

Kueri di luar cakupan dianalisis terpisah (apakah ambang skor menolak hasil).

## 5. Protokol pengujian
1. **Bekukan** korpus bersih, kueri, dan qrels sebelum membandingkan sistem.
2. Jalankan S0-S3 dengan kueri yang sama; simpan run per sistem.
3. Hitung metrik per kueri, lalu rata-rata, dan **per tipe kueri** (inti analisis lintas bahasa).
4. Ablation: BM25 dengan/tanpa stopword, dengan/tanpa stemming; dua model embedding.
5. Uji signifikansi: paired bootstrap atau Wilcoxon pada nDCG per kueri.
6. Analisis kegagalan: pilih 3-5 kueri terburuk tiap sistem dan jelaskan penyebabnya.

## 6. Keterbatasan yang harus dicatat
- Sampel 12 dokumen: metrik tidak stabil dan P@5 dibatasi jumlah dok relevan (2). Gunakan hasil sebagai uji pipeline, bukan kesimpulan.
- Semua dokumen dari Wikipedia: gaya teks seragam, kueri nyata pengguna bisa lebih beragam.
