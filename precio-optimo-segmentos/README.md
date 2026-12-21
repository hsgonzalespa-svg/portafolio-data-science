# Precio óptimo, rebajas y segmentos de precio: modelo de elección en margarina

**Resultado:** las rebajas profundas de la marca líder destruyen margen. Con un **piso de US$ 0.45** a sus rebajas (hoy llegan a US$ 0.19 sobre un precio regular de US$ 0.62), el margen de Parkay sube **63%** a cambio de 5 puntos de participación, y el resultado se sostiene con márgenes de 30% a 50% y en 30 réplicas de bootstrap (+58% a +73%). Un modelo de elección con **5 segmentos de hogares** predice la marca comprada en 58% de los casos (vs 47% del logit simple) y muestra que conviene **dirigir la rebaja** a los 2 segmentos sensibles en vez de dársela a todos.

![Piso a las rebajas: margen y participación](reports/figuras/piso_rebajas.png)

## El problema de negocio

El equipo de Revenue Growth Management de una marca líder de consumo masivo decide precio de lista, profundidad de las rebajas, escalera de precios entre presentaciones y a quién dirigir los descuentos. Este proyecto responde:

1. ¿Quiénes son sensibles al precio y cuánto pagarían por cada marca? (**segmentos y disposición a pagar**)
2. ¿Pagan las rebajas profundas? (**simulación de un piso de precio**)
3. ¿Cuál es el precio óptimo de la barra y del pote? (**optimización del margen y escalera de precios**)
4. ¿Conviene una rebaja dirigida? (**precio por segmento y cupón dirigido**)
5. ¿Qué pasa si la competencia reacciona? (**simulador de escenarios**)

## Datos

Panel público **Margarine** del paquete de R `bayesm` (Allenby y Rossi, 1991, *Marketing Science*): 4,470 compras de 516 hogares de EE.UU., con la marca elegida, **el precio de las 10 marcas en cada compra** (6 en barra y 4 en pote) y la demografía de cada hogar. Los datos no se suben al repositorio: `src/descargar_datos.py` los descarga.

## Qué hice

1. **Exploración:** participación, precio regular, frecuencia de rebajas, lealtad de los hogares y escalera de precios actual.
2. **Logit multinomial** programado desde cero (verosimilitud y gradiente con NumPy, optimización con SciPy): sensibilidad al precio y disposición a pagar por marca.
3. **Logit de clases latentes** con el algoritmo EM para encontrar segmentos de sensibilidad al precio. Elegí 5 segmentos con el log loss en validación (partición 70/15/15 dentro de cada hogar) y evalué una sola vez en prueba.
4. **Elasticidades propias y cruzadas** desde el modelo de segmentos.
5. **Simulación de políticas de precio** sobre las 4,470 compras reales: piso a las rebajas, precio fijo óptimo (L-BFGS-B) para barra y pote juntos, sensibilidad al costo y **bootstrap** por hogares.
6. **Precio por segmento y cupón dirigido**, y un **simulador de escenarios** con reacción de la marca propia.

## Resultados

| Pregunta | Resultado |
| --- | --- |
| Segmentos | 5: cazadores de precio (20%), leales a Parkay barra (48%), untable en pote (15%), Parkay pote (8%) y premium poco sensibles (10%). El más sensible al precio lo es 3 veces más que el menos sensible |
| Predicción en prueba | Acierta la marca en 58% de las compras (logit simple 47%, marca líder 38%); log loss 1.22 vs 1.69 |
| Disposición a pagar | Los leales pagarían US$ 0.66 más por Parkay barra que por la genérica; los cazadores, US$ 0.17 |
| Elasticidades | Parkay barra −2.5, la más baja de las marcas nacionales; si sube 1%, Blue Bonnet gana 2.6% |
| Piso de US$ 0.45 a las rebajas | +63% de margen, −5 puntos de participación (bootstrap: +58% a +73%) |
| Precio óptimo fijo | Barra US$ 0.62 (ya es el regular); pote de US$ 1.09 a US$ 1.03 |
| Cupón dirigido | US$ 0.09 solo a 2 segmentos: +2% de margen y +3 puntos de participación; la misma rebaja para todos resta 10% |
| Si la marca propia baja 10% | Parkay pierde 3% a 4% de margen; el piso sigue en +57% vs hoy |

![Probabilidad de elegir cada marca por segmento](reports/figuras/segmentos_marcas.png)

## Recomendaciones

- Poner un **piso de US$ 0.45 a 0.50** a las rebajas de Parkay barra y probarlo primero en un grupo de tiendas con control.
- **Mantener la barra en US$ 0.62** y **probar el pote cerca de US$ 1.03** con un piloto.
- Pasar de rebajas generales a **cupones dirigidos** a los segmentos sensibles, identificados por su historial de compra.
- **Vigilar a Blue Bonnet y a la marca propia**, que son las que más ganan cuando Parkay sube el precio.

## Limitaciones

El dataset no trae costos: supongo un margen bruto de 40% y pruebo 30% y 50%. El modelo es de elección entre marcas: no ve si una rebaja hace crecer la categoría ni el efecto despensa. No hay datos de exhibiciones ni avisos. Supongo que la marca paga todo el descuento. Datos de EE.UU. de inicios de los 90: se transfiere el método, no los números.

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica cada decisión de método y sus alternativas, los supuestos, la validación y cómo leer cada resultado. Las [preguntas de entrevista](preguntas_entrevista.md) resumen cómo defender el proyecto.

## Cómo correrlo

```
pip install -r requirements.txt
python src/descargar_datos.py
jupyter notebook notebooks/precio_optimo_segmentos.ipynb
```

El notebook completo tarda unos 8 minutos (la elección del número de segmentos y el bootstrap son lo más lento).

## Estructura

```
├── data/
│   ├── raw/          # datos descargados (no se suben)
│   └── processed/    # segmento de cada hogar y matriz de elasticidades
├── docs/documentacion_analisis.md
├── notebooks/precio_optimo_segmentos.ipynb
├── reports/
│   ├── precio_optimo_segmentos.html   # el notebook para leer en el navegador
│   └── figuras/
├── src/descargar_datos.py
├── preguntas_entrevista.md
└── requirements.txt
```
