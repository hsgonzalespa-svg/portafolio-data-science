"""Descarga el Berka Dataset (PKDD'99 Discovery Challenge) en data/raw/.

Es el registro real y anonimizado de un banco checo entre 1993 y 1998:
4,500 cuentas, 5,369 clientes, 1,056,320 movimientos, 682 préstamos y 892 tarjetas.
"""
from pathlib import Path
from urllib.request import urlretrieve

BASE = "https://raw.githubusercontent.com/jlacko/berka-dataset/master/"
ARCHIVOS = ["account", "card", "client", "disp", "district", "loan", "order", "trans"]

def main() -> None:
    destino = Path(__file__).resolve().parents[1] / "data" / "raw"
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ARCHIVOS:
        archivo = destino / f"{nombre}.asc"
        if archivo.exists():
            print(f"ya existe {archivo.name}")
            continue
        print(f"descargando {archivo.name}...")
        urlretrieve(BASE + f"{nombre}.asc", archivo)
    print("listo")

if __name__ == "__main__":
    main()
