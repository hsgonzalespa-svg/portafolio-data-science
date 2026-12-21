# Preguntas de entrevista: monitoreo con EWMA y CUSUM

**1. ¿Por qué hay que monitorear un modelo en producción?**
Porque el mundo cambia y el modelo no se entera: entra un competidor, cambia un precio, sale un producto del surtido. Si nadie mira, se toman decisiones con un pronóstico que ya no sirve. Monitorear es detectar eso antes de que cueste plata.

**2. ¿Qué diferencia hay entre Shewhart, EWMA y CUSUM?**
Shewhart mira cada semana por separado: alerta si una sola semana es muy rara. EWMA hace un promedio que da más peso a lo reciente, así que acumula corrimientos chicos. CUSUM suma solo lo que pasa de una tolerancia y vuelve a cero si todo se normaliza; además dice si el error va hacia arriba o hacia abajo.

**3. ¿Por qué no usaste los umbrales de manual, como 3 sigmas?**
Porque asumen errores normales e independientes, y estos no lo son: hay semanas extremas por promociones gigantes y el error de una semana se parece al de la siguiente. Con umbrales de manual, la mitad de las series daba alguna alerta en 6 meses. Calibré los umbrales con los datos para un presupuesto de alertas que el equipo pueda atender.

**4. ¿Cómo compararon los métodos de forma justa?**
Ajusté los 3 para que tengan la misma tasa de falsas alarmas (10% de series con alguna alerta en 28 semanas). Si no, el que tiene el umbral más bajo siempre “detecta más”, pero a costa de muchas alertas falsas.

**5. ¿Por qué inyectaste cambios artificiales?**
Porque en los datos reales no sé qué series cambiaron de verdad, así que no puedo contar aciertos. Inyectando caídas conocidas en series al azar, sé exactamente dónde y cuándo está el cambio y puedo medir detección y demora. Lo repetí 30 veces para que no dependa de la suerte.

**6. ¿Qué encontraste?**
CUSUM detectó 3 de cada 4 caídas de 50% en 14 semanas, EWMA dos tercios y Shewhart menos de 1 de cada 5. Caídas de 20% a 30% en una sola serie son difíciles: el ruido semanal es del mismo tamaño que la señal.

**7. Entonces, ¿el sistema no sirve para cambios chicos?**
Sirve si se diseña bien: aceptando más alertas (mostré la curva de compromiso) o monitoreando a nivel de marca o zona, donde el ruido de cada tienda se compensa. A nivel de marca sí encontré un corrimiento real en Dominick's 64.

**8. ¿Qué es Fase I y Fase II?**
Fase I es aprender qué es normal: calculo el error típico y la variabilidad con semanas tranquilas. Fase II es vigilar: comparo cada semana nueva contra ese estándar.

**9. ¿Por qué usaste una medida robusta (MAD) y no la desviación típica?**
Porque unas pocas semanas de promociones gigantes inflan mucho la desviación típica y harían que todo lo demás parezca normal. La MAD se fija en la mitad central de los datos y no se deja arrastrar por los extremos.

**10. ¿Por qué separaste las semanas de promoción?**
Porque son eventos planificados: el equipo ya sabe que vienen. Si el sistema alerta en esas semanas, avisa de algo conocido y pierde credibilidad. En el gráfico por marca, Tropicana 64 cruzaba el límite solo por las promociones; al sacarlas, la alerta desaparecía.

**11. ¿Qué es la fatiga de alertas?**
Cuando hay tantas alertas falsas que el equipo deja de mirarlas, y la alerta real se pierde entre las demás. Por eso el número de alertas se acuerda con el equipo.

**12. ¿Cómo lo pondrías en producción?**
Con un job semanal en Databricks y arquitectura Medallion: bronce con pronósticos y ventas, plata con los errores por serie, oro con el estado de EWMA y CUSUM y las alertas, y un dashboard que el planner revisa cada lunes. Cada alerta se cierra con una causa y una acción, y cada trimestre se recalibra y se mide qué % de alertas tuvo causa real.

**13. ¿Dónde aplicaste esto antes?**
En banca, para monitorear modelos de propensión: propuse EWMA y CUSUM para detectar desviaciones en sus indicadores y lo presenté a líderes de negocio. Aquí apliqué la misma idea a pronóstico de demanda.
