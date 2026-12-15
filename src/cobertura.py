"""Cobertura de fuentes SIN mostrar valores de resultado (fase 1 del plan).

Uso: python -I src/cobertura.py <carpeta_aei> <carpeta_entic>
Solo imprime qué filas, columnas y tamaños existen.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path


def aei(carpeta: Path) -> None:
    for f in sorted(carpeta.glob("*.csv")):
        print(f"\n## {f.name}")
        with f.open(encoding="utf-8", newline="") as fh:
            r = csv.DictReader(fh)
            nuevo = "category_name" in r.fieldnames
            faceta, metrica = ("category_name", "metric_id") if nuevo else ("facet", "variable")
            regiones, atl, fechas = set(), defaultdict(int), set()
            for fila in r:
                g = fila["geo_id"]
                if not g.startswith(("CO-", "COL-")):
                    continue
                regiones.add(g)
                if g.endswith("-ATL"):
                    fechas.add((fila["date_start"], fila["date_end"]))
                    atl[(fila[faceta], fila[metrica])] += 1
        print("columnas:", r.fieldnames)
        print(f"regiones de Colombia: {len(regiones)}", sorted(regiones))
        print("Atlántico, periodos:", sorted(fechas))
        for k, n in sorted(atl.items())[:45]:
            print("  ", k, n)


def entic(carpeta: Path) -> None:
    for f in sorted(p for p in carpeta.rglob("*") if p.suffix.lower() == ".csv"):
        with f.open(encoding="latin-1", newline="") as fh:
            sep = ";" if fh.readline().count(";") > 3 else ","
            fh.seek(0)
            r = csv.reader(fh, delimiter=sep)
            cab = [c.replace("﻿", "").replace("ï»¿", "").strip() for c in next(r)]
            dep = next((i for i, c in enumerate(cab) if c.upper() in {"DPTO", "DEPTO", "DEPARTAMENTO", "P1_DEPARTAMENTO"}), None)
            n = n_atl = 0
            for fila in r:
                n += 1
                n_atl += dep is not None and fila[dep].strip().strip('"') in {"8", "08"}
        print(f"\n## {f.name}: {n} filas, Atlántico {n_atl if dep is not None else 'sin columna de departamento'}")
        print("columnas:", cab)


if __name__ == "__main__":
    aei(Path(sys.argv[1]))
    entic(Path(sys.argv[2]))
