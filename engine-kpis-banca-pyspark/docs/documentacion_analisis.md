# Documentación del análisis: engine de KPIs y campañas para banca

## 1. Objetivo

Automatizar el reporte mensual de KPIs por producto (activos y pasivos), diagnosticar oportunidades y armar listas de clientes para campañas puntuales, con un proceso que se pueda volver a correr cada mes cambiando solo la fecha de corte.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Berka Dataset, PKDD'99 Discovery Challenge (Berka, 1999). Registros reales y anonimizados de un banco checo |
| Periodo | Enero de 1993 a diciembre de 1998 |
| Tamaño | 1,056,320 movimientos, 4,500 cuentas, 5,369 clientes, 682 préstamos, 892 tarjetas, 6,471 órdenes permanentes, 77 distritos |
| Moneda | Coronas checas (CZK) |
| Particularidades | Códigos en checo; fechas como número YYMMDD; sexo y fecha de nacimiento codificados en un solo número; orden de los movimientos dentro de un día no confiable |

## 3. Arquitectura del engine

| Capa | Qué hace | Dónde |
| --- | --- | --- |
| Bronze | Lee los archivos originales con esquema explícito (sin inferir tipos) | `src/engine/ingesta.py` |
| Silver | Limpia, traduce códigos a nombres de negocio, deriva sexo y edad, reconstruye el saldo diario | `src/engine/ingesta.py` |
| Calidad | 14 controles; se detiene si falla uno crítico | `src/engine/calidad.py` |
| Gold | KPIs en Spark SQL, un archivo por paso, parametrizados por el corte | `sql/*.sql`, `src/engine/consultas.py` |
| Modelo | Riesgo de impago con MLlib (regresión logística y validación cruzada) | `src/engine/modelo_riesgo.py` |
| Campañas | Reglas, prioridad, tope y riesgo máximo definidos en la configuración | `config/engine.yaml`, `src/engine/campanas.py` |
| Salida | Parquet por corte, csv para el dashboard y manifiesto de la corrida | `src/engine/exportar.py` |

## 4. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Esquema explícito al leer | Inferir el esquema | Más rápido en archivos grandes y evita que un cambio en el archivo cambie tipos sin aviso |
| Reglas de negocio en SQL y parámetros en YAML | Todo en Python | Negocio puede leer y revisar las reglas; cambiar una campaña no requiere tocar código |
| Panel cuenta × mes con meses sin movimientos | Solo meses con movimientos | Sin los meses vacíos, el saldo de fin de mes y las cuentas inactivas quedan mal |
| Saldo diario reconstruido | Ordenar por `trans_id` | Ordenando por `trans_id` solo cuadra 50% de los movimientos; reconstruyendo apertura y cierre de cada día cuadra 94% de los días |
| Umbral de conciliación de 90% | 99% | El 6% que no cuadra son días cuyo orden no se puede reconstruir; el control sigue detectando un problema mayor (por ejemplo, un archivo cortado) |
| Mora por cosecha | Mora mes a mes | El estado de cada préstamo es el del final de la base; no hay historia de atrasos |
| Saldo de préstamo = monto − cuotas pagadas | Tabla de amortización | La base no trae la tasa; es una estimación del capital pendiente |
| "Préstamo en otro banco" solo si la cuenta nunca tuvo préstamo con nosotros | Toda orden de pago de préstamo | 682 de las 717 órdenes pagan nuestro propio préstamo (mismo monto que la cuota) |
| Variables de los 6 meses previos al desembolso | Variables al final de la base | Evita usar información posterior al préstamo (fuga de información) |
| Regresión logística | Gradient boosting | Solo 76 préstamos malos; un modelo simple y regularizado es más estable y explicable |
| Modelo como filtro de riesgo | Modelo de aprobación | Pocos datos y antiguos; la aprobación real usa políticas y buró |
| Monto ofertable = 30% del ingreso menos pagos fijos, a 36 meses | Monto fijo | Escala con la capacidad de pago; se presenta como referencial |

## 5. Validación

- **Calidad:** llaves únicas, integridad entre tablas, nulos, montos y conciliación de saldos, en cada corrida (`tablas/controles_calidad.json`).
- **Pruebas unitarias:** `tests/test_engine.py` prueba fechas, traducción de códigos y la reconstrucción del saldo diario con el caso real de fin de mes.
- **Modelo:** AUC de 0.87 en validación cruzada de 5 particiones, eligiendo la regularización entre 3 valores (`tablas/modelo_riesgo.json`).
- **Coherencia:** el número de cuentas, préstamos y tarjetas de los KPIs coincide con los archivos originales.

## 6. Cómo leer los resultados

- `var_saldo_mensual` cae cerca de 19% todos los eneros y se recupera en febrero: no usar enero contra diciembre para medir captación sin revisar ese patrón.
- La cosecha 1998 se ve sana porque sus préstamos son jóvenes, no porque sean mejores.
- La prioridad de las campañas mezcla valor y riesgo (`monto × (1 − probabilidad de impago)`); el orden sirve para decidir a quién llamar primero.

## 7. Limitaciones

Datos de los 90 y de un solo banco. Sin tasas de interés, sin historia de atrasos y con solo 76 préstamos malos. Las órdenes permanentes no tienen fecha, así que se toman como vigentes al corte. Los montos ofertables son referenciales.
