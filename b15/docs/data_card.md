# Data card
- Source : Amazon ESCI (Shopping Queries Dataset), https://github.com/amazon-science/esci-data
- Conditions consultées le 23-12-2026 : le dépôt source publie `LICENSE` Apache License 2.0 et `NOTICE` (Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.). Conserver attribution, licence et notice selon les conditions de redistribution ; vérifier la portée de ces fichiers pour chaque composant. Références : https://github.com/amazon-science/esci-data/blob/main/LICENSE et https://github.com/amazon-science/esci-data/blob/main/NOTICE
- Langue : anglais (product_locale = us)
- Groupe de requêtes : small_version = 1 ; échantillon de 3000 requêtes train et 800 test (graine 42)
- Champs : query, query_id, product_id, product_title, product_description, product_bullet_point, product_brand, product_color, esci_label, split
- Labels : E exact, S substitut, C complément, I hors sujet
- Séparation : test officiel ; validation = 20 % des requêtes du train (aucune requête partagée)
- Effectifs par label : à calculer par `python run.py` après installation et chargement des fichiers réels ; les effectifs ne sont pas fournis sans corpus.
- Limites : une seule langue ; candidats limités aux produits jugés ; la version réduite contient surtout
  des requêtes difficiles ; descriptions parfois vides ; règles basées sur des mots-clés anglais. Le fichier `demo_data.csv` est fabriqué et ne constitue pas ESCI.
