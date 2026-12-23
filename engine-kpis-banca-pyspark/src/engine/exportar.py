"""Escribe las salidas del corte: parquet para el lago de datos y csv para el dashboard."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from pyspark.sql import DataFrame

# Tablas grandes que solo se guardan en parquet (no van al dashboard en csv).
SOLO_PARQUET = {"cuenta_mes"}


def exportar(tablas: dict[str, DataFrame], config: dict, log) -> dict[str, int]:
    corte = config["_corte"].etiqueta
    carpeta = Path(config["rutas"]["salida"]) / corte
    dashboard = Path(config["rutas"]["tablas_dashboard"])
    dashboard.mkdir(parents=True, exist_ok=True)
    filas = {}
    for nombre, df in tablas.items():
        df.write.mode("overwrite").parquet(str(carpeta / "parquet" / nombre))
        pdf = None
        if nombre not in SOLO_PARQUET:
            pdf = df.toPandas()
            (carpeta / "csv").mkdir(parents=True, exist_ok=True)
            pdf.to_csv(carpeta / "csv" / f"{nombre}.csv", index=False)
            shutil.copy(carpeta / "csv" / f"{nombre}.csv", dashboard / f"{nombre}.csv")
        filas[nombre] = len(pdf) if pdf is not None else df.count()
        log(f"  {nombre}: {filas[nombre]:,} filas")
    return filas


def guardar_json(datos: dict, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
