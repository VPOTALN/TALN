"""Deux variantes : 'title' et 'title_desc'."""
import html, re, unicodedata

def clean(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))      # balises HTML
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[^\w\s.\-/']", " ", text)                # emojis, symboles
    return re.sub(r"\s+", " ", text).strip()

def product_text(row, variant):
    title = clean(row.get("product_title"))
    if variant == "title":
        return title
    if variant == "title_desc":
        return f"{title} {clean(row.get('product_description'))[:1000]}".strip()
    raise ValueError(variant)

def tokenize(text):
    # pluriels simples : "headphones" -> "headphone" (pas "wireless")
    return [t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith("ss") else t
            for t in re.findall(r"[a-z0-9]+", clean(text))]
