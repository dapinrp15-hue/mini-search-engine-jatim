import json
from pathlib import Path

import numpy as np

DEFAULT_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


class DenseIndex:
    def __init__(self, model_name: str = DEFAULT_MODEL):
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.is_e5 = "e5" in model_name.lower()

    def fit(self, texts: list[str]):
        prepared = ["passage: " + t for t in texts] if self.is_e5 else texts
        self.emb = self.model.encode(
            prepared, normalize_embeddings=True, show_progress_bar=True
        )
        return self

    def score(self, query: str) -> np.ndarray:
        q_text = "query: " + query if self.is_e5 else query
        q = self.model.encode([q_text], normalize_embeddings=True)
        return (self.emb @ q.T).ravel()

    @classmethod
    def load_or_build(
        cls, doc_ids, texts, index_dir: Path, model_name: str = DEFAULT_MODEL
    ):
        idx = cls(model_name)
        emb_path = index_dir / "embeddings.npy"
        meta_path = index_dir / "dense_meta.json"
        if emb_path.exists() and meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            if meta["doc_ids"] == doc_ids and meta["model"] == model_name:
                idx.emb = np.load(emb_path)
                return idx
        idx.fit(texts)
        index_dir.mkdir(parents=True, exist_ok=True)
        np.save(emb_path, idx.emb)
        meta_path.write_text(
            json.dumps({"model": model_name, "doc_ids": doc_ids}), encoding="utf-8"
        )
        return idx