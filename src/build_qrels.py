import json
from pathlib import Path

POOL_PATH = Path("data/eval/pool_candidates.json")
QRELS_PATH = Path("data/eval/qrels.tsv")


def main():
    pool = json.loads(POOL_PATH.read_text(encoding="utf-8"))
    lines = []
    missing = []

    for qid, items in pool.items():
        for item in items:
            rel = item.get("relevance")
            if rel not in (0, 1, 2):
                missing.append((qid, item["doc_id"], rel))
                continue
            lines.append(f"{qid}\t0\t{item['doc_id']}\t{rel}")

    if missing:
        print(f"Peringatan: masih ada {len(missing)} item dengan relevance belum valid (0/1/2).")
        print("Contoh 5 item belum terisi:", missing[:5])

    QRELS_PATH.parent.mkdir(parents=True, exist_ok=True)
    QRELS_PATH.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    print(f"Tersimpan {len(lines)} baris judgement ke {QRELS_PATH}")


if __name__ == "__main__":
    main()