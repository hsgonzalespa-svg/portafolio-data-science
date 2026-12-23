"""Modelo de riesgo de impago con Spark MLlib.

Se entrena con los 682 préstamos de la base: un préstamo es "malo" si terminó sin
pagarse o está vigente en mora. Las variables describen el comportamiento de la cuenta
en los meses previos al desembolso, así que el mismo modelo puede puntuar hoy a
clientes que aún no tienen préstamo (es un filtro de riesgo para las campañas, no una
aprobación de crédito).
"""
from __future__ import annotations

from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.feature import StandardScaler, VectorAssembler
from pyspark.ml.functions import vector_to_array
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

VARIABLES = [
    "saldo_prom",
    "saldo_min",
    "ingreso_prom_mes",
    "cv_ingreso",
    "gasto_prom_mes",
    "retiros_efectivo_mes",
    "meses_saldo_negativo",
    "recibe_pension",
    "edad",
    "desempleo_distrito",
]


def _comportamiento(spark: SparkSession, desde: str, hasta: str, llave: str) -> str:
    """SQL que resume cuenta_mes entre dos meses relativos a una fecha por cuenta."""
    return f"""
        SELECT b.{llave},
               AVG(cm.saldo_fin) AS saldo_prom,
               MIN(COALESCE(cm.saldo_min_movs, cm.saldo_fin)) AS saldo_min,
               AVG(cm.abonos) AS ingreso_prom_mes,
               COALESCE(STDDEV_POP(cm.abonos) / NULLIF(AVG(cm.abonos), 0), 9) AS cv_ingreso,
               AVG(cm.cargos) AS gasto_prom_mes,
               AVG(cm.retiros_efectivo) AS retiros_efectivo_mes,
               SUM(CASE WHEN cm.n_interes_sancion > 0 OR cm.saldo_min_movs < 0 THEN 1 ELSE 0 END) AS meses_saldo_negativo,
               MAX(CASE WHEN cm.ingreso_pension > 0 THEN 1 ELSE 0 END) AS recibe_pension,
               COUNT(*) AS meses_historia
        FROM base b
        JOIN cuenta_mes cm
          ON cm.account_id = b.account_id
         AND cm.mes >= {desde} AND cm.mes <= {hasta}
        GROUP BY b.{llave}
    """


def datos_entrenamiento(spark: SparkSession, meses_previos: int) -> DataFrame:
    spark.sql(
        """
        SELECT p.loan_id, p.account_id, p.es_malo, p.fecha_desembolso,
               FLOOR(MONTHS_BETWEEN(p.fecha_desembolso, cl.fecha_nacimiento) / 12) AS edad,
               d.desempleo_96 AS desempleo_distrito
        FROM prestamos p
        JOIN disposiciones ds ON ds.account_id = p.account_id AND ds.rol = 'titular'
        JOIN clientes cl ON cl.client_id = ds.client_id
        JOIN cuentas c ON c.account_id = p.account_id
        JOIN distritos d ON d.district_id = c.district_id
        """
    ).createOrReplaceTempView("base")
    desde = f"date_format(add_months(b.fecha_desembolso, -{meses_previos}), 'yyyy-MM')"
    hasta = "date_format(add_months(b.fecha_desembolso, -1), 'yyyy-MM')"
    comp = spark.sql(_comportamiento(spark, desde, hasta, "loan_id"))
    return (
        spark.table("base")
        .join(comp, "loan_id")
        .filter("meses_historia >= 3")  # al menos 3 meses de historia antes del préstamo
        .withColumn("label", F.col("es_malo").cast("double"))
    )


def entrenar(datos: DataFrame, cfg: dict):
    ensamblador = VectorAssembler(inputCols=VARIABLES, outputCol="x")
    escalador = StandardScaler(inputCol="x", outputCol="features", withMean=True, withStd=True)
    logistica = LogisticRegression(featuresCol="features", labelCol="label", elasticNetParam=0.0)
    pipeline = Pipeline(stages=[ensamblador, escalador, logistica])
    grilla = ParamGridBuilder().addGrid(logistica.regParam, cfg["reg_params"]).build()
    evaluador = BinaryClassificationEvaluator(labelCol="label", metricName="areaUnderROC")
    cv = CrossValidator(
        estimator=pipeline,
        estimatorParamMaps=grilla,
        evaluator=evaluador,
        numFolds=cfg["folds"],
        seed=cfg["semilla"],
    )
    modelo = cv.fit(datos)
    mejor = int(max(range(len(modelo.avgMetrics)), key=lambda i: modelo.avgMetrics[i]))
    lr = modelo.bestModel.stages[-1]
    resultado = {
        "prestamos_entrenamiento": datos.count(),
        "prestamos_malos": int(datos.agg(F.sum("label")).first()[0]),
        "auc_cv_por_reg": {str(r): round(m, 4) for r, m in zip(cfg["reg_params"], modelo.avgMetrics)},
        "reg_elegido": cfg["reg_params"][mejor],
        "auc_cv": round(modelo.avgMetrics[mejor], 4),
        "coeficientes": {v: round(c, 4) for v, c in zip(VARIABLES, lr.coefficients.toArray())},
    }
    return modelo.bestModel, resultado


def puntuar_clientes(spark: SparkSession, modelo, meses_previos: int, corte: str) -> DataFrame:
    """Probabilidad de impago para cada cuenta de cliente_360, con su comportamiento al corte."""
    spark.sql(
        "SELECT account_id, edad, desempleo_distrito FROM cliente_360"
    ).createOrReplaceTempView("base")
    desde = f"date_format(add_months(to_date('{corte}-01'), -{meses_previos - 1}), 'yyyy-MM')"
    hasta = f"'{corte}'"
    comp = spark.sql(_comportamiento(spark, desde, hasta, "account_id"))
    datos = spark.table("base").join(comp, "account_id")
    return modelo.transform(datos).select(
        "account_id", F.round(vector_to_array("probability")[1], 4).alias("prob_riesgo")
    )
