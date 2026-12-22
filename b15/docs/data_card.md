# Data card
- Source : Amazon ESCI (Shopping Queries Dataset), https://github.com/amazon-science/esci-data
- Conditions consultées le 23-12-2026 : le dépôt source publie `LICENSE` Apache License 2.0 et `NOTICE` (Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.). Conserver attribution, licence et notice selon les conditions de redistribution ; vérifier la portée de ces fichiers pour chaque composant. Références : https://github.com/amazon-science/esci-data/blob/main/LICENSE et https://github.com/amazon-science/esci-data/blob/main/NOTICE
- Copies des conditions sources incluses dans `ESCI_LICENSE.txt` et `ESCI_NOTICE.txt` ; extrait de cinq lignes conservé dans `exemples_esci.csv` avec identifiants, labels et justifications de difficulté.
- Langue : anglais (product_locale = us)
- Groupe de requêtes : small_version = 1 ; échantillon aléatoire de 3 000 query_id train et 800 test (graine 42), avant division de validation
- Contrôle sur le fichier original d'exemples (révision `7916cdf6ab75a462e77f20ab40428a10923998d5`, SHA-256 `4a735b693b4a424a6fc67f5be6e4c811495c488bbf66d02a602d308b2744263a`) : 601 354 paires US, 29 844 query_id ; train 419 653 paires / 20 888 requêtes ; test 181 701 paires / 8 956 requêtes.
- Champs : query, query_id, product_id, product_title, product_description, product_bullet_point, product_brand, product_color, esci_label, split
- Labels : E exact, S substitut, C complément, I hors sujet
- Séparation : test officiel ; validation = 20 % des requêtes du train (aucune requête partagée)
- Effectifs E/S/C/I observés dans l'ensemble US `small_version=1` : E 261 527 ; S 211 191 ; C 27 189 ; I 101 447. L'échantillon de 3 000/800 requêtes utilisé par `load_esci` aura des effectifs différents ; il faut les recalculer sur cet échantillon et consigner la graine.
- Contrôle des effectifs après échantillonnage `load_esci` et division par `split_data` (2 400 train, 600 validation, 800 test) : train E/S/C/I = 20 434 / 17 121 / 2 176 / 7 935 ; validation = 4 981 / 4 129 / 554 / 2 183 ; test = 7 293 / 5 625 / 745 / 2 779. Calculé sur les vrais fichiers d'exemples et de produits ; les cinq lignes réelles sont dans `exemples_esci.csv`.
- Résultats de validation conservés dans `esci_validation.csv`, `esci_pair_classification.csv` et `esci_pair_confusion_title_desc.csv`.
- Limites : une seule langue ; candidats limités aux produits jugés ; la version réduite contient surtout
  des requêtes difficiles ; descriptions parfois vides ; règles basées sur des mots-clés anglais. Le fichier `demo_data.csv` est fabriqué et ne constitue pas ESCI.
