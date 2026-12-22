"""Scores lexical (BM25) et dense. Tout est ajusté sur le train uniquement."""
import math
from collections import Counter
import numpy as np
from .preprocess import tokenize, clean

class BM25:
    def __init__(self, corpus, k1=1.5, b=0.75):
        docs = [tokenize(d) for d in corpus]
        self.k1, self.b, self.n = k1, b, len(docs)
        self.avg = sum(map(len, docs)) / max(1, self.n)
        self.df = Counter(t for d in docs for t in set(d))

    def score(self, query, doc):
        d = tokenize(doc); tf = Counter(d); s = 0.0
        for t in set(tokenize(query)):
            if tf[t]:
                idf = math.log(1 + (self.n - self.df[t] + 0.5) / (self.df[t] + 0.5))
                s += idf * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * len(d) / self.avg))
        return s

class Dense:
    """backend='st' : Sentence-Transformers (à utiliser pour le projet).
    backend='lsa' : TF-IDF + SVD, seulement pour tester sans internet."""
    def __init__(self, corpus, backend="st", model="sentence-transformers/all-MiniLM-L6-v2"):
        self.backend = backend
        if backend == "st":
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(model)
        else:
            from sklearn.decomposition import TruncatedSVD
            from sklearn.feature_extraction.text import TfidfVectorizer
            self.vec = TfidfVectorizer(sublinear_tf=True)
            x = self.vec.fit_transform([clean(t) for t in corpus])
            n_components = min(128, min(x.shape) - 1)
            if n_components < 1:
                raise ValueError("Le backend LSA exige au moins deux documents et deux termes distincts.")
            self.svd = TruncatedSVD(n_components, random_state=42).fit(x)

    def encode(self, texts):
        texts = [clean(t) for t in texts]
        if self.backend == "st":
            return self.model.encode(texts, normalize_embeddings=True, batch_size=64)
        v = self.svd.transform(self.vec.transform(texts))
        return v / np.clip(np.linalg.norm(v, axis=1, keepdims=True), 1e-9, None)
