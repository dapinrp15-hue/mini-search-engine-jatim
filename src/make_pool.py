import json
import re
from pathlib import Path

CORPUS_PATH = Path("data/processed/corpus_processed.json")
OUT_DIR = Path("data/eval")

QUERIES = [
    {"query_id": "Q01", "query": "pemandangan matahari terbit gunung bromo", "lang": "id", "category": "wisata"},
    {"query_id": "Q02", "query": "fenomena api biru kawah ijen banyuwangi", "lang": "id", "category": "wisata"},
    {"query_id": "Q03", "query": "air terjun tumpak sewu coban sewu lumajang malang", "lang": "id", "category": "wisata"},
    {"query_id": "Q04", "query": "pantai pasir putih selatan malang blitar", "lang": "id", "category": "wisata"},
    {"query_id": "Q05", "query": "savana taman nasional baluran situbondo", "lang": "id", "category": "wisata"},
    {"query_id": "Q06", "query": "peninggalan kerajaan majapahit candi gapura trowulan", "lang": "id", "category": "wisata"},
    {"query_id": "Q07", "query": "monumen tugu pahlawan sejarah surabaya", "lang": "id", "category": "wisata"},
    {"query_id": "Q08", "query": "museum wisata edukasi keluarga batu malang", "lang": "id", "category": "wisata"},
    {"query_id": "Q09", "query": "taman kota ruang terbuka hijau surabaya kediri", "lang": "id", "category": "wisata"},
    {"query_id": "Q10", "query": "rawon kuah hitam keluak surabaya jawa timur", "lang": "id", "category": "kuliner"},
    {"query_id": "Q11", "query": "rujak cingur bumbu petis khas surabaya", "lang": "id", "category": "kuliner"},
    {"query_id": "Q12", "query": "soto lamongan bubuk koya bakso malang", "lang": "id", "category": "kuliner"},
    {"query_id": "Q13", "query": "Mount Bromo sunrise Tengger caldera East Java", "lang": "en", "category": "wisata"},
    {"query_id": "Q14", "query": "Ijen Crater blue fire volcanic lake Banyuwangi", "lang": "en", "category": "wisata"},
    {"query_id": "Q15", "query": "Tumpak Sewu waterfall East Java", "lang": "en", "category": "wisata"},
    {"query_id": "Q16", "query": "historical monuments and museums in East Java", "lang": "en", "category": "wisata"},
    {"query_id": "Q17", "query": "national park wildlife savanna East Java", "lang": "en", "category": "wisata"},
    {"query_id": "Q18", "query": "Rawon East Javanese beef soup keluak", "lang": "en", "category": "kuliner"},
    {"query_id": "Q19", "query": "Rujak Cingur Surabaya petis shrimp paste", "lang": "en", "category": "kuliner"},
    {"query_id": "Q20", "query": "makanan tradisional khas jawa timur", "lang": "id", "category": "kuliner"},
]

TOKEN_RE = re.compile(r"[a-z0-9]+")


def toks(s: str) -> set[str]:
    return set(TOKEN_RE.findall((s or "").lower()))


def main(top_k: int = 12):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    docs = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    (OUT_DIR / "queries.json").write_text(
        json.dumps(QUERIES, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    pool = {}
    for q in QUERIES:
        qt = toks(q["query"])
        scored = []
        for d in docs:
            title_t = toks(d.get("title", ""))
            body_t = toks(d.get("index_text") or d.get("text", ""))
            score = 2 * len(qt & title_t) + len(qt & body_t)
            if d.get("category") == q.get("category"):
                score += 0.5
            if score > 0:
                scored.append((score, d))
        scored.sort(key=lambda x: x[0], reverse=True)
        pool[q["query_id"]] = [
            {
                "doc_id": d["doc_id"],
                "title": d["title"],
                "category": d["category"],
                "lang": d["lang"],
                "match_score": sc,
                "relevance": None,  # isi 0, 1, atau 2 saat judging
                "snippet": d["text"][:220],
            }
            for sc, d in scored[:top_k]
        ]

    (OUT_DIR / "pool_candidates.json").write_text(
        json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Tersimpan {len(QUERIES)} kueri ke {OUT_DIR / 'queries.json'}")
    print(f"Tersimpan kandidat pool (top-{top_k}/kueri) ke {OUT_DIR / 'pool_candidates.json'}")


if __name__ == "__main__":
    main()