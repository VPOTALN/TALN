"""Règles de compatibilité annotées. Chaque règle : nom, raison, exemple."""
import re
from .preprocess import tokenize, clean

# R1 ACCESSOIRE : "iphone 13" -> "case for iphone 13" est un complément.
ACCESSORIES = {"case", "cover", "charger", "cable", "protector", "strap", "mount",
               "holder", "adapter", "refill", "filter", "bag", "stand", "pad", "tip"}
# R2 MESURE : "64gb usb drive" -> une clé de 16gb est incompatible.
UNITS = r"(gb|tb|mah|inch|in|oz|ml|l|w|v|mm|cm|ft|pack)"
# R3 EXCLUSION : "headphones without bluetooth" -> rejeter un produit bluetooth.
NEGATION = r"\b(?:without|not|no)\s+([a-z0-9]+)"

def measures(text):
    out = {}
    for value, unit in re.findall(rf"\b(\d+(?:\.\d+)?)[\s-]?{UNITS}\b", clean(text)):
        out.setdefault("inch" if unit == "in" else unit, set()).add(float(value))
    return out

def check(query, title):
    """Retourne la liste des (règle, verdict C ou I, justification)."""
    q, t, found = clean(query), clean(title), []
    q_tok, t_tok = set(tokenize(q)), set(tokenize(t))
    extra = (t_tok & ACCESSORIES) - q_tok
    # on exige "for"/"compatible" ou un titre commençant par la requête suivie de l'accessoire
    if extra and not (q_tok & ACCESSORIES) and re.search(r"\b(for|compatible|fits|replacement)\b", t):
        found.append(("R1_accessoire", "C", f"accessoire ({', '.join(sorted(extra))})"))
    mq, mt = measures(q), measures(t)
    for unit in mq.keys() & mt.keys():
        if not mq[unit] & mt[unit]:
            found.append(("R2_mesure", "I", f"{unit} différent"))
    for word in re.findall(NEGATION, q):
        word = tokenize(word)[0]
        if word in t_tok and not re.search(rf"\b(?:without|no|non)[\s-]+{word}", t):
            found.append(("R3_exclusion", "I", f"contient '{word}' exclu par la requête"))
    return found
