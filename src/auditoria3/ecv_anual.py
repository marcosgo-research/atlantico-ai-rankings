"""Auditoría 3: lector de la ECV (2021 a 2025) y brecha observada menos esperada por departamento.

Escrito desde cero: no importa src/replica_ecv.py ni src/brecha.py. Se ejecuta con `python -I`.
Diferencias deliberadas con el código del repositorio, para que la comparación sirva de algo:
  - el diseño se une por DIRECTORIO (es constante dentro de la vivienda), no por persona;
  - deciles de ingreso con cortes ponderados (los empates caen en el mismo decil);
  - valores faltantes de los predictores como categoría propia, no como la de referencia;
  - estratos con una sola UPM se agrupan con los demás de una sola UPM del mismo departamento;
  - el esperado se calcula con un ajuste exacto sin el departamento, para los 33.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zipcsv  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
ATL = 8
NOMBRE = {5: "Antioquia", 8: "Atlántico", 11: "Bogotá", 13: "Bolívar", 15: "Boyacá", 17: "Caldas", 18: "Caquetá",
          19: "Cauca", 20: "Cesar", 23: "Córdoba", 25: "Cundinamarca", 27: "Chocó", 41: "Huila", 44: "La Guajira",
          47: "Magdalena", 50: "Meta", 52: "Nariño", 54: "Norte de Santander", 63: "Quindío", 66: "Risaralda",
          68: "Santander", 70: "Sucre", 73: "Tolima", 76: "Valle del Cauca", 81: "Arauca", 85: "Casanare",
          86: "Putumayo", 88: "San Andrés", 91: "Amazonas", 94: "Guainía", 95: "Guaviare", 97: "Vaupés", 99: "Vichada"}
# Código de variable P1083S<k> (estable de 2021 a 2025; comprobado en los diccionarios)
ACT = {"info": 1, "correo": 2, "redes": 3, "comprar": 4, "banca": 5, "educacion": 6, "tramites": 7, "descargas": 8,
       "medios": 9, "video": 10, "otro": 11, "buscar_trabajo": 12, "nube": 13, "vender": 14, "trabajar": 15,
       "llamadas": 16, "opinar": 17, "subir": 18, "consultas_educ": 19, "medicas": 20, "ia": 21}
P = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]


def carpeta(y):
    return RAIZ / "data/raw/ecv2025" if y == 2025 else RAIZ / f"data/raw/ecv_previas/{y}"


def modulo(y, nombre, cols):
    return zipcsv.leer(carpeta(y) / f"{nombre}.zip", set(cols))


def cargar(y):
    """Una fila por persona de la composición del hogar, con TIC, educación, trabajo, hogar, vivienda y diseño."""
    act = [f"P1083S{k}" for k in ACT.values()]
    d = modulo(y, "composicion", P + ["FEX_C", "P6020", "P6040", "P6051", "P6016"])
    assert not d.duplicated(P).any()
    n = len(d)
    for nom, cols in (("tic", ["P1084"] + act), ("educacion", ["P8586", "P8587", "P1088"]),
                      ("trabajo", ["P6230", "P6240", "P6435", "P6370S2"])):
        m = modulo(y, nom, P + cols)
        assert not m.duplicated(P).any(), nom
        falta = m.merge(d[P], on=P, how="left", indicator=True)["_merge"].eq("left_only").sum()
        assert falta == 0, (nom, falta)  # toda fila del módulo es una persona de la composición
        d = d.merge(m, on=P, how="left")
    h = modulo(y, "servicios", ["DIRECTORIO", "SECUENCIA_ENCUESTA", "SECUENCIA_P", "I_HOGAR"])
    assert (h["SECUENCIA_P"] == 1).all() and not h.duplicated(["DIRECTORIO", "SECUENCIA_ENCUESTA"]).any()
    h = h.rename(columns={"SECUENCIA_ENCUESTA": "hog"}).drop(columns="SECUENCIA_P")
    d = d.merge(h, left_on=["DIRECTORIO", "SECUENCIA_P"], right_on=["DIRECTORIO", "hog"], how="left").drop(columns="hog")
    v = modulo(y, "vivienda", ["DIRECTORIO", "P1_DEPARTAMENTO", "P1_MUNICIPIO", "CLASE"])
    assert not v["DIRECTORIO"].duplicated().any()
    if "P1_MUNICIPIO" not in v:
        mu = modulo(y, "municipio", ["DIRECTORIO", "P1_MUNICIPIO"])
        v = v.merge(mu.drop_duplicates("DIRECTORIO"), on="DIRECTORIO", how="left")
    d = d.merge(v, on="DIRECTORIO", how="left")
    d["MPIO_V"] = d["P1_DEPARTAMENTO"] * 1000 + d["P1_MUNICIPIO"]
    if (carpeta(y) / "diseno.zip").exists():
        g = modulo(y, "diseno", ["DIRECTORIO", "MPIO", "SEGMENTO", "ESTRATO2020"])
        assert (g.groupby("DIRECTORIO").nunique() <= 1).all().all(), "diseño no constante en la vivienda"
        d = d.merge(g.drop_duplicates("DIRECTORIO"), on="DIRECTORIO", how="left")
        if "MPIO" not in d:
            d["MPIO"] = d["MPIO_V"]
    assert len(d) == n
    d = d.rename(columns={"FEX_C": "w", "P6020": "sexo", "P6040": "edad", "P1_DEPARTAMENTO": "dep", "CLASE": "zona",
                          "P6240": "activ", "P6435": "posic", "P8586": "asiste"})
    d["hogar"] = d["DIRECTORIO"] * 10 + d["SECUENCIA_P"]
    d["internet"] = d["P1084"].between(1, 4).astype(float)
    for nom, k in ACT.items():
        c = f"P1083S{k}"
        d[nom] = ((d[c] == 1) & (d["internet"] == 1)).astype(float) if c in d else np.nan
    # Nivel alcanzado (P8587) solo para quien no estudia; a quien estudia, el nivel que cursa, sin título
    d["educ"] = d["P8587"].fillna(d["P1088"].map({1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 8, 7: 10, 8: 12}))
    d["anio"] = y
    return d


def deciles(v, w):
    """Decil nacional ponderado; los valores iguales quedan en el mismo decil."""
    o = np.argsort(v, kind="stable")
    cw = np.cumsum(w[o]) / w.sum()
    cortes = [v[o][np.searchsorted(cw, q)] for q in np.arange(0.1, 1.0, 0.1)]
    return np.searchsorted(np.asarray(cortes), v, side="left").clip(0, 9)


def base(d):
    """Personas de 15 a 64 con los predictores de la especificación (plan 9.1)."""
    e = d[d["edad"].between(15, 64)].copy()
    ing = e["I_HOGAR"].fillna(e["I_HOGAR"].median()).to_numpy()
    e["decil"] = deciles(ing, e["w"].to_numpy())
    e["posic"] = e["posic"].fillna(0)
    return e.reset_index(drop=True)


def diseno_x(e, cat=("sxe", "educ", "zona", "activ", "posic", "decil"), extra=()):
    c = pd.DataFrame(index=e.index)
    c["sxe"] = e["sexo"].astype(int).astype(str) + "_" + (e["edad"] // 5).astype(int).astype(str)
    for k in cat[1:] + tuple(extra):
        c[k] = e[k].astype("Float64").astype(str)  # NaN queda como categoría "<NA>"
    x = pd.get_dummies(c.astype("category"), drop_first=True).to_numpy(float)
    return np.column_stack([np.ones(len(e)), x])


def logit(x, y, w, b=None, tol=1e-9, it=100, cresta=1e-6):
    w = w / w.mean()
    b = np.zeros(x.shape[1]) if b is None else b.copy()
    r = np.full(x.shape[1], cresta * len(y)); r[0] = 0
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(x @ b, -35, 35)))
        s = np.linalg.solve((x * (w * p * (1 - p))[:, None]).T @ x + np.diag(r), x.T @ (w * (y - p)) - r * b)
        b += s
        if np.abs(s).max() < tol:
            return b
    raise RuntimeError("no converge")


def pred(x, b):
    return 1 / (1 + np.exp(-np.clip(x @ b, -35, 35)))


def upm(e):
    """Conglomerado último: municipio si el estrato tiene varios; segmento si tiene uno (inclusión forzosa)."""
    m = e.groupby("ESTRATO2020")["MPIO"].transform("nunique")
    return np.where(m > 1, "M" + e["MPIO"].astype("Int64").astype(str), "S" + e["SEGMENTO"].astype("Int64").astype(str))


def ee_total(u, estr, cong):
    """Error estándar de un total linealizado, estratificado; estratos de una sola UPM agrupados entre sí."""
    t = pd.DataFrame({"u": u, "h": np.asarray(estr).astype(str), "c": np.asarray(cong)}).groupby(["h", "c"])["u"].sum().reset_index()
    nh = t.groupby("h")["c"].transform("size")
    t.loc[nh == 1, "h"] = "solos"
    nh = t.groupby("h")["c"].transform("size")
    dev = t["u"] - t.groupby("h")["u"].transform("mean")
    return float(np.sqrt((nh / (nh - 1) * dev ** 2)[nh > 1].sum()))


def ee_hogar(u, hogar):
    s = pd.Series(u).groupby(np.asarray(hogar)).sum()
    n = len(s)
    return float(np.sqrt(n / (n - 1) * ((s - s.mean()) ** 2).sum()))


def brechas(e, y, x=None, solo=None, extra=()):
    """Observado − esperado por departamento; el esperado, ajustado sin ese departamento (exacto)."""
    e = e[e[y].notna()].reset_index(drop=True) if x is None else e
    x = diseno_x(e, extra=extra) if x is None else x
    yv, w, dep = e[y].to_numpy(float), e["w"].to_numpy(float), e["dep"].to_numpy()
    b0 = logit(x, yv, w)
    tiene = "ESTRATO2020" in e and e["ESTRATO2020"].notna().all()
    filas = []
    for k in (np.unique(dep) if solo is None else solo):
        s = dep == k
        bk = logit(x[~s], yv[~s], w[~s], b0)
        p = pred(x[s], bk)
        ws = w[s]
        r = yv[s] - p
        u = ws * (r - np.average(r, weights=ws)) / ws.sum()
        es = e.loc[s]
        ee_h = ee_hogar(u, es["hogar"])
        ee_d = ee_total(u, es["ESTRATO2020"], upm(es)) if tiene else np.nan
        filas.append((int(k), NOMBRE[int(k)], int(s.sum()), 100 * np.average(yv[s], weights=ws),
                      100 * np.average(p, weights=ws), 100 * np.average(r, weights=ws), 100 * ee_d, 100 * ee_h))
    t = pd.DataFrame(filas, columns=["dep", "nombre", "n", "observado", "esperado", "brecha", "ee_diseno", "ee_hogar"])
    t["puesto"] = t["brecha"].rank(ascending=False, method="min").astype(int)
    return t


def brechas_todas(e, y, extra=(), exactos=()):
    """Las 33 brechas con un paso de Newton desde el ajuste completo (sin el departamento); exacto en `exactos`."""
    e = e[e[y].notna()].reset_index(drop=True)
    x = diseno_x(e, extra=extra)
    yv, w, dep = e[y].to_numpy(float), e["w"].to_numpy(float), e["dep"].to_numpy()
    wn = w / w.mean()
    b0 = logit(x, yv, w)
    p0 = pred(x, b0)
    r = np.full(x.shape[1], 1e-6 * len(yv)); r[0] = 0
    H = {k: (x[dep == k] * (wn * p0 * (1 - p0))[dep == k][:, None]).T @ x[dep == k] for k in np.unique(dep)}
    Ht = sum(H.values()) + np.diag(r)
    tiene = "ESTRATO2020" in e and e["ESTRATO2020"].notna().all()
    filas = []
    for k in np.unique(dep):
        s = dep == k
        if k in exactos:
            bk = logit(x[~s], yv[~s], w[~s], b0)
        else:  # quitar el departamento: gradiente −g_k, hessiano H − H_k (el término de cresta no cambia)
            bk = b0 - np.linalg.solve(Ht - H[k], x[s].T @ (wn[s] * (yv[s] - p0[s])))
        p = pred(x[s], bk)
        ws, res = w[s], yv[s] - p
        u = ws * (res - np.average(res, weights=ws)) / ws.sum()
        es = e.loc[s]
        filas.append((int(k), NOMBRE[int(k)], int(s.sum()), 100 * np.average(yv[s], weights=ws),
                      100 * np.average(p, weights=ws), 100 * np.average(res, weights=ws),
                      100 * ee_total(u, es["ESTRATO2020"], upm(es)) if tiene else np.nan,
                      100 * ee_hogar(u, es["hogar"]), k in exactos))
    t = pd.DataFrame(filas, columns=["dep", "nombre", "n", "observado", "esperado", "brecha", "ee_diseno", "ee_hogar",
                                     "exacto"])
    t["puesto"] = t["brecha"].rank(ascending=False, method="min").astype(int)
    return t
