"""Prueba 1 (lado ENTIC 2024): brechas departamentales, 18 a 64 años, con error de diseño calibrado con el anexo del DANE.

1. Factor de diseño por departamento: error publicado (cuadro Mod. 4-7, IC±/1,96 de la proporción entre internautas de
   5 y más años) / error por hogar de la misma cifra con los microdatos; mediana entre las actividades equivalentes.
2. Brechas 18-64 (observado − esperado, logístico sin el departamento con los predictores de ENTIC del repositorio),
   error = error por hogar × factor del departamento.
3. Lo mismo para la IA en 15-64 (para la prueba 4).
Especificación: results/fiabilidad/prerregistro.md. Uso: python -I src/fiabilidad/entic_items.py
Salida: results/fiabilidad/entic_calibracion.csv, entic_brechas.csv
"""
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "auditoria3"))
import ecv_anual as E  # noqa: E402
import entic  # noqa: E402
from a2_conglomerados import x_entic  # noqa: E402

RAIZ = E.RAIZ
OUT = RAIZ / "results/fiabilidad"
ANEXO = RAIZ / "data/raw/dane/anex-ENTICHogares-2024.xlsx"
# nombre común -> ítems ENTIC IV.10 (unión si hay varios)
ITEMS = {"correo": [3], "nube": [4], "comprar": [7], "vender": [8], "banca": [9], "educacion": [11],
         "buscar_trabajo": [12], "tramites": [14], "trabajar": [31], "opinar": [23], "subir": [28],
         "info": [1], "info_arm": [1, 13, 26], "video_arm": [16, 21], "redes_arm": [5, 2], "ia": [30]}
PRINCIPALES = ["correo", "nube", "comprar", "vender", "banca", "educacion", "buscar_trabajo", "tramites", "trabajar",
               "opinar", "subir"]
CAL = [3, 4, 7, 8, 9, 11, 12, 14, 23, 28, 31]  # ítems ENTIC de las actividades equivalentes
DEP_ANEXO = {"AMAZONAS": 91, "ANTIOQUIA": 5, "ARAUCA": 81, "ATLANTICO": 8, "BOGOTA": 11, "BOLIVAR": 13, "BOYACA": 15,
             "CALDAS": 17, "CAQUETA": 18, "CASANARE": 85, "CAUCA": 19, "CESAR": 20, "CHOCO": 27, "CORDOBA": 23,
             "CUNDINAMARCA": 25, "GUAINIA": 94, "GUAVIARE": 95, "HUILA": 41, "LA GUAJIRA": 44, "MAGDALENA": 47,
             "META": 50, "NARINO": 52, "NORTE DE SANTANDER": 54, "PUTUMAYO": 86, "QUINDIO": 63, "RISARALDA": 66,
             "SAN ANDRES": 88, "SANTANDER": 68, "SUCRE": 70, "TOLIMA": 73, "VALLE DEL CAUCA": 76, "VAUPES": 97,
             "VICHADA": 99}


def norm(s):
    import unicodedata
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().strip()


def cargar_entic():
    """Igual que src/auditoria3/entic.py:cargar (mismas variables y reglas), leyendo solo las columnas necesarias."""
    cab = entic.F.open(encoding="latin-1").readline()
    sep = ";" if cab.count(";") > 3 else ","
    num = {"p1r1c1": "dep", "p2r1c1": "mun", "p3r1c1": "zona", "iii4r1c1": "sexo", "iii7r1c1": "edad",
           "iii10r1c1": "educ", "iii14r1c1": "activ", "iii15r1c1": "posic", "ii4r1c1": "ingreso", "id": "id"}
    quiere = set(num) | {"fex_c", "uuid"} | {f"iv10r{k}c1" for k in range(1, 32)}
    limpia = lambda c: c.replace("ï»¿", "").replace("\ufeff", "").strip().lower()
    d = pd.read_csv(entic.F, sep=sep, encoding="latin-1", dtype=str, usecols=lambda c: limpia(c) in quiere)
    d.columns = [limpia(c) for c in d.columns]
    o = pd.DataFrame({n: pd.to_numeric(d[c], errors="coerce") for c, n in num.items()})
    o["w"] = pd.to_numeric(d["fex_c"].str.replace(",", "."), errors="coerce")
    o["hogar"] = d["uuid"]
    for k in range(1, 32):
        o[f"r{k}"] = pd.to_numeric(d[f"iv10r{k}c1"], errors="coerce")  # 1 sí, 2 no, vacío no preguntado
    o["internet"] = o["r30"].notna().astype(float)  # como en el repositorio: respondió la pregunta de IA
    return o


def anexo():
    ws = openpyxl.load_workbook(ANEXO, read_only=True, data_only=True)["Mod.4-7"]
    filas = []
    for r in ws.iter_rows(min_row=24, values_only=True):
        if not r[1] or not r[2] or norm(r[2]) != "TOTAL":  # departamento en la columna B, "TOTAL" en la C
            continue
        n = norm(r[1])
        k = next((v for c, v in DEP_ANEXO.items() if n.startswith(c)), None)
        if k is None:
            continue
        for it in CAL + [30]:
            j = 6 + 6 * (it - 1)
            try:
                filas.append((k, it, float(r[j + 3]), float(r[j + 4])))
            except (TypeError, ValueError):
                pass
    return pd.DataFrame(filas, columns=["dep", "item_entic", "prop_pub", "ic_pub"]).drop_duplicates(["dep", "item_entic"])


