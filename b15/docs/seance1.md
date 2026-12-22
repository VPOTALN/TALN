# Séance 1
**Besoin testable :** pour une requête sans résultat exact, retourner au plus 3 produits de même usage
et compatibles, sans aucun complément ni produit hors sujet (mesuré par P@3, R@3, taux C et I).
**Bon substitut :** même fonction principale, contraintes explicites de la requête respectées.

| Requête | Candidat | Attendu |
|---|---|---|
| 64gb usb drive | autre marque, 64 GB | S |
| 64gb usb drive | même marque, 16 GB | I (piège : mesure) |
| iphone 13 | case for iphone 13 | C (piège : mots communs) |
| headphones without bluetooth | wired headphones | S |
| running shoes | running socks | C |

(Ces cinq exemples sont des cas de cadrage, pas des lignes réelles d'ESCI. Ils doivent être remplacés par des exemples portant `query_id`, `product_id` et label observé avant de tirer une conclusion empirique. `demo_data.csv` est synthétique.)

**Pipeline :** requête → nettoyage → BM25 / dense → classification E/S/C/I → règles → filtrage C/I → MMR → top-k

**Avant / après :** `<b>SanDisk</b> Ultra 64GB ⭐ USB` → `sandisk ultra 64gb usb` (exemple de nettoyage synthétique)
**Prochain obstacle :** compatibilités implicites (modèle d'appareil, connecteur) non couvertes par les règles.
