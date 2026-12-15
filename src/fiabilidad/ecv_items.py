"""Brechas departamentales de la ECV 2021-2025 para las pruebas 10.1: actividades digitales y controles negativos.

Reutiliza el lector y el modelo validados de src/auditoria3/ecv_anual.py (sin tocarlo) y añade:
  - los módulos de vivienda (piso, tipo, acueducto, alcantarillado) y de tenencia de bienes (nevera, lavadora, ...);
  - por cada departamento, la matriz de covarianza muestral entre ítems (mismo diseño, valores linealizados).
Especificación: results/fiabilidad/prerregistro.md.

Uso: python -I src/fiabilidad/ecv_items.py <año> [<año> ...]
Salida: results/fiabilidad/por_anio/ecv_brechas_<año>.csv (largo: ítem, departamento) y ecv_covarianzas_<año>.csv.
Intermedio (no versionado): data/raw/ecv_previas/fiab_<año>.pkl (solo 15-64 y las columnas usadas).
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "auditoria3"))
import ecv_anual as E  # noqa: E402
import zipcsv  # noqa: E402

RAIZ = E.RAIZ
OUT = RAIZ / "results/fiabilidad"
PRINC = ["info", "correo", "nube", "buscar_trabajo", "tramites", "trabajar", "video", "vender", "banca"]
SECUN = ["comprar", "educacion", "redes", "descargas", "medios"]
EXTRA = ["opinar", "subir", "llamadas", "ia"]  # solo para la prueba 1 (18-64) y la IA de 2025; no entran en brechas()
HOGAR = {"nevera": ("P1077S2", 1), "lavadora": ("P1077S1", 1), "estufa": ("P1077S3", 1),
         "aire_acond": ("P1077S11", 1), "carro": ("P1077S15", 1)}
VIV = {"acueducto": ("P8520S5", 1), "alcantarillado": ("P8520S3", 1), "piso_tierra": ("P4015", 7),
       "apartamento": ("P1070", 2)}
CONTROLES_HOG = list(HOGAR) + list(VIV)
SUP = {7, 9, 11, 12, 13}  # técnico, tecnológico, universitario con título; posgrado con o sin título


def cargar(y):
    f = RAIZ / f"data/raw/ecv_previas/fiab_{y}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    d = E.cargar(y)
    n = len(d)
    v = E.modulo(y, "vivienda", ["DIRECTORIO"] + [c for c, _ in VIV.values()])
    assert not v["DIRECTORIO"].duplicated().any()
    d = d.merge(v, on="DIRECTORIO", how="left")
    b = zipcsv.leer(RAIZ / f"data/raw/ecv_previas/{y}/bienes.zip",
                    {"DIRECTORIO", "SECUENCIA_ENCUESTA", "SECUENCIA_P"} | {c for c, _ in HOGAR.values()})
    assert not b.duplicated(["DIRECTORIO", "SECUENCIA_ENCUESTA"]).any()
    b = b.drop(columns="SECUENCIA_P").rename(columns={"SECUENCIA_ENCUESTA": "hog"})
    d = d.merge(b, left_on=["DIRECTORIO", "SECUENCIA_P"], right_on=["DIRECTORIO", "hog"], how="left").drop(columns="hog")
    assert len(d) == n
    for nom, (c, val) in {**HOGAR, **VIV}.items():
        d[nom] = np.where(d[c].isna(), np.nan, (d[c] == val).astype(float))
    d["educ_sup"] = d["educ"].isin(SUP).astype(float).where(d["educ"].notna())
    d["mujer"] = (d["sexo"] == 2).astype(float)
    e = E.base(d)
    cols = (["DIRECTORIO", "SECUENCIA_P", "ORDEN", "w", "sexo", "edad", "dep", "zona", "activ", "posic", "educ",
             "decil", "hogar", "internet", "anio"] + [c for c in ("ESTRATO2020", "MPIO", "SEGMENTO") if c in e]
            + PRINC + SECUN + EXTRA + CONTROLES_HOG + ["educ_sup", "mujer", "P1084"])
    e = e[[c for c in cols if c in e]].copy()
    for c in e.columns:
        if e[c].dtype == "float64" and c not in ("w", "DIRECTORIO"):
            e[c] = e[c].astype("float32")
    e.to_pickle(f)
    return e


def x_sexo(e):
    c = pd.DataFrame({"e5": (e["edad"] // 5).astype(int).astype(str), "zona": e["zona"].astype("Float64").astype(str)})
    return np.column_stack([np.ones(len(e)), pd.get_dummies(c.astype("category"), drop_first=True).to_numpy(float)])


def cov_total(U, estr, cong):
    """Covarianza de los totales linealizados (columnas de U), estratificada; estratos de una UPM agrupados."""
    g = pd.DataFrame(U).groupby([np.asarray(estr).astype(str), np.asarray(cong)]).sum()
    h = g.index.get_level_values(0).to_numpy().copy()
    nh = pd.Series(h).map(pd.Series(h).value_counts()).to_numpy()
    h[nh == 1] = "solos"
    nh = pd.Series(h).map(pd.Series(h).value_counts()).to_numpy()
    M = g.to_numpy()
    dev = M - pd.DataFrame(M).groupby(h).transform("mean").to_numpy()
    ok = nh > 1
    f = (nh / np.maximum(nh - 1, 1))[ok]
    return (dev[ok] * f[:, None]).T @ dev[ok]


def cov_hogar(U, hogar):
    s = pd.DataFrame(U).groupby(np.asarray(hogar)).sum().to_numpy()
    n = len(s)
    dev = s - s.mean(0)
    return n / (n - 1) * dev.T @ dev


def brechas(e, items, xfun=None, etiqueta=""):
    """Como ecv_anual.brechas_todas (paso de Newton; exacto para el Atlántico), para varios ítems a la vez.
    Devuelve la tabla larga y, por departamento, la matriz de valores linealizados (personas × ítems)."""
    dep = e["dep"].to_numpy()
    deps = np.unique(dep)
    U = {k: np.zeros(((dep == k).sum(), len(items))) for k in deps}
    filas = []
    tiene = "ESTRATO2020" in e and e["ESTRATO2020"].notna().all()
    x_todos = None
    for j, it in enumerate(items):
        t0 = time.time()
        m = e[it].notna().to_numpy()
        ee = e[m].reset_index(drop=True)
        if m.all():  # mismas filas que el resto: la matriz de diseño es la misma
            if x_todos is None:
                x_todos = (xfun or E.diseno_x)(ee)
            x = x_todos
        else:
            x = (xfun or E.diseno_x)(ee)
        yv, w, dp = ee[it].to_numpy(float), ee["w"].to_numpy(float), ee["dep"].to_numpy()
        wn = w / w.mean()
        b0 = E.logit(x, yv, w)
        p0 = E.pred(x, b0)
        r = np.full(x.shape[1], 1e-6 * len(yv)); r[0] = 0
        H = {k: (x[dp == k] * (wn * p0 * (1 - p0))[dp == k][:, None]).T @ x[dp == k] for k in deps}
        Ht = sum(H.values()) + np.diag(r)
        nac = 100 * np.average(yv, weights=w)
        for k in deps:
            s = dp == k
            if k == E.ATL:
                bk = E.logit(x[~s], yv[~s], w[~s], b0)
            else:
                bk = b0 - np.linalg.solve(Ht - H[k], x[s].T @ (wn[s] * (yv[s] - p0[s])))
            p = E.pred(x[s], bk)
            ws, res = w[s], yv[s] - p
            u = ws * (res - np.average(res, weights=ws)) / ws.sum()
            es = ee.loc[s]
            uu = np.zeros((dep == k).sum())
            uu[m[dep == k]] = u  # quien no tiene dato aporta 0 a la linealización
            U[k][:, j] = uu
            filas.append((it, int(k), int(s.sum()), 100 * np.average(yv[s], weights=ws), 100 * np.average(p, weights=ws),
                          100 * np.average(res, weights=ws),
                          100 * E.ee_total(u, es["ESTRATO2020"], E.upm(es)) if tiene else np.nan,
                          100 * E.ee_hogar(u, es["hogar"]), nac, float(m.mean())))
        print(f"   {etiqueta}{it:15s} {time.time() - t0:5.1f}s  nacional {nac:5.1f}  cobertura {m.mean():.3f}", flush=True)
    t = pd.DataFrame(filas, columns=["item", "dep", "n", "observado", "esperado", "brecha", "ee_diseno", "ee_hogar",
                                     "nacional", "cobertura"])
    t["puesto"] = t.groupby("item")["brecha"].rank(ascending=False, method="min").astype(int)
    return t, U


def covs(e, U, items, y):
    dep = e["dep"].to_numpy()
    tiene = "ESTRATO2020" in e and e["ESTRATO2020"].notna().all()
    out = []
    for k, Uk in U.items():
        es = e[dep == k]
        Ch = cov_hogar(Uk, es["hogar"]) * 1e4
        Cd = cov_total(Uk, es["ESTRATO2020"], E.upm(es)) * 1e4 if tiene else np.full_like(Ch, np.nan)
        for i in range(len(items)):
            for j in range(i, len(items)):
                out.append((y, int(k), items[i], items[j], Cd[i, j], Ch[i, j]))
    return pd.DataFrame(out, columns=["anio", "dep", "item_i", "item_j", "cov_diseno", "cov_hogar"])


def guardar(t, nombre, y):
    (OUT / "por_anio").mkdir(exist_ok=True)
    t.round(6).to_csv(OUT / "por_anio" / f"{nombre}_{y}.csv", index=False)  # un archivo por año: se corren en paralelo


def main(anios):
    for y in anios:
        t0 = time.time()
        e = cargar(y)
        print(y, "personas 15-64:", len(e), f"({time.time() - t0:.0f}s)", flush=True)
        items = PRINC + SECUN + CONTROLES_HOG
        t, U = brechas(e, items)
        c = covs(e, U, items, y)
        a = e[e["edad"] >= 35].reset_index(drop=True)
        t2, _ = brechas(a, ["educ_sup"], lambda q: E.diseno_x(q, cat=("sxe", "zona", "activ", "posic", "decil")), "35-64 ")
        t3, _ = brechas(a, ["mujer"], x_sexo, "35-64 ")
        t = pd.concat([t, t2, t3]).assign(anio=y)
        guardar(t, "ecv_brechas", y)
        guardar(c, "ecv_covarianzas", y)
        print(y, f"listo en {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main([int(a) for a in sys.argv[1:]])
