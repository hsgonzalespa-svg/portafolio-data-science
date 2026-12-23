-- KPIs de pasivos (captaciones) por mes y región, con una fila "Total" por mes
-- (GROUPING SETS) y la variación mensual del saldo (LAG).
CREATE OR REPLACE TEMP VIEW kpi_pasivos_mes AS
WITH base AS (
    SELECT
        cm.mes,
        COALESCE(d.region, 'Total')                      AS region,
        COUNT(*)                                         AS cuentas_abiertas,
        SUM(cm.activa)                                   AS cuentas_activas,
        SUM(cm.saldo_fin)                                AS saldo_total,
        AVG(cm.saldo_fin)                                AS saldo_promedio,
        PERCENTILE_APPROX(cm.saldo_fin, 0.5)             AS saldo_mediano,
        SUM(cm.abonos)                                   AS abonos,
        SUM(cm.cargos)                                   AS cargos,
        SUM(cm.abonos) - SUM(cm.cargos)                  AS flujo_neto,
        SUM(CASE WHEN cm.ingreso_pension > 0 THEN 1 ELSE 0 END) AS cuentas_con_pension,
        SUM(CASE WHEN cm.n_interes_sancion > 0 THEN 1 ELSE 0 END) AS cuentas_sobregiradas
    FROM cuenta_mes cm
    JOIN distritos d ON d.district_id = cm.district_id
    GROUP BY GROUPING SETS ((cm.mes, d.region), (cm.mes))
)
SELECT
    *,
    ROUND(cuentas_activas / cuentas_abiertas, 4)                         AS tasa_actividad,
    ROUND(saldo_total / LAG(saldo_total) OVER (PARTITION BY region ORDER BY mes) - 1, 4) AS var_saldo_mensual,
    ROUND(saldo_total / LAG(saldo_total, 12) OVER (PARTITION BY region ORDER BY mes) - 1, 4) AS var_saldo_anual
FROM base;
