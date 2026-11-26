import json
from pathlib import Path

sample_docs = [
    {
        "doc_id": "JATIM_001",
        "title": "Gunung Bromo",
        "category": "wisata",
        "region": "Probolinggo / Pasuruan / Malang / Lumajang",
        "lang": "id",
        "text": "Gunung Bromo merupakan salah satu destinasi wisata alam terkenal di Jawa Timur yang dikenal dengan pemandangan matahari terbit dan lautan pasir.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Gunung_Bromo",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_002",
        "title": "Rawon",
        "category": "kuliner",
        "region": "Surabaya / Jawa Timur",
        "lang": "id",
        "text": "Rawon adalah masakan khas Indonesia berupa sup daging berkuah hitam yang menggunakan keluak sebagai bumbu utama dan berasal dari Jawa Timur.",
        "source_name": "Wikipedia Indonesia",
        "source_url": "https://id.wikipedia.org/wiki/Rawon",
        "license_or_access": "CC BY-SA / Publik"
    },
    {
        "doc_id": "JATIM_003",
        "title": "Mount Bromo",
        "category": "wisata",
        "region": "East Java",
        "lang": "en",
        "text": "Mount Bromo is an active volcano and popular tourist destination in East Java, Indonesia, famous for sunrise views across the Tengger caldera.",
        "source_name": "English Wikipedia",
        "source_url": "https://en.wikipedia.org/wiki/Mount_Bromo",
        "license_or_access": "CC BY-SA / Publik"
    }
]

output_path = Path("data/raw/sample_jatim.json")
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(sample_docs, f, ensure_ascii=False, indent=2)

print(f"Tersimpan {len(sample_docs)} dokumen ke {output_path}")