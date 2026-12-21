# Clientes en riesgo: segmentación RFM, cohortes y modelo de abandono

**Resultado:** el 20% de los clientes genera el 73% de los ingresos, y solo 1 de cada 5 clientes nuevos vuelve a comprar al mes siguiente. Un modelo de abandono validado fuera de tiempo (AUC 0.75 vs 0.68 de la regla de “días sin comprar”) más una métrica de **valor en riesgo** permiten priorizar a quién contactar. Recomiendo una campaña para los **496 clientes con más valor en riesgo**, con un grupo de control para medir su efecto real.

![Matriz de riesgo y valor](reports/figuras/matriz_riesgo_valor.png)

## Para quién es este proyecto

Un equipo de CRM o Customer Analytics con presupuesto limitado de retención que necesita saber **quién es valioso, quién está por irse y a quién llamar primero**. Incluye lo que se entrega a negocio, no solo el modelo:

- [Dashboard interactivo](reports/dashboard_clientes.html) (HTML) y [guía para armarlo en Power BI](powerbi/guia_dashboard.md)
- [Memo ejecutivo de una página](memo_ejecutivo.md)
- [Guion del video de 3 minutos](guion_video.md)
- [Notebook completo](notebooks/clientes_en_riesgo.ipynb) ([versión HTML](reports/clientes_en_riesgo.html))

## Datos

**Online Retail** (UCI Machine Learning Repository, Chen, 2015, CC BY 4.0): 541,909 líneas de factura de una tienda online del Reino Unido de regalos y artículos para el hogar, de diciembre 2010 a diciembre 2011. Los datos no se suben al repositorio: descárgalos de UCI y corre `src/preparar_datos.py`.

## Qué hice

1. **Limpieza documentada:** clientes sin identificar, cancelaciones, pedidos anulados por una cancelación idéntica (por ejemplo, un pedido de 80 mil unidades anulado el mismo día), códigos que no son productos y precios en cero. Una tabla dice cuánto quita cada regla.
2. **Exploración:** ingresos y clientes por mes, nuevos vs recurrentes, concentración de Pareto y países.
3. **Cohortes mensuales** de retención.
4. **Segmentación RFM** con 8 segmentos y acciones por segmento.
5. **Modelo de abandono** (no compra en 90 días) con fechas de corte: entreno con la foto del 1 de junio de 2011 y pruebo con la del 10 de setiembre (validación fuera de tiempo). Comparo regla simple, regresión logística y gradient boosting con AUC, PR-AUC, curva de ganancia y calibración.
6. **Valor en riesgo** = probabilidad de abandono × valor esperado a 90 días, y matriz de riesgo y valor.
7. **Tamaño óptimo de la campaña** con supuestos explícitos y tabla de sensibilidad.
8. **Entregables para negocio:** tablas para Power BI, dashboard HTML, memo y guion.

## Resultados

| Pregunta | Resultado |
| --- | --- |
| Concentración | 20% de clientes = 73% de ingresos; 1% = 30% |
| Retención de clientes nuevos | 21% vuelve al mes siguiente y se mantiene alrededor de 25% |
| Segmentos | Los Campeones son 26% de los clientes y 69% del ingreso |
| Modelo de abandono (prueba fuera de tiempo) | AUC 0.75 logística · 0.71 gradient boosting · 0.68 regla de recencia |
| Mayor driver | Número de compras: con 1 compra abandona el 62%; con 9 o más, el 4% |
| Campaña | Contactar a 496 clientes (11%): ganancia neta esperada £5,800 con costo de £7,400 |

![Abandono por compras y recencia](reports/figuras/abandono_por_compras_recencia_y_roc.png)

## Decisiones que vale la pena destacar

- **Validación fuera de tiempo**, no al azar: el periodo de prueba incluye la temporada de regalos, que el modelo no vio.
- **Me quedé con la regresión logística** porque predijo mejor que el gradient boosting con pocos miles de clientes y es más estable.
- **No interpreto los coeficientes uno por uno** porque hay multicolinealidad (recencia, antigüedad, monto y frecuencia se mueven juntas); para explicar uso tasas de abandono por grupos.
- **La lista se ordena por valor en riesgo**, no por riesgo: la porción más grande del valor en riesgo está en clientes grandes con riesgo moderado.
- **La campaña se mide con un grupo de control**, como un A/B test.

## Limitaciones

Un solo año de datos y una temporada de regalos muy marcada. Solo cubre clientes registrados. Muchos clientes son comercios mayoristas. Los supuestos de la campaña son ilustrativos y se reemplazan con los de la empresa.

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica cada decisión de método y sus alternativas, los supuestos, la validación, cómo leer cada resultado y las limitaciones.

## Cómo correrlo

```
pip install -r requirements.txt
python src/preparar_datos.py
jupyter notebook notebooks/clientes_en_riesgo.ipynb
```

## Estructura

```
├── data/raw/                     # datos descargados (no se suben)
├── docs/documentacion_analisis.md
├── notebooks/clientes_en_riesgo.ipynb
├── reports/
│   ├── clientes_en_riesgo.html   # notebook para leer en el navegador
│   ├── dashboard_clientes.html   # dashboard interactivo
│   └── figuras/
├── powerbi/
│   ├── guia_dashboard.md
│   └── tablas/                   # tablas para Power BI (fact_ventas.csv no se sube por tamaño)
├── memo_ejecutivo.md
├── guion_video.md
├── src/preparar_datos.py
└── requirements.txt
```
