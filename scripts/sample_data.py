import json
from pathlib import Path

sample_docs = [
    {
        "doc_id": "JATIM_001",
        "title": "Gunung Bromo",
        "category": "wisata",
        "region": "Probolinggo / Pasuruan / Malang / Lumajang",
        "lang": "id",
        "text": "Gunung Bromo merupakan destinasi wisata alam ikonik di Jawa Timur yang terkenal dengan pemandangan matahari terbit dan hamparan lautan pasir di kawasan Taman Nasional Bromo Tengger Semeru.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Gunung_Bromo",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_002",
        "title": "Mount Bromo",
        "category": "wisata",
        "region": "East Java",
        "lang": "en",
        "text": "Mount Bromo is an active volcano and famous tourist destination in East Java, Indonesia, renowned for sunrise viewpoints overlooking the Tengger caldera and Sea of Sand.",
        "source_name": "English Wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Mount_Bromo",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_003",
        "title": "Kawah Ijen",
        "category": "wisata",
        "region": "Banyuwangi / Bondowoso",
        "lang": "id",
        "text": "Kawah Ijen adalah danau kawah asam berwarna hijau toska di perbatasan Banyuwangi dan Bondowoso yang terkenal dengan fenomena api biru atau blue fire pada dini hari.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Gunung_Ijen",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_004",
        "title": "Ijen Crater",
        "category": "wisata",
        "region": "Banyuwangi / East Java",
        "lang": "en",
        "text": "Ijen Crater in East Java features a turquoise acidic volcanic lake and is one of the few places in the world where visitors can witness electric blue flames at night.",
        "source_name": "English Wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Ijen",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_005",
        "title": "Taman Nasional Baluran",
        "category": "wisata",
        "region": "Situbondo",
        "lang": "id",
        "text": "Taman Nasional Baluran di Situbondo dikenal sebagai Little Africa in Java karena padang savana Bekol yang luas serta habitat satwa liar seperti banteng dan rusa.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Taman_Nasional_Baluran",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_006",
        "title": "Baluran National Park",
        "category": "wisata",
        "region": "Situbondo / East Java",
        "lang": "en",
        "text": "Baluran National Park in Situbondo, East Java is nicknamed Little Africa in Java due to its expansive Bekol savanna and wildlife including wild banteng and deer.",
        "source_name": "English Wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Baluran_National_Park",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_007",
        "title": "Rawon",
        "category": "kuliner",
        "region": "Surabaya / Jawa Timur",
        "lang": "id",
        "text": "Rawon adalah masakan khas Jawa Timur berupa sup daging sapi berkuah hitam pekat yang menggunakan keluak sebagai bumbu utama dan disajikan bersama tauge pendek serta telur asin.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Rawon",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_008",
        "title": "Rawon Beef Soup",
        "category": "kuliner",
        "region": "Surabaya / East Java",
        "lang": "en",
        "text": "Rawon is a traditional East Javanese beef soup characterized by its rich dark broth flavored with keluak nuts, typically served with steamed rice, bean sprouts, and salted egg.",
        "source_name": "English Wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Rawon",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_009",
        "title": "Rujak Cingur",
        "category": "kuliner",
        "region": "Surabaya",
        "lang": "id",
        "text": "Rujak cingur adalah makanan tradisional khas Surabaya yang memadukan irisan cingur atau moncong sapi rebus dengan buah, sayuran, tempe, tahu, dan bumbu petis udang.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Rujak_cingur",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_010",
        "title": "Rujak Cingur Surabaya",
        "category": "kuliner",
        "region": "Surabaya / East Java",
        "lang": "en",
        "text": "Rujak cingur is an iconic Surabaya dish combining boiled beef snout slices with tropical fruits, vegetables, tofu, tempeh, and a savory black shrimp paste sauce called petis.",
        "source_name": "English Wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Rujak_cingur",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_011",
        "title": "Soto Lamongan",
        "category": "kuliner",
        "region": "Lamongan",
        "lang": "id",
        "text": "Soto Lamongan merupakan soto ayam berkuah kuning gurih khas Kabupaten Lamongan yang memiliki ciri khas taburan bubuk koya dari kerupuk udang dan bawang putih.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Soto_Lamongan",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_012",
        "title": "Bakso Malang",
        "category": "kuliner",
        "region": "Malang",
        "lang": "id",
        "text": "Bakso Malang adalah hidangan bakso sapi khas Kota Malang yang disajikan lengkap dengan tahu, siomay, pangsit goreng, mie kuning, dan kuah kaldu sapi hangat.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Bakso_Malang",
        "license_or_access": "CC BY-SA / Publik"
    }
]

output_path = Path("data/raw/sample_jatim.json")
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(sample_docs, f, ensure_ascii=False, indent=2)

print(f"Tersimpan {len(sample_docs)} dokumen ke {output_path}")