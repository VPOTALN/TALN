"""Build the PDF report and PowerPoint from the checked-in project facts."""
from pathlib import Path
import csv

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], alignment=TA_CENTER,
                          textColor=colors.HexColor("#17365D"), spaceAfter=18))
styles.add(ParagraphStyle(name="SmallBody", parent=styles["BodyText"], fontSize=9, leading=12))

story = [Paragraph("B15 — Sélection de produits substituables", styles["CoverTitle"]),
         Paragraph("Groupe 2 · Rapport de projet · 23 décembre 2026", styles["Heading2"]),
         Spacer(1, 8*mm), Paragraph("Résumé", styles["Heading1"]),
         Paragraph("Le projet étudie la proposition de produits de remplacement lorsqu'aucun résultat exact n'est disponible. Le système distingue les relations Exact (E), Substitute (S), Complement (C) et Irrelevant (I), puis classe les substituts sans confondre accessoire et remplacement.", styles["BodyText"]),
         Paragraph("Statut des résultats : le code a été vérifié par les tests unitaires ; cinq exemples ESCI réels ont été inspectés ; les métriques de validation ESCI et celles de la démo synthétique sont rapportées séparément. Aucune performance de la démo n'est présentée comme un résultat du corpus.", styles["BodyText"]),
         Paragraph("1. Besoin et périmètre", styles["Heading1"]),
         Paragraph("Besoin testable : pour une requête produit, retourner au plus k candidats substituables compatibles, séparer explicitement les compléments et signaler les incompatibilités détectées. Les candidats de l'évaluation sont les produits annotés dans ESCI ; le corpus ne fournit ni stock ni disponibilité réelle.", styles["BodyText"]),
         Paragraph("Un substitut répond au même usage principal et peut être utilisé à la place. Un complément s'utilise avec l'objet demandé. Un candidat lexicalement proche peut être incompatible par sa capacité, sa taille, son modèle, son connecteur, sa tension ou une contrainte négative de la requête.", styles["BodyText"]),
         Paragraph("2. Données et précautions", styles["Heading1"]),
         Paragraph("Source visée : Amazon Shopping Queries Dataset / ESCI, anglais (locale us). L'unité de partition est query_id : les produits d'une requête ne doivent pas être séparés entre apprentissage et validation. L'exploration du fichier d'exemples réel small_version=1 donne 601 354 paires US réparties sur 29 844 requêtes ; labels E=261 527, S=211 191, C=27 189, I=101 447. L'échantillon du protocole (graine 42) contient 75 955 paires ; après séparation par requête, le train compte 47 666 paires, la validation 11 847 et le test 16 442 (détail E/S/C/I dans docs/data_card.md). Le chargement des produits lit en flux les seules colonnes utiles et filtre les identifiants retenus pour limiter la mémoire. La fiche source publie un fichier LICENSE Apache License 2.0 ainsi qu'un NOTICE attribuant les droits à Amazon.com, Inc. ou ses affiliés. Conserver les avis requis et vérifier la portée pour chaque composant (https://github.com/amazon-science/esci-data). Les données ESCI ne sont pas intégrées au dépôt du projet.", styles["BodyText"]),
         Paragraph("La carte des données est dans docs/data_card.md. Cinq paires réelles extraites de l'échantillon sont reproduites ci-dessous. Deux cas C/I ont un recouvrement lexical maximal (1,0), tout en ayant des relations différentes ; ce sont les deux cas difficiles inspectés. Les identifiants et labels proviennent du fichier officiel ; les titres restent des données de catalogue.", styles["BodyText"]),
         Paragraph("Cinq entrées / sorties ESCI inspectées", styles["Heading2"])]

with (DOCS / "exemples_esci.csv").open(encoding="utf-8", newline="") as stream:
    examples = list(csv.DictReader(stream))
example_table = [["query_id", "Requête", "Titre candidat", "ESCI", "Analyse"]]
for row in examples:
    title = row["product_title"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    query = row["query"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    example_table.append([
        row["query_id"], Paragraph(query, styles["SmallBody"]),
        Paragraph(title, styles["SmallBody"]), row["esci_label"],
        Paragraph(row["difficulte"], styles["SmallBody"]),
    ])
story.append(Table(example_table, colWidths=[17*mm, 25*mm, 72*mm, 13*mm, 43*mm], repeatRows=1,
                   style=TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                                     ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                                     ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                                     ("FONTSIZE", (0, 0), (-1, -1), 7),
                                     ("GRID", (0, 0), (-1, -1), .3, colors.grey),
                                     ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                     ("LEFTPADDING", (0, 0), (-1, -1), 3),
                                     ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                                     ("TOPPADDING", (0, 0), (-1, -1), 3),
                                     ("BOTTOMPADDING", (0, 0), (-1, -1), 3)])))
