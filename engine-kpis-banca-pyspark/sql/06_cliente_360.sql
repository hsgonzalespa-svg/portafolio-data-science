-- Vista 360 de cada cuenta al corte (una fila por cuenta, con su titular): perfil,
-- comportamiento en los últimos ${ventana} meses, productos que tiene con nosotros y
-- pagos que hace a otros bancos con órdenes permanentes.
CREATE OR REPLACE TEMP VIEW cliente_360 AS
WITH ventana AS (
    SELECT
        account_id,
        AVG(saldo_fin)                                      AS saldo_prom,
        MIN(COALESCE(saldo_min_movs, saldo_fin))            AS saldo_min,
        AVG(abonos)                                         AS ingreso_prom_mes,
        CASE WHEN AVG(abonos) > 0 THEN STDDEV_POP(abonos) / AVG(abonos) END AS cv_ingreso,
        AVG(cargos)                                         AS gasto_prom_mes,
        AVG(retiros_efectivo)                               AS retiros_efectivo_mes,
        AVG(monto_retiros_efectivo)                         AS gasto_efectivo_mes,
        AVG(retiros_tarjeta)                                AS retiros_tarjeta_mes,
        AVG(transferencias_enviadas)                        AS transferencias_mes,
        MAX(CASE WHEN ingreso_pension > 0 THEN 1 ELSE 0 END) AS recibe_pension,
        COUNT(*)                                            AS meses_en_ventana
    FROM cuenta_mes
    WHERE mes > date_format(add_months(to_date('${corte}-01'), -${ventana}), 'yyyy-MM')
    GROUP BY account_id
),
sobregiro AS (
    SELECT account_id,
           SUM(CASE WHEN n_interes_sancion > 0 OR saldo_min_movs < 0 THEN 1 ELSE 0 END) AS meses_saldo_negativo_12m
    FROM cuenta_mes
    WHERE mes > date_format(add_months(to_date('${corte}-01'), -12), 'yyyy-MM')
    GROUP BY account_id
),
cierre AS (
    SELECT account_id, saldo_fin AS saldo_al_corte FROM cuenta_mes WHERE mes = '${corte}'
),
titular AS (
    SELECT d.account_id, d.client_id, c.sexo,
           FLOOR(MONTHS_BETWEEN('${fin_corte}', c.fecha_nacimiento) / 12) AS edad
    FROM disposiciones d JOIN clientes c ON c.client_id = d.client_id
    WHERE d.rol = 'titular'
),
usuarios AS (
    SELECT account_id, COUNT(*) AS n_personas FROM disposiciones GROUP BY account_id
),
prestamo AS (
    SELECT account_id,
           MAX(CASE WHEN fecha_desembolso <= '${fin_corte}'
                     AND ADD_MONTHS(fecha_desembolso, plazo_meses) > '${fin_corte}' THEN 1 ELSE 0 END) AS tiene_prestamo,
           MAX(CASE WHEN fecha_desembolso <= '${fin_corte}' THEN 1 ELSE 0 END) AS tuvo_prestamo,
           MAX(CASE WHEN fecha_desembolso <= '${fin_corte}' THEN es_malo ELSE 0 END) AS prestamo_malo
    FROM prestamos GROUP BY account_id
),
tarjeta AS (
    SELECT d.account_id, 1 AS tiene_tarjeta,
           MAX(CASE t.tipo_tarjeta WHEN 'gold' THEN 3 WHEN 'classic' THEN 2 ELSE 1 END) AS nivel_tarjeta
    FROM tarjetas t JOIN disposiciones d ON d.disp_id = t.disp_id
    WHERE t.fecha_emision <= '${fin_corte}'
    GROUP BY d.account_id
),
-- Las órdenes permanentes de 'pago_prestamo' casi siempre pagan nuestro propio préstamo
-- (mismo monto que la cuota). Solo cuentan como deuda en otro banco si la cuenta
-- nunca tuvo préstamo con nosotros.
pagos_fuera AS (
    SELECT o.account_id,
        MAX(CASE WHEN o.concepto = 'pago_prestamo' AND p.account_id IS NULL THEN 1 ELSE 0 END) AS paga_prestamo_otro_banco,
        SUM(CASE WHEN o.concepto = 'pago_prestamo' AND p.account_id IS NULL THEN o.monto ELSE 0 END) AS monto_prestamo_otro_banco,
        MAX(CASE WHEN o.concepto = 'seguro' THEN 1 ELSE 0 END)    AS paga_seguro_otro_banco,
        SUM(CASE WHEN o.concepto = 'seguro' THEN o.monto ELSE 0 END) AS monto_seguro_otro_banco,
        MAX(CASE WHEN o.concepto = 'leasing' THEN 1 ELSE 0 END)   AS paga_leasing_otro_banco,
        SUM(CASE WHEN o.concepto = 'leasing' THEN o.monto ELSE 0 END) AS monto_leasing_otro_banco,
        SUM(CASE WHEN o.concepto = 'pago_hogar' THEN o.monto ELSE 0 END) AS pagos_hogar_mes
    FROM ordenes o
    LEFT JOIN (SELECT DISTINCT account_id FROM prestamos) p ON p.account_id = o.account_id
    GROUP BY o.account_id
),
base AS (
    SELECT
        c.account_id,
        t.client_id,
        t.sexo,
        t.edad,
        d.region,
        d.distrito,
        d.salario_promedio AS salario_promedio_distrito,
        d.desempleo_96 AS desempleo_distrito,
        FLOOR(MONTHS_BETWEEN('${fin_corte}', c.fecha_apertura))  AS antiguedad_meses,
        u.n_personas,
        ROUND(cr.saldo_al_corte, 2)                            AS saldo_al_corte,
        ROUND(v.saldo_prom, 2)                                 AS saldo_prom,
        ROUND(v.saldo_min, 2)                                  AS saldo_min,
        ROUND(v.ingreso_prom_mes, 2)                           AS ingreso_prom_mes,
        ROUND(COALESCE(v.cv_ingreso, 9), 3)                    AS cv_ingreso,
        ROUND(v.gasto_prom_mes, 2)                             AS gasto_prom_mes,
        ROUND(v.retiros_efectivo_mes, 2)                       AS retiros_efectivo_mes,
        ROUND(v.gasto_efectivo_mes, 2)                         AS gasto_efectivo_mes,
        ROUND(v.retiros_tarjeta_mes, 2)                        AS retiros_tarjeta_mes,
        ROUND(v.transferencias_mes, 2)                         AS transferencias_mes,
        v.recibe_pension,
        COALESCE(s.meses_saldo_negativo_12m, 0)                AS meses_saldo_negativo_12m,
        COALESCE(pr.tiene_prestamo, 0)                         AS tiene_prestamo,
        COALESCE(pr.tuvo_prestamo, 0)                          AS tuvo_prestamo,
        COALESCE(pr.prestamo_malo, 0)                          AS prestamo_malo,
        COALESCE(tj.tiene_tarjeta, 0)                          AS tiene_tarjeta,
        CASE tj.nivel_tarjeta WHEN 3 THEN 'gold' WHEN 2 THEN 'classic' WHEN 1 THEN 'junior' END AS tipo_tarjeta,
        COALESCE(pf.paga_prestamo_otro_banco, 0)               AS paga_prestamo_otro_banco,
        COALESCE(pf.monto_prestamo_otro_banco, 0)              AS monto_prestamo_otro_banco,
        COALESCE(pf.paga_seguro_otro_banco, 0)                 AS paga_seguro_otro_banco,
        COALESCE(pf.monto_seguro_otro_banco, 0)                AS monto_seguro_otro_banco,
        COALESCE(pf.paga_leasing_otro_banco, 0)                AS paga_leasing_otro_banco,
        COALESCE(pf.monto_leasing_otro_banco, 0)               AS monto_leasing_otro_banco,
        COALESCE(pf.pagos_hogar_mes, 0)                        AS pagos_hogar_mes
    FROM cuentas c
    JOIN titular t      ON t.account_id = c.account_id
    JOIN distritos d    ON d.district_id = c.district_id
    JOIN ventana v      ON v.account_id = c.account_id
    LEFT JOIN cierre cr ON cr.account_id = c.account_id
    LEFT JOIN usuarios u ON u.account_id = c.account_id
    LEFT JOIN sobregiro s ON s.account_id = c.account_id
    LEFT JOIN prestamo pr ON pr.account_id = c.account_id
    LEFT JOIN tarjeta tj ON tj.account_id = c.account_id
    LEFT JOIN pagos_fuera pf ON pf.account_id = c.account_id
    WHERE c.fecha_apertura <= '${fin_corte}'
)
SELECT
    *,
    ELT(NTILE(5) OVER (ORDER BY saldo_prom), 'Muy bajo', 'Bajo', 'Medio', 'Alto', 'Muy alto') AS segmento_saldo,
    -- Monto referencial: cuota máxima de 30% del ingreso mensual menos pagos fijos, a 36 meses.
    GREATEST(FLOOR((0.30 * ingreso_prom_mes - pagos_hogar_mes) * 36 / 1000) * 1000, 0)    AS monto_ofertable
FROM base;
