# Documentación del análisis: reseñas con NLP

## 1. Objetivo

Entender por qué las clientas no recomiendan un producto, en qué categorías pasa más, y detectar automáticamente las reseñas de clientas insatisfechas para que atención al cliente actúe.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Women's E-Commerce Clothing Reviews, publicado en Kaggle; reseñas reales con el nombre de la tienda reemplazado por “retailer” |
| Tamaño | 23,486 reseñas; 22,641 con texto (845 sin texto se excluyen) |
| Idioma | Inglés |
| Objetivo del modelo | `no_recomienda` = 1 − `Recommended IND` (18.1% de las reseñas) |
| Sin fecha | No se puede ordenar en el tiempo ni ver tendencias |
| Texto usado | Título + texto de la reseña para el modelo; solo el texto para el diccionario y NMF |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Predecir la recomendación, no la calificación | Calificación 1 a 5, sentimiento | Es la decisión que importa (recomendar o no) y es binaria |
| TF-IDF con palabras y pares de palabras | Solo palabras, embeddings, transformers (BERT) | Rápido, sin GPU, interpretable; los pares capturan “wanted love” y “runs small” |
| `min_df=5`, `max_df=0.9`, sin palabras vacías | Vocabulario completo | Quita ruido (errores de tipeo) y palabras sin información |
| Regresión logística con pesos balanceados | Naive Bayes, gradient boosting, SVM | Muy buena con texto disperso y sus coeficientes se leen como “palabras que empujan” |
| Partición estratificada al azar 75/25, semilla 42 | Partición en el tiempo | El dataset no tiene fecha |
| AUC y PR-AUC como métricas principales | Exactitud | Con 18% de clase positiva, la exactitud engaña |
| Umbral para 85% de recall | 0.5 por defecto | El uso (bandeja de atención) prioriza no perder insatisfechas |
| Diccionario de expresiones de queja | Solo palabras temáticas (“size”, “fabric”) | Las palabras temáticas aparecen igual en elogios; las expresiones de queja (“runs small”, “too big”) son más específicas |
| Comparar negativas (1-2) vs positivas (4-5) | Mirar solo las negativas | Sin comparación, un tema frecuente en todas las reseñas parece una queja |
| NMF con 8 temas sobre las negativas | LDA, clustering de embeddings | NMF funciona bien con TF-IDF y da temas más limpios en textos cortos |

## 4. Supuestos

- La recomendación declarada refleja la satisfacción real.
- Una expresión del diccionario indica el tema aunque no siempre en tono de queja; la comparación negativas vs positivas corrige en parte esto.
- Las reseñas representan a quienes escriben, no a todos los clientes (sesgo de autoselección).

## 5. Validación

| Medida | Resultado | Cómo leerlo |
| --- | --- | --- |
| AUC modelo / regla | 0.95 / 0.77 | El modelo ordena mucho mejor que una lista de palabras |
| PR-AUC modelo / regla / azar | 0.79 / 0.46 / 0.18 | Métrica principal para clase minoritaria |
| Umbral 0.44 | Recall 85%, precisión 65% | Se marca 24% de las reseñas para revisar |
| AUC en reseñas de 3 estrellas | 0.70 | El grupo más difícil: útil para ordenar, no para decidir solo |
| Revisión manual | Coeficientes y ejemplos de reseñas marcadas | Las palabras tienen sentido de negocio; los ejemplos marcados son quejas claras |

## 6. Cómo leer los resultados

- **Coeficientes del modelo:** cuanto más alto, más empuja la palabra a “no recomienda”. Son asociaciones, no causas.
- **Tabla de temas:** % de reseñas que mencionan cada queja en negativas, neutrales y positivas, y el cociente negativas/positivas. Cociente cercano a 1 = tema de conversación; cociente alto = motivo de insatisfacción.
- **Mapa por departamento:** % de las reseñas negativas de cada departamento que mencionan cada tema; sirve para asignar responsables.
- **Temas NMF:** grupos de palabras descubiertos sin supervisión; el nombre lo pone el analista leyendo las palabras.
- **Bandeja:** reseñas de 3 estrellas ordenadas por probabilidad de no recomendar, con los temas detectados.

## 7. Limitaciones y riesgos

- Inglés y una sola tienda: para español hay que cambiar palabras vacías y diccionario, o usar un modelo multilingüe.
- TF-IDF no entiende sinónimos ni negaciones largas.
- El diccionario de quejas es manual y puede tener falsos positivos (“not cheap”).
- Sin fecha: no se puede ver si un problema crece o se resolvió.
- La interpretación de temas NMF es subjetiva y cambia si cambian los datos.

## 8. Próximos pasos

1. Comparar con embeddings de oraciones o un transformer pequeño, midiendo cuánto mejora el AUC y cuánto se pierde en interpretabilidad.
2. Análisis por aspecto con sentimiento (aspect-based sentiment) para saber si “tela” se menciona bien o mal en cada reseña.
3. Unir reseñas con devoluciones reales para validar que los temas predicen devoluciones.
4. Monitorear mensualmente el % de cada queja por categoría.

## 9. Reproducibilidad

- Semillas fijas: partición (42) y NMF (0).
- Python 3.11 o superior, versiones en `requirements.txt`.
- El notebook corre en menos de 2 minutos en una laptop.