story += [
         Paragraph("3. Prétraitement et pipeline", styles["Heading1"]),
         Paragraph("Le nettoyage décode les entités HTML, retire les balises, applique Unicode NFKC et minuscules, remplace les symboles et compacte les espaces. Deux variantes sont comparées : titre seul ; titre concaténé à une description tronquée à 1 000 caractères. Le pipeline de projet combine BM25, similarité dense (Sentence Transformers, ou LSA pour une démo locale), recouvrement lexical, classification logistique E/S/C/I, règles de compatibilité, filtrage des catégories et MMR.", styles["BodyText"]),
         Paragraph("Exemple synthétique avant/après : <b>&lt;b&gt;SanDisk&lt;/b&gt; Ultra 64GB ⭐ USB</b> devient <b>sandisk ultra 64gb usb</b>. Le nettoyage ne retire pas les nombres et unités, car ils peuvent exprimer une compatibilité critique.", styles["BodyText"]),
          Paragraph("4. Résultats ESCI sur validation", styles["Heading1"]),
          Paragraph("Les 11 847 paires de validation appartiennent à 600 query_id distincts des partitions train et test. Le protocole compare les systèmes sur les mêmes groupes et les mêmes candidats.", styles["BodyText"])]

with (DOCS / "esci_validation.csv").open(encoding="utf-8", newline="") as stream:
    validation = list(csv.DictReader(stream))
validation_table = [["Variante", "Système", "P@3", "R@3", "Couverture", "taux C", "taux I"]]
for row in validation:
    validation_table.append([row["variante"], row["systeme"], row["P@3"], row["R@3"],
                             row["couverture"], row["taux_C"], row["taux_I"]])
story.append(Table(validation_table, colWidths=[24*mm, 25*mm, 18*mm, 18*mm, 26*mm, 23*mm, 23*mm], repeatRows=1,
                   style=TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                                     ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                                     ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                                     ("FONTSIZE", (0, 0), (-1, -1), 8),
                                     ("GRID", (0, 0), (-1, -1), .3, colors.grey),
                                     ("ALIGN", (2, 1), (-1, -1), "CENTER"),
                                     ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])))
story += [
          Paragraph("Dense LSA + title_desc obtient le meilleur P@3 (0,331) et R@3 (0,180). Macro-F1 du classifieur de paires : 0,32 avec title_desc et 0,31 avec title. Pour S, precision=0,45, recall=0,21 et F1=0,29 (4 129 paires) ; pour C, precision=0,09 et recall=0,42. Les détails et la matrice de confusion sont dans docs/esci_pair_classification.csv et docs/esci_pair_confusion_title_desc.csv. Le système binôme title_desc couvre 51,7 % des emplacements top-3 ; ses taux C et I sont respectivement 0,044 et 0,175. Il réduit légèrement les compléments à tort face au dense title_desc (0,048), mais perd du rappel et ne réduit pas le taux I : il s'agit d'un compromis, pas d'une amélioration générale.", styles["BodyText"]),
          Paragraph("La démo synthétique de 7 paires donne des métriques très instables (Dense LSA P@3=0,667 / R@3=1,0 ; classifieur couverture 0). Elle sert uniquement aux tests logiciels et n'est pas mélangée à l'évaluation ESCI.", styles["BodyText"]),
          Paragraph("5. Test officiel (une seule exécution)", styles["Heading1"]),
          Paragraph("La variante title_desc, sélectionnée avant inspection du test, a été évaluée sur les 16 442 paires de 800 query_id officiels.", styles["BodyText"])]

with (DOCS / "esci_test.csv").open(encoding="utf-8", newline="") as stream:
    test_results = list(csv.DictReader(stream))
test_table = [["Système", "P@3", "R@3", "Couverture", "taux C", "taux I"]]
for row in test_results:
    test_table.append([row["systeme"], row["P@3"], row["R@3"], row["couverture"], row["taux_C"], row["taux_I"]])
story.append(Table(test_table, colWidths=[30*mm, 22*mm, 22*mm, 30*mm, 27*mm, 27*mm], repeatRows=1,
                   style=TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                                     ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                                     ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                                     ("FONTSIZE", (0, 0), (-1, -1), 8),
                                     ("GRID", (0, 0), (-1, -1), .3, colors.grey),
                                     ("ALIGN", (1, 1), (-1, -1), "CENTER")])))
story += [
          Paragraph("Dense LSA title_desc obtient P@3=0,349 et R@3=0,168. Le classifieur filtré a P@3=0,228, R@3=0,098 et couverture=0,512. Son taux C (0,044) est inférieur à BM25 (0,051), mais supérieur au dense (0,037) ; il ne réduit pas non plus le taux I face au dense (0,141 contre 0,135). La classification de paires n'améliore donc pas le classement dense dans cette expérience. Les métriques de classification et la matrice de confusion du test figurent dans docs/esci_test_classification.csv et docs/esci_test_confusion_title_desc.csv.", styles["BodyText"]),
          Paragraph("6. Limites", styles["Heading1"]),
          Paragraph("Le corpus de démo est fabriqué ; il ne mesure pas la généralisation. Les règles par mots-clés sont fragiles, les descriptions peuvent manquer, les produits non jugés ne sont pas candidats, et la similarité dense peut rapprocher un accessoire du produit. Le score p_S du classifieur ne garantit pas la compatibilité physique. Il faut annoter et auditer les cas sensibles, puis conserver une politique de refus en cas d'attribut critique inconnu.", styles["BodyText"]),
          Paragraph("La comparaison valide l'usage d'une validation distincte puis d'un test unique. Les commandes de reproduction sont dans b15/README.md.", styles["BodyText"]),
         Spacer(1, 5*mm), Paragraph("Reproductibilité : graine 42. Code, tests, notebook, rapport et slides sont versionnés dans ce dépôt. Les dépendances de génération des livrables sont dans requirements-docs.txt.", styles["SmallBody"])]

