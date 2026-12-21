# Preguntas de entrevista sobre este A/B test, y cómo responderlas

Responde corto: primero la idea, luego el ejemplo de este proyecto.

**1. ¿Qué es un A/B test?**
Es un experimento: reparto al azar tiendas o clientes entre la versión actual y una nueva, y comparo una métrica. Como el reparto es al azar, la diferencia se le puede atribuir al cambio. Aquí fueron 3 promociones en 137 tiendas.

**2. ¿Por qué analizaste por tienda y no las 548 filas?**
Porque el azar se aplicó a tiendas. Las 4 semanas de una tienda no son 4 experimentos independientes. Si uso las 548 filas como independientes, los p-valores salen más chicos de lo que deberían. Lo verifiqué también con las filas, usando errores agrupados por tienda.

**3. ¿Qué revisas antes de mirar el resultado?**
Que el reparto haya salido como se planeó (sample ratio mismatch) y que los grupos se parezcan en lo que había antes, como tamaño de mercado y antigüedad. Si eso falla, el resultado no sirve.

**4. ¿Qué es un p-valor?**
La probabilidad de ver una diferencia así de grande si en realidad las promociones vendieran lo mismo. Si es menor a 0.05, digo que la diferencia es significativa.

**5. ¿Qué es el poder y el efecto mínimo detectable?**
El poder es la probabilidad de detectar un efecto que sí existe; se busca 80%. El efecto mínimo detectable es la diferencia más chica que el test puede ver con esa muestra. Aquí, con 45 tiendas por grupo y sin controles, solo se veían diferencias de 21% o más.

**6. ¿Por qué usaste Bonferroni?**
Porque hice 3 comparaciones de a pares. Cada comparación tiene 5% de riesgo de falsa alarma, y al hacer varias el riesgo total sube. Bonferroni lo corrige multiplicando cada p-valor por el número de comparaciones.

**7. Con la prueba t, la promoción 1 y la 3 no se diferenciaban. ¿Por qué con la regresión sí?**
Porque los mercados venden muy distinto y ese ruido tapaba la diferencia. Al comparar tiendas del mismo mercado, con efectos fijos de mercado, el ruido bajó de 16 mil a menos de 3 mil y la diferencia de 4.9 mil se volvió clara. Es la misma idea de estratificar o de CUPED.

**8. ¿Significativo quiere decir que hay que lanzarlo?**
No. Significativo dice que probablemente no es azar. Para decidir importa si la diferencia paga la promoción. Aquí la diferencia con la promoción 2 es grande, pero entre la 1 y la 3 habría que sumar el costo de cada una.

**9. ¿Qué pasa si miras el test todos los días y lo paras cuando sale significativo?**
Aumentan las falsas alarmas. En mi simulación de tests sin efecto real, mirar cada día y parar al primer p < 0.05 subió los falsos positivos de 5% a 28%. La duración se fija antes.

**10. ¿Y si no se puede repartir al azar?**
Por ejemplo, si el área comercial ya eligió las tiendas. Ahí uso diferencias en diferencias: comparo cómo cambiaron las tiendas con promoción frente a tiendas parecidas sin promoción, antes y después.

**11. ¿Qué harías distinto si diseñaras este test?**
Repartir las promociones parejo dentro de cada mercado (aleatorización estratificada), medir margen y costo además de ventas, y calcular antes cuántas tiendas hacían falta.

**12. ¿Has hecho A/B tests en el trabajo?**
Sí: analicé pilotos de promociones con grupo de control, identificados con un flag de piloto. Abrí los resultados por segmento, ubicación y ciclo de vida para ver dónde funcionaba la promoción, y medí la efectividad por producto con datos de ventas. Lo presentaba a negocio cada quince días.
