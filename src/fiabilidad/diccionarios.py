"""Extrae de los diccionarios de la ECV 2021-2025 las filas de las variables que usa src/fiabilidad/.

Uso: python -I src/fiabilidad/diccionarios.py  ->  results/fiabilidad/diccionario_items.txt
"""
import re
import sys
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parents[2]
DOC = RAIZ / "data/raw/ecv_previas/docs"
DIC = {2021: DOC / "diccionario2021/DICCIONARIO_ENCV_2021.xlsx", 2022: DOC / "diccionario2022/DICCIONARIO_ECV_2022.xlsx",
       2023: DOC / "diccionario2023/Diccionario de datos_ECV 2023.xlsx", 2024: DOC / "diccionario2024.xlsx",
       2025: DOC / "diccionario2025.xlsx"}
VARS = (["P1084", "P1083"] + [f"P1083S{k}" for k in range(1, 22)] + ["P1077"] + [f"P1077S{k}" for k in range(1, 31)]
        + ["P4005", "P4015", "P1070", "P8520S1", "P8520S1A1", "P8520S5", "P8520S3", "P8520S4", "P8587", "P6020",
           "P5000", "P5010"])


def filas(f):
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    for ws in wb.worksheets:
        for r in ws.iter_rows(values_only=True):
            cel = [str(x).strip() for x in r if x is not None and str(x).strip() not in ("", "None")]
            if cel:
                yield ws.title, cel


def main():
    out = []
    for y, f in DIC.items():
        out.append(f"\n######## {y}  ({f.name})")
        vistos = {}
        for hoja, cel in filas(f):
            for c in cel[:5]:
                v = re.sub(r"^\(PK\)\s*", "", c).strip().upper()
                if v in VARS and v not in vistos:
                    vistos[v] = f"[{hoja}] " + " | ".join(x.replace("\n", " / ") for x in cel)[:700]
                    break
        for v in VARS:
            out.append(f"{y} {v}: {vistos.get(v, '-- no está --')}")
    (RAIZ / "results/fiabilidad/diccionario_items.txt").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
