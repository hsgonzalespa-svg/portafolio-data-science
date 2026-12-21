# Preguntas de entrevista: precio óptimo, rebajas y segmentos

Respuestas cortas, en tus palabras, para defender el proyecto.

**1. ¿Por qué un modelo de elección y no una regresión de ventas?**
Porque tengo cada compra con el precio de todas las marcas en ese momento. El logit modela la decisión del hogar entre marcas, me da la disposición a pagar de cada marca y me deja encontrar segmentos que reaccionan distinto al precio. Es la misma lógica de un estudio conjoint.

**2. ¿Qué es la disposición a pagar y cómo la calculaste?**
Es cuánto más pagaría el consumidor por una marca frente a la de referencia. En el logit es la constante de la marca dividida entre el valor absoluto del coeficiente de precio. Por ejemplo, los leales pagarían US$ 0.66 más por Parkay barra que por la genérica; los cazadores de precio, solo US$ 0.17.

**3. ¿Qué es un logit de clases latentes?**
Supone que hay grupos de hogares que no vemos, cada uno con sus propias preferencias y su propia sensibilidad al precio. Lo estimé con el algoritmo EM: calculo la probabilidad de que cada hogar sea de cada segmento con todas sus compras, reestimo un logit por segmento ponderado por esa probabilidad, y repito.

**4. ¿Cómo elegiste 5 segmentos?**
El BIC seguía bajando hasta 7, así que usé el log loss en un conjunto de validación: paré cuando agregar un segmento mejoraba menos de 2%. Después reentrené y evalué una sola vez en prueba: 58% de acierto contra 47% del logit simple.

**5. ¿Por qué separaste las compras dentro de cada hogar y no hogares completos?**
Porque el uso es dirigir cupones a clientes que ya tienen historial. Si quisiera clasificar clientes nuevos, separaría hogares completos y usaría solo la probabilidad inicial de cada segmento.

**6. ¿Por qué programaste el logit en vez de usar una librería?**
Para entender y controlar cada paso: la verosimilitud, el gradiente y el EM. Además el gradiente analítico hace la optimización rápida. En una empresa usaría una librería probada si existe, pero saber qué hace por dentro ayuda a detectar errores.

**7. ¿Cómo sabes que las rebajas profundas no pagan si no tienes costos?**
Supuse un margen de 40% y lo cambié a 30% y 50%: en los 3 casos el piso a las rebajas mejora el margen (entre +35% y +177%). Además hice bootstrap por hogares: en el 90% de las réplicas la mejora queda entre +58% y +73%. La dirección es sólida; el tamaño depende del costo real.

**8. Si el margen sube tanto, ¿por qué no recomiendas eliminar todas las rebajas?**
Porque Parkay caería de 44% a 33% de participación. Eso afecta el espacio en góndola y la negociación con el supermercado. El piso de US$ 0.45 se queda con gran parte de la ganancia perdiendo solo 5 puntos.

**9. ¿Qué limitaciones tiene tu conclusión sobre las rebajas?**
El modelo no ve si la rebaja agranda la categoría o adelanta compras, ni las exhibiciones que acompañan a las rebajas. Lo primero subestima el beneficio de la promoción; lo segundo lo sobreestima. Por eso recomiendo validar el piso con un piloto en tiendas con grupo de control.

**10. ¿Por qué optimizaste la barra y el pote juntos?**
Porque se canibalizan: si bajo el pote, parte de lo que gano viene de la barra. Optimizar por separado daría precios que se pisan entre sí.

**11. ¿Qué es la escalera de precios y qué recomendaste?**
Es el orden y la distancia de precios entre marcas y presentaciones. Recomendé mantener la barra en US$ 0.62 y acercar el pote a US$ 1.03, porque la brecha actual entre barra y pote es más grande de lo que los clientes valoran.

**12. ¿Por qué el cupón dirigido gana y la rebaja general pierde?**
Porque la rebaja general se la regalas a los leales, que habrían comprado igual. El cupón va solo a los segmentos que cambian de marca por precio: suma 2% de margen y 3 puntos de participación, mientras la misma rebaja para todos resta 10%.

**13. ¿Qué es el supuesto IIA y cómo lo manejas?**
En un logit simple, si una marca sube su precio, sus clientes se reparten entre las demás en proporción a su participación, aunque una sea más parecida. Con segmentos se relaja: dentro de un segmento de pote, los clientes se van a otro pote. Un logit anidado o mixto lo relajaría más.

**14. ¿Cómo usaría esto un equipo de RGM en Perú?**
Con datos de un panel de hogares (por ejemplo Kantar) o de una tarjeta de fidelidad de un supermercado: mismo modelo, costos reales, y un piloto para validar el piso de precio y el cupón dirigido antes de escalar.

**15. ¿Qué harías con más tiempo?**
Un logit mixto, dependencia del estado (comprar la misma marca que la vez anterior) para separar lealtad de preferencia, y modelar la reacción de la competencia como un juego de precios.
