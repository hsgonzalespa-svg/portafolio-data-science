"""Capa de ingesta y limpieza.

Lee los archivos originales con un esquema explícito (bronze) y los deja limpios,
traducidos y con tipos correctos (silver). Los códigos del banco están en checo;
aquí se traducen a nombres de negocio en español.
"""
from __future__ import annotations

from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

ESQUEMAS = {
    "account": "account_id INT, district_id INT, frequency STRING, date INT",
    "client": "client_id INT, birth_number STRING, district_id INT",
    "disp": "disp_id INT, client_id INT, account_id INT, type STRING",
    "loan": "loan_id INT, account_id INT, date INT, amount DOUBLE, duration INT, payments DOUBLE, status STRING",
    "card": "card_id INT, disp_id INT, type STRING, issued STRING",
    "order": "order_id INT, account_id INT, bank_to STRING, account_to STRING, amount DOUBLE, k_symbol STRING",
    "trans": (
        "trans_id INT, account_id INT, date INT, type STRING, operation STRING, amount DOUBLE, "
        "balance DOUBLE, k_symbol STRING, bank STRING, account STRING"
    ),
    "district": (
        "A1 INT, A2 STRING, A3 STRING, A4 INT, A5 INT, A6 INT, A7 INT, A8 INT, A9 INT, A10 DOUBLE, "
        "A11 INT, A12 DOUBLE, A13 DOUBLE, A14 INT, A15 STRING, A16 INT"
    ),
}

CANAL = {
    "VYBER KARTOU": "retiro_tarjeta",
    "VKLAD": "deposito_efectivo",
    "PREVOD Z UCTU": "transferencia_recibida",
    "VYBER": "retiro_efectivo",
    "PREVOD NA UCET": "transferencia_enviada",
}
CONCEPTO = {
    "POJISTNE": "seguro",
    "SLUZBY": "comision_extracto",
    "UROK": "interes",
    "SANKC. UROK": "interes_sancion",
    "SIPO": "pago_hogar",
    "DUCHOD": "pension",
    "UVER": "pago_prestamo",
    "LEASING": "leasing",
}
FRECUENCIA = {
    "POPLATEK MESICNE": "mensual",
    "POPLATEK TYDNE": "semanal",
    "POPLATEK PO OBRATU": "por_movimiento",
}
ESTADO_PRESTAMO = {
    "A": "terminado_pagado",
    "B": "terminado_impago",
    "C": "vigente_al_dia",
    "D": "vigente_en_mora",
}


def _mapear(columna: str, diccionario: dict, otro: str | None = None):
    expr = F.lit(otro)
    for clave, valor in diccionario.items():
        expr = F.when(F.trim(F.col(columna)) == clave, valor).otherwise(expr)
    return expr


def _fecha_yymmdd(columna: str):
    """Fechas guardadas como número YYMMDD, todas de los años 90."""
    texto = F.lpad(F.col(columna).cast("string"), 6, "0")
    return F.to_date(F.concat(F.lit("19"), texto), "yyyyMMdd")


def leer_bronze(spark: SparkSession, carpeta: Path, nombre: str) -> DataFrame:
    return (
        spark.read.option("header", True)
        .option("sep", ";")
        .option("quote", '"')
        .schema(ESQUEMAS[nombre])
        .csv(str(carpeta / f"{nombre}.asc"))
    )


