"""Pruebas de las reglas más delicadas del engine, con datos pequeños hechos a mano."""
from datetime import date

from pyspark.sql import functions as F

from src.engine.configuracion import Corte
from src.engine.ingesta import _fecha_yymmdd, _mapear, CANAL, saldo_diario


def test_corte_fin_de_mes():
    assert Corte.desde_texto("1998-12").fin_de_mes == date(1998, 12, 31)
    assert Corte.desde_texto("1996-02").fin_de_mes == date(1996, 2, 29)


def test_fecha_yymmdd(spark):
    df = spark.createDataFrame([(930101,), (981231,)], "d INT")
    fechas = [r[0] for r in df.select(_fecha_yymmdd("d")).collect()]
    assert fechas == [date(1993, 1, 1), date(1998, 12, 31)]


def test_traduccion_de_canales(spark):
    df = spark.createDataFrame([("VYBER KARTOU",), ("PREVOD NA UCET",), (None,)], "op STRING")
    canales = [r[0] for r in df.select(_mapear("op", CANAL, "interno")).collect()]
    assert canales == ["retiro_tarjeta", "transferencia_enviada", "interno"]


def test_saldo_diario_reconstruye_el_cierre_aunque_el_orden_venga_mal(spark):
    # Fin de mes: la base trae primero la comisión (trans_id menor) y luego el interés,
    # pero el orden real fue interés y después comisión.
    filas = [
        (1, 10, date(1995, 8, 21), "cargo", 7500.0, -7500.0, 21402.7),
        (2, 10, date(1995, 8, 31), "cargo", 14.6, -14.6, 21487.3),   # comisión
        (3, 10, date(1995, 8, 31), "abono", 99.2, 99.2, 21501.9),    # interés
    ]
    mov = spark.createDataFrame(
        filas, "trans_id INT, account_id INT, fecha DATE, tipo STRING, monto DOUBLE, monto_con_signo DOUBLE, saldo DOUBLE"
    ).withColumn("mes", F.date_format("fecha", "yyyy-MM"))
    dia = saldo_diario(mov).filter("fecha = '1995-08-31'").first()
    assert dia["saldo_apertura"] == 21402.7
    assert dia["saldo_cierre"] == 21487.3
    assert dia["cuadra_dia"] == 1
