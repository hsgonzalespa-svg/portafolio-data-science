"""Lectura de la configuración y del periodo de corte."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[2]


@dataclass
class Corte:
    """Mes de corte (último mes cerrado) y fechas que se derivan de él."""

    anio: int
    mes: int

    @classmethod
    def desde_texto(cls, texto: str) -> "Corte":
        anio, mes = texto.split("-")
        return cls(int(anio), int(mes))

    @property
    def etiqueta(self) -> str:
        return f"{self.anio:04d}-{self.mes:02d}"

    @property
    def fin_de_mes(self) -> date:
        siguiente = date(self.anio + (self.mes == 12), self.mes % 12 + 1, 1)
        return date.fromordinal(siguiente.toordinal() - 1)


def cargar_config(ruta: str | Path, corte: str | None = None) -> dict:
    with open(ruta, encoding="utf-8") as f:
        config = yaml.safe_load(f)
    if corte:
        config["corte"] = corte
    config["_corte"] = Corte.desde_texto(config["corte"])
    for clave, valor in config["rutas"].items():
        ruta_abs = Path(valor)
        config["rutas"][clave] = ruta_abs if ruta_abs.is_absolute() else RAIZ / ruta_abs
    return config
