"""Pasos 2 y 3 del plan: brecha entre uso de IA observado y esperado, por departamento.

Uso: uv run --locked python src/brecha.py
Lee data/raw; escribe results/brecha_entic.csv, results/aei_colombia.csv y results/resumen.json.
La especificación está en docs/plan_investigacion.md, sección 8.
"""
import json
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

RAW, OUT = Path("data/raw"), Path("results")
ATL = 8
ISO = {"ANT": 5, "ATL": 8, "DC": 11, "BOL": 13, "BOY": 15, "CAL": 17, "CAQ": 18, "CAU": 19, "CES": 20,
       "COR": 23, "CUN": 25, "CHO": 27, "HUI": 41, "LAG": 44, "MAG": 47, "MET": 50, "NAR": 52, "NSA": 54,
       "QUI": 63, "RIS": 66, "SAN": 68, "SUC": 70, "TOL": 73, "VAC": 76, "ARA": 81, "CAS": 85, "PUT": 86,
       "SAP": 88, "AMA": 91, "GUA": 94, "GUV": 95, "VAU": 97, "VID": 99}
NOMBRE = {5: "Antioquia", 8: "Atlántico", 11: "Bogotá", 13: "Bolívar", 15: "Boyacá", 17: "Caldas",
          18: "Caquetá", 19: "Cauca", 20: "Cesar", 23: "Córdoba", 25: "Cundinamarca", 27: "Chocó",
          41: "Huila", 44: "La Guajira", 47: "Magdalena", 50: "Meta", 52: "Nariño", 54: "Norte de Santander",
          63: "Quindío", 66: "Risaralda", 68: "Santander", 70: "Sucre", 73: "Tolima", 76: "Valle del Cauca",
          81: "Arauca", 85: "Casanare", 86: "Putumayo", 88: "San Andrés", 91: "Amazonas", 94: "Guainía",
          95: "Guaviare", 97: "Vaupés", 99: "Vichada"}


def leer_entic() -> pd.DataFrame:
    f = RAW / "entic" / "BASE DEFINITIVA ENTIC HOGARES 2024.csv"
    cab = f.open(encoding="latin-1").readline()
    d = pd.read_csv(f, sep=";" if cab.count(";") > 3 else ",", encoding="latin-1", dtype=str)
    d.columns = [c.replace("ï»¿", "").strip().lower() for c in d.columns]
    num = {"p1r1c1": "dep", "p2r1c1": "mun", "p3r1c1": "zona", "iii4r1c1": "sexo", "iii7r1c1": "edad",
           "iii10r1c1": "educ", "iii14r1c1": "activ", "iii15r1c1": "posic", "ii4r1c1": "ingreso",
           "iv10r30c1": "q_ia", "iv11ar2c1": "q_tareas"}
    o = pd.DataFrame({n: pd.to_numeric(d[c], errors="coerce") for c, n in num.items()})
    o["hogar"] = d["uuid"]
    o["w"] = d["fex_c"].str.replace(",", ".").astype(float)
    o["internet"] = o["q_ia"].notna().astype(int)
    o["ia"] = (o["q_ia"] == 1).astype(float)
    o["ia_tareas"] = ((o["q_ia"] == 1) & (o["q_tareas"] == 1)).astype(float)
    o["superior"] = o["educ"].isin([7, 9, 11, 12, 13, 14, 15, 16, 17]).astype(float)
    return o


def matriz(d: pd.DataFrame, internet: bool) -> np.ndarray:
    cat = pd.DataFrame({
        "sxe": d["sexo"].astype(int).astype(str) + "_" + (d["edad"] // 5).astype(int).astype(str),
        "educ": d["educ"], "zona": d["zona"], "activ": d["activ"],
        "posic": d["posic"].fillna(0), "ingreso": d["ingreso"]})
    if internet:
        cat["internet"] = d["internet"]
    x = pd.get_dummies(cat.astype("category"), drop_first=True, dummy_na=False).to_numpy(float)
    return np.column_stack([np.ones(len(d)), x])


def logit(x, y, w, b=None, it=30):
    w = w / w.mean()
    b = np.zeros(x.shape[1]) if b is None else b.copy()
    r = np.full(x.shape[1], 1e-3)
    r[0] = 0  # cresta mínima: actividad y posición en el empleo son colineales; no altera las predicciones
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(x @ b, -30, 30)))
        g = x.T @ (w * (y - p)) - r * b
        h = (x * (w * p * (1 - p))[:, None]).T @ x + np.diag(r)
        s = np.linalg.solve(h, g)
        b += s
        if np.abs(s).max() < 1e-6:
            return b
    raise RuntimeError("el modelo logístico no convergió")


