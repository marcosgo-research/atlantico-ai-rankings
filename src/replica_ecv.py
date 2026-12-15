"""Réplica de la brecha de uso de IA y conversión en las personas, con la ECV 2025 (plan, 9.1 y 9.2).

Uso: uv run --locked python src/replica_ecv.py validar    (cifras y márgenes publicados; no toca la IA)
     uv run --locked python src/replica_ecv.py estimar
"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

import brecha as b

ECV, OUT = Path("data/raw/ecv2025"), Path("results/ecv")
ATL = 8
# Orden de las actividades en el cuadro C.6 del anexo (20 = IA, que el DANE no publicó en el cuadro)
ANEXO = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20]
TEXTO = {1: "obtener información", 2: "correo", 3: "redes sociales", 4: "comprar", 5: "banca", 6: "educación",
         7: "trámites con el Estado", 8: "descargas y juegos", 9: "medios", 10: "video y entretenimiento",
         12: "buscar trabajo", 13: "nube", 14: "vender", 15: "trabajar en línea por requisito", 16: "llamadas",
         17: "opinar sobre productos", 18: "subir contenido", 19: "consultas educativas", 20: "gestiones médicas",
         21: "IA"}


def csv(nombre, cols):
    with zipfile.ZipFile(ECV / f"{nombre}.zip") as z:
        f = next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(f) as h:
            d = pd.read_csv(h, sep=";", encoding="latin-1", dtype=str, usecols=lambda c: c.strip("ï»¿") in cols)
    d.columns = [c.strip("ï»¿") for c in d.columns]
    for c in d.columns:
        d[c] = pd.to_numeric(d[c].str.replace(",", "."), errors="coerce")
    return d


def leer():
    per = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]
    d = csv("composicion", per + ["FEX_C", "P6020", "P6040"])
    n = len(d)
    act = [f"P1083S{k}" for k in TEXTO]
    for nom, cols in (("tic", ["P1084"] + act), ("educacion", ["P8586", "P8587", "P1088"]),
                      ("trabajo", ["P6240", "P6250", "P6260", "P6270", "P6370S2", "P6435", "P8634", "P3193"]),
                      ("diseno", ["MPIO", "SEGMENTO", "ESTRATO2020"])):
        d = d.merge(csv(nom, per + cols), on=per, how="left", validate="1:1")
    s = csv("servicios", ["DIRECTORIO", "SECUENCIA_ENCUESTA", "I_HOGAR"])  # ahí es el número de hogar
    d = d.merge(s.rename(columns={"SECUENCIA_ENCUESTA": "SECUENCIA_P"}), on=["DIRECTORIO", "SECUENCIA_P"],
                how="left", validate="m:1")
    v = csv("vivienda", ["DIRECTORIO", "P1_DEPARTAMENTO", "CLASE"])
    d = d.merge(v, on="DIRECTORIO", how="left", validate="m:1")
    assert len(d) == n
    d = d.rename(columns={"FEX_C": "w", "P6020": "sexo", "P6040": "edad", "CLASE": "zona", "P1_DEPARTAMENTO": "dep",
                          "P6240": "activ", "P6435": "posic"})
    d["internet"] = d["P1084"].between(1, 4).astype(int)
    for k in TEXTO:
        d[f"a{k}"] = ((d[f"P1083S{k}"] == 1) & (d["internet"] == 1)).astype(float)
    d["estudia"] = (d["P8586"] == 1).astype(int)
    # A quien estudia se le pregunta el nivel que cursa (P1088), no el alcanzado: se lleva a la misma escala, sin título
    d["educ"] = d["P8587"].fillna(d["P1088"].map({1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 8, 7: 10, 8: 12}))
    m = d.groupby("ESTRATO2020")["MPIO"].transform("nunique")
    d["upm"] = np.where(m > 1, d["MPIO"], d["SEGMENTO"] + 1e7)
    return d


def ee_diseno(u, est, upm):
    """Error de un total linealizado u (ya ponderado), estratificado y por conglomerados."""
    t = pd.DataFrame({"u": u, "e": np.asarray(est), "p": np.asarray(upm)}).groupby(["e", "p"])["u"].sum()
    n = t.groupby("e").transform("size"); med = t.groupby("e").transform("mean")
    solo = n == 1
    return float(np.sqrt(((t - med)[~solo] ** 2 * (n / (n - 1).where(~solo, 1))[~solo]).sum()
                         + ((t - t.mean())[solo] ** 2).sum()))


def ee_media(v, g):
    w = g["w"].to_numpy()
    return ee_diseno(w * (v - np.average(v, weights=w)) / w.sum(), g["ESTRATO2020"], g["upm"])


def validar():
    d = leer(); d5 = d[d["edad"] >= 5]; u = d5[d5["internet"] == 1]
    wb = openpyxl.load_workbook(ECV / "anex-TICH-2025.xlsx", read_only=True, data_only=True)
    filas, dep, area = [], None, None
    cod = {v.upper(): k for k, v in b.NOMBRE.items()}
    for f in wb["C.6"].iter_rows(min_row=14, values_only=True):
        dep, area = (str(f[0]).strip(), str(f[1]).strip()) if f[0] else (dep, str(f[1]).strip() if f[1] else area)
        if not (f[2] and str(f[2]).strip() == "TOTAL" and area == "TOTAL" and isinstance(f[3], (int, float))):
            continue
        k = next((c for n, c in cod.items() if dep.upper().startswith(n)), None)
        g = u if "NACIONAL" in dep.upper() else u[u["dep"] == k]
        if g.empty:
            print("sin emparejar:", dep); continue
        filas.append((dep, "usuarios", f[3], g["w"].sum() / 1e3, f[4] / 1.96, np.nan))
        for j, a in enumerate(ANEXO):
            c = 7 + 5 * j
            x = (g["w"] * g[f"a{a}"])
            # margen publicado del total expandido; aquí, el error del total de la actividad en el departamento
            filas.append((dep, TEXTO[a], f[c], x.sum() / 1e3, f[c + 1] / 1.96,
                          ee_diseno(x / 1e3, g["ESTRATO2020"], g["upm"])))
    t = pd.DataFrame(filas, columns=["dominio", "dato", "publicado", "propio", "ee_dane", "ee_propio"])
    t["dif"] = t["propio"] - t["publicado"]
    t.round(4).to_csv(OUT / "validacion.csv", index=False)
    print(len(d), "personas;", t["dominio"].nunique(), "dominios;", len(t), "cifras; diferencia máx. (miles):", t["dif"].abs().max())
    print(t[t["dif"].abs() > 0.01].head(10))
    r = (t["ee_propio"] / t["ee_dane"]); print("razón ee propio/DANE:", r.describe().round(2).to_dict())
    print(d[["sexo", "edad", "zona", "dep", "activ", "I_HOGAR", "ESTRATO2020"]][d["edad"].between(15, 64)].isna().mean())
    e = d[d["edad"].between(15, 64)]
    print("sin nivel:", e["P8587"].isna().mean(), "estudia:", e["estudia"].mean(), pd.crosstab(e["estudia"], e["P8587"].isna()))
    print(e[e.dep == ATL].agg({"MPIO": "nunique", "SEGMENTO": "nunique"}), len(e), (e.dep == ATL).sum())


def matriz(d, extra=()):
    cat = pd.DataFrame({"sxe": d["sexo"].astype(int).astype(str) + "_" + (d["edad"] // 5).astype(int).astype(str),
                        "educ": d["educ"], "zona": d["zona"], "activ": d["activ"], "posic": d["posic"].fillna(0),
                        "ingreso": d["decil"]})
    for c in extra:
        cat[c] = d[c]
    x = pd.get_dummies(cat.astype("category"), drop_first=True).to_numpy(float)
    return np.column_stack([np.ones(len(d)), x])


def brechas(d, y, extra=(), exacto=False):
    """Observado menos esperado en cada departamento, con el modelo ajustado en los demás."""
    d = d.reset_index(drop=True)
    x, yv, w, dep = matriz(d, extra), d[y].to_numpy(float), d["w"].to_numpy(), d["dep"].to_numpy()
    b0 = b.logit(x, yv, w, it=300); p0 = b.pred(x, b0); wn = w / w.mean()
    h = {k: (x[dep == k] * (wn * p0 * (1 - p0))[dep == k][:, None]).T @ x[dep == k] for k in np.unique(dep)}
    r = np.full(x.shape[1], 1e-3); r[0] = 0; ht, filas = sum(h.values()) + np.diag(r), []
    for k in np.unique(dep):
        e = dep == k
        bk = b.logit(x[~e], yv[~e], w[~e], it=300) if exacto else \
            b0 - np.linalg.solve(ht - h[k], x[e].T @ (wn[e] * (yv[e] - p0[e])))
        p = b.pred(x[e], bk)
        o, q = np.average(yv[e], weights=w[e]), np.average(p, weights=w[e])
        filas.append((int(k), b.NOMBRE[int(k)], int(e.sum()), 100 * o, 100 * q, 100 * (o - q),
                      100 * ee_media(yv[e] - p, d[e])))
    t = pd.DataFrame(filas, columns=["dep", "nombre", "n", "observado", "esperado", "brecha", "ee"])
    t["ic_inf"], t["ic_sup"] = t["brecha"] - 1.96 * t["ee"], t["brecha"] + 1.96 * t["ee"]
    t["puesto"] = t["brecha"].rank(ascending=False).astype(int)
    return t


def estimar():
    d = leer(); d = d[d["edad"].between(15, 64)].copy()
    o = d.sort_values("I_HOGAR"); ac = (o["w"].cumsum() - o["w"] / 2) / o["w"].sum()
    d["decil"] = np.minimum((ac * 10).astype(int), 9)
    d["ia"] = d["a21"]; d["economica"] = ((d["a14"] == 1) | (d["a15"] == 1)).astype(float)
    c = pd.read_csv("data/processed/geih/cruce_ciuo_exposicion.csv", dtype={"oficio_c8": str})
    d["oficio"] = d["P6370S2"].map(lambda v: f"{int(v):05d}"[:4] if pd.notna(v) else None)
    d = d.merge(c[["oficio_c8", "grupo_a"]], left_on="oficio", right_on="oficio_c8", how="left")
    d["ocupado"] = d["posic"].notna()
    emp = d[d["ocupado"] & (d["estudia"] == 0)]
    print("ocupados sin grupo de exposición:", emp["grupo_a"].isna().mean().round(4), "| ocupados:", len(emp))
    partes, atl = [], d["dep"] == ATL
    def suma(nom, t):
        partes.append(t.assign(prueba=nom)); a = t[t["dep"] == ATL].iloc[0]
        print(f"{nom:58s} n={a.n:5d} obs={a.observado:5.1f} esp={a.esperado:5.1f} brecha={a.brecha:+5.1f} "
              f"({a.ic_inf:+.1f}, {a.ic_sup:+.1f}) puesto {a.puesto}/{len(t)}")
    suma("9.1 PRINCIPAL uso de IA, 15-64", brechas(d, "ia", exacto=True))
    suma("9.1 + asistencia escolar", brechas(d, "ia", ("estudia",)))
    suma("9.1 solo quienes no estudian", brechas(d[d["estudia"] == 0], "ia"))
    suma("9.1 + usa internet", brechas(d, "ia", ("internet",)))
    suma("9.1 15-24", brechas(d[d["edad"] < 25], "ia")); suma("9.1 25-64", brechas(d[d["edad"] >= 25], "ia"))
    suma("9.2 PRINCIPAL vende o trabaja en línea | usa IA", brechas(emp[emp["ia"] == 1], "economica", exacto=True))
    suma("9.2 uso de IA, ocupados que no estudian", brechas(emp, "ia"))
    for g in ("alta", "baja"):
        suma(f"9.2 uso de IA, ocupaciones de exposición {g}", brechas(emp[emp["grupo_a"] == g], "ia"))
    suma("9.2 vende por internet, ocupados", brechas(emp, "a14"))
    suma("9.2 trabaja en línea por requisito, ocupados", brechas(emp, "a15"))
    for k, n in TEXTO.items():
        if k != 21:
            suma(f"actividad: {n}", brechas(d, f"a{k}"))
    cap = d[d["MPIO"] % 1000 == 1].copy()
    suma("exploratorio: solo capitales, uso de IA", brechas(cap, "ia"))
    t = pd.concat(partes); t.round(3).to_csv(OUT / "brechas_ecv.csv", index=False)
    v = pd.read_csv("results/brecha_entic.csv").query("medida=='uso' and variante=='A'")
    m = v.merge(partes[0], on="dep", suffixes=("_2024", "_2025"))
    r = lambda q: np.corrcoef(q["brecha_2024"].rank(), q["brecha_2025"].rank())[0, 1]
    print("Spearman 2024-2025:", round(r(m), 2), "| sin Amazonia, Orinoquia e islas:", round(r(m[m["dep"] < 81]), 2))
    m[["dep", "nombre_2024", "brecha_2024", "ee_2024", "puesto_2024", "observado_2024", "observado_2025", "brecha_2025",
       "ee_2025", "puesto_2025"]].round(2).to_csv(OUT / "estabilidad_2024_2025.csv", index=False)
    print(m.sort_values("puesto_2025")[["nombre_2024", "observado_2024", "observado_2025", "brecha_2024", "brecha_2025",
                                         "ee_2025", "puesto_2024", "puesto_2025"]].round(1).to_string(index=False))
    q = partes[0]; tau = np.sqrt(max(0, q["brecha"].var() - (q["ee"] ** 2).mean()))
    print("nacional IA 15-64:", round(100 * np.average(d["ia"], weights=d["w"]), 1), "| tau entre departamentos:", round(tau, 2))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    {"validar": validar, "estimar": estimar}[sys.argv[1]]()
