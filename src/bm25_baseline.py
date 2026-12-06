"""Baseline leksikal BM25 (implementasi murni Python, tanpa dependensi).
Dipakai sebagai pembanding utama untuk dense / hybrid retrieval."""
import json
import math
from collections import Counter

from preprocess import tokenize, get_indonesian_stemmer


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75, stem=False):
        self.k1, self.b = k1, b
        stemmer = get_indonesian_stemmer() if stem else None
        self._an = lambda t: tokenize(t, stemmer=stemmer)
        self.ids = [d["doc_id"] for d in docs]
        self.tf = [Counter(self._an(d["index_text"])) for d in docs]
        self.len = [sum(c.values()) for c in self.tf]
        self.avg = sum(self.len) / len(self.len)
        df = Counter(t for c in self.tf for t in c)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query, k=10):
        q = self._an(query)
        scores = []
        for i, c in enumerate(self.tf):
            s = 0.0
            for t in q:
                if t in c:
                    f = c[t]
                    s += self.idf[t] * f * (self.k1 + 1) / (
                        f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            scores.append((self.ids[i], s))
        scores.sort(key=lambda x: -x[1])
        return scores[:k]


def load(path="data/clean/corpus_clean.json"):
    return json.load(open(path, encoding="utf-8"))
