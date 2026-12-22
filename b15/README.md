# B15 : sélection de produits substituables

## Installation
    py -m venv .venv
    .venv\Scripts\activate                 # Windows
    # source .venv/bin/activate              # Linux/macOS
    python -m pip install -r requirements.txt

Pour le vrai corpus, suivre les instructions du dépôt https://github.com/amazon-science/esci-data et installer Git LFS si nécessaire. Les fichiers de données ne sont pas redistribués ici. Vérifier les conditions d'utilisation de la source avant téléchargement ou partage.

## Test rapide (données fabriquées)
    python make_demo_data.py
    python -m pytest -q
    python run.py --demo --backend lsa

## Vraies données
    python run.py --data esci-data/shopping_queries_dataset
    # choisir variante, k, lam sur la validation, puis UNE seule fois :
    python run.py --data esci-data/shopping_queries_dataset --variant title --test
    python demo.py "64gb usb drive" candidats.txt --data esci-data/shopping_queries_dataset

Graine : 42. Sorties dans `results/`. Le mode démo utilise des données fabriquées et sert uniquement à vérifier l'exécution. Il ne produit aucune mesure scientifique sur ESCI.

## Répartition
- Étudiant A : ingestion, prétraitement, BM25, règles
- Étudiant B : recherche dense, classifieur E/S/C/I, classement, évaluation
- Binôme : compatibilité annotée, vérification des cas réels, rapport et présentation

Livrables présents : notebook `notebooks/exploration_b15.ipynb`, rapport PDF `docs/rapport_b15.pdf` et présentation `docs/presentation_b15.pptx`.
