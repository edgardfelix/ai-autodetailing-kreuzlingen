import base64, io, json, re
from PIL import Image, ImageEnhance

SRC = "assets-src"

# Recortes (fracoes x0,y0,x1,y1) que evitam o botao play no centro das capas de reel
CROPS = {
    "bmw-m4":        {"hero": (0, 0.05, 0.42, 0.95), "card": (0, 0.12, 0.42, 0.88)},
    "gclass":        {"hero": (0, 0, 0.42, 1), "card": (0, 0, 0.42, 1)},
    "reel-dez10":    {"hero": (0.02, 0.56, 0.58, 1), "card": (0, 0.58, 1, 1)},
    "politur-2step": {"hero": (0.56, 0, 1, 0.92), "card": (0.10, 0, 1, 0.42)},
    "dampf":         {"card": (0, 0, 1, 0.42)},
    "vw-nov":        {"card": (0, 0, 1, 0.42)},
    "transporter":   {"card": (0, 0.02, 1, 0.42)},
    "mercedes-innen": {"card": (0, 0.55, 1, 1)},
    "seat-fullwash": {"card": (0, 0, 0.42, 1)},
    "vw-workvan":    {"card": (0, 0.58, 1, 1)},
    "passat-innen":  {"card": (0, 0, 1, 0.42)},
    "mercedes-stammkunde": {"card": (0, 0.55, 1, 1)},
    "transit-politur": {"card": (0.58, 0, 1, 1)},
    "politur-fahrschule": {"card": (0, 0.26, 0.42, 0.74)},
    "reel-nov05":    {"card": (0.08, 0.58, 0.92, 0.90)},
    "bmw-x5":        {"card": (0, 0, 1, 0.42)},
    "reel-okt23":    {"card": (0, 0, 1, 0.42)},
    "firmenfahrzeug": {"card": (0, 0, 1, 0.42)},
}

def data_uri(name, variant="card", max_w=900, q=74):
    im = Image.open(f"{SRC}/{name}.jpg").convert("RGB")
    box = CROPS.get(name, {}).get(variant) or CROPS.get(name, {}).get("card")
    if box:
        w, h = im.size
        im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
    im = ImageEnhance.Brightness(im).enhance(1.07)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = ImageEnhance.Sharpness(im).enhance(1.35)
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

gal = [
    ("bmw-m4", "Schwarzer BMW M4 nach dem Detailing", "BMW M4 · Fresh Detail"),
    ("gclass", "Innenraum einer Mercedes G-Klasse", "Mercedes G-Klasse · Innenreinigung"),
    ("dampf", "Tiefenreinigung mit Dampf am Sitz", "Dampfreinigung · Tiefenreinigung"),
    ("transporter", "Blauer Firmen-Transporter", "Transporter · Firmenfahrzeug"),
    ("seat-fullwash", "Türbereich nach der Komplettwäsche", "Komplettwäsche · Arbeitsfahrzeug"),
    ("vw-workvan", "Sitze eines Arbeitsfahrzeugs nach der Reinigung", "Arbeitsfahrzeug · Innenreinigung"),
    ("passat-innen", "Sitz nach der Innenreinigung", "Innenreinigung · Sitze"),
    ("mercedes-stammkunde", "Mercedes Innenraum eines Stammkunden", "Mercedes · Stammkunde"),
    ("transit-politur", "Weisser Lieferwagen nach Politur", "Lieferwagen · Politur"),
    ("politur-fahrschule", "SUV nach der Politur auf der Strasse", "Politur · Fahrschulauto"),
    ("reel-nov05", "Schaltknauf nach der Detailreinigung", "Perfektion im Detail"),
    ("reel-okt23", "Dampf an der Frontscheibe bei der Reinigung", "Dampfreinigung"),
]

html = open("template.html", encoding="utf-8").read()
for name, variant in set(re.findall(r"\{\{img:([\w-]+)(?::(\w+))?\}\}", html)):
    html = html.replace("{{img:%s%s}}" % (name, (":" + variant) if variant else ""),
                        data_uri(name, variant or "card"))
gal_js = [{"src": data_uri(n, "card", 760, 72), "alt": a, "cap": c} for n, a, c in gal]
html = html.replace("{{GAL}}", json.dumps(gal_js, ensure_ascii=False))
assert "{{" not in html, "placeholder sobrando"
open("index.html", "w", encoding="utf-8").write(html)
print("index.html bytes:", len(html.encode()))
