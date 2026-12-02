"""Baseline recommenders + ranking metrics (Precision@K, Recall@K, NDCG@K)."""
import math
import random
from collections import Counter

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class RandomRec:
    name = "Random"

    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def fit(self, train, materials):
        self.ids = [m["id"] for m in materials]

    def recommend(self, history, exclude, k):
        c = [i for i in self.ids if i not in exclude]
        self.rng.shuffle(c)
        return c[:k]


class PopularityRec:
    name = "Popularity"

    def fit(self, train, materials):
        self.cnt = Counter(i for s in train.values() for i in s)
        self.ids = [m["id"] for m in materials]

    def recommend(self, history, exclude, k):
        c = [i for i in self.ids if i not in exclude]
        return sorted(c, key=lambda i: (-self.cnt[i], i))[:k]


class ContentRec:
    name = "Content-based"

    def __init__(self, index):
        self.index = index

    def fit(self, train, materials):
        self.ids = [m["id"] for m in materials]

    def recommend(self, history, exclude, k):
        sims = self.index.sims_from_history(history)
        return sorted((i for i in self.ids if i not in exclude), key=lambda i: (-sims[i], i))[:k]


class CollaborativeRec:
    """Item-item collaborative filtering on the binary student x material matrix."""
    name = "Collaborative filtering"

    def fit(self, train, materials):
        self.ids = [m["id"] for m in materials]
        pos = {i: n for n, i in enumerate(self.ids)}
        M = np.zeros((len(train), len(self.ids)))
        for r, s in enumerate(train.values()):
            for i in s:
                M[r, pos[i]] = 1
        self.pos, self.sim = pos, cosine_similarity(M.T)

    def recommend(self, history, exclude, k):
        rows = [self.pos[h] for h in history if h in self.pos]
        score = self.sim[rows].sum(axis=0) if rows else np.zeros(len(self.ids))
        return sorted((i for i in self.ids if i not in exclude),
                      key=lambda i: (-score[self.pos[i]], i))[:k]


# ---------- metrics ----------
def precision_at_k(rec, rel, k):
    return len(set(rec[:k]) & rel) / k


def recall_at_k(rec, rel, k):
    return len(set(rec[:k]) & rel) / len(rel) if rel else 0.0


def ndcg_at_k(rec, rel, k):
    dcg = sum(1 / math.log2(i + 2) for i, r in enumerate(rec[:k]) if r in rel)
    idcg = sum(1 / math.log2(i + 2) for i in range(min(len(rel), k)))
    return dcg / idcg if idcg else 0.0
