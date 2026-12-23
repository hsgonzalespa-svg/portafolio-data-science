"""Cruces tácticos: arma la lista de clientes de cada campaña definida en la configuración."""
from __future__ import annotations

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

COLUMNAS_SALIDA = [
    "account_id", "client_id", "region", "edad", "segmento_saldo", "saldo_prom",
    "ingreso_prom_mes", "monto_ofertable", "monto_prestamo_otro_banco",
    "retiros_efectivo_mes", "gasto_efectivo_mes", "prob_riesgo",
]


def armar_campanas(spark: SparkSession, config: dict, log) -> tuple[dict[str, DataFrame], DataFrame]:
    listas, resumen = {}, []
    for c in config["campanas"]:
        elegibles = spark.sql(f"SELECT * FROM cliente_riesgo WHERE {c['filtro']}")
        n_elegibles = elegibles.count()
        aptos = elegibles.filter(F.col("prob_riesgo") <= c["riesgo_max"])
        n_aptos = aptos.count()
        lista = (
            aptos.withColumn("prioridad", F.expr(c["prioridad"]))
            .orderBy(F.desc("prioridad"))
            .limit(c["max_clientes"])
            .select(*COLUMNAS_SALIDA, F.round("prioridad", 2).alias("prioridad"))
            .withColumn("campana", F.lit(c["nombre"]))
            .withColumn("producto", F.lit(c["producto"]))
        )
        listas[f"campana_{c['nombre']}"] = lista
        n_lista = lista.count()
        resumen.append((c["nombre"], c["producto"], n_elegibles, n_elegibles - n_aptos, n_lista))
        log(f"  campaña {c['nombre']}: {n_elegibles} elegibles, {n_elegibles - n_aptos} fuera por riesgo, {n_lista} en la lista")
    tabla = spark.createDataFrame(
        resumen, "campana STRING, producto STRING, elegibles INT, excluidos_por_riesgo INT, en_lista INT"
    )
    return listas, tabla
