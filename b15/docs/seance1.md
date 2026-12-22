# Séance 1
**Besoin testable :** pour une requête sans résultat exact, retourner au plus 3 produits de même usage
et compatibles, sans aucun complément ni produit hors sujet (mesuré par P@3, R@3, taux C et I).
**Bon substitut :** même fonction principale, contraintes explicites de la requête respectées.

| query_id | product_id | Requête | Candidat réel | Label ESCI | Analyse |
|---:|---|---|---|:---:|---|
| 71114 | 002867698X | `movie dvd` | VideoHound's Golden Movie Retriever 2021: The Complete Guide to Movies on VHS, DVD, and Hi-Def Formats | E | Exact selon l'annotation |
| 103499 | 0060580860 | `toad` | The Frog and Toad Collection Box Set: Includes 3 Favorite Frog and Toad Stories! (I Can Read Level 2) | S | Substitut annoté |
| 18269 | 0399580107 | `bong` | Bong Appétit: Mastering the Art of Cooking with Weed [A Cookbook] | C | **Difficile** : fort recouvrement lexical (1,0), mais complément |
| 112694 | 0520242637 | `women without men` | Women with Mustaches and Men without Beards: Gender and Sexual Anxieties of Iranian Modernity | I | **Difficile** : recouvrement lexical (1,0), mais non pertinent |
| 56122 | 0300171293 | `john cage silence` | No Such Thing as Silence: John Cage's 4'33'' (Icons of America) | S | Substitut annoté |

Ces cinq lignes sont extraites de l'échantillon ESCI réel (graine 42). Les labels sont les annotations officielles, pas les prédictions du système. `demo_data.csv` reste fabriqué et sert uniquement aux tests.

**Pipeline :** requête → nettoyage → BM25 / dense → classification E/S/C/I → règles → filtrage C/I → MMR → top-k

**Avant / après :** `<b>SanDisk</b> Ultra 64GB ⭐ USB` → `sandisk ultra 64gb usb` (exemple de nettoyage synthétique)
**Prochain obstacle :** compatibilités implicites (modèle d'appareil, connecteur) non couvertes par les règles.
