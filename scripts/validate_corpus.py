import json
from pathlib import Path

REQUIRED_FIELDS = [
    "doc_id",
    "title",
    "category",
    "region",
    "lang",
    "text",
    "source_name",
    "source_url",
    "license_or_access",
]

VALID_CATEGORIES = {"wisata", "kuliner"}
VALID_LANGS = {"id", "en"}


def validate_raw_folder(raw_dir: str = "data/raw") -> None:
    files = sorted(Path(raw_dir).glob("*.json"))
    if not files:
        print("Tidak ada file .json ditemukan di data/raw/")
        return

    seen_ids = set()
    total_docs = 0
    errors = []

    for file_path in files:
        with open(file_path, "r", encoding="utf-8") as f:
            docs = json.load(f)

        for idx, doc in enumerate(docs, start=1):
            total_docs += 1
            for field in REQUIRED_FIELDS:
                if field not in doc or not str(doc[field]).strip():
                    errors.append(f"{file_path.name} item #{idx}: field '{field}' kosong/tidak ada")

            doc_id = doc.get("doc_id", "")
            if doc_id in seen_ids:
                errors.append(f"{file_path.name} item #{idx}: duplikat doc_id '{doc_id}'")
            seen_ids.add(doc_id)

            if doc.get("category") not in VALID_CATEGORIES:
                errors.append(f"{file_path.name} ({doc_id}): category harus 'wisata' atau 'kuliner'")

            if doc.get("lang") not in VALID_LANGS:
                errors.append(f"{file_path.name} ({doc_id}): lang harus 'id' atau 'en'")

    print(f"Total file diperiksa: {len(files)} | Total dokumen: {total_docs}")
    if errors:
        print("Ditemukan error:")
        for err in errors:
            print(" -", err)
    else:
        print("VALID: Semua dokumen memenuhi skema 9 field standar.")


if __name__ == "__main__":
    validate_raw_folder()