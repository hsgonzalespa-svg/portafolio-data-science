# ¿Qué dicen los clientes? Análisis de reseñas con NLP

**Resultado:** en 22,641 reseñas de una tienda online de ropa, un modelo de texto (TF-IDF + regresión logística) detecta a las clientas que no recomiendan el producto con **AUC de 0.95**, frente a 0.77 de una lista de palabras negativas. El análisis de quejas da un resultado no obvio: **la talla se menciona igual en reseñas felices y negativas**. Lo que separa a las insatisfechas es que la prenda **no se parece a la foto** (1 de cada 3 reseñas negativas), **cae mal en el cuerpo** (4 veces más que en las positivas) o tiene **mala calidad** (6 veces más).

![Temas en reseñas negativas vs positivas](reports/figuras/temas_negativas_vs_positivas.png)

## El problema de negocio

Las reseñas son la voz del cliente, pero nadie puede leer 20 mil. Producto y experiencia de cliente necesitan saber qué problemas aparecen, en qué categorías, cuánto pesan, y detectar a tiempo a las clientas insatisfechas.

## Datos

**Women's E-Commerce Clothing Reviews** (Kaggle): 23,486 reseñas reales y anonimizadas de una tienda online de ropa de mujer, con texto, calificación, recomendación, edad y categoría del producto. En inglés. Revisa la licencia en su ficha de Kaggle; los datos no se suben al repositorio.

## Qué hice

1. **Exploración:** calificaciones, % que no recomienda por calificación y por departamento.
2. **Modelo de texto:** TF-IDF con palabras y pares de palabras, regresión logística balanceada, comparada con una regla de 20 palabras negativas. Métricas para clase desbalanceada (PR-AUC).
3. **Umbral según el uso:** elegí el que encuentra al 85% de las clientas insatisfechas.
4. **Interpretación:** las palabras que más empujan a no recomendar y a recomendar.
5. **Diccionario de quejas** (7 temas) comparando reseñas negativas contra positivas, y mapa por departamento.
6. **Modelado de temas con NMF** para descubrir temas y validar el diccionario.
7. **Bandeja de revisión** para las reseñas ambiguas de 3 estrellas.

## Resultados

| Pregunta | Resultado |
| --- | --- |
| ¿Se puede detectar a quien no recomienda por el texto? | Sí: AUC 0.95 y PR-AUC 0.79 (0.77 y 0.46 con la lista de palabras) |
| Con el umbral elegido | Encuentra al 85% de las insatisfechas; 65% de lo marcado es correcto |
| Queja más frecuente en reseñas negativas | “No se parece a la foto”: 34% (19% en positivas) |
| Quejas que más separan negativas de positivas | Mala calidad (6.4 veces), calce poco favorecedor (4.3), problemas al lavar (2.9) |
| ¿Y la talla? | 16% en negativas y 16% en positivas: se comenta, no separa |

![Palabras clave](reports/figuras/palabras_clave.png)

## Recomendaciones

1. **Fotografía y ficha de producto:** fotos con luz natural, en distintas tallas y cuerpos, y descripción de la silueta (holgada, recta, entallada).
2. **Control de calidad** con los proveedores de las clases con más quejas de calidad.
3. **Bandeja semanal** para atención al cliente, ordenada por el modelo.
4. Medir cada cambio con un **A/B test** en páginas de producto (devoluciones y reseñas negativas).

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica las decisiones de método, supuestos, validación, cómo leer los resultados y las limitaciones.

## Cómo correrlo

Descarga “Women's E-Commerce Clothing Reviews” de Kaggle y guarda el CSV en `data/raw/Womens_Clothing_E-Commerce_Reviews.csv`.

```
pip install -r requirements.txt
jupyter notebook notebooks/resenas_nlp.ipynb
```

## Estructura

```
├── data/
│   ├── raw/          # datos descargados (no se suben)
│   └── processed/    # bandeja de revisión
├── docs/documentacion_analisis.md
├── notebooks/resenas_nlp.ipynb
├── reports/
│   ├── resenas_nlp.html
│   └── figuras/
└── requirements.txt
```
