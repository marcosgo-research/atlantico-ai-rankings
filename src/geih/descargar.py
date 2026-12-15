"""Descarga los microdatos mensuales de la GEIH marco 2018 desde el catálogo del DANE.

Uso:  python -I src/geih/descargar.py <carpeta_destino>      (p. ej. data/raw/geih/zips)

- Lista fija de recursos (catálogo, id de descarga, mes), leída de las páginas
  "Obtener microdatos" de microdatos.dane.gov.co el 2026-12-15.
- Cabecera User-Agent genérica; no se envía ningún dato personal.
- Los archivos descargados son datos no confiables: se guardan tal cual, nunca se
  descomprimen ni se ejecuta nada de ellos. El procesamiento los lee dentro del zip.
- Escribe <carpeta_destino>/manifiesto.csv con tamaño y SHA-256 de cada archivo.
"""
import csv
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (compatible; research-data-client/1.0)"
BASE = "https://microdatos.dane.gov.co/index.php/catalog/{cat}/download/{rid}"

# (periodo, catálogo, id de descarga, nombre publicado)
# 2021: el catálogo 701 trae los meses del marco 2005 (archivos mensuales de ~6 MB) y,
# aparte, los dos semestres de la encuesta paralela con el marco 2018. Solo se usan estos.
RECURSOS = [
    ("2021S1", 701, 22829, "GEIH - Marco-2018(I.Semestre).zip"),
    ("2021S2", 701, 22661, "GEIH_Marco_2018(II. semestre).zip"),
    ("2022-01", 771, 22688, "GEIH_Enero_2022_Marco_2018.zip"),
    ("2022-02", 771, 22689, "GEIH_Febrero_2022_Marco_2018.zip"),
    ("2022-03", 771, 22690, "GEIH_Marzo_2022_Marco_2018.zip"),
    ("2022-04", 771, 22894, "GEIH_Abril_2022_Marco_2018_Act.zip"),
    ("2022-05", 771, 22692, "GEIH_Mayo_2022_Marco_2018.zip"),
    ("2022-06", 771, 22693, "GEIH_Junio_2022_Marco_2018.zip"),
    ("2022-07", 771, 22694, "GEIH_Julio_2022_Marco_2018.zip"),
    ("2022-08", 771, 22695, "GEIH_Agosto_2022_Marco_2018.zip"),
    ("2022-09", 771, 22696, "GEIH_Septiembre_Marco_2018.zip"),
    ("2022-10", 771, 22697, "GEIH_Octubre_Marco_2018.zip"),
    ("2022-11", 771, 23016, "GEIH_Noviembre_2022_Marco_2018.act.zip"),
    ("2022-12", 771, 22699, "GEIH_Diciembre_2022_Marco_2018.zip"),
    ("2023-01", 782, 22349, "Enero.zip"),
    ("2023-02", 782, 22466, "Febrero.zip"),
    ("2023-03", 782, 22553, "Marzo.zip"),
    ("2023-04", 782, 22610, "Abril.zip"),
    ("2023-05", 782, 22819, "Mayo.zip"),
    ("2023-06", 782, 22888, "Junio.zip"),
    ("2023-07", 782, 22917, "Julio.zip"),
    ("2023-08", 782, 22946, "Agosto.zip"),
    ("2023-09", 782, 23017, "Septiembre.zip"),
    ("2023-10", 782, 23081, "Octubre.zip"),
    ("2023-11", 782, 23115, "Noviembre.zip"),
    ("2023-12", 782, 23243, "Diciembre.zip"),
    ("2024-01", 819, 23313, "Ene_2024.zip"),
    ("2024-02", 819, 23362, "Febrero_2024.zip"),
    ("2024-03", 819, 23596, "Marzo 2024.zip"),
    ("2024-04", 819, 23496, "Abril 2024.zip"),
    ("2024-05", 819, 23598, "Mayo_2024 1.zip"),
    ("2024-06", 819, 23625, "Junio_2024.zip"),
    ("2024-07", 819, 23631, "Julio_2024.zip"),
    ("2024-08", 819, 23651, "Agosto_2024.zip"),
    ("2024-09", 819, 23671, "Septiembre_2024.zip"),
    ("2024-10", 819, 23677, "Octubre_2024.zip"),
    ("2024-11", 819, 23729, "Noviembre_ 2024.zip"),
    ("2024-12", 819, 23794, "Diciembre_2024.zip"),
    ("2025-01", 853, 24263, "Enero 2025.zip"),
    ("2025-02", 853, 24264, "Febrero 2025.zip"),
    ("2025-03", 853, 24267, "Marzo 2025.zip"),
    ("2025-04", 853, 24269, "Abril 2025.zip"),
    ("2025-05", 853, 24268, "Mayo 2025.zip"),
    ("2025-06", 853, 24266, "Junio 2025.zip"),
    ("2025-07", 853, 24265, "Julio 2025.zip"),
    ("2025-08", 853, 24307, "Agosto 2025.zip"),
    ("2025-09", 853, 24324, "Septiembre 2025.zip"),
    ("2025-10", 853, 24382, "Octubre 2025.zip"),
    ("2025-11", 853, 24406, "Noviembre 2025.zip"),
    ("2025-12", 853, 24463, "Diciembre 2025.zip"),
    ("2026-01", 900, 24530, "Enero 2026.zip"),
    ("2026-02", 900, 24594, "Febrero 2026.zip"),
    ("2026-03", 900, 24674, "Marzo 2026.zip"),
    ("2026-04", 900, 24703, "Abril 2026.zip"),
    ("2026-05", 900, 24731, "Mayo 2026.zip"),
    ("2026-06", 900, 24760, "Junio 2026.zip"),
    ("2026-07", 900, 24791, "Julio 2026.zip"),
    ("2026-08", 900, 24811, "Agosto 2026.zip"),
    ("2026-09", 900, 24884, "Septiembre 2026.zip"),
    ("2026-10", 900, 24901, "Octubre 2026.zip"),
]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def tamano_total(url: str) -> int:
    """Tamaño del archivo, leído de Content-Range en una petición de 2 bytes."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=0-1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers["Content-Range"].rpartition("/")[2])


def bajar(url: str, destino: Path, intentos: int = 15) -> None:
    """Descarga reanudable por trozos con cabecera Range.

    El servidor del DANE (NADA/PHP) devuelve un byte de menos con "bytes=N-": omite el
    último byte del archivo. Con "bytes=N-<total>" devuelve justo los bytes N..total-1
    (comprobado el 2026-12-15 contra una descarga completa). Por eso se pide siempre
    el rango con final explícito y se exige que el tamaño final sea el total anunciado.
    """
    tmp = destino.with_suffix(".part")
    total = None
    for k in range(intentos):
        try:
            if total is None:
                total = tamano_total(url)
            hecho = tmp.stat().st_size if tmp.exists() else 0
            if hecho > total:
                tmp.unlink()
                hecho = 0
            if hecho < total:
                req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": f"bytes={hecho}-{total}"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    if r.status != 206 or not r.headers.get("Content-Range", "").startswith(f"bytes {hecho}-"):
                        raise IOError(f"respuesta inesperada al pedir el rango: {r.status} {r.headers.get('Content-Range')}")
                    with tmp.open("ab") as out:
                        while b := r.read(1 << 20):
                            out.write(b)
            if tmp.stat().st_size != total:
                raise IOError(f"incompleto: {tmp.stat().st_size} de {total} bytes")
            tmp.replace(destino)
            return
        except Exception as e:  # red inestable: reintentar desde donde quedó
            print(f"  intento {k + 1} falló en {tmp.stat().st_size if tmp.exists() else 0} bytes: {e}", flush=True)
            time.sleep(min(60, 5 * (k + 1)))
    raise RuntimeError(f"no se pudo descargar {url}")


def main(carpeta: Path) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    filas = []
    for periodo, cat, rid, nombre in RECURSOS:
        destino = carpeta / f"{periodo}_{cat}_{rid}.zip"
        if not destino.exists():
            print(f"{periodo}: descargando {nombre}", flush=True)
            bajar(BASE.format(cat=cat, rid=rid), destino)
        with destino.open("rb") as fh:
            if fh.read(2) != b"PK":
                raise RuntimeError(f"{destino} no es un zip")
        filas.append({"periodo": periodo, "catalogo": cat, "id_descarga": rid, "nombre_publicado": nombre,
                      "archivo": destino.name, "bytes": destino.stat().st_size, "sha256": sha256(destino),
                      "url": BASE.format(cat=cat, rid=rid)})
        print(f"{periodo}: ok {filas[-1]['bytes'] / 1e6:.1f} MB", flush=True)
    with (carpeta / "manifiesto.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
