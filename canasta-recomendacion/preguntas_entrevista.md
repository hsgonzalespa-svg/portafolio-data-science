# Preguntas de entrevista: canasta y recomendador

**1. ¿Qué son el soporte, la confianza y el lift?**
Soporte: % de compras que tienen los 2 productos. Confianza A→B: de las compras con A, qué % tiene B. Lift: cuántas veces más se compra B cuando está A que en general; 1 es independencia.

**2. ¿Por qué no basta la confianza?**
Porque si B es muy popular, cualquier regla hacia B tiene confianza alta aunque no haya relación. El lift corrige por la popularidad de B.

**3. ¿Por qué hiciste una prueba estadística?**
Porque evalué cerca de 1.6 millones de pares. Con tantos, muchos tienen lift alto por casualidad. Usé una prueba hipergeométrica, que es la prueba exacta de Fisher de una cola, con corrección de Bonferroni. Quedaron 12,872 pares significativos.

**4. ¿Qué es la corrección de Bonferroni?**
Multiplicar cada p-valor por el número de pruebas. Es conservadora, pero evita declarar patrones que son azar cuando se hacen muchas pruebas a la vez.

**5. ¿Por qué separaste variantes de venta cruzada?**
Porque muchas reglas fuertes eran el mismo producto en otro color: es real, pero no ayuda a armar packs. Usé similitud de palabras en las descripciones y revisé ejemplos: atrapa los cambios de color, no siempre los de diseño. Con categorías reales sería exacto.

**6. ¿Cómo funciona el filtrado colaborativo ítem a ítem?**
2 productos son parecidos si los compran los mismos clientes; lo mido con similitud coseno. A cada cliente le recomiendo los productos más parecidos a los que ya compró. Es el método clásico de Amazon.

**7. ¿Cómo evaluaste el recomendador?**
En el tiempo: entrené con compras hasta setiembre y medí si el cliente compró en octubre a diciembre alguno de los 10 productos recomendados. Comparé contra recomendar lo más vendido.

**8. ¿Qué resultados obtuviste?**
Acierto de 40% vs 29% de lo más vendido, recall de 4.5% vs 1.9% y cobertura del catálogo de 33% vs 3%.

**9. ¿Por qué importa la cobertura?**
Porque un recomendador que siempre muestra los mismos 10 productos no ayuda a vender el resto del catálogo. La personalización se ve en la cobertura.

**10. La precisión es 7%. ¿No es muy baja?**
Se mide sobre compras hechas sin ver la recomendación, así que subestima el efecto real. Lo importante es la comparación con los baselines. El impacto real se mide con un A/B test.

**11. ¿Qué es el arranque en frío y cómo lo resolverías?**
Es cuando un cliente o producto no tiene historia. Para clientes nuevos usaría lo más vendido o las reglas de canasta según lo que tenga en el carrito; para productos nuevos, su categoría y descripción.

**12. ¿Por qué usaste 0/1 y no cantidades?**
Porque muchos clientes son comercios que compran cantidades muy distintas. Con cantidades, unos pocos clientes grandes dominarían la similitud.

**13. ¿Cómo lo pondrías en producción?**
Recalculando la matriz de similitud cada semana en un pipeline (por ejemplo en Databricks), guardando los 20 vecinos de cada producto en una tabla, y sirviendo las recomendaciones desde esa tabla. Y midiendo con un A/B test.

**14. ¿Qué probarías después?**
Factorización de matrices (ALS implícito), reglas de 3 productos y agregar categoría y precio para recomendar complementos y no solo productos parecidos.
