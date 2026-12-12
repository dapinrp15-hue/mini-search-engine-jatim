import csv
import json
from pathlib import Path

OUT_DIR = Path("eval")
QUERIES_JSON = Path("data/eval/queries.json")
QRELS_TSV = Path("data/eval/qrels.tsv")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    qs = json.loads(QUERIES_JSON.read_text(encoding="utf-8"))
    with open(OUT_DIR / "queries.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["query_id", "type", "query", "lang", "category"]
        )
        writer.writeheader()
        for q in qs:
            writer.writerow({
                "query_id": q["query_id"],
                "type": f"{q.get('lang', '')}/{q.get('category', '')}",
                "query": q["query"],
                "lang": q.get("lang", ""),
                "category": q.get("category", ""),
            })

    q_rows = [
        line.strip().split("\t")
        for line in QRELS_TSV.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    with open(OUT_DIR / "qrels.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["query_id", "doc_id", "relevance"])
        for r in q_rows:
            writer.writerow([r[0], r[2], r[3]])

    print(f"OK: {len(qs)} kueri -> eval/queries.csv | {len(q_rows)} baris -> eval/qrels.csv")


if __name__ == "__main__":
    main()