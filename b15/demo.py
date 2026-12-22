"""Requête inédite : python demo.py "64gb usb drive" candidats.txt [--backend lsa] [--demo]
candidats.txt : un titre de produit par ligne."""
import argparse
import pandas as pd
from src.data import load_esci, load_demo, split_data
from src.model import Pipeline
from src.rank import recommend

ap = argparse.ArgumentParser()
ap.add_argument("query"); ap.add_argument("candidates")
ap.add_argument("--data"); ap.add_argument("--demo", action="store_true")
ap.add_argument("--backend", default="st", choices=["st", "lsa"])
a = ap.parse_args()
train, _, _ = split_data(load_demo() if a.demo else load_esci(a.data))
titles = [l.strip() for l in open(a.candidates, encoding="utf-8") if l.strip()]
cand = pd.DataFrame({"query": a.query, "product_title": titles, "product_description": ""})
pred = Pipeline(train, "title", a.backend).predict(cand)
res = recommend(pred)
print("EXACTS:", *res["exacts"] or ["aucun"], sep="\n  ")
print("SUBSTITUTS:", *[f"{r['product_title']}  (p_S={r['p_S']:.2f}, {r['reason']})"
                       for r in res["substituts"]] or ["aucun"], sep="\n  ")
print("COMPLEMENTS (pas des substituts):", *res["complements"] or ["aucun"], sep="\n  ")
