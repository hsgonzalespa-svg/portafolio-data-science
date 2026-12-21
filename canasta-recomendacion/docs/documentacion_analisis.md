# Documentación del análisis: canasta y recomendador

## 1. Objetivo

Encontrar qué productos se compran juntos más de lo que explica el azar (para packs, ubicación y “frecuentemente comprados juntos”) y construir un recomendador personalizado que le gane a recomendar lo más vendido, evaluado con compras futuras.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Online Retail, UCI Machine Learning Repository (Chen, 2015), licencia CC BY 4.0 |
| Periodo y grano | Líneas de factura, 1 de diciembre de 2010 a 9 de diciembre de 2011 |
| Después de limpiar | 391,030 líneas, 18,162 compras, 4,321 clientes, 3,644 productos |
| Limpieza | Sin cliente, cancelaciones, líneas anuladas por una cancelación idéntica, códigos que no son productos, cantidades o precios no positivos (misma limpieza que el proyecto de clientes en riesgo) |
| Particularidad | Muchos clientes son comercios: las compras son grandes (mediana de 15 productos distintos) |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Pares de productos (reglas 1 a 1) | Apriori o FP-Growth con conjuntos de 3 o más | Los pares cubren el uso de negocio (packs de 2, “comprados juntos”) y se calculan exactos con una multiplicación de matrices |
| Productos en al menos 50 compras | Todos los productos | Con pocas compras el lift es inestable y llena la lista de casualidades |
| Al menos 30 compras juntas por par | Umbral de soporte en % | Un mínimo absoluto es más fácil de explicar y asegura peso de negocio |
| Prueba hipergeométrica + Bonferroni (p < 0.01) | Solo umbral de lift | Con 1.6 millones de pares, muchos tienen lift alto por azar |
| Variantes por similitud de descripciones (Jaccard ≥ 0.5, sin colores) | Categorías de producto (no existen en el dataset), modelos de texto | Simple y transparente; su error se revisa con ejemplos |
| Filtrado colaborativo ítem a ítem con coseno | Usuario a usuario, factorización de matrices (ALS), modelos secuenciales | Baseline fuerte, rápido, explicable (“porque compraste X”) y fácil de poner en producción |
| Compras como 0/1 | Cantidades | Los comercios compran cantidades muy distintas; con cantidades, unos pocos clientes grandes dominarían la similitud |
| Partición en el tiempo (hasta setiembre / octubre a diciembre) | Ocultar compras al azar | Es como se usa en la realidad: recomendar con el pasado lo que se compra después |
| Recomendar solo productos que el cliente no compró | Incluir recompras | El objetivo es descubrimiento; la recompra se trata con otra lógica (reposición) |

## 4. Supuestos

- Comprar 2 productos juntos indica que se complementan o se usan en la misma ocasión, no que uno cause la compra del otro.
- Los gustos de los clientes de octubre a diciembre se parecen a los de antes (no siempre cierto: es temporada navideña).
- Un acierto offline (el cliente compró el producto sin ver la recomendación) es una señal de relevancia, no una medida del impacto en ventas.

## 5. Validación

| Medida | Resultado | Cómo leerlo |
| --- | --- | --- |
| Pares significativos | 12,872 de 24,108 con 30 o más compras juntas | Patrones que sobreviven a la corrección por comparaciones múltiples |
| Acierto @10 | 40% vs 29% (lo más vendido) | % de clientes que compró al menos 1 de los 10 recomendados |
| Recall @10 | 4.5% vs 1.9% | % de los productos nuevos comprados que estaban en la lista |
| Cobertura | 33% vs 3% | Qué parte del catálogo llega a recomendarse |
| Revisión manual | Ejemplos de reglas y de un cliente | Las reglas automáticas se validan mirando casos |

## 6. Cómo leer los resultados

- **Lift 10:** quien compra A compra B 10 veces más que el cliente promedio. No dice qué tan frecuente es: mírelo junto al soporte.
- **Confianza A→B 0.6:** el 60% de las compras con A también tienen B.
- **Gráfico soporte vs lift:** arriba a la derecha, patrones frecuentes y fuertes (promociones masivas); arriba a la izquierda, fuertes pero de nicho (recomendaciones personalizadas).
- **Tabla de comprados juntos:** para cada producto top, sus 3 compañeros de venta cruzada con más lift.
- **Métricas del recomendador:** los valores absolutos son bajos porque se miden sobre compras hechas sin ver la recomendación; lo que importa es la comparación con los baselines.

## 7. Limitaciones y riesgos

- La separación de variantes es aproximada: capta cambios de color, pero no siempre de diseño. Con categorías reales se vuelve exacta.
- Patrones de comerciantes, no de consumidores finales.
- Periodo de prueba en temporada navideña, con productos de temporada que el modelo casi no vio.
- Clientes nuevos sin historia: no reciben recomendaciones personalizadas (arranque en frío); se usaría lo más vendido o las reglas de canasta.
- Riesgo de burbuja: recomendar solo lo parecido a lo comprado; se mitiga mezclando con novedades.

## 8. Próximos pasos

1. A/B test del bloque “frecuentemente comprados juntos” midiendo tasa de agregar al carrito y ticket promedio.
2. Agregar categorías y precio para recomendar complementos, no solo variantes.
3. Probar factorización de matrices (ALS implícito) y comparar con la misma evaluación.
4. Reglas de 3 productos (FP-Growth) para packs más grandes.

## 9. Reproducibilidad

- Sin aleatoriedad: los resultados son exactos y se repiten igual en cada corrida.
- Python 3.11 o superior, versiones en `requirements.txt`.
- El notebook corre en 1 a 2 minutos en una laptop.
