# ¿Qué promoción vende más? A/B test de 3 promociones

**Resultado:** la promoción 1 es la que más vende. Comparando tiendas del mismo mercado, vende unos 9.7 mil más por tienda y semana que la promoción 2 (+20%) y unos 4.9 mil más que la promoción 3 (+9%). Recomiendo lanzar la promoción 1 y descartar la 2.

![Efecto de cada promoción frente a la promoción 1](reports/figuras/efecto_vs_promocion1.png)

## El problema de negocio

Una cadena de comida rápida va a lanzar un producto nuevo y tiene 3 ideas de promoción. Para elegir una, asignó al azar una promoción a cada una de 137 tiendas en 10 mercados y midió las ventas del producto durante 4 semanas.

**Pregunta:** ¿qué promoción conviene lanzar en todas las tiendas?

## Qué hice

1. **Definí el diseño antes de mirar resultados:** hipótesis, métrica principal (ventas semanales por tienda), unidad de aleatorización (la tienda) y nivel de significancia (5%).
2. **Analicé por tienda, no por fila:** el azar se aplicó a 137 tiendas, no a 548 filas tienda-semana. Tratar las filas como independientes habría inflado la significancia.
3. **Revisé que el experimento estuviera sano:** reparto de tiendas entre grupos (sample ratio mismatch) y balance en tamaño de mercado y antigüedad de tienda. Todo correcto.
4. **Calculé el poder del test:** con unas 45 tiendas por grupo, una comparación simple solo detecta diferencias de 21% o más.
5. **Probé si hay diferencias:** ANOVA y Kruskal-Wallis (p < 0.01), luego pruebas t de Welch de a pares con corrección de Bonferroni e intervalos de confianza.
6. **Comparé tiendas del mismo mercado:** una regresión con efectos fijos de mercado quitó el ruido entre mercados, que venden muy distinto, y separó la promoción 1 de la 3.
7. **Lo traduje a dinero** y mostré con una simulación por qué no se debe mirar el test cada día y pararlo antes.

![Ventas por promoción y por semana](reports/figuras/ventas_por_promocion.png)

## Resultados

| Comparación | Diferencia por tienda y semana | Intervalo de confianza 95% |
| --- | --- | --- |
| Promoción 2 vs 1 (mismo mercado) | -9.7 mil | -10.8 a -8.6 mil |
| Promoción 3 vs 1 (mismo mercado) | -4.9 mil | -6.0 a -3.8 mil |

- La promoción 2 es la peor en mercados pequeños, medianos y grandes.
- No hay efecto novedad: las ventas semanales se mantienen estables las 4 semanas.
- Si las 137 tiendas usaran la promoción 1 en vez de la 2 durante 4 semanas, venderían unos 5,300 mil más.

## Recomendación

1. Lanzar la promoción 1.
2. Descartar la promoción 2.
3. Antes de decidir entre la 1 y la 3, sumar el costo de cada promoción, porque la diferencia entre ellas es menor.
4. Si se quiere una promoción distinta por tipo de mercado, diseñar un test nuevo con suficientes tiendas por segmento.

## Limitaciones

- El dataset no trae costo, margen ni ventas de otros productos: mido ventas, no ganancia.
- No se indica la moneda ni el país.
- 4 semanas no muestran el efecto de largo plazo.
- Dentro de cada mercado las tiendas venden casi igual, algo raro en datos reales. Con datos reales los intervalos serían más anchos.

## Datos

**Fast Food Marketing Campaign A/B Test**, dataset público de Kaggle, archivo `WA_Marketing-Campaign.csv`: 548 filas (137 tiendas x 4 semanas) con mercado, tamaño de mercado, antigüedad de la tienda, promoción, semana y ventas en miles. Búscalo en Kaggle por su nombre y guárdalo en `data/`.

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica cada decisión de método y sus alternativas, los supuestos, la validación, cómo leer cada resultado y las limitaciones.

## Cómo correrlo

```
pip install -r requirements.txt
jupyter notebook notebooks/ab_test_promociones.ipynb
```

## Estructura

```
data/                          datos (no se suben al repositorio)
docs/documentacion_analisis.md   decisiones, supuestos, validación y límites
notebooks/ab_test_promociones.ipynb   análisis completo, explicado paso a paso
reports/ab_test_promociones.html   el notebook en versión para leer en el navegador
reports/figuras/               gráficos del README
```

**Herramientas:** Python, pandas, SciPy, statsmodels, matplotlib.
