# Marketing Mix Modeling: ¿cuánto vende cada canal y cómo repartir el presupuesto?

**Resultado:** construí desde cero un Marketing Mix Model con arrastre (adstock) y saturación (curva de Hill) para 5 canales de medios. Predice semanas que no vio con **7.2% de error**. El canal de buscadores está saturado: su ROAS promedio es 3.5, pero el siguiente dólar devuelve solo **0.7**. Pasando 30% de buscadores a prensa, Facebook y TV con el mismo gasto total, el modelo estima **+0.76 millones de ventas al año**, con 83% de probabilidad de que el efecto sea positivo. Recomiendo validarlo con un geo-experimento antes de escalarlo.

![Retorno por canal](reports/figuras/roas_por_canal.png)

## El problema de negocio

En consumo masivo, la mayor parte de la inversión va a medios que no se miden con clics (TV, vía pública, prensa), y cada plataforma digital se atribuye sus propias ventas. Marketing necesita una medición independiente para saber qué canal rinde más y cómo repartir el presupuesto del próximo año.

## Datos

Dataset de ejemplo que publica Meta con su herramienta de MMM, **Robyn** (licencia MIT): 208 semanas de una marca simulada, con ventas, inversión en 5 canales, ventas de la competencia, newsletter y eventos.

## Qué hice

1. **Exploración:** inversión por canal, ventas en el tiempo y correlación entre canales (multicolinealidad).
2. **Transformaciones de medios:** adstock geométrico y curva de Hill, implementadas desde cero.
3. **Modelo:** regresión con coeficientes de medios no negativos (`lsq_linear`) y base con tendencia, estacionalidad, competencia, newsletter y eventos.
4. **Hiperparámetros** (arrastre, forma y saturación por canal) elegidos con validación cruzada en el tiempo; prueba final con 32 semanas no usadas.
5. **Descomposición** de las ventas por canal, **ROAS** y **ROAS marginal**.
6. **Incertidumbre** con bootstrap por bloques de 8 semanas.
7. **Curvas de respuesta** por canal.
8. **Optimización del presupuesto** con SciPy (mismo gasto total, cada canal entre −30% y +30%) y probabilidad de que el beneficio sea positivo.

## Resultados

| Canal | Inversión último año | ROAS | ROAS marginal | IC 90% del ROAS |
| --- | --- | --- | --- | --- |
| Prensa | 140 mil | 25.6 | 11.3 | 1.9 a 75 |
| Facebook | 106 mil | 11.9 | 6.1 | 0 a 43 |
| Vía pública | 456 mil | 5.2 | 3.7 | 0.1 a 12 |
| TV | 591 mil | 4.5 | 4.1 | 3.1 a 6.6 |
| Buscadores | 494 mil | 3.5 | 0.7 | 0 a 29 |

![Reasignación sugerida](reports/figuras/reasignacion_presupuesto.png)

## Recomendación

1. **No subir buscadores:** está saturado.
2. **Probar la reasignación con un geo-experimento:** subir prensa, Facebook y TV y bajar buscadores en algunas regiones, con otras como control.
3. **Medir los canales chicos con experimentos:** sus ROAS altos vienen con intervalos muy amplios.

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica cada decisión de método y sus alternativas, los supuestos, la validación, cómo leer cada resultado y las limitaciones.

## Cómo correrlo

```
pip install -r requirements.txt
python src/descargar_datos.py
jupyter notebook notebooks/marketing_mix_modeling.ipynb
```

## Estructura

```
├── data/raw/                          # datos descargados (no se suben)
├── docs/documentacion_analisis.md
├── notebooks/marketing_mix_modeling.ipynb
├── reports/
│   ├── marketing_mix_modeling.html
│   └── figuras/
├── src/descargar_datos.py
└── requirements.txt
```
