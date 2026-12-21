# Documentación del análisis: monitoreo con EWMA y CUSUM

## 1. Objetivo

Diseñar y evaluar un sistema de alertas que detecte cuándo un modelo de pronóstico en producción empieza a fallar de forma persistente, en cientos de series a la vez y con un número de alertas que un equipo pueda atender.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Pronósticos fuera de muestra del proyecto de demanda y promociones (jugo de naranja de Dominick's) |
| Tamaño | 35,497 filas: 913 series tienda × marca, semanas 121 a 160 |
| Variables | Venta real, pronóstico, cuantiles 10% y 90%, cupón, aviso, precio |
| Error monitoreado | log(pronóstico) − log(real) |
| Fase I / Fase II | Semanas 121–132 para calibrar; 133–160 para monitorear |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Error logarítmico | Error absoluto o porcentual | Compara tiendas grandes y chicas en la misma escala |
| Estandarizar con el promedio de cada serie y la variabilidad robusta (MAD) de cada marca | Desviación típica por serie | 12 semanas por serie es poco para estimar su variabilidad; la MAD no se infla con promociones gigantes |
| Calibrar umbrales con los datos | Umbrales de manual (3 sigmas, h = 5) | Hay colas pesadas y autocorrelación: con los de manual, la mitad de las series alertaba |
| Presupuesto de 10% de series con alguna alerta en 28 semanas | Otro presupuesto | Unas 3 series por semana: algo que un equipo puede revisar; la curva de compromiso muestra otras opciones |
| Comparar a igual tasa de falsas alarmas | Comparar con umbrales distintos | Si no, el método con umbral más bajo siempre “detecta más” |
| Inyectar caídas conocidas (10% a 50%) en 80 series al azar, 30 repeticiones | Solo datos reales | En datos reales no se sabe qué series cambiaron: no se pueden contar aciertos |
| EWMA con λ = 0.2 | Otros λ | Valor estándar que equilibra memoria y rapidez |
| CUSUM con k = 0.5 y reinicio tras cada alerta | Sin reinicio | Sin reinicio, una alerta vieja queda “prendida” semanas |
| Monitoreo por marca sin semanas con aviso | Con todas las semanas | Las promociones son eventos planificados: no deben disparar alertas de modelo roto |
| Panel con error habitual y cambio vs lo habitual | Solo el desvío reciente | CUSUM compara contra lo normal de cada serie; sin el error habitual la alerta se malinterpreta |

## 4. Supuestos

- El comportamiento de las semanas 121–132 representa lo “normal” de cada serie.
- Las caídas inyectadas son instantáneas y constantes (una entrada de competidor o una salida de surtido).
- El modelo de pronóstico no se reentrena durante el periodo (a propósito).

## 5. Validación

| Medida | Resultado | Lectura |
| --- | --- | --- |
| Desviación típica de z en Fase II | 1.28 (ideal 1) | Colas más pesadas de lo normal |
| Autocorrelación de un periodo | 0.18 (mediana) | Las semanas no son independientes |
| % series con alerta con umbrales de manual | 49% a 53% | Inmanejable: fatiga de alertas |
| Umbrales calibrados | Shewhart 4.9 · EWMA 5.05 · CUSUM h = 13 | Todos con 10% de series con alerta |
| Detección de caídas de 50% en 14 semanas | Shewhart 17% · EWMA 67% · CUSUM 75% | CUSUM detecta más con la misma tasa de falsas alarmas |
| Detección de caídas de 30% | 5% · 25% · 32% | Cambios moderados en una serie son difíciles de ver |
| Falsas alarmas en series sin cambio, mismo periodo | 4% a 7% | Dentro del presupuesto: la comparación es justa |

## 6. Cómo leer los resultados

- **Tabla de calibración:** umbral de manual vs calibrado y % de series con alerta.
- **Detección y demora:** % de caídas detectadas en 14 semanas y semanas hasta la primera alerta (solo en las detectadas).
- **Curva de compromiso:** cuánto sube la detección si se acepta revisar más series.
- **EWMA por marca:** curvas fuera de las líneas rojas = corrimiento sostenido del sesgo.
- **Panel de alertas:** “venta más baja de lo normal” = el error se corrió hacia sobrepronóstico respecto de lo habitual de esa serie.

## 7. Limitaciones y riesgos

- Umbrales calibrados con las mismas semanas del experimento; en producción se calibran con un periodo anterior.
- Las caídas reales pueden ser graduales, donde EWMA suele rendir mejor.
- Fase I corta (12 semanas): el error habitual de cada serie es ruidoso.

## 8. Próximos pasos

1. Calibrar con un periodo anterior y validar en uno posterior.
2. Probar caídas graduales y aumentos de demanda.
3. Monitorear también el sesgo por zona y por canal.
4. Registrar causa y acción de cada alerta para medir la precisión del sistema.

## 9. Reproducibilidad

- Semillas fijas en los experimentos (42 y 7).
- Python 3.11 o superior, versiones en `requirements.txt`.
- El notebook corre en unos 5 a 8 minutos por las simulaciones.