def construir_silver(spark: SparkSession, carpeta: Path) -> dict[str, DataFrame]:
    b = {nombre: leer_bronze(spark, carpeta, nombre) for nombre in ESQUEMAS}

    cuentas = b["account"].select(
        "account_id",
        "district_id",
        _mapear("frequency", FRECUENCIA, "otra").alias("frecuencia_extracto"),
        _fecha_yymmdd("date").alias("fecha_apertura"),
    )

    # birth_number: YYMMDD en hombres y YY(MM+50)DD en mujeres
    mes_codificado = F.substring("birth_number", 3, 2).cast("int")
    clientes = b["client"].select(
        "client_id",
        "district_id",
        F.when(mes_codificado > 50, "F").otherwise("M").alias("sexo"),
        F.to_date(
            F.concat(
                F.lit("19"),
                F.substring("birth_number", 1, 2),
                F.lpad((mes_codificado - F.when(mes_codificado > 50, 50).otherwise(0)).cast("string"), 2, "0"),
                F.substring("birth_number", 5, 2),
            ),
            "yyyyMMdd",
        ).alias("fecha_nacimiento"),
    )

    disposiciones = b["disp"].select(
        "disp_id", "client_id", "account_id",
        F.when(F.col("type") == "OWNER", "titular").otherwise("usuario").alias("rol"),
    )

    distritos = b["district"].select(
        F.col("A1").alias("district_id"),
        F.col("A2").alias("distrito"),
        F.col("A3").alias("region"),
        F.col("A4").alias("habitantes"),
        F.col("A10").alias("pct_urbano"),
        F.col("A11").alias("salario_promedio"),
        F.col("A13").alias("desempleo_96"),
    )

    prestamos = b["loan"].select(
        "loan_id",
        "account_id",
        _fecha_yymmdd("date").alias("fecha_desembolso"),
        F.col("amount").alias("monto"),
        F.col("duration").alias("plazo_meses"),
        F.col("payments").alias("cuota"),
        F.col("status").alias("estado"),
        _mapear("status", ESTADO_PRESTAMO).alias("estado_desc"),
        F.col("status").isin("B", "D").cast("int").alias("es_malo"),
        F.col("status").isin("C", "D").cast("int").alias("vigente"),
    )

    tarjetas = b["card"].select(
        "card_id",
        "disp_id",
        F.col("type").alias("tipo_tarjeta"),
        F.to_date(F.concat(F.lit("19"), F.substring("issued", 1, 6)), "yyyyMMdd").alias("fecha_emision"),
    )

    ordenes = b["order"].select(
        "order_id",
        "account_id",
        F.col("bank_to").alias("banco_destino"),
        F.col("amount").alias("monto"),
        _mapear("k_symbol", CONCEPTO, "otro").alias("concepto"),
    )

    es_abono = F.col("type") == "PRIJEM"
    movimientos = b["trans"].select(
        "trans_id",
        "account_id",
        _fecha_yymmdd("date").alias("fecha"),
        F.when(es_abono, "abono").otherwise("cargo").alias("tipo"),
        _mapear("operation", CANAL, "interno").alias("canal"),
        _mapear("k_symbol", CONCEPTO, "otro").alias("concepto"),
        F.col("amount").alias("monto"),
        F.when(es_abono, F.col("amount")).otherwise(-F.col("amount")).alias("monto_con_signo"),
        F.col("balance").alias("saldo"),
        F.col("bank").alias("banco_contraparte"),
    ).withColumn("mes", F.date_format("fecha", "yyyy-MM"))

    return {
        "saldo_diario": saldo_diario(movimientos),
        "cuentas": cuentas,
        "clientes": clientes,
        "disposiciones": disposiciones,
        "distritos": distritos,
        "prestamos": prestamos,
        "tarjetas": tarjetas,
        "ordenes": ordenes,
        "movimientos": movimientos,
    }


def saldo_diario(movimientos: DataFrame) -> DataFrame:
    """Saldo de apertura y de cierre de cada cuenta en cada día con movimientos.

    La base no guarda el orden de los movimientos dentro de un mismo día (el interés y la
    comisión de fin de mes, por ejemplo, vienen con un trans_id que no sigue el orden real).
    Por eso el cierre del día se reconstruye así: el saldo de apertura es el único
    "saldo antes del movimiento" que no es el saldo de otro movimiento del mismo día, y el
    cierre es apertura + suma de los movimientos del día.
    """
    por_dia = movimientos.groupBy("account_id", "fecha", "mes").agg(
        F.round(F.sum("monto_con_signo"), 2).alias("neto_dia"),
        F.collect_set(F.round("saldo", 2)).alias("saldos"),
        F.collect_list(F.round(F.col("saldo") - F.col("monto_con_signo"), 2)).alias("previos"),
        F.count("*").alias("n_movimientos"),
    )
    # Si no hay un único candidato (por ejemplo, movimientos de monto cero), se toma el primero.
    apertura = F.coalesce(
        F.try_element_at(F.filter("previos", lambda x: ~F.array_contains("saldos", x)), F.lit(1)),
        F.try_element_at("previos", F.lit(1)),
    )
    return (
        por_dia.withColumn("saldo_apertura", apertura)
        .withColumn("saldo_cierre", F.round(F.col("saldo_apertura") + F.col("neto_dia"), 2))
        .withColumn("cuadra_dia", F.array_contains("saldos", F.col("saldo_cierre")).cast("int"))
        .drop("saldos", "previos")
    )


def calendario_meses(spark: SparkSession, desde: str, hasta: str) -> DataFrame:
    """Una fila por mes entre dos meses AAAA-MM (incluidos)."""
    return spark.sql(
        f"""
        SELECT date_format(m, 'yyyy-MM') AS mes, last_day(m) AS fin_mes
        FROM (SELECT explode(sequence(to_date('{desde}-01'), to_date('{hasta}-01'), interval 1 month)) AS m)
        """
    )

