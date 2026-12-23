#!/usr/bin/env bash
# Corre el engine para el mes que se acaba de cerrar y regenera el dashboard.
# Ejemplo de programación mensual con cron (día 2 de cada mes a las 6:00):
#   0 6 2 * * cd /ruta/engine-kpis-banca-pyspark && ./scripts/correr_corte.sh >> logs/engine.log 2>&1
set -euo pipefail
CORTE="${1:-$(date -d "$(date +%Y-%m-01) -1 month" +%Y-%m)}"
python -m src.engine.run --corte "$CORTE"
python src/reportes.py
