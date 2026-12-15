"""Descarga los módulos de EMICRON 2022 a 2025 (DANE, microdatos) y anota tamaño y SHA-256.

Uso: python -I src/emicron/descargar.py data/raw/emicron
Los zip se guardan tal cual (datos no confiables): no se descomprimen ni se ejecuta nada de ellos.
User-Agent genérico. Reanudable: un archivo ya bajado con tamaño > 0 no se vuelve a pedir.
"""
import csv
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

URL = "https://microdatos.dane.gov.co/index.php/catalog/{c}/download/{i}"
# año, catálogo, id, módulo (nombre corto propio; el nombre original queda en el manifiesto)
ARCHIVOS = [
    (2025, 914, 24775, "capital_social"), (2025, 914, 24776, "caracteristicas"),
    (2025, 914, 24777, "costos"), (2025, 914, 24778, "emprendimiento"),
    (2025, 914, 24779, "identificacion"), (2025, 914, 24780, "inclusion_financiera"),
    (2025, 914, 24781, "propietario"), (2025, 914, 24782, "personal_ocupado"),
    (2025, 914, 24783, "sitio"), (2025, 914, 24784, "tic"), (2025, 914, 24785, "ventas"),
    (2024, 875, 24185, "capital_social"), (2024, 875, 24186, "caracteristicas"),
    (2024, 875, 24187, "costos"), (2024, 875, 24188, "emprendimiento"),
    (2024, 875, 24189, "identificacion"), (2024, 875, 24190, "inclusion_financiera"),
    (2024, 875, 24191, "propietario"), (2024, 875, 24192, "personal_ocupado"),
    (2024, 875, 24193, "sitio"), (2024, 875, 24194, "tic"), (2024, 875, 24195, "ventas"),
    (2024, 875, 24196, "factores_departamental"),
    (2023, 832, 23526, "capital_social"), (2023, 832, 23527, "caracteristicas"),
    (2023, 832, 23528, "costos"), (2023, 832, 23529, "emprendimiento"),
    (2023, 832, 23530, "identificacion"), (2023, 832, 23531, "inclusion_financiera"),
    (2023, 832, 23536, "propietario"), (2023, 832, 23532, "personal_ocupado"),
    (2023, 832, 23533, "sitio"), (2023, 832, 23534, "tic"), (2023, 832, 23535, "ventas"),
    (2023, 832, 24179, "factores_departamental"),
    (2022, 796, 22671, "capital_social"), (2022, 796, 22672, "caracteristicas"),
    (2022, 796, 22673, "costos"), (2022, 796, 22674, "emprendimiento"),
    (2022, 796, 22675, "identificacion"), (2022, 796, 22676, "inclusion_financiera"),
    (2022, 796, 22681, "propietario"), (2022, 796, 22677, "personal_ocupado"),
    (2022, 796, 22678, "sitio"), (2022, 796, 22679, "tic"), (2022, 796, 22680, "ventas"),
    (2022, 796, 23114, "factores_departamental"),
]


def bajar(url: str, destino: Path) -> None:
    for intento in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=120) as r, open(destino.with_suffix(".part"), "wb") as f:
                while bloque := r.read(1 << 20):
                    f.write(bloque)
            destino.with_suffix(".part").replace(destino)
            return
        except Exception as e:  # noqa: BLE001 - reintento simple
            print(f"  reintento {intento + 1}: {e}", flush=True)
            time.sleep(5 * (intento + 1))
    raise RuntimeError(f"no se pudo bajar {url}")


def main(raiz: str) -> None:
    raiz = Path(raiz)
    filas = []
    for anio, cat, i, mod in ARCHIVOS:
        d = raiz / str(anio)
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"{mod}.zip"
        url = URL.format(c=cat, i=i)
        if not (f.exists() and f.stat().st_size > 0):
            bajar(url, f)
        datos = f.read_bytes()
        if datos[:2] != b"PK":
            raise RuntimeError(f"{f} no es un zip")
        filas.append([anio, cat, i, mod, url, len(datos), hashlib.sha256(datos).hexdigest()])
        print(anio, mod, len(datos), flush=True)
    with open(raiz / "manifiesto.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["anio", "catalogo", "id", "modulo", "url", "bytes", "sha256"])
        w.writerows(filas)


if __name__ == "__main__":
    main(sys.argv[1])