def pred(x, b):
    return 1 / (1 + np.exp(-np.clip(x @ b, -30, 30)))


def ee_hogar(v, w, hogar):
    """Error estándar linealizado de una media ponderada, con conglomerado = hogar."""
    m = np.average(v, weights=w)
    s = pd.Series(w * (v - m)).groupby(np.asarray(hogar)).sum().to_numpy()
    n = len(s)
    return float(np.sqrt(n / (n - 1) * np.sum(s**2)) / w.sum())


def margen_dane():
    """Proporción y error estándar publicados (Mod. 4-7, uso de IA) para cada departamento."""
    wb = openpyxl.load_workbook(RAW / "dane" / "anex-ENTICHogares-2024.xlsx", data_only=True, read_only=True)
    filas = list(wb["Mod.4-7"].iter_rows(min_row=1, values_only=True))
    j0 = 180
    assert "INTELIGENCIA ARTIFICIAL" in str(filas[11][j0])
    return {str(f[1]).strip().upper(): (float(f[j0 + 3]), float(f[j0 + 4]) / 1.96)
            for f in filas[23:] if len(f) > j0 + 4 and str(f[2]).strip() == "TOTAL"}


def brechas(d, y, internet, deft):
    x, yv, w = matriz(d, internet), d[y].to_numpy(), d["w"].to_numpy()
    b0, filas = logit(x, yv, w), []
    for k in sorted(d["dep"].unique()):
        e = (d["dep"] == k).to_numpy()
        p = pred(x[e], logit(x[~e], yv[~e], w[~e], b0))
        obs, esp = np.average(yv[e], weights=w[e]), np.average(p, weights=w[e])
        ee = ee_hogar(yv[e] - p, w[e], d.loc[e, "hogar"]) * deft
        filas.append([int(k), NOMBRE[int(k)], int(e.sum()), 100 * obs, 100 * esp, 100 * (obs - esp), 100 * ee])
    t = pd.DataFrame(filas, columns=["dep", "nombre", "n", "observado", "esperado", "brecha", "ee"])
    t["ic_inf"], t["ic_sup"] = t["brecha"] - 1.96 * t["ee"], t["brecha"] + 1.96 * t["ee"]
    t["puesto"] = t["brecha"].rank(ascending=False).astype(int)
    return t


def pib():
    wb = openpyxl.load_workbook(RAW / "dane" / "pib_dep.xlsx", data_only=True, read_only=True)
    filas = list(wb["Cuadro 3"].iter_rows(values_only=True))
    c = next(f for f in filas if f and "DEPARTAMENTOS" in [str(v) for v in f])
    j, jc = [str(v) for v in c].index("2025pr"), [str(v) for v in c].index("DEPARTAMENTOS")
    return {int(f[jc - 1]): float(f[j]) for f in filas
            if str(f[jc - 1] or "").strip().isdigit() and isinstance(f[j], (int, float))}


