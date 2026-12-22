"""Export five real ESCI pairs, including lexically misleading C/I cases."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data import load_esci
from src.preprocess import tokenize


def overlap(query, title):
    q, t = set(tokenize(query)), set(tokenize(title))
    return len(q & t) / max(1, len(q))


def select_examples(df):
    work = df.copy()
    work["overlap"] = [overlap(q, t) for q, t in zip(work["query"], work["product_title"].fillna(""))]
    chosen = []
    # One straightforward E, two S, and the most lexically similar C and I.
    for label in ("E", "S", "C", "I", "S"):
        pool = work[work.esci_label == label]
        if chosen:
            used = {r["product_id"] for r in chosen}
            pool = pool[~pool.product_id.isin(used)]
        if pool.empty:
            raise ValueError(f"Pas assez d'exemples ESCI pour le label {label}.")
        row = pool.sort_values(
            ["overlap", "product_id"], ascending=[False, True], kind="stable"
        ).iloc[0]
        difficulty = "difficile : complément lexicalement proche" if label == "C" else (
            "difficile : non-pertinent lexicalement proche" if label == "I" else "standard")
        chosen.append({
            "query_id": row.query_id,
            "product_id": row.product_id,
            "query": row["query"],
            "product_title": row.product_title,
            "esci_label": label,
            "overlap_requete": round(float(row.overlap), 3),
            "difficulte": difficulty,
        })
    return chosen


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="Dossier shopping_queries_dataset")
    ap.add_argument("--output", default="docs/exemples_esci.csv")
    args = ap.parse_args()
    data = load_esci(args.data)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    pd.DataFrame(select_examples(data)).to_csv(out, index=False)
    print(f"Exemples réels exportés : {out}")
