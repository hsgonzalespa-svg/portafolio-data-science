# Preguntas de entrevista: Marketing Mix Modeling

**1. ¿Qué es un Marketing Mix Model?**
Una regresión con datos semanales que separa las ventas en una base (lo que se vende sin publicidad) y la contribución de cada canal de marketing. Sirve para medir canales que no tienen clics, como TV o vía pública, y para comparar todos los canales con la misma vara.

**2. ¿En qué se diferencia de la atribución digital?**
La atribución sigue a cada usuario con clics y cookies, así que solo ve lo digital y cada plataforma se da el mérito. El MMM usa datos agregados de ventas e inversión, cubre medios offline y no depende de cookies.

**3. ¿Qué es el adstock?**
El efecto de arrastre: un anuncio de esta semana sigue vendiendo las siguientes, cada vez menos. Lo modelé como adstock geométrico: lo de esta semana más una fracción θ de lo acumulado.

**4. ¿Y la saturación?**
Rendimientos decrecientes: el décimo millón en un canal rinde menos que el primero. Usé una curva de Hill, que tiene un punto de media saturación y puede tener forma de S.

**5. ¿Por qué obligaste a que los coeficientes de medios sean positivos?**
Porque la publicidad no debería restar ventas. Cuando 2 canales se mueven juntos (multicolinealidad), una regresión libre puede darle signo negativo a uno para compensar al otro. La restricción evita ese resultado absurdo.

**6. ¿Cómo elegiste los hiperparámetros?**
Con una búsqueda aleatoria de 1,500 combinaciones y validación cruzada en el tiempo: entreno hasta un corte y mido el error en las 26 semanas siguientes, en 3 cortes. Me quedé con la combinación de menor error. Las últimas 32 semanas las guardé para una prueba final.

**7. ¿Qué tan bueno es tu modelo?**
Predice las semanas que no vio con 7.2% de error (MAPE), cerca del 6.7% de entrenamiento. Pero aclaro que predecir bien no garantiza repartir bien el mérito entre canales, por eso reporto intervalos.

**8. ¿Qué diferencia hay entre ROAS y ROAS marginal?**
El ROAS es ventas atribuidas entre inversión: dice si lo que gasté valió la pena. El ROAS marginal es lo que rinde el siguiente dólar: dice dónde poner el próximo dólar. Buscadores tenía ROAS de 3.5 pero marginal de 0.7: funcionó, pero ya está saturado.

**9. ¿Cómo mediste la incertidumbre?**
Con bootstrap por bloques: reajusté el modelo 200 veces con remuestras de bloques de 8 semanas, para respetar que una semana se parece a la siguiente. TV quedó entre 3.1 y 6.6 de ROAS; prensa entre 1.9 y 75, porque es un canal chico con poca variación.

**10. ¿Cómo hiciste la optimización del presupuesto?**
Con SLSQP de SciPy: maximizar las ventas atribuidas a medios con el mismo gasto total, y cada canal entre −30% y +30% de su inversión actual. Dio +0.76 millones al año, con 83% de probabilidad de que sea positivo.

**11. ¿Por qué limitaste los cambios a ±30%?**
Porque un cambio más grande no lo aprueba nadie de un año a otro, y además el modelo no vio esos niveles de inversión: estaría extrapolando.

**12. ¿Recomendarías aplicar la reasignación directamente?**
No. Recomendaría un geo-experimento: hacer el cambio en algunas regiones y dejar otras como control. Es el mismo principio de un A/B test. Con el resultado se recalibra el modelo.

**13. ¿Qué conoces de Robyn y Meridian?**
Son las herramientas de MMM de Meta y Google. Robyn busca hiperparámetros con un algoritmo evolutivo y regresión Ridge; Meridian es bayesiano y trabaja con datos por región. Yo construí la versión simple desde cero para entender cada pieza.

**14. ¿Qué agregarías para una empresa de consumo masivo real?**
Precio, distribución numérica y promociones en la base, datos por región, y experimentos para calibrar los canales con más incertidumbre.