def aei(todos):
    adultos = todos[todos["edad"].between(15, 64)]
    pob = adultos.groupby("dep")["w"].sum()
    parte = pob / pob.sum()
    sup = adultos.groupby("dep").apply(lambda g: np.average(g["superior"], weights=g["w"]), include_groups=False)
    ppc, filas = pib(), []
    for f in sorted((RAW / "aei").glob("*.csv")):
        a = pd.read_csv(f, dtype={"geo_id": str}, low_memory=False)
        a = a[a["geo_id"].fillna("").str.match(r"^CO-[A-Z]+$")]
        if a.empty:
            continue
        if "metric_id" in a:
            q = a[(a["category_name"] == "overall") & a["metric_id"].isin(["usage_pct", "use_case_work_pct"])]
            q = q.assign(m=q["metric_id"])
        else:
            u = a[(a["facet"] == "country-state") & (a["variable"] == "usage_pct")].assign(m="usage_pct")
            n = a[(a["facet"] == "country-state") & (a["variable"] == "usage_count")].assign(m="n")
            t = a[(a["facet"] == "use_case") & (a["variable"] == "use_case_pct") & (a["cluster_name"] == "work")]
            q = pd.concat([u, n, t.assign(m="use_case_work_pct")])
        p = q.pivot_table(index=["date_start", "geo_id"], columns="m", values="value").reset_index()
        filas.append(p)
    t = pd.concat(filas, ignore_index=True)
    t["dep"] = t["geo_id"].str[3:].map(ISO)
    t["nombre"] = t["dep"].map(NOMBRE)
    t["indice"] = t["usage_pct"] / 100 / t["dep"].map(parte)
    t["pibpc"], t["superior"] = t["dep"].map(ppc), t["dep"].map(sup)
    res = []
    for per, g in t.groupby("date_start"):
        g = g.copy()
        g["puesto_indice"] = g["indice"].rank(ascending=False).astype(int)
        g["puesto_trabajo"] = g["use_case_work_pct"].rank(ascending=False)
        for nom, pr in (("pib", np.log(g["pibpc"])), ("educ", np.log(g["superior"]))):
            ly, r = np.log(g["indice"]).to_numpy(), []
            for i in range(len(g)):
                m = np.arange(len(g)) != i
                b = np.polyfit(pr.to_numpy()[m], ly[m], 1)
                r.append(ly[i] - np.polyval(b, pr.to_numpy()[i]))
            g[f"razon_{nom}"] = np.exp(r)
            g[f"puesto_{nom}"] = g[f"razon_{nom}"].rank(ascending=False).astype(int)
        g["n_dep"] = len(g)
        g["n_con_trabajo"] = int(g["use_case_work_pct"].notna().sum())  # denominador de puesto_trabajo
        res.append(g)
    return pd.concat(res)


def main():
    OUT.mkdir(exist_ok=True)
    todos = leer_entic()
    u = todos[(todos["dep"] == ATL) & (todos["internet"] == 1)]
    dane = margen_dane()
    prop, ee_dane = next(v for k, v in dane.items() if k.startswith("ATL"))
    propia = 100 * np.average(u["ia"], weights=u["w"])
    ee_prop = 100 * ee_hogar(u["ia"].to_numpy(), u["w"].to_numpy(), u["hogar"])
    assert abs(prop - propia) < 0.06, (prop, propia)
    deft = ee_dane / ee_prop
    d = todos[todos["edad"].between(15, 64)].reset_index(drop=True)
    assert d[["sexo", "educ", "zona", "activ", "ingreso"]].notna().all().all()
    emp = d[d["activ"] == 1].reset_index(drop=True)
    partes = []
    for nom, base, y in (("uso", d, "ia"), ("uso_laboral", emp, "ia_tareas")):
        for var, internet in (("A", False), ("B", True)):
            partes.append(brechas(base, y, internet, deft).assign(medida=nom, variante=var))
    t = pd.concat(partes)
    t.round(3).to_csv(OUT / "brecha_entic.csv", index=False)
    a = aei(todos)
    a.round(4).to_csv(OUT / "aei_colombia.csv", index=False)
    (OUT / "resumen.json").write_text(json.dumps(
        {"ee_dane": ee_dane, "ee_hogar": ee_prop, "deft": deft, "n_15_64": len(d), "n_ocupados": len(emp)},
        indent=1), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(f"margen: DANE {ee_dane:.3f}, hogares {ee_prop:.3f}, razón {deft:.2f}; n={len(d)}, ocupados={len(emp)}")
    print(t[t["dep"] == ATL].round(2).to_string(index=False))
    for (m, v), g in t.groupby(["medida", "variante"]):
        print(f"\n{m} {v}: desviación entre departamentos {g['brecha'].std():.2f}")
        print(g.sort_values("puesto")[["puesto", "nombre", "observado", "esperado", "brecha", "ee"]].round(1).to_string(index=False))
    print(a[a["dep"] == ATL].round(3).T.to_string())


if __name__ == "__main__":
    main()
