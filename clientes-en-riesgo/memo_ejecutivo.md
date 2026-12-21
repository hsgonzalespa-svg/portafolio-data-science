# Memo: clientes en riesgo y plan de retención

**Para:** Gerencia Comercial y CRM · **De:** Hillary Gonzales, Customer Analytics · **Datos:** compras de clientes registrados, diciembre 2010 a diciembre 2011

## Recomendación

Lanzar una campaña de retención para los **496 clientes con más valor en riesgo** (11% de la base), con un **grupo de control** al azar para medir el resultado. Con los supuestos de abajo, la campaña deja una ganancia neta esperada de **£5,800** sobre un costo de **£7,400**.

## Por qué

1. **El ingreso depende de pocos clientes.** El 20% de los clientes genera el 73% de los ingresos. Perder a uno grande cuesta lo mismo que perder a decenas de clientes chicos.
2. **La segunda compra es el punto débil.** Solo 1 de cada 5 clientes nuevos vuelve a comprar al mes siguiente. Quien compra 5 veces o más casi no abandona.
3. **Podemos anticipar el abandono.** Un modelo validado en un periodo que no vio al entrenar ordena a los clientes por riesgo mejor que la regla de “días sin comprar”: contactando al 20% más riesgoso llegamos al 32% de los que se iban a ir.
4. **La porción más grande del valor en riesgo (36%) está en clientes grandes con riesgo moderado,** no en los de riesgo alto. Por eso la lista se ordena por valor en riesgo (riesgo × valor esperado).

## Plan

| Grupo | Clientes | Acción |
| --- | --- | --- |
| Lista de campaña (mayor valor en riesgo) | 496 | Llamada del ejecutivo + beneficio de envío o descuento. 20% al azar queda como control |
| Clientes nuevos (primeros 30 días) | Todos los que llegan | Incentivo automático a la segunda compra |
| Campeones | 1,114 | Atención preferente, sin descuentos |

## Supuestos y riesgos

- Costo de £15 por cliente contactado, la campaña reduce el riesgo en 20% de su valor y el margen bruto es 30%. **Si el efecto real es la mitad**, conviene contactar solo a unos 100 clientes (ver la tabla de sensibilidad en el notebook).
- El modelo sobreestima un poco el riesgo en temporada de regalos; se reentrena cada mes.
- El análisis cubre solo a clientes registrados (75% de las líneas de venta).

## Cómo sabremos si funcionó

A los 90 días comparamos compras e ingresos entre contactados y grupo de control. La diferencia es el efecto real de la campaña, y con ese número se decide si se escala.
