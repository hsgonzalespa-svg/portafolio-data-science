"""Descarga el dataset de ejemplo de Robyn (Meta, licencia MIT) y lo guarda en CSV.

Uso (desde la carpeta del proyecto):
    python src/descargar_datos.py
"""
from pathlib import Path
import urllib.request

import pyreadr  # pip install pyreadr

URL = "https://raw.githubusercontent.com/facebookexperimental/Robyn/main/R/data/dt_simulated_weekly.RData"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
destino = RAW / "dt_simulated_weekly.RData"
if not destino.exists():
    urllib.request.urlretrieve(URL, destino)
df = pyreadr.read_r(destino)["dt_simulated_weekly"]
df.to_csv(RAW / "dt_simulated_weekly.csv", index=False)
print("Listo:", RAW / "dt_simulated_weekly.csv", df.shape)
