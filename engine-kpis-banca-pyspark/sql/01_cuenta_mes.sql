-- Panel cuenta x mes: una fila por cuenta y por mes desde su apertura hasta el corte,
-- aunque ese mes no tenga movimientos. El saldo de fin de mes se arrastra del último
-- movimiento conocido. Es la base de casi todos los KPIs.
CREATE OR REPLACE TEMP VIEW cuenta_mes AS
WITH mov_mes AS (
    SELECT
        account_id,
        mes,
        COUNT(*)                                                                   AS n_movimientos,
        SUM(CASE WHEN tipo = 'abono' AND concepto <> 'interes' THEN monto ELSE 0 END) AS abonos,
        SUM(CASE WHEN tipo = 'cargo' THEN monto ELSE 0 END)                       AS cargos,
        SUM(CASE WHEN concepto = 'pension' THEN monto ELSE 0 END)                 AS ingreso_pension,
        SUM(CASE WHEN canal = 'retiro_efectivo' THEN 1 ELSE 0 END)                AS retiros_efectivo,
        SUM(CASE WHEN canal = 'retiro_efectivo' THEN monto ELSE 0 END)            AS monto_retiros_efectivo,
        SUM(CASE WHEN canal = 'retiro_tarjeta' THEN 1 ELSE 0 END)                 AS retiros_tarjeta,
        SUM(CASE WHEN canal = 'retiro_tarjeta' THEN monto ELSE 0 END)             AS monto_retiros_tarjeta,
        SUM(CASE WHEN canal = 'transferencia_enviada' THEN 1 ELSE 0 END)          AS transferencias_enviadas,
        SUM(CASE WHEN canal = 'transferencia_recibida' THEN 1 ELSE 0 END)         AS transferencias_recibidas,
        SUM(CASE WHEN concepto = 'interes_sancion' THEN 1 ELSE 0 END)             AS n_interes_sancion,
        MIN(saldo)                                                                 AS saldo_min
    FROM movimientos
    WHERE mes <= '${corte}'
    GROUP BY account_id, mes
),
-- Cierre del mes = cierre del último día con movimientos (ver saldo_diario en ingesta.py).
cierre_mes AS (
    SELECT account_id, mes, MAX_BY(saldo_cierre, fecha) AS saldo_cierre_mov
    FROM saldo_diario
    WHERE mes <= '${corte}'
    GROUP BY account_id, mes
),
panel AS (
    SELECT c.account_id, c.district_id, cal.mes, cal.fin_mes
    FROM cuentas c
    JOIN calendario cal
      ON cal.fin_mes >= c.fecha_apertura
     AND cal.mes <= '${corte}'
)
SELECT
    p.account_id,
    p.district_id,
    p.mes,
    p.fin_mes,
    CASE WHEN m.n_movimientos > 0 THEN 1 ELSE 0 END                AS activa,
    COALESCE(m.n_movimientos, 0)                                   AS n_movimientos,
    COALESCE(m.abonos, 0)                                          AS abonos,
    COALESCE(m.cargos, 0)                                          AS cargos,
    COALESCE(m.ingreso_pension, 0)                                 AS ingreso_pension,
    COALESCE(m.retiros_efectivo, 0)                                AS retiros_efectivo,
    COALESCE(m.monto_retiros_efectivo, 0)                          AS monto_retiros_efectivo,
    COALESCE(m.retiros_tarjeta, 0)                                 AS retiros_tarjeta,
    COALESCE(m.monto_retiros_tarjeta, 0)                           AS monto_retiros_tarjeta,
    COALESCE(m.transferencias_enviadas, 0)                         AS transferencias_enviadas,
    COALESCE(m.transferencias_recibidas, 0)                        AS transferencias_recibidas,
    COALESCE(m.n_interes_sancion, 0)                               AS n_interes_sancion,
    COALESCE(
        LAST_VALUE(cm.saldo_cierre_mov, TRUE) OVER (
            PARTITION BY p.account_id ORDER BY p.mes
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        0)                                                         AS saldo_fin,
    m.saldo_min                                                    AS saldo_min_movs
FROM panel p
LEFT JOIN mov_mes m
  ON m.account_id = p.account_id AND m.mes = p.mes
LEFT JOIN cierre_mes cm
  ON cm.account_id = p.account_id AND cm.mes = p.mes;
