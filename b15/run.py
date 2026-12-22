"""Évaluation. Exemples :
  python run.py --demo --backend lsa
  python run.py --data esci-data/shopping_queries_dataset            (validation)
  python run.py --data ... --variant title --test                    (une seule fois, à la fin)
"""
import argparse, os
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from src.data import load_esci, load_demo, split_data
from src.model import Pipeline
from src.evaluate import ranking_metrics

ap = argparse.ArgumentParser()
ap.add_argument("--data"); ap.add_argument("--demo", action="store_true")
ap.add_argument("--backend", default="st", choices=["st", "lsa"])
ap.add_argument("--variant", choices=["title", "title_desc"])
ap.add_argument("--k", type=int, default=3); ap.add_argument("--lam", type=float, default=0.8)
ap.add_argument("--test", action="store_true")
a = ap.parse_args()
if not (a.demo or a.data):
    ap.error("indiquer --data DOSSIER ou --demo")
if a.test and not a.variant:
    ap.error("avec --test, fixer --variant (choisie sur la validation)")

df = load_demo() if a.demo else load_esci(a.data)
train, val, test = split_data(df)
target = test if a.test else val
os.makedirs("results", exist_ok=True)
rows = []
for variant in [a.variant] if a.variant else ["title", "title_desc"]:
    pipe = Pipeline(train, variant, a.backend)
    pred = pipe.predict(target)
    for name, system in [("BM25", "bm25"), ("Dense", "dense"), ("Binome", "binome")]:
        rows.append({"variante": variant, "systeme": name,
                     **ranking_metrics(pred, system, a.k, a.lam)})
    labels = list("ESCI")
    print(f"\n=== {variant} ({'test' if a.test else 'validation'}) ===")
    print(classification_report(pred.esci_label, pred.pred, labels=labels, zero_division=0))
    print(pd.DataFrame(confusion_matrix(pred.esci_label, pred.pred, labels=labels),
                       index=labels, columns=labels))
    pred[pred.pred != pred.esci_label][["query", "product_title", "esci_label", "pred", "reason"]] \
        .to_csv(f"results/erreurs_{variant}.csv", index=False)
table = pd.DataFrame(rows)
print("\n", table.to_string(index=False))
table.to_csv("results/comparaison.csv", index=False)
