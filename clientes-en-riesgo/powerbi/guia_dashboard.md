# Guía para armar el dashboard en Power BI

El notebook deja 4 tablas en `powerbi/tablas/`. Con esta guía armas el dashboard en unas 2 a 3 horas. Al terminar, guarda el archivo como `powerbi/clientes_en_riesgo.pbix` y toma capturas de cada página para el README.

## 1. Cargar las tablas

Inicio > Obtener datos > Texto/CSV, una por una:

| Tabla | Qué tiene | Filas |
| --- | --- | --- |
| `fact_ventas.csv` | Una fila por línea de factura limpia | ~391 mil |
| `dim_clientes.csv` | Una fila por cliente: RFM, segmento, riesgo, valor y prioridad | ~4.3 mil |
| `cohortes.csv` | Retención por cohorte y mes | ~140 |
| `lista_campana.csv` | Clientes recomendados para la campaña, en orden | ~500 |

En Power Query revisa los tipos: `fecha` como Fecha, `CustomerID` como número entero, montos como decimal.

## 2. Modelo de datos

- Relación `fact_ventas[CustomerID]` (muchos) → `dim_clientes[CustomerID]` (uno).
- Crea una tabla calendario: Modelado > Nueva tabla:

```
Calendario = CALENDAR(DATE(2010,12,1), DATE(2011,12,31))
```

  Agrega columnas `Mes = FORMAT([Date], "YYYY-MM")` y relaciónala con `fact_ventas[fecha]`. Márcala como tabla de fechas.

## 3. Medidas DAX

```
Ingresos = SUM(fact_ventas[monto])
Clientes activos = DISTINCTCOUNT(fact_ventas[CustomerID])
Facturas = DISTINCTCOUNT(fact_ventas[InvoiceNo])
Ticket promedio = DIVIDE([Ingresos], [Facturas])
Valor en riesgo = SUM(dim_clientes[valor_en_riesgo])
Clientes en alto riesgo = CALCULATE(COUNTROWS(dim_clientes), dim_clientes[prob_abandono] >= 0.5)
% ingresos top 20% =
VAR tope = PERCENTILEX.INC(VALUES(dim_clientes[CustomerID]), CALCULATE([Ingresos]), 0.8)
RETURN DIVIDE(
    SUMX(FILTER(VALUES(dim_clientes[CustomerID]), CALCULATE([Ingresos]) >= tope), CALCULATE([Ingresos])),
    [Ingresos])
Ingresos mes anterior = CALCULATE([Ingresos], DATEADD(Calendario[Date], -1, MONTH))
Variación mensual % = DIVIDE([Ingresos] - [Ingresos mes anterior], [Ingresos mes anterior])
```

## 4. Páginas

**Página 1: Resumen del negocio**
- Tarjetas: Ingresos, Clientes activos, Ticket promedio, % ingresos top 20%.
- Columnas: Ingresos por Mes. Línea: Clientes activos por Mes.
- Mapa o barras: Ingresos por país (Country).
- Segmentador: país.

**Página 2: Segmentos RFM**
- Barras agrupadas: % de clientes y % de ingresos por segmento.
- Tabla: segmento, clientes, ingresos, recencia mediana, compras promedio.
- Texto con la acción sugerida por segmento (cópiala del notebook).

**Página 3: Retención por cohorte**
- Matriz: filas `cohorte`, columnas `mes_n`, valores `retencion` (formato %). Formato condicional > Escala de colores en azul.
- Tarjeta: retención promedio del mes 1.

**Página 4: Clientes en riesgo**
- Dispersión: eje X `valor_90d` (escala logarítmica), eje Y `prob_abandono`, leyenda `prioridad`.
- Tarjetas: Valor en riesgo, Clientes en alto riesgo.
- Tabla de `lista_campana`: cliente, riesgo, valor a 90 días, valor en riesgo, segmento. Ordenada por valor en riesgo.
- Segmentadores: segmento y prioridad.

## 5. Consejos de diseño

- Una idea por página, con un título que diga la conclusión (por ejemplo, “El 20% de clientes genera 73% de los ingresos”), no solo el tema.
- Máximo 2 o 3 colores; el rojo solo para riesgo.
- Deja en cada página un texto corto con “qué hacer”: es lo que hace que un dashboard se use.
