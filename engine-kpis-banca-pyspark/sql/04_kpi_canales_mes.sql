-- Uso de canales: cuántos cargos se hacen en efectivo, con tarjeta o por transferencia,
-- y qué parte del total representa cada uno en el mes.
CREATE OR REPLACE TEMP VIEW kpi_canales_mes AS
WITH base AS (
    SELECT mes, canal, COUNT(*) AS n_operaciones, SUM(monto) AS monto
    FROM movimientos
    WHERE tipo = 'cargo' AND canal <> 'interno' AND mes <= '${corte}'
    GROUP BY mes, canal
)
SELECT
    mes,
    canal,
    n_operaciones,
    monto,
    ROUND(n_operaciones / SUM(n_operaciones) OVER (PARTITION BY mes), 4) AS participacion_operaciones,
    ROUND(monto / SUM(monto) OVER (PARTITION BY mes), 4)                 AS participacion_monto
FROM base;
