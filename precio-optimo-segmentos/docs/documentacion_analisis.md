# Documentación del análisis: precio óptimo, rebajas y segmentos

## 1. Objetivo

Medir la sensibilidad al precio de los hogares y cómo cambia entre segmentos; evaluar si las rebajas profundas de la marca líder pagan; encontrar el precio óptimo de su barra y su pote; y medir el valor de dirigir las rebajas a los segmentos sensibles.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Margarine (Allenby y Rossi, 1991, *Marketing Science*), distribuido en el paquete de R `bayesm` |
| Tamaño | 4,470 compras de 516 hogares (mediana de 7 compras por hogar, máximo 43) |
| Variables | Marca elegida, precio de las 10 marcas en cada compra, ingreso, tamaño de familia, estudios, tipo de trabajo y jubilación |
| Calidad | Sin nulos. 212 filas idénticas que son compras reales repetidas (mismo hogar, marca y precios) |
| Particularidades | Imperial barra (1.7%) y marca propia pote (0.7%) tienen muy pocas compras; sus estimaciones son inestables |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Logit multinomial (modelo de elección) | Regresión de ventas agregadas | Tengo cada compra con el precio de todas las marcas: el logit usa la decisión individual y da disposición a pagar directamente |
| Programar la verosimilitud y el gradiente con NumPy y optimizar con SciPy | Paquetes como `pylogit` o `biogeme` | Control total y fácil de explicar; el gradiente analítico hace la optimización rápida y estable |
| Precio como variable común a todas las marcas | Un coeficiente de precio por marca | Con 10 marcas y poca variación de precio en algunas (Fleischmann's casi no cambia) un coeficiente por marca sería inestable |
| Clases latentes con EM | Logit mixto con coeficientes continuos, segmentar por demografía | Los segmentos son fáciles de usar para negocio; la demografía separa poco el comportamiento |
| Varios arranques del EM | Un solo arranque | El EM puede quedar en un óptimo local |
| Partición 70/15/15 dentro de cada hogar | Separar hogares completos | Simula clientes con historial, que es el caso de uso (cupones dirigidos por historial). Separar hogares mediría otra cosa: clientes nuevos |
| Elegir K con log loss en validación (mejora menor a 2%) | Solo BIC | El BIC sigue bajando hasta 7 segmentos; el log loss mide lo que importa: predecir compras no vistas |
| Simular sobre las 4,470 compras reales | Simular a precios promedio | Respeta las rebajas reales de la competencia en cada compra y el segmento de cada hogar |
| Margen por cada 1,000 compras de la categoría | Margen total en dólares | No hay tamaño de mercado; la comparación entre políticas no lo necesita |
| Optimizar barra y pote juntos | Optimizar cada uno por separado | Se canibalizan: el óptimo de uno depende del otro |
| Bootstrap por hogares | Bootstrap por compras | Las compras de un mismo hogar no son independientes |

## 4. Supuestos

- Margen bruto de Parkay de 40% sobre su precio regular (costo de la barra US$ 0.37, del pote US$ 0.65). Pruebo 30% y 50%.
- El costo no cambia con el volumen y la marca paga todo el descuento de la rebaja.
- Elección condicional: el hogar ya decidió comprar margarina; una rebaja no agranda la categoría ni adelanta compras.
- Los precios de la competencia no reaccionan a Parkay, salvo en el escenario explícito de la marca propia.
- Los segmentos y preferencias son estables en el periodo de los datos.

## 5. Validación

| Medida | Resultado | Lectura |
| --- | --- | --- |
| Log loss en prueba | 1.22 (5 segmentos) vs 1.69 (logit simple) vs 1.87 (participación de mercado) | Los segmentos predicen mucho mejor compras no vistas |
| Acierto en prueba | 58% vs 47% vs 38% | Hay 10 marcas posibles |
| Calibración | Participación predicha a 1 punto o menos de la real en todas las marcas | Sirve para simular escenarios |
| Certeza de asignación a segmentos | 90% en promedio | Los segmentos están bien separados |
| Error estándar del precio (logit simple) | 0.21 sobre un coeficiente de −6.8 | Mucha información sobre la sensibilidad al precio |
| Bootstrap (30 réplicas, 5%–95%) | Piso: +58% a +73%; precio óptimo barra US$ 0.61–0.64; pote US$ 0.96–1.16 | La recomendación del piso es sólida; el precio del pote es lo menos preciso |
| Sensibilidad al costo | Piso: +35% a +177% con márgenes de 50% a 30% | La dirección no depende del supuesto; el tamaño sí |

## 6. Cómo leer los resultados

- **Coeficiente de precio:** cuánto baja la "utilidad" por cada dólar. Más negativo = más sensible.
- **Disposición a pagar (DAP):** constante de la marca dividida entre el valor absoluto del coeficiente de precio. Es cuánto más que la genérica en barra pagaría el consumidor por esa marca.
- **Elasticidad en el logit:** propia = β · precio · (1 − participación); con segmentos la calculo numéricamente subiendo 1% el precio.
- **Matriz de elasticidades:** cada celda dice cuánto cambia la participación de la fila si sube 1% el precio de la columna. Positivo = sustitutos.
- **Curva del piso:** cada punto es una política "Parkay barra nunca baja de X". Muestra el margen y la participación que resultan.
- **Precio por segmento:** es una cota superior; en góndola no se puede cobrar distinto, pero sí dirigir cupones, packs o canales.

## 7. Limitaciones

- Sin costos reales ni datos de quién financia las rebajas.
- Sin exhibiciones ni avisos: si su efecto se carga al precio, el modelo sobreestima la respuesta a las rebajas, lo que refuerza la conclusión.
- Sin opción de no comprar ni cantidad comprada: subestima algo el beneficio de las promociones (crecimiento de la categoría).
- Supuesto IIA dentro de cada segmento (las marcas compiten en proporción a su participación); la mezcla de segmentos lo relaja a nivel total.
- Datos de EE.UU. de inicios de los 90: se transfiere el método, no los números.
