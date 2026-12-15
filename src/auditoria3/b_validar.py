"""Parte B, paso previo: reproducir las cifras publicadas por el DANE antes de estimar ninguna brecha.

2022, 2023 y 2025: anexo TIC, cuadro C.6 (internautas de 5 y más años y cada actividad, por departamento).
2021 y 2024: no hay anexo TIC de la ECV; se usa el anexo general de la ECV (personas de 5 y más que usaron internet).
Uso: python -I src/auditoria3/b_validar.py 2021 2022 2023 2024 2025
Salida: results/auditoria3/b_validacion.csv; guarda data/raw/ecv_previas/p<año>.pkl para los pasos siguientes.
"""
import sys
import unicodedata
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecv_anual as E  # noqa: E402

AN = E.RAIZ / "data/raw/ecv_previas/anexos"
OUT = E.RAIZ / "results/auditoria3"
CLAVE = [("gestiones med", "medicas"), ("obtener inform", "info"), ("correo", "correo"), ("redes soc", "redes"), ("comprar", "comprar"),
         ("banca", "banca"), ("consulta de informacion con fines", "consultas_educ"), ("educacion", "educacion"),
         ("tramites", "tramites"), ("descargar", "descargas"), ("medios", "medios"), ("television", "video"),
         ("buscar trabajo", "buscar_trabajo"), ("nube", "nube"), ("vender", "vender"), ("trabajar", "trabajar"),
         ("llamadas", "llamadas"), ("opiniones", "opinar"), ("subir", "subir")]


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace("\n", " ").split())


def dep_cod(nombre):
    n = norm(nombre)
    if "nacional" in n:
        return 0
    if "san andres" in n or "archipielago" in n:
        return 88
    if n.startswith("valle"):
        return 76
    if "bogota" in n:
        return 11
    for k, v in E.NOMBRE.items():
        if n.startswith(norm(v)):
            return k
    return None


def anexo_c6(y):
    f = AN / f"anex-TICH-{y}.xlsx" if y != 2025 else E.RAIZ / "data/raw/ecv2025/anex-TICH-2025.xlsx"
    filas = list(openpyxl.load_workbook(f, read_only=True, data_only=True)["C.6"].iter_rows(values_only=True))
    i = next(j for j, r in enumerate(filas) if r[0] and norm(r[0]).startswith("departamento"))
    nombres = filas[i + 1]
    cols = {}
    for j in range(7, len(nombres)):
        if nombres[j]:
            act = next((a for k, a in CLAVE if k in norm(nombres[j])), None)
            if act:
                cols[act] = j
    pub, dep, area = [], None, None
    for r in filas[i + 3:]:
        if r[0]:
            dep = r[0]
        if r[1]:
            area = r[1]
        if not (dep and area and norm(area) == "total" and r[2] and norm(r[2]) == "total"):
            continue
        k = dep_cod(dep)
        if k is None or not isinstance(r[3], (int, float)):
            continue
        pub.append((k, "internautas", float(r[3])))
        for a, j in cols.items():
            if isinstance(r[j], (int, float)):
                pub.append((k, a, float(r[j])))
    return pd.DataFrame(pub, columns=["dep", "dato", "publicado"]).drop_duplicates(["dep", "dato"])  # 2021: Arauca cabecera rotulada "Total"


def anexo_general(y):
    f, hoja, jt = (AN / "anex-ECV-2024.xlsx", "Cuadro 31", 14) if y == 2024 else (AN / "Anexos-ECV-2021.xlsx", "Cuadro 32", 8)
    pub, dep = [], None
    for r in openpyxl.load_workbook(f, read_only=True, data_only=True)[hoja].iter_rows(min_row=15, values_only=True):
        if r[0] and str(r[0]) != "NA":
            dep = r[0]
        if dep and r[1] and norm(r[1]) == "total" and isinstance(r[jt], (int, float)):
            k = dep_cod(dep)
            if k is not None:
                pub += [(k, "personas_5", float(r[2])), (k, "internautas", float(r[jt]))]
    return pd.DataFrame(pub, columns=["dep", "dato", "publicado"]).drop_duplicates(["dep", "dato"])  # 2021: Arauca cabecera rotulada "Total"


def propio(d, datos):
    c = d[d["edad"] >= 5]
    filas = []
    for k, g in [(0, c)] + list(c.groupby("dep")):
        for a in datos:
            if a == "personas_5":
                v = g["w"].sum()
            elif a == "internautas":
                v = (g["w"] * g["internet"]).sum()
            else:
                v = (g["w"] * g[a]).sum()
            filas.append((int(k), a, v / 1e3))
    return pd.DataFrame(filas, columns=["dep", "dato", "propio"])


def main(anios):
    tabs = []
    for y in anios:
        f = E.RAIZ / f"data/raw/ecv_previas/p{y}.pkl"
        d = pd.read_pickle(f) if f.exists() else E.cargar(y)
        if not f.exists():
            d.to_pickle(f)
        pub = anexo_c6(y) if y in (2022, 2023, 2025) else anexo_general(y)
        t = pub.merge(propio(d, pub["dato"].unique()), on=["dep", "dato"], how="left").assign(anio=y)
        t["dif"] = t["propio"] - t["publicado"]
        t["dif_rel"] = t["dif"] / t["publicado"]
        tol = 0.6 if y in (2021, 2024) else 0.01  # 2021 y 2024 se publican redondeados a miles
        t["coincide"] = t["dif"].abs() <= tol
        tabs.append(t)
        print(y, f"personas {len(d)}; cifras {len(t)}; coinciden {t['coincide'].sum()}; |dif| máx {t['dif'].abs().max():.3f} mil;"
              f" sin dato propio {t['propio'].isna().sum()}; deptos {t['dep'].nunique() - 1}", flush=True)
        if (~t["coincide"]).any():
            print(t[~t["coincide"]].head(8).to_string())
    out = OUT / "b_validacion.csv"
    t = pd.concat(tabs)
    if out.exists():
        old = pd.read_csv(out)
        t = pd.concat([old[~old["anio"].isin(anios)], t])
    t.round(4).to_csv(out, index=False)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main([int(a) for a in sys.argv[1:]])
