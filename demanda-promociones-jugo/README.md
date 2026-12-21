# Demanda y promociones en jugo de naranja: elasticidades, pronóstico y escenarios

**Resultado:** la demanda de jugo de naranja es muy sensible al precio y a la promoción. En las 4 marcas grandes de 64 oz, bajar el precio 10% sube las unidades entre 33% y 49%, y a igual precio, el aviso en folleto más que duplica las ventas de Tropicana 64, Minute Maid 64 y Dominick's 64. Las marcas se roban ventas entre sí, sobre todo a la marca propia de la cadena. Un modelo de gradient boosting que usa el plan comercial pronostica la demanda a 4 semanas con **30% menos error** (WAPE 45% vs 65%) que el mejor método simple.

![Elasticidades y efecto de la promoción](reports/figuras/elasticidades_y_promocion.png)

## El problema de negocio

Un equipo de Revenue Growth Management o Trade Marketing decide cada mes precios y promociones por marca, y el equipo de demanda necesita saber cuánto mandar a cada tienda. Este proyecto responde:

1. ¿Cuánto cambian las ventas cuando cambia el precio o hay promoción? (**elasticidades**)
2. ¿Qué marcas se quitan ventas entre sí? (**canibalización**)
3. ¿Todas las tiendas responden igual? (**micro-marketing**)
4. ¿Cuánto voy a vender en 4 semanas por tienda y marca? (**pronóstico**)
5. ¿Qué promoción deja más margen para la categoría? (**simulador de escenarios**)

## Datos

Ventas semanales de jugo de naranja refrigerado de **Dominick's Finer Foods** (Chicago): 83 tiendas, 11 marcas, 121 semanas, 106 mil filas, con el precio de todas las marcas, cupones, avisos en folleto y demografía de cada zona. Fuente: Kilts Center for Marketing, Chicago Booth, distribuido en el paquete de R `bayesm` (Montgomery, 1997, *Marketing Science*). Los datos no se suben al repositorio: `src/descargar_datos.py` los descarga.

## Qué hice

1. **Exploración:** participación por marca, frecuencia de promociones y relación precio-unidades.
2. **Modelo de demanda log-log por marca** con elasticidad propia, elasticidades cruzadas, efecto de cupón y de aviso, tendencia, estacionalidad y efecto fijo de tienda; errores agrupados por tienda.
3. **Matriz de elasticidades cruzadas** entre las 4 marcas grandes de 64 oz.
4. **Elasticidad por tienda** (83 regresiones) y una segunda etapa que la explica con la demografía de la zona.
5. **Pronóstico a 4 semanas** con `HistGradientBoostingRegressor`: rezagos de 4 semanas o más, precio y promoción planeados, profundidad del descuento y presión promocional de la competencia. Validación en el tiempo (entreno semanas 40-120, pruebo 121-160), comparación con 3 baselines, corrección de smearing, análisis de error, rangos por cuantiles e importancia por permutación.
6. **Simulador de escenarios** de promoción para Tropicana 64: unidades, ingresos y margen, restando la canibalización por precio en Minute Maid y Dominick's.

## Resultados

| Pregunta | Resultado |
| --- | --- |
| Elasticidad precio propia | Entre −2.7 y −4.0 en las marcas de 64 oz; −0.9 en Dominick's 128 oz |
| Aviso en folleto (con cupón), a igual precio | +49% a +204% de unidades según la marca |
| Cupón solo, a igual precio | Entre −4% y +16%: casi no mueve la venta |
| Canibalización | Si Tropicana 64 baja su precio 1%, Dominick's 64 pierde 1.4% de unidades |
| Micro-marketing | Las zonas con más hogares grandes y más adultos mayores son más sensibles al precio |
| Pronóstico a 4 semanas | WAPE 45% vs 65% del mejor baseline. Sesgo de −19%, concentrado en el 1% de semanas con promociones gigantes |

![Real vs pronóstico](reports/figuras/pronostico_real_vs_predicho.png)

## Recomendaciones

- Evaluar cada promoción por el **margen de la categoría**, no de la marca: bajar 10% el precio de Tropicana sin aviso le resta margen a la categoría.
- Priorizar el **aviso en folleto** en las marcas que más responden, y probar con un piloto avisos con rebajas menores.
- Probar **zonas de precio** con una prueba controlada en algunas tiendas.
- En el pronóstico, sumar el **juicio comercial** en las promociones grandes, **recalibrar los rangos** antes de usarlos para stock de seguridad y **monitorear el error** cada semana (ver el proyecto de monitoreo con EWMA y CUSUM).

## Limitaciones

Datos de los años 90 y de una sola cadena: se transfiere el método, no los números. Las elasticidades vienen de datos observacionales. La columna de margen no está bien documentada y la uso solo como referencia. No modelé el efecto despensa (la caída de ventas después de una promoción).

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica cada decisión de método y sus alternativas, los supuestos, la validación, cómo leer cada resultado y las limitaciones.

## Cómo correrlo

```
pip install -r requirements.txt
python src/descargar_datos.py
jupyter notebook notebooks/demanda_promociones_jugo.ipynb
```

El notebook guarda los pronósticos fuera de muestra en `data/processed/`, que usa el proyecto de monitoreo.

## Estructura

```
├── data/
│   ├── raw/          # datos descargados (no se suben)
│   └── processed/    # pronósticos fuera de muestra
├── docs/documentacion_analisis.md
├── notebooks/demanda_promociones_jugo.ipynb
├── reports/
│   ├── demanda_promociones_jugo.html   # el notebook para leer en el navegador
│   └── figuras/
├── src/descargar_datos.py
└── requirements.txt
```
