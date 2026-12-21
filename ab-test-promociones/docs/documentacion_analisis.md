# Documentación del análisis: A/B test de 3 promociones

## 1. Objetivo

Decidir qué promoción lanzar en todas las tiendas, con evidencia de un experimento aleatorizado, y estimar cuánto más vende frente a las otras.

## 2. Datos

| Aspecto | Detalle |
| --- | --- |
| Fuente | Fast Food Marketing Campaign A/B Test, dataset público de Kaggle (`WA_Marketing-Campaign.csv`) |
| Tamaño | 548 filas: 137 tiendas × 4 semanas, 10 mercados |
| Variables | Mercado, tamaño de mercado, tienda, antigüedad de la tienda, promoción (1, 2 o 3), semana, ventas en miles |
| Calidad | Sin valores faltantes ni duplicados |
| Particularidad | Dentro de cada mercado las tiendas venden casi igual (R² de 0.98 con efectos de mercado): probablemente es un dataset de práctica |

## 3. Decisiones de método

| Decisión | Alternativas | Por qué esta |
| --- | --- | --- |
| Analizar por tienda (promedio de 4 semanas) | Analizar las 548 filas | El azar se aplicó a tiendas; tratar filas como independientes es pseudorreplicación e infla la significancia |
| Chequeo de sample ratio mismatch (chi-cuadrado) | No chequear | Un reparto desbalanceado de tiendas indica un problema en la asignación |
| Chequeos de balance (tamaño de mercado, antigüedad) | No chequear | Confirma que la aleatorización funcionó antes de mirar resultados |
| ANOVA + Kruskal-Wallis, luego Welch de a pares con Bonferroni | Solo pruebas t sin corrección | 3 comparaciones a la vez aumentan el riesgo de falsos positivos; Welch no asume varianzas iguales |
| Regresión con efectos fijos de mercado | Comparación simple de promedios | Los mercados venden muy distinto; compararse dentro del mercado quita ese ruido (la misma idea que la estratificación o CUPED) |
| Errores robustos agrupados por tienda (modelo por fila) | Errores clásicos | Confirma el resultado con las 4 semanas sin fingir independencia |
| Cálculo de poder y efecto mínimo detectable | No calcularlo | Dice qué diferencias podía ver el test y cuántas tiendas haría falta para ver diferencias menores |
| Simulación de “mirar cada día” (2,000 pruebas A/A) | Solo explicarlo | Muestra con números por qué detener el test antes infla los falsos positivos |

## 4. Supuestos

- La asignación de promociones fue realmente al azar por tienda (los chequeos lo respaldan).
- Las tiendas no se influyen entre sí (sin contagio entre grupos).
- 4 semanas representan el efecto de la promoción, sin efecto novedad (las ventas semanales son estables).
- Ventas en miles de una moneda no indicada.

## 5. Validación

| Chequeo | Resultado | Lectura |
| --- | --- | --- |
| Sample ratio mismatch | p = 0.89 | El reparto de tiendas entre grupos es el esperado |
| Balance de tamaño de mercado / antigüedad | p = 0.88 / 0.56 | Los grupos son comparables |
| ANOVA / Kruskal-Wallis | p = 0.004 / 0.0002 | Hay diferencias entre promociones |
| Levene | p = 0.63 | Varianzas similares |
| Efecto mínimo detectable | 21% (unas 45 tiendas por grupo) | El test simple no ve diferencias menores; la regresión por mercado sí |
| Simulación de mirar cada día | 5% de falsos positivos al final vs 28% mirando a diario | Justifica fijar la duración antes de empezar |

## 6. Cómo leer los resultados

- **Diferencia por tienda y semana:** cuántas ventas (en miles) más o menos vende una tienda con esa promoción que con la promoción 1, en el mismo mercado.
- **Intervalo de confianza 95%:** el rango plausible del efecto real. Si no cruza el cero, la diferencia es estadísticamente clara.
- **Lift %:** la diferencia en porcentaje sobre la promoción de referencia.
- **Traducción a dinero:** diferencia × 137 tiendas × 4 semanas; sirve para comparar contra el costo de cada promoción.

## 7. Limitaciones y riesgos

- Sin costo, margen ni ventas de otros productos: se mide venta, no ganancia, ni canibalización.
- Datos muy limpios para ser reales: con datos reales los intervalos serían más anchos.
- 4 semanas no muestran el efecto de largo plazo ni la fatiga de la promoción.
- Pocos mercados por tamaño: no alcanza para recomendar una promoción distinta por segmento.

## 8. Próximos pasos

1. Sumar costo de cada promoción para comparar la 1 con la 3 por ganancia.
2. Si se quiere segmentar, diseñar un test estratificado por tamaño de mercado con el tamaño de muestra calculado antes.
3. Medir canibalización con las ventas de otros productos de la carta.

## 9. Reproducibilidad

- Semilla fija en la simulación de mirar cada día.
- Python 3.11 o superior, versiones en `requirements.txt`.
- El notebook corre en menos de 1 minuto.
