"""Punto de entrada del engine.

Uso:
    python -m src.engine.run                      # corte de la configuración
    python -m src.engine.run --corte 1998-06      # otro corte, mismo proceso

Pasos: ingesta y limpieza → controles de calidad → KPIs en Spark SQL → modelo de riesgo
→ campañas → exportación (parquet, csv y manifiesto de la corrida).
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime

from .calidad import correr_controles, resumen
from .campanas import armar_campanas
from .configuracion import RAIZ, cargar_config
from .consultas import ejecutar_sql
from .exportar import exportar, guardar_json
from .ingesta import calendario_meses, construir_silver
from .modelo_riesgo import datos_entrenamiento, entrenar, puntuar_clientes
from .sesion import crear_sesion


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Engine de KPIs y campañas para banca")
    parser.add_argument("--config", default=str(RAIZ / "config" / "engine.yaml"))
    parser.add_argument("--corte", help="Mes de corte AAAA-MM (reemplaza al de la configuración)")
    args = parser.parse_args(argv)

    config = cargar_config(args.config, args.corte)
    corte = config["_corte"].etiqueta
    inicio = time.time()
    tiempos: dict[str, float] = {}

    def log(texto: str) -> None:
        print(f"[{time.time() - inicio:6.1f}s] {texto}", flush=True)

    def paso(nombre: str, t0: float) -> None:
        tiempos[nombre] = round(time.time() - t0, 1)

    log(f"Engine de KPIs, corte {corte}")
    spark = crear_sesion(config)

    t0 = time.time()
    log("1/6 Ingesta y limpieza")
    tablas = construir_silver(spark, config["rutas"]["datos_raw"])
    for nombre in ("movimientos", "saldo_diario"):
        tablas[nombre] = tablas[nombre].cache()
    for nombre, df in tablas.items():
        df.createOrReplaceTempView(nombre)
    calendario_meses(spark, "1993-01", corte).createOrReplaceTempView("calendario")
    paso("ingesta", t0)

    t0 = time.time()
    log("2/6 Controles de calidad")
    controles = correr_controles(tablas, config)
    for c in controles:
        log(f"  {'OK   ' if c.ok else 'FALLA'} {c.nombre}: {c.detalle}")
    paso("calidad", t0)
    salida = config["rutas"]["salida"] / corte
    guardar_json(resumen(controles), salida / "controles_calidad.json")
    fallas = [c for c in controles if c.critico and not c.ok]
    if fallas and config["calidad"]["detener_si_falla"]:
        log(f"Se detiene: {len(fallas)} controles críticos fallaron")
        return 1

    t0 = time.time()
    log("3/6 KPIs en Spark SQL")
    vistas = ejecutar_sql(spark, config, log)
    for vista in ("cuenta_mes", "cliente_360"):
        spark.table(vista).cache().createOrReplaceTempView(vista)
    paso("kpis", t0)

    t0 = time.time()
    log("4/6 Modelo de riesgo (MLlib, validación cruzada)")
    cfg_modelo = config["modelo_riesgo"]
    entrenamiento = datos_entrenamiento(spark, cfg_modelo["meses_previos"]).cache()
    modelo, metricas = entrenar(entrenamiento, cfg_modelo)
    log(f"  AUC en validación cruzada: {metricas['auc_cv']} con {metricas['prestamos_entrenamiento']} préstamos")
    riesgo = puntuar_clientes(spark, modelo, cfg_modelo["meses_previos"], corte)
    spark.table("cliente_360").join(riesgo, "account_id", "left").cache().createOrReplaceTempView("cliente_riesgo")
    guardar_json(metricas, salida / "modelo_riesgo.json")
    paso("modelo", t0)

    t0 = time.time()
    log("5/6 Campañas")
    listas, resumen_campanas = armar_campanas(spark, config, log)
    paso("campanas", t0)

    t0 = time.time()
    log("6/6 Exportación")
    salidas = {v: spark.table(v) for v in vistas if v != "cliente_360"}
    salidas["cliente_360"] = spark.table("cliente_riesgo")
    salidas.update(listas)
    salidas["resumen_campanas"] = resumen_campanas
    filas = exportar(salidas, config, log)
    paso("exportacion", t0)

    manifiesto = {
        "corte": corte,
        "ejecutado": datetime.now().isoformat(timespec="seconds"),
        "spark": spark.version,
        "segundos_por_paso": tiempos,
        "segundos_total": round(time.time() - inicio, 1),
        "filas_por_tabla": filas,
        "controles_ok": sum(c.ok for c in controles),
        "controles_total": len(controles),
        "auc_modelo_riesgo": metricas["auc_cv"],
    }
    guardar_json(manifiesto, salida / "manifiesto.json")
    guardar_json(manifiesto, config["rutas"]["tablas_dashboard"] / "manifiesto.json")
    guardar_json(metricas, config["rutas"]["tablas_dashboard"] / "modelo_riesgo.json")
    guardar_json(resumen(controles), config["rutas"]["tablas_dashboard"] / "controles_calidad.json")
    log(f"Listo en {manifiesto['segundos_total']} s. Salidas en {salida}")
    spark.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
