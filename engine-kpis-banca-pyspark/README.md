# Engine de KPIs y campañas para banca con PySpark y SQL

**Resultado:** construí un engine en PySpark que, con un solo comando, procesa 1 millón de movimientos bancarios reales, valida la calidad de los datos, calcula los KPIs de activos y pasivos con Spark SQL, entrena un modelo de riesgo y arma las listas de clientes de 3 campañas. Corre en 2.5 minutos en una laptop y deja las tablas listas para Power BI o Looker Studio. El diagnóstico encontró que **1.4 millones de coronas al mes en seguros y leasing se pagan a otros bancos**, que el préstamo llega solo a 12-15% de las cuentas de saldo alto y que 75% del dinero sale de las cuentas en efectivo, aunque el cliente tenga tarjeta.

![KPIs de pasivos y activos](reports/figuras/pasivos_y_activos.png)

## El problema de negocio

Un equipo de analítica de productos de un banco entrega cada mes los mismos reportes, revisa cómo van los productos de activo (préstamos, tarjetas) y de pasivo (cuentas, saldos) y arma cruces de clientes para campañas puntuales. Hacerlo a mano cada mes toma tiempo y es fácil equivocarse. Este proyecto responde:

1. ¿Cómo automatizo el entregable mensual para que corra igual cada mes y avise si los datos vienen mal?
2. ¿Cómo van los pasivos (saldos, actividad, flujos) y los activos (cartera, desembolsos, calidad)?
3. ¿Dónde están las oportunidades por producto?
4. ¿A qué clientes llamo en cada campaña, y en qué orden?

## Datos

**Berka Dataset** (PKDD'99 Discovery Challenge): registros reales y anonimizados de un banco checo entre 1993 y 1998. 1,056,320 movimientos, 4,500 cuentas, 5,369 clientes, 682 préstamos, 892 tarjetas, 6,471 órdenes permanentes y datos de 77 distritos. Montos en coronas checas (CZK). Los datos no se suben al repositorio: `src/descargar_datos.py` los descarga.

## Qué hice

1. **Ingesta con esquema explícito** y una capa limpia: traduje los códigos del banco (en checo) a nombres de negocio, decodifiqué sexo y fecha de nacimiento y convertí las fechas.
2. **14 controles de calidad** antes de calcular nada: llaves únicas, integridad entre tablas, nulos, montos y conciliación de saldos. Si un control crítico falla, el engine se detiene.
3. **Reconstruí el saldo diario.** Ordenando por fecha e id solo cuadraba la mitad de los movimientos, porque la base no guarda el orden dentro del día. Reconstruyendo la apertura y el cierre de cada día cuadra el 94%.
4. **KPIs en Spark SQL**, un archivo por paso y parametrizados por el mes de corte: panel cuenta × mes, pasivos por región (con `GROUPING SETS` y `LAG`), cartera y calidad por cosecha, canales, tarjetas, vista 360 de cada cliente y oportunidades por producto.
5. **Modelo de riesgo en Spark MLlib**: regresión logística con el comportamiento de los 6 meses previos a cada préstamo y validación cruzada. Lo uso como filtro de riesgo en las campañas.
6. **Cruces tácticos configurables**: cada campaña se define en `config/engine.yaml` con su filtro, su prioridad, su tope de clientes y su riesgo máximo.
7. **Salidas listas para dashboard**: parquet por corte, csv con nombre fijo para Power BI o Looker Studio, un dashboard HTML y un manifiesto con tiempos, filas y resultado de los controles.

## Resultados

| Pregunta | Resultado (corte diciembre de 1998) |
| --- | --- |
| Pasivos | 197 millones de CZK en cuentas, +16% en 12 meses; 4,424 de 4,500 cuentas activas en el mes |
| Activos | 448 préstamos vigentes y 47 millones de CZK de cartera; 12.6% del saldo vigente está en préstamos malos |
| Calidad por cosecha | 13% a 14% de préstamos malos en las cosechas 1994-1997; a 12 meses, 8% |
| Canales | 75% del dinero sale en efectivo y 1% con tarjeta; tener tarjeta no reduce los retiros en efectivo |
| Fuga a otros bancos | 532 cuentas pagan un seguro y 341 un leasing a otro banco: 1.4 millones de CZK al mes |
| Modelo de riesgo | AUC 0.87 en validación cruzada (682 préstamos, 76 malos) |
| Campañas | Compra de deuda: 11 clientes. Préstamo preaprobado: 500 de 1,016 elegibles. Tarjeta digital: 331 |

![Tenencia de productos por segmento](reports/figuras/penetracion_por_segmento.png)

![Canales](reports/figuras/canales.png)

## Recomendaciones

- **Bancaseguros primero:** es la fuga más grande; un piloto con las 532 cuentas que pagan un seguro fuera.
- **Préstamo preaprobado** a los segmentos de saldo alto, con un grupo de control para medir el efecto real.
- **Tarjeta con meta de uso**, no de emisión: la tarjeta sola no cambia el hábito del efectivo.
- **Compra de deuda** como campaña pequeña y personalizada.
- **Revisar el patrón de enero** (el saldo cae 19% cada enero) antes de fijar metas mensuales.

## Limitaciones

Datos de un banco checo de los 90: se transfiere el método, no los números. El saldo de los préstamos es estimado (monto menos cuotas, sin intereses). El estado de los préstamos es el del final de la base, por eso la mora se mide por cosecha. El modelo tiene solo 76 préstamos malos y es un filtro, no una aprobación de crédito.

## Documentación

- [Documentación del análisis](docs/documentacion_analisis.md): arquitectura, decisiones de método, validación y limitaciones.
- [Notebook con el diagnóstico y la historia](notebooks/diagnostico_oportunidades.ipynb) ([versión HTML](reports/diagnostico_oportunidades.html)).
- [Dashboard HTML](reports/dashboard_kpis.html) y [guía para Power BI y Looker Studio](powerbi/guia_dashboard.md).

## Cómo correrlo

Necesita Python 3.10+ y Java 17 o 21.

```
pip install -r requirements.txt
python src/descargar_datos.py
python -m src.engine.run --corte 1998-12
python src/reportes.py
pytest tests
```

Para otro mes basta cambiar `--corte`. `scripts/correr_corte.sh` corre el mes recién cerrado y trae un ejemplo para programarlo con cron.

## Estructura

```
├── config/engine.yaml            # corte, rutas, umbrales de calidad y campañas
├── sql/                          # pasos del engine en Spark SQL
│   ├── 01_cuenta_mes.sql
│   ├── 02_kpi_pasivos_mes.sql
│   ├── 03_kpi_activos.sql
│   ├── 04_kpi_canales_mes.sql
│   ├── 05_kpi_tarjetas_mes.sql
│   ├── 06_cliente_360.sql
│   └── 07_oportunidades.sql
├── src/
│   ├── engine/                   # ingesta, calidad, consultas, modelo, campañas, exportación, run
│   ├── descargar_datos.py
│   └── reportes.py               # gráficos y dashboard HTML
├── tablas/                       # salidas del último corte para el dashboard (csv y json)
├── reports/
│   ├── dashboard_kpis.html
│   ├── diagnostico_oportunidades.html
│   └── figuras/
├── notebooks/diagnostico_oportunidades.ipynb
├── powerbi/guia_dashboard.md
├── docs/documentacion_analisis.md
├── tests/
├── scripts/correr_corte.sh
└── requirements.txt
```
