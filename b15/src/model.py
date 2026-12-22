"""Classification E/S/C/I et construction des trois systèmes."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .preprocess import product_text, tokenize
from .retrieval import BM25, Dense
from .rules import check

class Pipeline:
    def __init__(self, train, variant="title", backend="st"):
        self.variant = variant
        corpus = [product_text(r, variant) for r in train.to_dict("records")]
        self.bm25, self.dense = BM25(corpus), Dense(corpus, backend)
        x, _ = self.features(train)
        self.clf = make_pipeline(StandardScaler(),
                                 LogisticRegression(max_iter=2000, class_weight="balanced"))
        self.clf.fit(x, train.esci_label)

    def features(self, df):
        rows = df.to_dict("records")
        texts = [product_text(r, self.variant) for r in rows]
        q = self.dense.encode([r["query"] for r in rows])
        p = self.dense.encode(texts)
        cos = (q * p).sum(axis=1)
        x = []
        for r, text, c in zip(rows, texts, cos):
            qt, tt = set(tokenize(r["query"])), set(tokenize(text))
            flags = {name for name, _, _ in check(r["query"], r["product_title"])}
            x.append([self.bm25.score(r["query"], text), c, len(qt & tt) / max(1, len(qt)),
                      "R1_accessoire" in flags, "R2_mesure" in flags, "R3_exclusion" in flags])
        return np.array(x, dtype=float), rows

    def predict(self, df):
        if df.empty:
            out = df.copy()
            for col in ("bm25", "dense", "pred", "p_S", "reason"):
                out[col] = []
            return out
        x, rows = self.features(df)
        proba = self.clf.predict_proba(x)
        classes = list(self.clf.classes_)
        out = df.copy()
        out["bm25"], out["dense"] = x[:, 0], x[:, 1]
        out["pred"] = self.clf.predict(x)
        out["p_S"] = proba[:, classes.index("S")]
        reasons = []
        for i, r in enumerate(rows):
            found = check(r["query"], r["product_title"])
            if found:  # les règles priment sur le classifieur
                out.iloc[i, out.columns.get_loc("pred")] = found[0][1]
            reasons.append("; ".join(f"{n}: {why}" for n, _, why in found) or "classifieur")
        out["reason"] = reasons
        return out
