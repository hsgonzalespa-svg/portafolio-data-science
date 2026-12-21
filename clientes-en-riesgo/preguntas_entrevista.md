# Preguntas de entrevista: clientes en riesgo

**1. ¿Cómo definiste el abandono y por qué?**
Un cliente abandona si no compra en los 90 días siguientes a una fecha de corte. Elegí 90 días porque los clientes que compran seguido lo hacen cada pocas semanas, así que 3 meses sin comprar es una señal clara. En una empresa esa definición se acuerda con negocio, porque cambia todo el modelo.

**2. ¿Qué es la validación fuera de tiempo y por qué la usaste?**
Entrené con la foto del 1 de junio y probé con la del 10 de setiembre. Así simulo usar el modelo en el futuro. Si mezclara clientes al azar, el modelo vería el mismo periodo que predice y el resultado saldría optimista.

**3. ¿Cómo evitaste la fuga de información?**
Todas las variables se calculan solo con compras antes de la fecha de corte, y la etiqueta solo con compras después. Nunca uso información del futuro para describir al cliente.

**4. ¿Por qué ganó la regresión logística al gradient boosting?**
Con pocos miles de clientes y relaciones bastante simples, el gradient boosting no tiene mucho más que aprender y puede sobreajustar. La logística predijo mejor en el periodo de prueba y es más estable.

**5. ¿Qué significa un AUC de 0.75?**
Que si tomo un cliente que abandonó y uno que no, el modelo le da más riesgo al que abandonó el 75% de las veces. Al azar sería 50%.

**6. ¿Por qué no mostraste los coeficientes del modelo?**
Porque recencia, antigüedad, monto y frecuencia están muy relacionadas (multicolinealidad). El modelo predice bien, pero cada coeficiente por separado puede salir con un signo raro. Para explicar a negocio uso tasas de abandono por grupos, que son claras: con 1 compra abandona el 62%, con 9 o más el 4%.

**7. ¿Qué es la calibración y qué encontraste?**
Es ver si un riesgo predicho de 60% corresponde a 60% de abandono real. En la prueba el modelo sobreestimó un poco el riesgo, porque la temporada de regalos trajo de vuelta a más clientes. Para ordenar no importa; para calcular plata conviene recalibrar con datos recientes.

**8. ¿Por qué ordenaste la lista por valor en riesgo y no por riesgo?**
Porque perder a un cliente de £5,000 no es lo mismo que perder a uno de £100. Valor en riesgo = probabilidad × valor esperado. Así encontré que la porción más grande del valor en riesgo está en clientes grandes con riesgo moderado.

**9. ¿Cómo decidiste a cuántos clientes contactar?**
Calculé la ganancia neta esperada de cada cliente con supuestos de costo, efecto de la campaña y margen, y sumé hasta que el siguiente cliente costaba más de lo que aportaba. Como depende de supuestos, mostré una tabla de sensibilidad.

**10. ¿Cómo sabrías si la campaña funcionó?**
Dejando un grupo de control al azar dentro de la lista, sin contactar. A los 90 días comparo compras entre contactados y control. Es un A/B test aplicado a CRM.

**11. ¿Qué es RFM y para qué sirve si ya tienes un modelo?**
Recencia, frecuencia y monto. Es simple y negocio lo entiende de inmediato, así que sirve para describir la base y definir acciones por segmento. El modelo sirve para otra cosa: anticipar quién se va.

**12. ¿Qué es un análisis de cohortes?**
Seguir a los clientes que empezaron el mismo mes y medir qué % vuelve en los meses siguientes. Muestra la retención sin que el crecimiento del negocio la disfrace. Aquí mostró que la segunda compra es el punto débil.

**13. ¿Qué limpieza hiciste que haya cambiado el resultado?**
Quitar los pedidos que se anularon con una cancelación idéntica. Había un pedido de 80 mil unidades anulado el mismo día; si lo dejaba, ese cliente parecía el mejor del año.

**14. ¿Qué harías con más tiempo o datos?**
Varios años para separar estacionalidad, modelos de valor de vida del cliente (por ejemplo, BG/NBD y Gamma-Gamma), y un piloto real con grupo de control para estimar el efecto de la campaña en lugar de suponerlo.
