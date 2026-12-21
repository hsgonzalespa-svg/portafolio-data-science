# Análisis de canasta y recomendador de productos

**Resultado:** en un año de compras de una tienda online (18 mil compras, 1,783 productos analizados), **12,872 pares de productos** se compran juntos más de lo que explica el azar, con corrección por comparaciones múltiples. Separo las variantes del mismo producto de la venta cruzada entre productos distintos, que es la que sirve para packs. Un recomendador de **filtrado colaborativo ítem a ítem**, evaluado con compras futuras reales, acierta con **40% de los clientes** frente a 29% de “lo más vendido”, recupera más del doble de productos nuevos comprados y recomienda **33% del catálogo** frente a 3%.

![Resultados del recomendador](reports/figuras/recomendador_resultados.png)

## El problema de negocio

En retail y e-commerce, crecer el ticket y hacer que el cliente descubra productos depende de saber **qué va con qué** (packs, ubicación, “frecuentemente comprados juntos”) y **qué recomendar a cada cliente** (correos, “te puede interesar”).

## Datos

**Online Retail** (UCI Machine Learning Repository, Chen, 2015, CC BY 4.0): facturas de diciembre 2010 a diciembre 2011 de una tienda online del Reino Unido de regalos y artículos para el hogar. Limpieza documentada en el notebook.

## Qué hice

1. **Reglas de asociación** con matrices dispersas: soporte, confianza y lift de 1.6 millones de pares posibles.
2. **Prueba hipergeométrica** (equivalente a Fisher) con **corrección de Bonferroni** para quedarme solo con patrones que no son azar.
3. **Separación de variantes vs venta cruzada** con similitud de descripciones, validada mirando ejemplos.
4. **Tabla “frecuentemente comprados juntos”** para los 20 productos más vendidos.
5. **Recomendador ítem a ítem** (similitud coseno) contra 2 baselines de popularidad.
6. **Evaluación como en producción:** entreno hasta setiembre de 2011 y mido aciertos en octubre a diciembre con tasa de acierto, recall, precisión y cobertura del catálogo, a 10 recomendaciones.

## Resultados del recomendador

| Modelo | Acierto @10 | Recall @10 | Precisión @10 | Cobertura del catálogo |
| --- | --- | --- | --- | --- |
| Lo más vendido | 29% | 1.9% | 4.1% | 3% |
| Lo más vendido (60 días) | 36% | 2.6% | 5.5% | 3% |
| **Filtrado colaborativo** | **40%** | **4.5%** | **7.2%** | **33%** |

*1,739 clientes con historia y con al menos un producto nuevo comprado entre octubre y diciembre de 2011.*

## Cómo lo usaría el negocio

- **Packs** de temporada con los pares de venta cruzada de soporte alto.
- **Bloque “frecuentemente comprados juntos”** en la página de producto.
- **Correo mensual personalizado** con el recomendador.
- El impacto real de cada uno se mide con un **A/B test**, no con la evaluación offline.

## Documentación

La [documentación del análisis](docs/documentacion_analisis.md) explica las decisiones de método, supuestos, validación, cómo leer los resultados y las limitaciones.

## Cómo correrlo

Descarga “Online Retail” del UCI Machine Learning Repository, guarda `Online Retail.xlsx` en `data/raw/` y corre:

```
pip install -r requirements.txt
python src/preparar_datos.py
jupyter notebook notebooks/canasta_recomendacion.ipynb
```

## Estructura

```
├── data/
│   ├── raw/          # datos descargados (no se suben)
│   └── processed/    # reglas y tabla de comprados juntos
├── docs/documentacion_analisis.md
├── notebooks/canasta_recomendacion.ipynb
├── reports/
│   ├── canasta_recomendacion.html
│   └── figuras/
├── src/preparar_datos.py
└── requirements.txt
```
