"""Convierte el Excel original de UCI Online Retail a CSV.

1. Descarga "Online Retail" desde el UCI Machine Learning Repository (búscalo por su nombre)
   y guarda "Online Retail.xlsx" en data/raw/.
2. Corre, desde la carpeta del proyecto:
       python src/preparar_datos.py
"""
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
df = pd.read_excel(RAW / "Online Retail.xlsx", dtype={"InvoiceNo": str, "StockCode": str})
df.to_csv(RAW / "online_retail.csv", index=False)
print(f"Listo: {len(df):,} filas en {RAW / 'online_retail.csv'}")
