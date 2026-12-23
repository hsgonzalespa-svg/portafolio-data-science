-- KPIs de activos (préstamos).
-- 1) kpi_activos_mes: desembolsos del mes y cartera vigente con su saldo pendiente
--    estimado (monto menos cuotas pagadas; no separa intereses).
-- 2) kpi_calidad_cartera: tasa de préstamos malos por cosecha (año de desembolso)
--    y plazo. El estado del préstamo es el del final de la base, por eso la mora se
--    mide por cosecha y no mes a mes.
CREATE OR REPLACE TEMP VIEW kpi_activos_mes AS
WITH cartera AS (
    SELECT
        cal.mes,
        p.loan_id,
        p.monto,
        p.cuota,
        p.es_malo,
        CASE WHEN date_format(p.fecha_desembolso, 'yyyy-MM') = cal.mes THEN 1 ELSE 0 END AS es_desembolso,
        GREATEST(p.monto - p.cuota * MONTHS_BETWEEN(TRUNC(cal.fin_mes, 'MM'), TRUNC(p.fecha_desembolso, 'MM')), 0) AS saldo_pendiente
    FROM prestamos p
    JOIN calendario cal
      ON cal.fin_mes >= p.fecha_desembolso
     AND TRUNC(cal.fin_mes, 'MM') < ADD_MONTHS(TRUNC(p.fecha_desembolso, 'MM'), p.plazo_meses)
     AND cal.mes <= '${corte}'
)
SELECT
    mes,
    SUM(es_desembolso)                                     AS n_desembolsos,
    SUM(CASE WHEN es_desembolso = 1 THEN monto ELSE 0 END) AS monto_desembolsado,
    COUNT(*)                                               AS prestamos_vigentes,
    SUM(saldo_pendiente)                                   AS saldo_cartera,
    SUM(CASE WHEN es_malo = 1 THEN saldo_pendiente ELSE 0 END) AS saldo_cartera_mala,
    ROUND(SUM(CASE WHEN es_malo = 1 THEN saldo_pendiente ELSE 0 END) / SUM(saldo_pendiente), 4) AS pct_cartera_mala,
    SUM(cuota)                                             AS cuotas_por_cobrar_mes
FROM cartera
GROUP BY mes;

CREATE OR REPLACE TEMP VIEW kpi_calidad_cartera AS
SELECT
    YEAR(fecha_desembolso)          AS cosecha,
    plazo_meses,
    COUNT(*)                        AS prestamos,
    SUM(monto)                      AS monto_desembolsado,
    ROUND(AVG(monto), 0)            AS monto_promedio,
    SUM(es_malo)                    AS prestamos_malos,
    ROUND(AVG(es_malo), 4)          AS tasa_malos,
    SUM(CASE WHEN estado = 'D' THEN 1 ELSE 0 END) AS vigentes_en_mora
FROM prestamos
WHERE fecha_desembolso <= '${fin_corte}'
GROUP BY YEAR(fecha_desembolso), plazo_meses;
