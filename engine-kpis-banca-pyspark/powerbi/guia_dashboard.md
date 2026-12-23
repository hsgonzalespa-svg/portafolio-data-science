# Guía para armar el dashboard en Power BI o Looker Studio

El engine deja en `tablas/` un csv por tabla, siempre con el mismo nombre y las mismas columnas. Así el dashboard se conecta una vez y cada mes solo se actualiza.

## Tablas y para qué sirve cada una

| Tabla | Grano | Uso en el dashboard |
| --- | --- | --- |
| `kpi_pasivos_mes` | mes × región (más una fila "Total") | Saldo en cuentas, flujo neto, cuentas activas, variación mensual y anual |
| `kpi_activos_mes` | mes | Desembolsos, cartera vigente, % de cartera en préstamos malos |
| `kpi_calidad_cartera` | cosecha × plazo | Tasa de préstamos malos por año de desembolso |
| `kpi_canales_mes` | mes × canal | Participación de efectivo, transferencia y tarjeta |
| `kpi_tarjetas_mes` | mes × tipo de tarjeta | Stock de tarjetas y penetración |
| `oportunidades_segmento` | segmento de saldo | Tenencia de productos por segmento |
| `oportunidades_fuga` | producto | Pagos mensuales a otros bancos |
| `cliente_360` | cuenta | Detalle por cliente y filtros (región, segmento, riesgo) |
| `campana_*` | cuenta | Listas para el equipo comercial |
| `resumen_campanas` | campaña | Embudo: elegibles, excluidos por riesgo, en lista |

## Modelo en Power BI

1. **Obtener datos > Carpeta** y apuntar a `tablas/`. Combinar no hace falta: cargar cada csv como tabla.
2. Crear una tabla calendario y relacionarla por `mes` con `kpi_pasivos_mes`, `kpi_activos_mes`, `kpi_canales_mes` y `kpi_tarjetas_mes` (relación de uno a muchos).
3. En `kpi_pasivos_mes`, filtrar `region <> "Total"` en los visuales por región y usar la fila "Total" en las tarjetas de resumen.

Medidas sugeridas (DAX):

```DAX
Saldo en cuentas = SUM(kpi_pasivos_mes[saldo_total])
Saldo mes anterior = CALCULATE([Saldo en cuentas], DATEADD(Calendario[Fecha], -1, MONTH))
Variación mensual = DIVIDE([Saldo en cuentas] - [Saldo mes anterior], [Saldo mes anterior])
% cartera mala = DIVIDE(SUM(kpi_activos_mes[saldo_cartera_mala]), SUM(kpi_activos_mes[saldo_cartera]))
% efectivo = DIVIDE(
    CALCULATE(SUM(kpi_canales_mes[monto]), kpi_canales_mes[canal] = "retiro_efectivo"),
    SUM(kpi_canales_mes[monto]))
```

## Páginas sugeridas

1. **Resumen del mes:** 6 tarjetas (saldo, cuentas activas, cartera, % cartera mala, penetración de tarjeta, % efectivo) y dos líneas de tendencia: pasivos y activos, cada una en su propio gráfico.
2. **Pasivos:** saldo por región y mes, variación anual, cuentas con pensión.
3. **Activos:** desembolsos, cartera y tasa de malos por cosecha y plazo.
4. **Canales:** participación por canal en el tiempo.
5. **Oportunidades y campañas:** tenencia por segmento, fuga a otros bancos, embudo de campañas y tabla de clientes con filtro por campaña.

## Looker Studio

Subir los csv a Google Sheets o BigQuery (una tabla por archivo) y crear una fuente de datos por tabla. Las mismas medidas se arman como campos calculados, por ejemplo `SUM(saldo_cartera_mala) / SUM(saldo_cartera)`.

El archivo `reports/dashboard_kpis.html` es una versión estática del resumen, generada por `src/reportes.py`.
