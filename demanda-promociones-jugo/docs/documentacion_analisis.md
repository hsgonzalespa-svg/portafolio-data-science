# Documentación del análisis: demanda, elasticidades y pronóstico

## 1. Objetivo

Medir cuánto mueven la demanda el precio propio, el precio de la competencia y las promociones; pronosticar la demanda a 4 semanas por tienda y marca; y simular el margen de distintas promociones restando la canibalización.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Orange Juice de Dominick's Finer Foods (Kilts Center, Chicago Booth), distribuido en el paquete de R `bayesm` (Montgomery, 1997) |
| Tamaño | 106,139 filas: 83 tiendas × 11 marcas × hasta 121 semanas (40 a 160) |
| Variables | Log de unidades, precio por onza de las 11 marcas, cupón (`deal`), aviso en folleto (`feat`), margen (`profit`), demografía por tienda |
| Calidad | Sin duplicados; cada serie tiene entre 87 y 121 semanas |
| Particularidades | El aviso casi siempre viene con cupón (solo 33 filas con aviso sin cupón); `profit` no está bien documentado |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| 3 estados de promoción (sin, solo cupón, cupón + aviso) | Cupón y aviso por separado | Aviso y cupón van casi siempre juntos; por separado el modelo no puede distinguir sus efectos |
| Regresión log-log por marca | Modelo lineal, un modelo para todas las marcas | En log-log el coeficiente del precio es la elasticidad; por marca, cada una tiene su propia sensibilidad |
| Efecto fijo de tienda, tendencia y estacionalidad con seno y coseno | Efecto fijo de semana | Dominick's fija precios por zona casi a la vez en todas las tiendas: un efecto de semana absorbería casi toda la variación de precio |
| Errores agrupados por tienda | Errores clásicos | Las semanas de una tienda no son independientes |
| Competidores clave por separado (4 marcas de 64 oz), resto promediado | Las 11 marcas por separado | Evita demasiadas variables correlacionadas |
| Elasticidad por tienda + segunda etapa ponderada por precisión | Interacciones en un solo modelo | Más fácil de explicar; la ponderación baja el peso de las tiendas con estimaciones ruidosas |
| Pronóstico a 4 semanas con rezagos de 4 o más | Rezagos de 1 semana | Abastecimiento pide con anticipación; usar la semana anterior sería fuga de información |
| Plan comercial (precio, promoción) como variable | Excluirlo | Está decidido antes de la semana objetivo, así que es información legítima |
| Gradient boosting sobre log, con corrección de smearing | Modelos clásicos de series (ETS, ARIMA) por serie | 913 series con promociones y precios: un modelo global aprende de todas y usa el plan comercial |
| Partición en el tiempo (≤120 / 121–160), sin reentrenar | Partición al azar, reentrenar cada semana | Simula un modelo en producción; los errores alimentan el proyecto de monitoreo |
| WAPE y sesgo | MAPE | El MAPE explota con ventas bajas y no pesa por volumen |
| Cuantiles 10% y 90% | Solo el número central | Abastecimiento necesita un rango para el stock de seguridad |
| Simulador con el modelo de demanda, no con el de pronóstico | Usar el gradient boosting | Para escenarios “si hago X” hacen falta efectos interpretables |

## 4. Supuestos

- Las elasticidades estimadas con datos observacionales se acercan al efecto causal una vez controlados tienda, tendencia y estacionalidad (puede haber sesgo si la cadena baja precios cuando espera más demanda).
- No hay efecto despensa (caída de ventas después de una promoción).
- En el simulador: precio y ventas base = medianas de semanas sin promoción; costo = precio base × (1 − margen mediano); el costo no cambia con la promoción; la canibalización por aviso de la competencia no se modela.

## 5. Validación

| Medida | Resultado | Lectura |
| --- | --- | --- |
| R² de los modelos de demanda | 0.61 a 0.86 | Explican la mayor parte de la variación semanal |
| Intervalos de las elasticidades | Angostos (±0.1 a ±0.4) | Mucha información, aunque angosto no significa causal |
| WAPE pronóstico vs mejor baseline | 45% vs 65% | 30% menos error que el promedio de 12 semanas |
| Sesgo del pronóstico | −19% | Concentrado en el 1% de filas con promociones gigantes (−67% ahí, −11% en el resto) |
| Cobertura del rango 10%-90% | 66% (ideal 80%) | El rango es muy angosto: recalibrar antes de usarlo |
| Chequeo del simulador | 23% de los avisos vinieron sin rebaja de 5% o más | El escenario “aviso sin bajar precio” tiene datos, pero menos: validarlo con un piloto |

## 6. Cómo leer los resultados

- **Elasticidad propia −3:** si el precio baja 1%, las unidades suben cerca de 3%. Para cambios grandes se calcula 0.9^elasticidad − 1 (bajar 10%).
- **Matriz de elasticidades cruzadas:** cada celda dice cuánto cambian las unidades de la fila si el precio de la columna sube 1%. Positivo = sustitutos.
- **Efecto de promoción %:** unidades extra a igual precio (exp(β) − 1).
- **Segunda etapa por tienda:** coeficiente negativo = las tiendas con más de esa característica son más sensibles al precio.
- **WAPE por segmento:** dónde se equivoca el modelo (semanas con aviso, marcas, el 1% de mayor venta).
- **Importancia por permutación:** cuánto empeora el modelo si se desordena una variable.
- **Simulador:** margen extra por tienda y semana vs no hacer nada, para Tropicana 64 y para la categoría.

## 7. Limitaciones y riesgos

- Datos de los años 90 y de una sola cadena: se transfiere el método, no los números.
- `profit` sin documentación clara: el margen es una referencia.
- Sin efecto despensa ni entrada de marcas nuevas.
- Los árboles no extrapolan: subestiman promociones más extremas que las vistas en entrenamiento.

## 8. Próximos pasos

1. Agregar el rezago de la promoción para medir el efecto despensa.
2. Elasticidades jerárquicas (por tienda, con información compartida) para reducir ruido.
3. Recalibrar los rangos con predicción conformal.
4. Validar el escenario de aviso sin rebaja con un piloto por tiendas.

## 9. Reproducibilidad

- Semillas fijas (7 en gradient boosting y cuantiles; 1 y 3 en muestras para gráficos e importancia).
- Python 3.11 o superior, versiones en `requirements.txt`; datos con `src/descargar_datos.py`.
- El notebook corre en unos 3 a 5 minutos.
