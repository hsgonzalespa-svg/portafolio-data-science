# Preguntas de entrevista: demanda, elasticidades y pronóstico

Respuestas cortas, en tus palabras, para defender el proyecto.

**1. ¿Qué es una elasticidad precio y cómo la estimaste?**
Es el % de cambio en unidades cuando el precio sube 1%. La estimé con una regresión log-log por marca: en log-log, el coeficiente del precio es directamente la elasticidad. Controlé por promociones, precio de la competencia, tendencia, estacionalidad y efecto fijo de tienda.

**2. Te salió −3.8 para Tropicana 64. ¿Qué significa para el negocio?**
Que es muy elástica: bajar el precio 10% sube las unidades cerca de 49%, así que el ingreso sube. Pero el margen por envase baja, y parte de esas ventas vienen de otras marcas. Por eso no basta con la elasticidad: hay que mirar el margen de la categoría.

**3. ¿Por qué usaste efecto fijo de tienda?**
Porque las tiendas grandes venden más y además pueden tener más promociones. Sin el efecto fijo confundiría "tienda grande" con "promoción que funciona". Con efecto fijo comparo cada tienda consigo misma.

**4. ¿Por qué agrupaste los errores estándar por tienda?**
Las semanas de una misma tienda se parecen entre sí; no son observaciones independientes. Si no agrupo, los intervalos salen más angostos de lo que deberían.

**5. ¿Tus elasticidades son causales?**
No del todo. La cadena decide precios y promociones, a veces mirando la demanda esperada, y eso puede sesgar la elasticidad. Los efectos fijos ayudan, pero lo ideal es validar con un experimento de precios por tiendas, o usar variables instrumentales como el costo mayorista.

**6. ¿Qué es la canibalización y cómo la mediste?**
Son las ventas que mi promoción le quita a otras marcas. La medí con elasticidades cruzadas: si Tropicana 64 baja su precio 1%, Dominick's 64 pierde 1.4% de unidades. En el simulador resto ese margen perdido para ver el efecto neto en la categoría.

**7. ¿Por qué el cupón solo casi no tiene efecto?**
Porque el cupón viene con una rebaja de precio, y esa rebaja ya está en la variable de precio. Lo que queda es el efecto del cupón "a igual precio", que es chico. El aviso en folleto, en cambio, sí suma visibilidad.

**8. ¿Por qué validaste el pronóstico por tiempo y no con una partición al azar?**
Porque en la vida real pronostico el futuro con el pasado. Si mezclo semanas al azar, el modelo ve semanas vecinas de la que predice y el error sale artificialmente bajo.

**9. ¿Cómo evitaste la fuga de información?**
Pronostico a 4 semanas, así que solo uso ventas de hace 4 semanas o más. Precio y promoción de la semana objetivo sí los uso, porque ya están en el plan comercial cuando se hace el pronóstico.

**10. ¿Por qué WAPE y no MAPE?**
El MAPE explota cuando las ventas reales son pequeñas y pesa igual una tienda chica que una grande. El WAPE suma todos los errores y los divide entre el volumen total, así que pesa más donde hay más venta, que es lo que le importa a abastecimiento.

**11. Tu modelo tiene sesgo de −19%. ¿No es malo?**
Lo analicé: viene casi entero del 1% de semanas con promociones gigantes, que multiplican las ventas por 10 o más. En el resto el sesgo es −11%. Los árboles no extrapolan más allá de lo que vieron. En una empresa sumaría el juicio comercial para esas promociones, recalibraría y monitorearía el error.

**12. ¿Qué es la corrección de smearing?**
Si entreno en logaritmo y luego hago `exp(predicción)`, obtengo algo cercano a la mediana, no al promedio, y me quedo corto. La corrección de Duan multiplica por el promedio de `exp(residuo)` del entrenamiento.

**13. ¿Para qué sirven los cuantiles?**
Para dar un rango y no solo un número. Abastecimiento decide stock de seguridad según el riesgo de quedarse sin producto. Mi rango 10%-90% cubrió 66%, menos del 80% esperado, así que lo recalibraría antes de usarlo.

**14. ¿Cómo usaría esto un equipo de RGM?**
Para evaluar el calendario promocional antes de aprobarlo: cuántas unidades y cuánto margen deja cada promoción, cuánto le quita a otras marcas, y cuánto vale el espacio en folleto para negociar con el proveedor.

**15. ¿Qué harías distinto con más tiempo?**
Modelar el efecto despensa (la caída después de la promoción), estimar elasticidades jerárquicas por tienda (para reducir ruido), y validar con un piloto de precios.
