# Documentación del análisis: Marketing Mix Modeling

## 1. Objetivo

Medir cuánto vende cada canal de medios, cuánto rinde el siguiente dólar en cada uno y cómo reasignar el presupuesto anual sin cambiar el gasto total. El resultado está pensado para un equipo de marketing o de Revenue Growth Management que planifica medios.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Dataset de ejemplo `dt_simulated_weekly` del paquete Robyn de Meta (licencia MIT) |
| Periodo y grano | 208 semanas, nivel nacional, noviembre 2015 a noviembre 2019 |
| Variable objetivo | `revenue` (ventas semanales) |
| Medios | Inversión en TV, vía pública, prensa, Facebook y buscadores |
| Controles | Ventas de la competencia, newsletter, 2 eventos |
| Calidad | Sin valores faltantes. Los datos son **simulados**: sirven para aprender el método, no para sacar conclusiones sobre canales reales |
| Transformaciones | Ventas en millones; competencia en millones; newsletter en decenas de miles; eventos como 0/1 |

## 3. Decisiones de método

| Decisión | Alternativas consideradas | Por qué esta |
| --- | --- | --- |
| Adstock geométrico | Weibull (más flexible) | Un solo parámetro por canal, fácil de explicar; con 208 semanas, más parámetros sobreajustan |
| Saturación con curva de Hill | Logaritmo, exponencial negativa | Permite forma en S y tiene un punto de media saturación interpretable |
| Coeficientes de medios ≥ 0 (`lsq_linear`) | Regresión sin restricciones, Ridge | Un canal no puede restar ventas; evita signos absurdos con canales correlacionados |
| Hiperparámetros por búsqueda aleatoria (1,500 combinaciones) | Grilla completa, algoritmo evolutivo (Robyn), bayesiano (Meridian) | Simple, transparente y suficiente para 15 hiperparámetros; la semilla fija lo hace reproducible |
| Validación cruzada en el tiempo (3 cortes de 26 semanas) | Partición al azar | Una serie de tiempo no se puede mezclar: el modelo vería el futuro |
| Prueba final con las últimas 32 semanas | Usar todo para entrenar | Da una medida honesta del error en semanas que no se usaron para elegir nada |
| Bootstrap por bloques de 8 semanas | Bootstrap de semanas sueltas | Respeta que una semana se parece a la siguiente |
| Optimización con SLSQP y límites de ±30% por canal | Sin límites | Un cambio mayor de un año a otro no es realista ni lo aprobaría un gerente, y además sale del rango que el modelo vio |

## 4. Supuestos

- La relación entre inversión y ventas es la misma en todo el periodo (no cambia la creatividad ni el mensaje).
- El arrastre dura semanas, no años: no se mide el efecto de largo plazo en el valor de la marca.
- Los canales no interactúan entre sí (por ejemplo, TV que hace crecer las búsquedas). Si lo hacen, parte del mérito de TV puede quedar en buscadores.
- La competencia y el newsletter se tratan como externos: no dependen de nuestra inversión.
- Para el optimizador, las curvas del último año siguen valiendo el año siguiente.

## 5. Validación

| Medida | Resultado | Cómo leerlo |
| --- | --- | --- |
| MAPE validación cruzada | 6.0% | Error promedio al predecir 26 semanas no vistas, en 3 cortes |
| MAPE prueba final | 7.2% | Error en las últimas 32 semanas; cercano al de entrenamiento (6.7%), así que no hay sobreajuste fuerte |
| R² entrenamiento | 0.89 | El modelo explica 89% de la variación semanal de las ventas |

**Lo que la validación no prueba:** que el reparto entre canales sea el correcto. Dos repartos distintos pueden predecir igual de bien. Por eso se reportan intervalos (bootstrap) y se recomienda validar con geo-experimentos.

## 6. Cómo leer los resultados

- **Descomposición:** de cada semana de ventas, qué parte es base y qué parte es cada canal. La base incluye tendencia, estacionalidad, competencia, newsletter y eventos.
- **ROAS:** ventas atribuidas al canal en el último año dividido entre su inversión. Mayor a 1 significa que vendió más de lo que costó (en ventas, no en margen).
- **ROAS marginal:** ventas extra al subir 10% la inversión, divididas entre ese 10% extra. Si es mucho menor al ROAS, el canal está saturado.
- **Intervalos (p5 a p95):** rango del ROAS en 200 reajustes con bootstrap. Un intervalo ancho significa que el modelo no puede medir bien ese canal.
- **Curvas de respuesta:** ventas que generaría el canal según su inversión anual; el punto rojo es la inversión actual.
- **Reasignación:** cambio sugerido por canal y beneficio esperado, con su intervalo y la probabilidad de que sea positivo.

## 7. Limitaciones y riesgos

- Datos simulados y nacionales. Con datos por región el modelo tendría más variación para separar canales.
- Los hiperparámetros se fijan antes del bootstrap, así que los intervalos reales son algo más anchos que los reportados.
- Canales chicos (prensa, Facebook) tienen intervalos muy amplios: el optimizador les sube inversión por su ROAS alto, pero esa es justamente la recomendación menos segura.
- No se usan impresiones, alcance ni frecuencia, solo inversión.
- No se modelan cambios de precio ni promociones de la propia marca; en consumo masivo habría que agregarlos a la base.

## 8. Próximos pasos

1. Geo-experimento: subir prensa y bajar buscadores en algunas regiones, dejar otras como control, durante 8 a 12 semanas.
2. Usar el resultado del experimento como dato previo para recalibrar el modelo (es lo que hacen Robyn y Meridian).
3. Agregar precio, distribución y promociones a la base.
4. Pasar a un modelo bayesiano (Meridian o PyMC-Marketing) para obtener incertidumbre de todos los parámetros a la vez.

## 9. Reproducibilidad

- Semillas fijas en la búsqueda de hiperparámetros (11) y en los bootstraps (5 y 9).
- Python 3.11 o superior, versiones en `requirements.txt`.
- El notebook corre completo en unos 2 a 4 minutos en una laptop.
