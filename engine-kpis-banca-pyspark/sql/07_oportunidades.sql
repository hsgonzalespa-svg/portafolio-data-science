-- Diagnóstico de oportunidades por producto.
-- 1) oportunidades_segmento: tenencia de cada producto por segmento de saldo.
-- 2) oportunidades_fuga: pagos mensuales que nuestros clientes hacen a otros bancos
--    por productos que también ofrecemos (préstamo, seguro, leasing).
CREATE OR REPLACE TEMP VIEW oportunidades_segmento AS
SELECT
    segmento_saldo,
    COUNT(*)                                   AS cuentas,
    ROUND(AVG(saldo_prom), 0)                  AS saldo_prom,
    ROUND(AVG(ingreso_prom_mes), 0)            AS ingreso_prom_mes,
    ROUND(AVG(tiene_prestamo), 4)              AS pct_con_prestamo,
    ROUND(AVG(tiene_tarjeta), 4)               AS pct_con_tarjeta,
    ROUND(AVG(paga_seguro_otro_banco), 4)      AS pct_seguro_otro_banco,
    ROUND(AVG(paga_leasing_otro_banco), 4)     AS pct_leasing_otro_banco,
    ROUND(AVG(CASE WHEN meses_saldo_negativo_12m > 0 THEN 1 ELSE 0 END), 4) AS pct_con_sobregiro,
    ROUND(AVG(retiros_efectivo_mes), 2)        AS retiros_efectivo_mes,
    SUM(CASE WHEN tiene_prestamo = 0 AND meses_saldo_negativo_12m = 0 THEN 1 ELSE 0 END) AS sin_prestamo_y_sin_sobregiro
FROM cliente_360
GROUP BY segmento_saldo;

CREATE OR REPLACE TEMP VIEW oportunidades_fuga AS
SELECT 'prestamo' AS producto, SUM(paga_prestamo_otro_banco) AS cuentas,
       ROUND(SUM(monto_prestamo_otro_banco), 0) AS pago_mensual_total,
       ROUND(SUM(monto_prestamo_otro_banco) / NULLIF(SUM(paga_prestamo_otro_banco), 0), 0) AS pago_mensual_promedio
FROM cliente_360
UNION ALL
SELECT 'seguro', SUM(paga_seguro_otro_banco), ROUND(SUM(monto_seguro_otro_banco), 0),
       ROUND(SUM(monto_seguro_otro_banco) / NULLIF(SUM(paga_seguro_otro_banco), 0), 0)
FROM cliente_360
UNION ALL
SELECT 'leasing', SUM(paga_leasing_otro_banco), ROUND(SUM(monto_leasing_otro_banco), 0),
       ROUND(SUM(monto_leasing_otro_banco) / NULLIF(SUM(paga_leasing_otro_banco), 0), 0)
FROM cliente_360;
