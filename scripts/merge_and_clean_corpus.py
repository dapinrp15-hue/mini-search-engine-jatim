import argparse
import json
from pathlib import Path

REQUIRED_KEYS = {
    "doc_id",
    "title",
    "category",
    "region",
    "lang",
    "text",
    "index_text",
    "entity_group",
    "source_name",
    "source_url",
    "license_or_access",
}


def clean_text(val: str) -> str:
    return " ".join(str(val or "").split()).strip()


def load_json_array(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8-sig")
    start = raw.find("[")
    if start == -1:
        raise ValueError(f"Tidak ditemukan array JSON '[' pada {path}")
    data = json.loads(raw[start:])
    if not isinstance(data, list):
        raise ValueError(f"Isi {path} bukan list/array JSON")
    return data


def merge_and_clean(base_docs: list[dict], extra_docs: list[dict]) -> list[dict]:
    merged: list[dict] = []
    seen: set[tuple[str, str]] = set()

    for doc in base_docs + extra_docs:
        lang = clean_text(doc.get("lang", "")).lower()
        title = clean_text(doc.get("title", ""))
        dedup_key = (lang, title.lower())
        if not title or dedup_key in seen:
            continue
        seen.add(dedup_key)

        text = clean_text(doc.get("text", ""))
        index_text = clean_text(doc.get("index_text") or f"{title}. {text}")

        item = {
            "doc_id": f"JATIM_{len(merged) + 1:03d}",
            "title": title,
            "category": clean_text(doc.get("category", "")).lower(),
            "region": clean_text(doc.get("region", "")),
            "lang": lang,
            "text": text,
            "index_text": index_text,
            "entity_group": clean_text(doc.get("entity_group", "")),
            "source_name": clean_text(doc.get("source_name", "")),
            "source_url": clean_text(doc.get("source_url", "")),
            "license_or_access": "CC BY-SA / Publik",
        }
        merged.append(item)

    return merged


def validate_docs(docs: list[dict]) -> list[str]:
    errors: list[str] = []
    ids_seen: set[str] = set()
    if not docs:
        return ["Korpus kosong."]

    for idx, d in enumerate(docs):
        missing = REQUIRED_KEYS - set(d.keys())
        if missing:
            errors.append(f"Item #{idx} kurang field: {sorted(missing)}")
            continue
        if d["doc_id"] in ids_seen:
            errors.append(f"Duplikat doc_id: {d['doc_id']}")
        ids_seen.add(d["doc_id"])
        if d["lang"] not in {"id", "en"}:
            errors.append(f"{d['doc_id']}: lang tidak valid ({d['lang']})")
        if d["category"] not in {"wisata", "kuliner"}:
            errors.append(f"{d['doc_id']}: category tidak valid ({d['category']})")
        if not d["text"] or not d["index_text"]:
            errors.append(f"{d['doc_id']}: text/index_text kosong")
        if not d["source_name"] or not d["source_url"]:
            errors.append(f"{d['doc_id']}: source_name/source_url kosong")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Gabung & bersihkan korpus Jatim ke data/processed/")
    parser.add_argument("--base", default="data/raw/sample_jatim.json", help="File JSON korpus awal")
    parser.add_argument(
        "--extra-records",
        default="data/raw/jatim_extra_records.json",
        help="File JSON tambahan korpus",
    )
    parser.add_argument("--out", default="data/processed/corpus_processed.json", help="Output JSON bersih")
    args = parser.parse_args()

    base_docs = load_json_array(Path(args.base))
    extra_docs = load_json_array(Path(args.extra_records))
    cleaned = merge_and_clean(base_docs, extra_docs)
    errors = validate_docs(cleaned)

    print(f"Total dokumen bersih: {len(cleaned)}")
    print("Bahasa  :", {l: sum(1 for d in cleaned if d["lang"] == l) for l in ("id", "en")})
    print("Kategori:", {c: sum(1 for d in cleaned if d["category"] == c) for c in ("wisata", "kuliner")})

    if errors:
        print("\n[ERROR VALIDASI]")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Berhasil disimpan ke: {out_path}")


if __name__ == "__main__":
    main()