import math
from collections import Counter, defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from src.retrieval_utils import preprocess


class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b

    def fit(self, doc_ids: list[str], tokenized_docs: list[list[str]]):
        self.doc_ids = doc_ids
        self.N = len(doc_ids)
        self.dl = np.array([len(t) for t in tokenized_docs], dtype=float)
        self.avgdl = self.dl.mean() if self.N > 0 else 1.0
        self.postings = defaultdict(dict)
        for i, toks in enumerate(tokenized_docs):
            for term, tf in Counter(toks).items():
                self.postings[term][i] = tf
        self.idf = {
            t: math.log(1 + (self.N - len(p) + 0.5) / (len(p) + 0.5))
            for t, p in self.postings.items()
        }
        return self

    def score(self, query_tokens: list[str]) -> np.ndarray:
        scores = np.zeros(self.N)
        for term in set(query_tokens):
            if term not in self.postings:
                continue
            for i, tf in self.postings[term].items():
                norm = tf + self.k1 * (1 - self.b + self.b * self.dl[i] / self.avgdl)
                scores[i] += self.idf[term] * tf * (self.k1 + 1) / norm
        return scores


class TfidfIndex:
    def __init__(self, ngram_range=(1, 2), sublinear_tf=True):
        self.vec = TfidfVectorizer(
            tokenizer=preprocess,
            lowercase=False,
            token_pattern=None,
            ngram_range=ngram_range,
            sublinear_tf=sublinear_tf,
        )

    def fit(self, texts: list[str]):
        self.X = self.vec.fit_transform(texts)
        return self

    def score(self, query: str) -> np.ndarray:
        q = self.vec.transform([query])
        return (self.X @ q.T).toarray().ravel()