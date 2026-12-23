"""Controles de calidad de datos que corren antes de calcular los KPIs.

Si un control crítico falla, el engine se detiene: es preferible no publicar un
reporte a publicarlo con datos malos.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F


@dataclass
class Control:
    nombre: str
    ok: bool
    detalle: str
    critico: bool = True


def _unico(df: DataFrame, llave: str, tabla: str) -> Control:
    total = df.count()
    distintos = df.select(llave).distinct().count()
    return Control(f"llave única {tabla}.{llave}", total == distintos, f"{total:,} filas, {distintos:,} llaves")


def _referencia(hijo: DataFrame, padre: DataFrame, llave: str, nombre: str) -> Control:
    huerfanos = hijo.join(padre.select(llave).distinct(), llave, "left_anti").count()
    return Control(f"integridad {nombre}", huerfanos == 0, f"{huerfanos:,} filas sin {llave} válido")


def _sin_nulos(df: DataFrame, columnas: list[str], tabla: str) -> Control:
    nulos = df.filter(" OR ".join(f"{c} IS NULL" for c in columnas)).count()
    return Control(f"sin nulos en {tabla} ({', '.join(columnas)})", nulos == 0, f"{nulos:,} filas con nulos")


def conciliacion_saldos(saldo_diario: DataFrame, tolerancia: float) -> tuple[float, int]:
    """Porcentaje de días en que el saldo de apertura es igual al cierre del día anterior
    con movimientos y el cierre calculado coincide con un saldo registrado."""
    w = Window.partitionBy("account_id").orderBy("fecha")
    con_previo = saldo_diario.withColumn("cierre_previo", F.lag("saldo_cierre").over(w)).filter("cierre_previo IS NOT NULL")
    cuadra = (F.abs(F.col("cierre_previo") - F.col("saldo_apertura")) <= tolerancia) & (F.col("cuadra_dia") == 1)
    resultado = con_previo.select(F.avg(cuadra.cast("double")).alias("tasa"), F.count("*").alias("n")).first()
    return float(resultado["tasa"]), int(resultado["n"])


def correr_controles(t: dict[str, DataFrame], config: dict) -> list[Control]:
    cfg = config["calidad"]
    fin = config["_corte"].fin_de_mes.isoformat()
    controles = [
        _unico(t["movimientos"], "trans_id", "movimientos"),
        _unico(t["cuentas"], "account_id", "cuentas"),
        _unico(t["clientes"], "client_id", "clientes"),
        _unico(t["prestamos"], "loan_id", "prestamos"),
        _unico(t["prestamos"], "account_id", "prestamos"),
        _referencia(t["movimientos"], t["cuentas"], "account_id", "movimientos → cuentas"),
        _referencia(t["prestamos"], t["cuentas"], "account_id", "préstamos → cuentas"),
        _referencia(t["disposiciones"], t["clientes"], "client_id", "disposiciones → clientes"),
        _referencia(t["tarjetas"], t["disposiciones"], "disp_id", "tarjetas → disposiciones"),
        _sin_nulos(t["movimientos"], ["fecha", "monto", "saldo", "account_id"], "movimientos"),
        _sin_nulos(t["clientes"], ["fecha_nacimiento"], "clientes"),
    ]
    fuera = t["movimientos"].filter(f"fecha > '{fin}'").count()
    controles.append(Control("movimientos después del corte", True, f"{fuera:,} movimientos se excluyen del corte", critico=False))

    negativos = t["movimientos"].filter("monto < 0").count()
    controles.append(Control("montos no negativos", negativos == 0, f"{negativos:,} montos negativos"))

    tasa, n = conciliacion_saldos(t["saldo_diario"], cfg["tolerancia_saldo"])
    controles.append(
        Control(
            "conciliación de saldos",
            tasa >= cfg["min_conciliacion_saldo"],
            f"{tasa:.2%} de {n:,} días con movimientos cuadran con el cierre del día anterior",
        )
    )
    return controles


def resumen(controles: list[Control]) -> list[dict]:
    return [asdict(c) for c in controles]
