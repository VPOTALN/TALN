# B15 : sélection de produits substituables

## Installation
    py -m venv .venv
    .venv\Scripts\activate                 # Windows
    # source .venv/bin/activate              # Linux/macOS
    python -m pip install -r requirements.txt

Pour le vrai corpus, installer Git LFS puis, depuis le dossier `b15/` :

    git lfs install
    git clone https://github.com/amazon-science/esci-data.git
    git -C esci-data lfs pull
    python run.py --data esci-data/shopping_queries_dataset --backend lsa
    python tools/extract_examples.py --data esci-data/shopping_queries_dataset

Vérifier que les fichiers Parquet ont une taille réelle et ne sont pas des pointeurs de quelques octets. Les données ne sont pas redistribuées ici. La fiche source comporte une licence Apache-2.0 et un NOTICE ; respecter leurs conditions.

`tools/extract_examples.py` exporte cinq paires du sous-ensemble échantillonné vers `docs/exemples_esci.csv`, en conservant les `query_id`. Les exemples C et I ayant le plus fort recouvrement lexical sont marqués comme cas difficiles ; vérifier leurs titres manuellement avant interprétation.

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

Livrables présents : notebook `notebooks/exploration_b15.ipynb`, rapport détaillé `docs/rapport_b15_detaille.pdf` (source LaTeX `docs/rapport_b15_detaille.tex`), rapport PDF `docs/rapport_b15.pdf`, présentation finale simplifiée `docs/presentation_b15.pdf` (10 diapositives : sommaire, problématique et objectifs inclus) et version PowerPoint détaillée `docs/presentation_b15.pptx`.
Le site de démonstration hors ligne est dans `demo/index.html` : il s'ouvre directement dans un navigateur, sans installation ni connexion.
Les cinq exemples réels, les résultats de validation et la matrice de confusion sont dans `docs/` ; les métriques de test sont ajoutées après l'exécution unique décrite plus haut.

Pour regénérer le PDF et les slides :

    python -m pip install -r requirements-docs.txt
    python tools/make_deliverables.py
