# Laporan Eksplorasi Korpus

## 1. Statistik korpus

| Lang | Wisata | Kuliner | Total | Rata-rata token (setelah stopword) |
|---|---|---|---|---|
| id | 3 | 4 | 7 | 21.6 |
| en | 3 | 2 | 5 | 21.4 |

Panjang teks: min 24, maks 30, rata-rata 26.2 kata.

## 2. Frekuensi term (top 12 per bahasa)

**id** (vocab=112, token=151): khas(5), sapi(4), bromo(3), taman(3), nasional(3), kawah(3), cingur(3), soto(3), lamongan(3), bakso(3), malang(3), gunung(2)

**en** (vocab=87, token=107): east(4), java(4), beef(3), mount(2), bromo(2), ijen(2), crater(2), baluran(2), national(2), park(2), rawon(2), soup(2)

Hapax legomena (term muncul 1x): id=87 (78% dari vocab), en=72 (83% dari vocab)

## 3. Tumpang-tindih kosakata ID-EN (kunci cross-lingual leksikal)

Term yang sama di kedua bahasa (17): africa, baluran, banteng, bekol, blue, bromo, cingur, ijen, java, keluak, little, petis, rawon, rujak, situbondo, surabaya, tengger

Interpretasi: tumpang-tindih terbatas pada *named entity* (bromo, ijen, surabaya, rawon, cingur, petis, banteng...). Kata umum (matahari terbit vs sunrise, sup vs soup) TIDAK ber-overlap, inilah celah yang ditutup embedding multibahasa.

## 4. Kualitas data

- Total 12 dokumen; entitas dengan pasangan ID+EN: 5; tanpa pasangan (hanya 1 bahasa): 2 ['SOTO_LAMONGAN', 'BAKSO_MALANG']
- Seluruh sumber: ['English Wikipedia', 'Wikipedia Indonesia'] (satu jenis sumber -> bias gaya penulisan)
- Duplikat doc_id/teks: 0; field kosong: 0; label bahasa konsisten dengan isi teks.
- Dokumen JATIM_005 memuat frasa Inggris ('Little Africa in Java') -> code-mixing wajar, dipertahankan.
- Field `region` tidak seragam ('Surabaya' vs 'Surabaya / East Java' vs 'Jawa Timur') -> tidak dipakai sebagai filter sampai dibakukan.
- Teks sangat pendek (24-30 kata, 1 kalimat): cocok untuk prototipe, tetapi variasi kosakata kecil sehingga metrik rentan tidak stabil.

## 5. Representasi leksikal (TF-IDF): uji pasangan terjemahan

| Dokumen | Pasangan teratas menurut TF-IDF | Rank pasangan benar | Cosine |
|---|---|---|---|
| JATIM_001 Gunung Bromo | Mount Bromo | 1 | 0.21 |
| JATIM_002 Mount Bromo | Gunung Bromo | 1 | 0.21 |
| JATIM_003 Kawah Ijen | Ijen Crater | 1 | 0.16 |
| JATIM_004 Ijen Crater | Kawah Ijen | 1 | 0.16 |
| JATIM_005 Taman Nasional Baluran | Baluran National Park | 1 | 0.34 |
| JATIM_006 Baluran National Park | Taman Nasional Baluran | 1 | 0.34 |
| JATIM_007 Rawon | Rawon Beef Soup | 1 | 0.16 |
| JATIM_008 Rawon Beef Soup | Rawon | 1 | 0.16 |
| JATIM_009 Rujak Cingur | Rujak Cingur Surabaya | 1 | 0.38 |
| JATIM_010 Rujak Cingur Surabaya | Rujak Cingur | 1 | 0.38 |

(Tabel dibatasi 15 baris dari 10 pasangan.)

Hit@1 lintas bahasa (TF-IDF): 10/10. Catatan: berhasil bila ada named entity bersama; akan gagal pada kueri/dokumen tanpa entitas bersama. Skor cosine rendah menunjukkan kemiripan hanya dari 1-3 term.
