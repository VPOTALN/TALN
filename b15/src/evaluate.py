import numpy as np
from .rank import mmr

def ranking_metrics(pred, system, k=3, lam=0.8):
    P, R, c_rate, i_rate, coverage = [], [], [], [], []
    for _, g in pred.groupby("query_id"):
        if system == "binome":
            top = mmr(g[g.pred == "S"], k, lam)
        else:
            top = g.sort_values(system, ascending=False).head(k).to_dict("records")
        labels = [r["esci_label"] for r in top]
        n_s = (g.esci_label == "S").sum()
        P.append(labels.count("S") / k)          # une liste courte est pénalisée
        if n_s:
            R.append(labels.count("S") / n_s)
        coverage.append(len(top) / k)
        if labels:
            c_rate.append(labels.count("C") / len(labels))
            i_rate.append(labels.count("I") / len(labels))
    m = lambda v: round(float(np.mean(v)), 3) if v else float("nan")
    return {f"P@{k}": m(P), f"R@{k}": m(R), "couverture": m(coverage),
            "taux_C": m(c_rate), "taux_I": m(i_rate)}
