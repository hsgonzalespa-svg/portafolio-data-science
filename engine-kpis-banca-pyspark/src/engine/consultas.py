"""Ejecuta los archivos .sql en orden, reemplazando los parámetros del corte."""
from __future__ import annotations

import re
from pathlib import Path
from string import Template

from pyspark.sql import SparkSession

from .configuracion import RAIZ

PATRON_VISTA = re.compile(r"CREATE\s+OR\s+REPLACE\s+TEMP\s+VIEW\s+(\w+)", re.IGNORECASE)


def parametros(config: dict) -> dict:
    corte = config["_corte"]
    return {
        "corte": corte.etiqueta,
        "fin_corte": corte.fin_de_mes.isoformat(),
        "ventana": config["ventana_meses"],
    }


def ejecutar_sql(spark: SparkSession, config: dict, log) -> list[str]:
    """Corre cada archivo de config['sql'] y devuelve las vistas que creó."""
    vistas = []
    params = parametros(config)
    for nombre in config["sql"]:
        texto = (RAIZ / "sql" / f"{nombre}.sql").read_text(encoding="utf-8")
        texto = Template(texto).substitute(params)
        sin_comentarios = "\n".join(l for l in texto.splitlines() if not l.strip().startswith("--"))
        for sentencia in (s.strip() for s in sin_comentarios.split(";")):
            if not sentencia:
                continue
            spark.sql(sentencia)
            vista = PATRON_VISTA.search(sentencia)
            if vista:
                vistas.append(vista.group(1))
                log(f"  vista {vista.group(1)} lista")
    return vistas
