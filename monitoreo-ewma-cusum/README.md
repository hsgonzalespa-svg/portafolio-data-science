# Alertas tempranas para un modelo de pronóstico: EWMA y CUSUM

**Resultado:** construí un sistema de alertas para 913 series de pronóstico de demanda (tienda × marca) y comparé 3 métodos de control estadístico con **la misma tasa de falsas alarmas**. CUSUM detecta 3 de cada 4 caídas de ventas de 50% en 14 semanas; EWMA queda cerca y el umbral fijo semanal casi no detecta nada. A nivel de marca encontré un corrimiento real: el modelo pronostica de más la marca propia de la cadena en las últimas semanas, sin que haya promociones de por medio.

![Detección por método](reports/figuras/deteccion_por_metodo.png)

## El problema de negocio

Un modelo de pronóstico en producción se degrada sin avisar (entra un competidor, cambia el surtido, una tienda entra en obras). Si nadie lo nota, abastecimiento sigue pidiendo con un pronóstico que ya no sirve. El reto es separar el **ruido normal** de un **cambio persistente**, en cientos de series a la vez, sin llenar al equipo de alertas falsas.

Es la continuación de mi [proyecto de demanda y promociones](../demanda-promociones-jugo): uso sus pronósticos fuera de muestra (40 semanas que el modelo no vio).

## Qué hice

1. **Error a monitorear:** error logarítmico por serie y semana, estandarizado con lo normal de cada serie (Fase I, semanas 121 a 132) usando una medida robusta (MAD).
2. **Diagnóstico:** el error tiene colas pesadas (por las promociones gigantes) y autocorrelación, así que **los umbrales de manual no sirven**: con ellos, la mitad de las series daría alguna alerta en 6 meses.
3. **Calibración justa:** ajusté Shewhart, EWMA y CUSUM para que solo el 10% de las series dé alguna alerta en 28 semanas.
4. **Experimento controlado:** inyecté caídas de ventas de 10%, 20%, 30% y 50% en 80 series al azar desde la semana 147, 30 repeticiones, y medí detección, demora y falsas alarmas.
5. **Curva de compromiso:** cuánto sube la detección si el equipo acepta revisar más alertas.
6. **Monitoreo por marca** con EWMA, separando las semanas de promociones planificadas.
7. **Panel de alertas** semanal con dirección del cambio, desvío reciente y acción sugerida.
8. **Diseño para producción:** tablas Medallion (bronce, plata, oro), proceso de revisión con el equipo y métricas del propio sistema.

## Resultados

| Caída inyectada | Shewhart | EWMA | CUSUM |
| --- | --- | --- | --- |
| 20% | 4% | 12% | 14% |
| 30% | 5% | 25% | 32% |
| 50% | 17% | 67% | 75% |

*% de series con la caída detectada en 14 semanas, con 10% de series con falsas alarmas.*

![Compromiso entre alertas y detección](reports/figuras/compromiso_alertas_deteccion.png)

## Conclusiones

- **CUSUM como método principal por serie:** es el que más detecta y dice hacia dónde se movió la venta.
- **EWMA por marca o zona:** el ruido de cada tienda se compensa y aparecen corrimientos que una serie sola no muestra.
- **Separar los eventos planificados** (promociones) del monitoreo, o el sistema alerta sobre lo que el equipo ya sabe.
- **El número de alertas es una decisión de negocio:** la curva de compromiso muestra el costo de cada opción.

## Limitaciones

Las caídas inyectadas son instantáneas y constantes (en la realidad pueden ser graduales). Calibré los umbrales con las mismas semanas del experimento; en producción se calibran con un periodo anterior.

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica cada decisión de método y sus alternativas, los supuestos, la validación, cómo leer cada resultado y las limitaciones.

## Cómo correrlo

Primero corre el notebook del proyecto de demanda, que genera `pronosticos_fuera_de_muestra.csv`, y cópialo a `data/raw/`.

```
pip install -r requirements.txt
jupyter notebook notebooks/monitoreo_ewma_cusum.ipynb
```

## Estructura

```
├── data/
│   ├── raw/pronosticos_fuera_de_muestra.csv   # viene del proyecto de demanda
│   └── processed/panel_alertas_semana_160.csv
├── docs/documentacion_analisis.md
├── notebooks/monitoreo_ewma_cusum.ipynb
├── reports/
│   ├── monitoreo_ewma_cusum.html
│   └── figuras/
└── requirements.txt
```
