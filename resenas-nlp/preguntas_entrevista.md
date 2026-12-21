# Preguntas de entrevista: reseñas con NLP

**1. ¿Qué es TF-IDF?**
Una forma de convertir texto en números: cada palabra pesa más si aparece mucho en esa reseña y poco en el resto. Así “disappointed” pesa más que “dress”, que aparece en casi todas.

**2. ¿Por qué usaste pares de palabras?**
Porque en reseñas el sentido cambia con la palabra vecina: “love” es positivo, “wanted to love” es negativo; “small” es neutro, “runs small” es una queja.

**3. ¿Por qué regresión logística y no un modelo más complejo?**
Porque con TF-IDF funciona muy bien (AUC 0.95) y sus coeficientes dicen qué palabras empujan a no recomendar. Para un equipo de producto, entender el porqué vale tanto como predecir.

**4. ¿Cómo manejaste el desbalance de clases?**
Con pesos balanceados en el entrenamiento y con métricas adecuadas: PR-AUC en vez de exactitud. Un modelo que dice “todos recomiendan” tiene 82% de exactitud y no sirve.

**5. ¿Contra qué comparaste el modelo?**
Contra una regla de 20 palabras negativas. La regla da AUC 0.77 y el modelo 0.95: el modelo aprende vocabulario y contexto que nadie pondría en una lista.

**6. ¿Cómo elegiste el umbral?**
Según el uso. Para una bandeja de atención al cliente quiero encontrar a casi todas las insatisfechas, así que elegí el umbral que encuentra al 85%; a cambio, 65% de lo marcado es correcto.

**7. ¿Cuál fue el hallazgo más importante?**
Que la talla se menciona igual en reseñas felices y negativas: las clientas contentas también dicen “corre chica”. Lo que separa a las insatisfechas es que la prenda no se parece a la foto, cae mal en el cuerpo o tiene mala calidad.

**8. ¿Por qué comparaste negativas contra positivas?**
Porque si miro solo las negativas, cualquier tema frecuente parece una queja. El cociente negativas/positivas separa los temas de conversación de los motivos de insatisfacción.

**9. ¿Qué es NMF y para qué lo usaste?**
Factorización de matrices no negativas: encuentra grupos de palabras que suelen aparecer juntas, sin decirle qué buscar. Lo usé para descubrir temas y validar el diccionario.

**10. ¿Por qué no te quedaste solo con NMF para reportar?**
Porque sus temas cambian si cambian los datos y mezclan problemas con tipos de prenda. Para reportar a negocio prefiero un diccionario estable y auditable; NMF sirve para descubrir.

**11. ¿Qué tan bien funciona en las reseñas de 3 estrellas?**
Peor: AUC de 0.70, porque son las más ambiguas. Lo digo así: sirve para ordenar la bandeja, no para decidir solo.

**12. ¿Qué harías para reseñas en español?**
Cambiar palabras vacías y diccionario, y probar un modelo multilingüe de embeddings. Validaría con una muestra etiquetada a mano.

**13. ¿Usarías un modelo de lenguaje grande?**
Lo probaría para clasificar temas con más matiz, comparando contra este modelo en la misma partición. Pesaría la mejora contra el costo, la latencia y la dificultad de explicar el resultado.

**14. ¿Cómo medirías el impacto de las recomendaciones?**
Con un A/B test en páginas de producto: por ejemplo, fotos nuevas en un grupo de productos y no en otro, midiendo devoluciones y reseñas negativas.
