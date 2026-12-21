# Documentación del análisis: clientes en riesgo

## 1. Objetivo

Describir la base de clientes (valor, retención, segmentos), anticipar qué clientes van a dejar de comprar y decidir a cuántos contactar en una campaña de retención, priorizando por valor en riesgo.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Online Retail, UCI Machine Learning Repository (Chen, 2015), licencia CC BY 4.0 |
| Periodo | 1 de diciembre de 2010 a 9 de diciembre de 2011 |
| Original | 541,909 líneas de factura |
| Después de limpiar | 391,030 líneas, 18,162 facturas, 4,321 clientes, £8.2 millones |
| Limpieza | Sin cliente (25% de líneas), cancelaciones, 5,563 líneas anuladas por una cancelación idéntica, códigos que no son productos, cantidades o precios no positivos |
| Particularidad | Muchos clientes son comercios mayoristas; diciembre 2011 solo tiene 9 días |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Quitar líneas anuladas por una cancelación idéntica | Solo quitar cancelaciones | Hay pedidos enormes anulados el mismo día (80 mil unidades); dejarlos distorsiona al “mejor cliente” |
| Cohortes mensuales sin diciembre 2011 | Incluirlo | Es un mes incompleto y bajaría artificialmente la última columna |
| RFM con quintiles y 8 segmentos con reglas | K-means | Las reglas son estables y negocio las entiende; K-means cambia con los datos |
| Abandono = no comprar en 90 días | 60 o 180 días | Los clientes frecuentes compran cada pocas semanas; en una empresa se acuerda con negocio |
| Fotos en fechas de corte (1 jun para entrenar, 10 set para probar) | Partición al azar | Evita fuga de información y prueba en un periodo distinto (con temporada de regalos) |
| Regresión logística como modelo final | Gradient boosting | Predijo mejor fuera de tiempo (AUC 0.75 vs 0.71) y es más estable con pocos miles de clientes |
| Variables en logaritmo y estandarizadas | Sin transformar | Montos y frecuencias muy asimétricos |
| No interpretar coeficientes uno por uno | Mostrar coeficientes | Hay multicolinealidad (recencia, antigüedad, frecuencia y monto se mueven juntas) |
| Valor en riesgo = probabilidad × valor esperado a 90 días | Ordenar solo por riesgo | Prioriza a quien más cuesta perder |
| Supuestos de campaña explícitos + tabla de sensibilidad | Un solo número | La recomendación depende de supuestos que negocio debe validar |

## 4. Supuestos

- 90 días sin comprar es abandono para este negocio.
- El valor futuro de un cliente se parece a su gasto diario histórico × 90.
- Campaña: £15 por cliente, reduce el riesgo en 20% de su valor, margen bruto de 30%.
- El comportamiento al 10 de diciembre se parece al de setiembre (modelo final entrenado con la foto más reciente con etiqueta).

## 5. Validación

| Medida | Resultado | Lectura |
| --- | --- | --- |
| AUC prueba fuera de tiempo | Logística 0.75 · gradient boosting 0.71 · regla de recencia 0.68 | El modelo ordena mejor que mirar solo los días sin comprar |
| PR-AUC | 0.64 vs 0.43 al azar | Mejora clara sobre el azar |
| Curva de ganancia | Top 20% alcanza 32% de los que abandonan (azar 20%, máximo 46%) | Mejora real, no mágica |
| Calibración | Sobreestima un poco el riesgo en temporada de regalos | Para ordenar no afecta; para calcular dinero, recalibrar |
| Sensibilidad de la campaña | De 34 a 1,725 clientes según efecto y costo | El número a contactar depende mucho de los supuestos |

## 6. Cómo leer los resultados

- **Tabla de limpieza:** cuántas filas quita cada regla y por qué.
- **Cohortes:** % de clientes de cada mes de primera compra que vuelve en el mes N.
- **Segmentos RFM:** % de clientes vs % de ingresos, con acción sugerida.
- **Abandono por grupos:** tasa real por número de compras y por días sin comprar; es la forma de explicar el modelo a negocio.
- **Matriz riesgo-valor:** 4 cuadrantes; la lista final se ordena por valor en riesgo, no por cuadrante.
- **Curva de campaña:** ganancia neta acumulada al ir sumando clientes; el máximo indica a cuántos contactar.

## 7. Limitaciones y riesgos

- Un solo año con estacionalidad muy marcada.
- Solo clientes registrados.
- Clientes mayoristas: las reglas cambiarían con consumidores finales.
- Los supuestos de la campaña son ilustrativos; el efecto real se mide con un grupo de control.

## 8. Próximos pasos

1. Campaña con 20% de grupo de control al azar dentro de la lista.
2. Modelos de valor de vida del cliente (BG/NBD y Gamma-Gamma).
3. Reentrenar mensualmente y recalibrar las probabilidades.
4. Armar el dashboard en Power BI con la guía incluida.

## 9. Reproducibilidad

- Semilla fija en el gradient boosting (1).
- Python 3.11 o superior, versiones en `requirements.txt`; datos con `src/preparar_datos.py`.
- El notebook corre en unos 2 a 3 minutos.
