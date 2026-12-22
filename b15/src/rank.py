"""Classement final : filtrage C/I puis diversification (MMR)."""
from .preprocess import tokenize

def jaccard(a, b):
    a, b = set(tokenize(a)), set(tokenize(b))
    return len(a & b) / max(1, len(a | b))

def mmr(group, k, lam=0.8, score="p_S"):
    """lam=1 : pertinence seule ; plus bas : plus de diversité."""
    left, chosen = group.to_dict("records"), []
    while left and len(chosen) < k:
        best = max(left, key=lambda r: lam * r[score] - (1 - lam) * max(
            (jaccard(r["product_title"], c["product_title"]) for c in chosen), default=0))
        chosen.append(best); left.remove(best)
    return chosen

def recommend(pred, k=3, lam=0.8):
    """pred : prédictions pour UNE requête."""
    return {"exacts": pred[pred.pred == "E"].product_title.tolist(),
            "substituts": mmr(pred[pred.pred == "S"], k, lam),
            "complements": pred[pred.pred == "C"].product_title.tolist()}