def calibracion(o):
    u = o[(o["edad"] >= 5) & (o["internet"] == 1)]
    filas = []
    for k, g in u.groupby("dep"):
        w = g["w"].to_numpy()
        for it in CAL + [30]:
            y = (g[f"r{it}"] == 1).to_numpy(float)
            p = np.average(y, weights=w)
            z = w * (y - p) / w.sum()
            filas.append((int(k), it, 100 * p, 100 * E.ee_hogar(z, g["hogar"]), len(g)))
    m = pd.DataFrame(filas, columns=["dep", "item_entic", "prop_micro", "ee_hogar", "n"]).merge(anexo(), on=["dep", "item_entic"])
    m["ee_pub"] = m["ic_pub"] / 1.96
    m["razon"] = m["ee_pub"] / m["ee_hogar"]
    m["dif_prop"] = m["prop_micro"] - m["prop_pub"]
    return m


def brechas(o, items, edad_min, factor):
    e = o[o["edad"].between(edad_min, 64) & o["dep"].notna()].reset_index(drop=True)
    x = x_entic(e)
    dep = e["dep"].to_numpy()
    w = e["w"].to_numpy(float)
    wn = w / w.mean()
    filas = []
    for it in items:
        yv = e[it].to_numpy(float)
        b0 = E.logit(x, yv, w)
        p0 = E.pred(x, b0)
        r = np.full(x.shape[1], 1e-6 * len(yv)); r[0] = 0
        H = {k: (x[dep == k] * (wn * p0 * (1 - p0))[dep == k][:, None]).T @ x[dep == k] for k in np.unique(dep)}
        Ht = sum(H.values()) + np.diag(r)
        for k in np.unique(dep):
            s = dep == k
            bk = E.logit(x[~s], yv[~s], w[~s], b0) if k == E.ATL else \
                b0 - np.linalg.solve(Ht - H[k], x[s].T @ (wn[s] * (yv[s] - p0[s])))
            p = E.pred(x[s], bk)
            res, ws = yv[s] - p, w[s]
            u = ws * (res - np.average(res, weights=ws)) / ws.sum()
            eh = 100 * E.ee_hogar(u, e.loc[s, "hogar"])
            filas.append((it, f"{edad_min}-64", int(k), int(s.sum()), 100 * np.average(yv[s], weights=ws),
                          100 * np.average(p, weights=ws), 100 * np.average(res, weights=ws), eh, eh * factor[int(k)],
                          100 * np.average(yv, weights=w)))
        print(f"  ENTIC {it:15s} {edad_min}-64 listo", flush=True)
    t = pd.DataFrame(filas, columns=["item", "edades", "dep", "n", "observado", "esperado", "brecha", "ee_hogar", "ee",
                                     "nacional"])
    t["puesto"] = t.groupby(["item", "edades"])["brecha"].rank(ascending=False, method="min").astype(int)
    return t


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    o = cargar_entic()
    o = o[o["dep"].notna()].copy()
    for nom, its in ITEMS.items():
        o[nom] = np.zeros(len(o))
        for it in its:
            o[nom] = np.maximum(o[nom], (o[f"r{it}"] == 1).astype(float))
    m = calibracion(o)
    m.round(4).to_csv(OUT / "entic_calibracion.csv", index=False)
    tot = (o.loc[(o["edad"] >= 5), "w"] * o.loc[(o["edad"] >= 5), "internet"]).sum()
    print(f"internautas 5+ (microdatos): {tot:,.0f} | anexo: 39.023.408")
    print(f"proporciones reproducidas: |dif| máx {m['dif_prop'].abs().max():.2f} puntos; "
          f"{(m['dif_prop'].abs() <= 0.1).mean():.1%} con |dif| ≤ 0,1")
    cal = m[m["item_entic"].isin(CAL)]
    factor = cal.groupby("dep")["razon"].median()
    print("factor de diseño por departamento: mediana", round(factor.median(), 3), "rango", round(factor.min(), 3),
          "-", round(factor.max(), 3), "| Atlántico", round(factor[E.ATL], 3),
          "| IA Atlántico (razón propia)", round(m[(m["dep"] == E.ATL) & (m["item_entic"] == 30)]["razon"].iloc[0], 3))
    factor.rename("factor").to_csv(OUT / "entic_factor_diseno.csv")
    t = pd.concat([brechas(o, list(ITEMS), 18, factor), brechas(o, ["ia"], 15, factor)])
    t.round(5).to_csv(OUT / "entic_brechas.csv", index=False)
    a = t[(t["dep"] == E.ATL)]
    print(a[["item", "edades", "observado", "esperado", "brecha", "ee", "puesto"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
