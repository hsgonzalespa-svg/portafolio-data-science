"""Descarga el dataset Orange Juice (Dominick's) del paquete de R bayesm y lo guarda en CSV.

Uso (desde la carpeta del proyecto):
    python src/descargar_datos.py
"""
from pathlib import Path
import urllib.request

import rdata  # pip install rdata

URL = "https://raw.githubusercontent.com/cran/bayesm/master/data/orangeJuice.rda"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

destino = RAW / "orangeJuice.rda"
if not destino.exists():
    urllib.request.urlretrieve(URL, destino)

oj = rdata.read_rda(destino)["orangeJuice"]
oj["yx"].to_csv(RAW / "oj_yx.csv", index=False)
oj["storedemo"].to_csv(RAW / "oj_storedemo.csv", index=False)
print("Listo:", RAW / "oj_yx.csv", RAW / "oj_storedemo.csv")
