import math
from collections import Counter, defaultdict

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from src.preprocess import preprocess

class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75):