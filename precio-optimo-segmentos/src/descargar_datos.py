"""Descarga el dataset Margarine del paquete de R bayesm y lo guarda en CSV.

Uso (desde la carpeta del proyecto):
    python src/descargar_datos.py
"""
from pathlib import Path
import urllib.request

import rdata  # pip install rdata

URL = "https://raw.githubusercontent.com/cran/bayesm/master/data/margarine.rda"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

destino = RAW / "margarine.rda"
if not destino.exists():
    urllib.request.urlretrieve(URL, destino)

m = rdata.read_rda(destino)["margarine"]
m["choicePrice"].to_csv(RAW / "compras.csv", index=False)
m["demos"].to_csv(RAW / "hogares.csv", index=False)
print("Listo:", RAW / "compras.csv", RAW / "hogares.csv")
