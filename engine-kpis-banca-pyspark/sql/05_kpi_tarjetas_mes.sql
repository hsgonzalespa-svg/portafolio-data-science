-- Tarjetas: stock por tipo al cierre de cada mes y penetración sobre las cuentas abiertas.
CREATE OR REPLACE TEMP VIEW kpi_tarjetas_mes AS
WITH tarjeta_cuenta AS (
    SELECT t.card_id, t.tipo_tarjeta, t.fecha_emision, d.account_id
    FROM tarjetas t
    JOIN disposiciones d ON d.disp_id = t.disp_id
),
stock AS (
    SELECT cal.mes, tc.tipo_tarjeta, COUNT(*) AS tarjetas, COUNT(DISTINCT tc.account_id) AS cuentas_con_tarjeta
    FROM calendario cal
    JOIN tarjeta_cuenta tc ON tc.fecha_emision <= cal.fin_mes
    WHERE cal.mes <= '${corte}'
    GROUP BY GROUPING SETS ((cal.mes, tc.tipo_tarjeta), (cal.mes))
),
cuentas_mes AS (
    SELECT mes, COUNT(*) AS cuentas_abiertas, SUM(retiros_tarjeta) AS retiros_tarjeta,
           SUM(monto_retiros_tarjeta) AS monto_retiros_tarjeta
    FROM cuenta_mes GROUP BY mes
)
SELECT
    s.mes,
    COALESCE(s.tipo_tarjeta, 'total') AS tipo_tarjeta,
    s.tarjetas,
    s.cuentas_con_tarjeta,
    c.cuentas_abiertas,
    ROUND(s.cuentas_con_tarjeta / c.cuentas_abiertas, 4) AS penetracion,
    CASE WHEN s.tipo_tarjeta IS NULL THEN c.retiros_tarjeta END       AS retiros_tarjeta,
    CASE WHEN s.tipo_tarjeta IS NULL THEN c.monto_retiros_tarjeta END AS monto_retiros_tarjeta
FROM stock s
JOIN cuentas_mes c ON c.mes = s.mes;
