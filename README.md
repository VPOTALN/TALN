# TALN — Groupe 2 — B15

Projet de sélection de produits substituables à partir du jeu Amazon ESCI.
Le dossier `b15/` ci-dessous est la version de référence maintenue ; `B15_projet.zip` est l'archive initiale fournie au groupe.

## Livrables

- Code, tests, notebook et documentation : [`b15/`](b15/README.md)
- Rapport détaillé : [`b15/docs/rapport_b15_detaille.pdf`](b15/docs/rapport_b15_detaille.pdf)
- Présentation finale : [`b15/docs/presentation_b15.pdf`](b15/docs/presentation_b15.pdf)
- Démonstrateur HTML hors ligne : [`b15/demo/index.html`](b15/demo/index.html)

## Démarrage rapide

```powershell
cd b15
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python run.py --demo --backend lsa
```

Le mode démo utilise des données fabriquées, uniquement pour tester l'exécution. Il ne constitue pas une évaluation sur ESCI. Pour le corpus réel, consulter les instructions et conditions du dépôt [amazon-science/esci-data](https://github.com/amazon-science/esci-data) ; les fichiers de données ne sont pas redistribués ici.
