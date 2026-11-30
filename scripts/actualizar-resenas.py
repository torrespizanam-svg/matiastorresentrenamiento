"""Actualiza en la web el número de reseñas y la nota media de Google.

Lee los datos de la ficha de Google Business (Places API, versión nueva)
y cambia los textos marcados con data-g="n" (número) y data-g="r" (nota)
en index.html, además de las descripciones para Google y redes.

Necesita la variable de entorno GOOGLE_PLACES_API_KEY.
"""
import json
import os
import re
import sys
import urllib.request

PLACE_ID = os.environ.get("GOOGLE_PLACE_ID", "ChIJwRFDZdWZYw0RTnxexASuOUs")
KEY = os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
ARCHIVOS = ["index.html"]

if not KEY:
    print("Falta GOOGLE_PLACES_API_KEY: no se actualiza nada.")
    sys.exit(0)

req = urllib.request.Request(
    f"https://places.googleapis.com/v1/places/{PLACE_ID}",
    headers={"X-Goog-Api-Key": KEY, "X-Goog-FieldMask": "rating,userRatingCount"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    datos = json.load(r)

n = int(datos.get("userRatingCount") or 0)
nota = float(datos.get("rating") or 0)
if n < 100 or not (1 <= nota <= 5):
    print(f"Datos raros de Google ({datos}); no se toca la web.")
    sys.exit(0)

nota_txt = f"{nota:.1f}".replace(".", ",")
print(f"Google: {n} reseñas, nota {nota_txt}")

for archivo in ARCHIVOS:
    s = open(archivo, encoding="utf-8").read()
    antes = s
    s = re.sub(r'(data-g="n">)\d+(<)', rf"\g<1>{n}\2", s)
    s = re.sub(r'(data-g="r">)[\d,]+(<)', rf"\g<1>{nota_txt}\2", s)
    s = re.sub(r"\d+ reseñas de 5 estrellas", f"{n} reseñas de 5 estrellas", s)
    if s != antes:
        open(archivo, "w", encoding="utf-8").write(s)
        print(f"Actualizado {archivo}")
