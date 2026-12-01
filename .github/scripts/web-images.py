"""Erzeugt verkleinerte WebP-Fassungen aller Bilder in assets/img (nur oberste Ebene).

Pro Bild zwei Größen (längste Seite): 1200 px für die Karten, 2000 px für die Projektseite.
Die Originale bleiben unangetastet. Ergebnis liegt in assets/img/_web/, dazu manifest.json
mit der Liste der Bilder, für die es Fassungen gibt – die Webseite nutzt nur diese, sonst das Original.
"""
import hashlib, json, os
from PIL import Image, ImageOps

SRC = "assets/img"
OUT = os.path.join(SRC, "_web")
SIZES = (1200, 2000)
EXT = (".jpg", ".jpeg", ".png", ".webp")

os.makedirs(OUT, exist_ok=True)
man_path = os.path.join(OUT, "manifest.json")
try:
    old = json.load(open(man_path))
except Exception:
    old = {}
hashes = old.get("hash", {})

files, new_hashes = [], {}
for name in sorted(os.listdir(SRC)):
    path = os.path.join(SRC, name)
    if not os.path.isfile(path) or not name.lower().endswith(EXT):
        continue
    h = hashlib.sha1(open(path, "rb").read()).hexdigest()
    outs = [os.path.join(OUT, f"{name}-{s}.webp") for s in SIZES]
    try:
        if hashes.get(name) != h or not all(os.path.exists(o) for o in outs):
            im = ImageOps.exif_transpose(Image.open(path))
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            for s, o in zip(SIZES, outs):
                c = im.copy()
                c.thumbnail((s, s), Image.LANCZOS)   # vergrößert nie
                c.save(o, "WEBP", quality=82, method=6)
            print("neu:", name)
        files.append(name)
        new_hashes[name] = h
    except Exception as e:
        print("übersprungen:", name, e)

# Fassungen von gelöschten Bildern entfernen
keep = {f"{n}-{s}.webp" for n in files for s in SIZES} | {"manifest.json"}
for f in os.listdir(OUT):
    if f not in keep:
        os.remove(os.path.join(OUT, f))
        print("entfernt:", f)

json.dump({"files": files, "sizes": list(SIZES), "hash": new_hashes}, open(man_path, "w"), indent=1)
