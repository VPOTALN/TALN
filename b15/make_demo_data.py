"""Données FABRIQUÉES pour vérifier que le code tourne. Aucune valeur scientifique."""
import pandas as pd
items = [("64gb usb drive", "usb flash drive", "64gb", "16gb"),
         ("wireless mouse", "wireless mouse", "", ""),
         ("running shoes", "running shoes", "", ""),
         ("water bottle", "water bottle", "32oz", ""),
         ("desk lamp", "desk lamp", "", ""),
         ("coffee maker", "coffee maker", "", ""),
         ("yoga mat", "yoga mat", "", ""),
         ("laptop stand", "laptop stand", "", ""),
         ("bluetooth speaker", "bluetooth speaker", "", ""),
         ("iphone 13", "smartphone", "", "")]
rows = []
for i, (q, kind, size, wrong) in enumerate(items):
    cands = [("E", f"Acme {q} {kind}"), ("S", f"Zenit {size} {kind}"),
             ("S", f"Nova {kind} {size} black"), ("C", f"Carry case for {q}"),
             ("C", f"Replacement cable for {q}"), ("I", f"Poster about {q}"),
             ("I", f"{wrong or 'kids'} {q} themed sticker")]
    for label, title in cands:
        rows.append({"query_id": i, "query": q, "product_title": " ".join(title.split()),
                     "product_description": f"{title}. Demo description.",
                     "esci_label": label, "split": "test" if i >= 8 else "train"})
pd.DataFrame(rows).to_csv("demo_data.csv", index=False)