pdf = SimpleDocTemplate(str(DOCS / "rapport_b15.pdf"), pagesize=A4,
                        rightMargin=20*mm, leftMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm)
pdf.build(story)

prs = Presentation()
prs.core_properties.title = "B15 — Sélection de produits substituables"
prs.core_properties.subject = "Groupe 2 — TALN"
slides = [
    ("B15 | Produits substituables", ["Groupe 2 — projet TALN", "Distinguer remplacement, complément et produit non pertinent"]),
    ("Problème et objectif", ["Quand aucun résultat exact n'est disponible, proposer des remplacements utiles.", "Un produit proche dans le texte n'est pas nécessairement compatible.", "Ne pas présenter un accessoire comme un substitut."]),
    ("Données ESCI", ["Amazon Shopping Queries Dataset : relations E / S / C / I", "Langue retenue : anglais, locale US", "Partition par query_id ; cinq paires réelles examinées", "Licence et NOTICE source inclus ; pas de corpus complet redistribué"]),
    ("Pipeline", ["Nettoyage : HTML, Unicode, casse, espaces", "BM25 et recherche dense (LSA démo / Sentence Transformers)", "Features de paire → classifieur logistique E/S/C/I", "Règles de compatibilité → filtrage C/I → MMR"]),
    ("Incompatibilités difficiles", ["Capacité ou dimension différente (64 GB / 16 GB)", "Modèle d'appareil ou connecteur non compatible", "Contrainte négative (sans Bluetooth)", "Information absente : ne pas inventer la compatibilité"]),
    ("Vérification locale", ["10 tests automatisés réussis", "Démo synthétique : BM25 P@3 0,333 / R@3 0,5", "Démo synthétique : LSA P@3 0,667 / R@3 1,0", "Classifieur : couverture nulle sur ce très petit exemple — résultat non généralisable"]),
    ("Conclusion et suite", ["Le parcours logiciel est exécutable ; démo ≠ validation scientifique.", "Exemples réels et effectifs consignés ; évaluation complète à exécuter.", "Évaluer P/R@k, taux de compléments proposés à tort et couverture."])
]
example_bullets = []
for row in examples:
    title = row["product_title"]
    if len(title) > 55:
        title = title[:52].rstrip() + "…"
    hard = " — difficile, lexicalement proche" if row["esci_label"] in {"C", "I"} else ""
    example_bullets.append(f"{row['query']}: {title} [{row['esci_label']}]{hard}")
slides.insert(3, ("Cinq paires réelles inspectées", example_bullets))
validation_dense = next(r for r in validation if r["variante"] == "title_desc" and r["systeme"] == "Dense")
validation_pair = next(r for r in validation if r["variante"] == "title_desc" and r["systeme"] == "Binome")
slides.insert(-1, ("Validation réelle ESCI (11 847 paires)", [
    f"Dense LSA title_desc : P@3={validation_dense['P@3']} ; R@3={validation_dense['R@3']}.",
    f"Compléments/hors-sujet dans top-3 : C={validation_dense['taux_C']} ; I={validation_dense['taux_I']}.",
    f"Binôme filtré : couverture={validation_pair['couverture']} ; P@3={validation_pair['P@3']} ; R@3={validation_pair['R@3']}.",
    f"Binôme : C={validation_pair['taux_C']} ; I={validation_pair['taux_I']} — compromis, pas de gain général."
]))
test_dense = next(r for r in test_results if r["systeme"] == "Dense")
test_pair = next(r for r in test_results if r["systeme"] == "Binome")
slides.insert(-1, ("Test officiel ESCI (16 442 paires)", [
    f"Dense LSA title_desc : P@3={test_dense['P@3']} ; R@3={test_dense['R@3']}.",
    f"Taux C/I du dense : {test_dense['taux_C']} / {test_dense['taux_I']}.",
    f"Binôme filtré : P@3={test_pair['P@3']} ; R@3={test_pair['R@3']} ; couverture={test_pair['couverture']}.",
    f"Le binôme ne dépasse pas le dense sur les métriques top-3 : C={test_pair['taux_C']} ; I={test_pair['taux_I']}."
]))
for title, bullets in slides:
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    body = slide.placeholders[1].text_frame
    body.clear()
    for i, text in enumerate(bullets):
        p = body.paragraphs[0] if i == 0 else body.add_paragraph()
        p.text, p.level = text, 0
        p.font.size = Pt(15 if title == "Cinq paires réelles inspectées" else (23 if len(bullets) < 4 else 20))
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(245, 248, 252)
prs.save(DOCS / "presentation_b15.pptx")
print("Created", DOCS / "rapport_b15.pdf", "and", DOCS / "presentation_b15.pptx")
