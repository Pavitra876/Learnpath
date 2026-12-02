"""TF-IDF content features for materials (used by the ranker and the content-based baseline)."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def material_text(m):
    return f"{m['title']} {m['topic']} {m.get('description', '')}"


class ContentIndex:
    def __init__(self, materials):
        self.ids = [m["id"] for m in materials]
        self.pos = {m["id"]: i for i, m in enumerate(materials)}
        self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.X = self.vec.fit_transform([material_text(m) for m in materials])

    def sims_from_text(self, text):
        if not text.strip():
            return {i: 0.0 for i in self.ids}
        s = cosine_similarity(self.vec.transform([text]), self.X)[0]
        return dict(zip(self.ids, s.tolist()))

    def sims_from_history(self, history):
        rows = [self.pos[h] for h in history if h in self.pos]
        if not rows:
            return {i: 0.0 for i in self.ids}
        centroid = np.asarray(self.X[rows].mean(axis=0))
        return dict(zip(self.ids, cosine_similarity(centroid, self.X)[0].tolist()))
