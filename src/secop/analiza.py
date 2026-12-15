"""Tasas, peso en valor, intervalos y puestos por departamento (docs/datos_secop.md, secciones 6 a 9).

Uso: python -I src/secop/analiza.py
Lee data/raw/secop/ (denominadores, aciertos de SECOP II y SECOP I, entidades) y
results/secop/etiquetas_manuales.csv. Escribe results/secop/*.csv, *.md y resumen.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clasifica import ATL, PERSONA, SERV_PERSONALES, limpia  # noqa: E402
from clasifica_s1 import departamento as depto_s1, es_persona  # noqa: E402
import anonimo  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
CRUDOS = RAIZ / "data" / "raw" / "secop"
RES = RAIZ / "results" / "secop"
REPS = 10000
SEMILLA = 20261215
TOPE = 1e12
VENTANAS = {"2023-2026": (2023, 2026), "2019-2026": (2019, 2026)}
VERSIONES = {
    "principal": lambda d: pd.Series(True, index=d.index),
    "S1_sin_servicios_personas": lambda d: ~d["persona"],
    "S2_sin_nacionales": lambda d: ~d["nacional"],
    "S3_sin_ambos": lambda d: ~d["persona"] & ~d["nacional"],
}
CLASES = {"a": ["a"], "b": ["b"], "a+b": ["a", "b"], "c": ["c"]}
DISTRITO, GOBERNACION = "890102018", "890102006"
FUERA = ("No Definido", "(vacío)")


# ---------------------------------------------------------------- estadística
def _poisson_cdf(k: int, mu: float) -> float:
    if mu <= 0:
        return 1.0
    logs = [-mu + i * math.log(mu) - math.lgamma(i + 1) for i in range(k + 1)]
    m = max(logs)
    return min(1.0, math.exp(m) * sum(math.exp(x - m) for x in logs))


def _biseccion(f, lo: float, hi: float) -> float:
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) else (lo, mid)
    return (lo + hi) / 2


def garwood(k: int, n: float) -> tuple[float, float]:
    """Intervalo exacto de Poisson al 95 % para la tasa k/n, por cada 10.000."""
    techo = 10 * k + 50
    lo = 0.0 if k == 0 else _biseccion(lambda mu: 1 - _poisson_cdf(k - 1, mu) < 0.025, 0.0, techo)
    hi = _biseccion(lambda mu: _poisson_cdf(k, mu) > 0.025, 0.0, techo)
    return lo / n * 1e4, hi / n * 1e4


def wilson(k: int, n: int) -> tuple[float, float, float]:
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    z, p = 1.96, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


def puestos(valores: np.ndarray, col: int) -> np.ndarray:
    """Puesto (1 = mayor) de la columna col en cada repetición."""
    return 1 + (valores > valores[:, [col]]).sum(axis=1)


# ---------------------------------------------------------------- datos
def den_s2() -> pd.DataFrame:
    filas = []
    for f in sorted(CRUDOS.glob("denominadores_*_*.json")):
        anio = int(f.stem.split("_")[1])
        d = json.loads(f.read_text(encoding="utf-8"))
        clave = ["departamento", "orden", "justificacion_modalidad_de", "tipodocproveedor"]
        n, v = pd.DataFrame(d["n"]), pd.DataFrame(d["v"])
        for c in clave:
            n[c] = n[c].fillna("(vacío)") if c in n else "(vacío)"
            v[c] = v[c].fillna("(vacío)") if c in v else "(vacío)"
        m = n.merge(v, on=clave, how="left")
        m["anio"] = anio
        filas.append(m)
    d = pd.concat(filas, ignore_index=True)
    for c in ("n", "n_id", "n_v", "valor"):
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["persona"] = d["justificacion_modalidad_de"].eq(SERV_PERSONALES) & d["tipodocproveedor"].isin(PERSONA)
    d["nacional"] = d["orden"].eq("Nacional")
    d["plataforma"] = "SECOP II"
    d["camara"] = False
    return d[["departamento", "anio", "persona", "nacional", "plataforma", "camara", "n", "n_id", "n_v", "valor"]]


def den_s1() -> pd.DataFrame:
    filas = []
    for f in sorted(CRUDOS.glob("s1_denominadores_*.json")):
        anio = int(f.stem.split("_")[-1])
        d = json.loads(f.read_text(encoding="utf-8"))
        clave = ["departamento_entidad", "orden_entidad", "tipo_de_contrato", "modalidad_de_contratacion",
                 "tipo_identifi_del_contratista"]
        n, v = pd.DataFrame(d["n"]), pd.DataFrame(d["v"])
        for c in clave:
            n[c] = n[c].fillna("") if c in n else ""
            v[c] = v[c].fillna("") if c in v else ""
        m = n.merge(v, on=clave, how="left")
        m["anio"] = anio
        filas.append(m)
    if not filas:
        return pd.DataFrame()
    d = pd.concat(filas, ignore_index=True)
    for c in ("n", "n_v", "valor"):
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["n_id"] = d["n"]
    d["departamento"] = d["departamento_entidad"].map(depto_s1)
    d["persona"] = [es_persona(t, m, x) for t, m, x in zip(d["tipo_de_contrato"], d["modalidad_de_contratacion"],
                                                           d["tipo_identifi_del_contratista"])]
    d["nacional"] = d["orden_entidad"].str.startswith("NACIONAL")
    d["plataforma"] = "SECOP I"
    d["camara"] = False
    return d[["departamento", "anio", "persona", "nacional", "plataforma", "camara", "n", "n_id", "n_v", "valor"]]


def den_camaras() -> pd.DataFrame:
    """Filas negativas: contratos de cámaras de comercio en SECOP I, para restarlos del denominador."""
    f = CRUDOS / "s1_camaras.json"
    if not f.exists():
        return pd.DataFrame()
    d = json.loads(f.read_text(encoding="utf-8"))
    clave = ["departamento_entidad", "anno_firma_contrato", "nombre_entidad"]
    m = pd.DataFrame(d["n"]).merge(pd.DataFrame(d["v"]), on=clave, how="left")
    for c in ("n", "n_v", "valor"):
        m[c] = -pd.to_numeric(m[c], errors="coerce").fillna(0)
    m["n_id"] = m["n"]
    m["departamento"] = m["departamento_entidad"].map(depto_s1)
    m["anio"] = pd.to_numeric(m["anno_firma_contrato"])
    m["persona"], m["nacional"], m["plataforma"], m["camara"] = False, False, "SECOP I", True
    return m[["departamento", "anio", "persona", "nacional", "plataforma", "camara", "n", "n_id", "n_v", "valor"]]


def anios_s1() -> set[int]:
    den = {int(f.stem.split("_")[-1]) for f in CRUDOS.glob("s1_denominadores_*.json")}
    cand = {int(f.stem.split("_")[-1]) for f in CRUDOS.glob("s1_cand_*.json")}
    return den & cand


def aciertos_todos(man: pd.DataFrame) -> pd.DataFrame:
    h2 = pd.read_csv(CRUDOS / "aciertos.csv", dtype={"nit_entidad": str, "id_contrato": str})
    h2["plataforma"] = "SECOP II"
    h2["nacional"] = h2["orden"].eq("Nacional")
    partes = [h2]
    if (CRUDOS / "aciertos_s1.csv").exists():
        h1 = pd.read_csv(CRUDOS / "aciertos_s1.csv", dtype={"nit_entidad": str, "id_contrato": str})
        h1["nacional"] = h1["orden"].fillna("").str.startswith("NACIONAL")
        partes.append(h1)
    h = pd.concat(partes, ignore_index=True)
    for c in ("persona_servicios", "fuerte", "fuerte_reg", "muestra", "atl"):
        h[c] = h[c].astype(str).eq("True")
    h["persona"] = h["persona_servicios"]
    nom = h["nombre_entidad"].fillna("").str.upper().str.replace("Á", "A")
    h["camara"] = nom.str.contains("CAMARA DE COMERCIO")
    h["anio"] = pd.to_numeric(h["anio"], errors="coerce")
    h = h.merge(man[["id_contrato", "manual", "motivo"]], on="id_contrato", how="left")
    return h


def filtra(den, hits, ventana, version, plataformas, con_camaras=False):
    """Sin cámaras de comercio (principal): se quitan sus aciertos y se restan sus contratos del denominador.
    Con cámaras: se quitan las filas negativas, así que quedan dentro."""
    y0, y1 = VENTANAS[ventana]
    dd = den[(den["anio"] >= y0) & (den["anio"] <= y1) & den["plataforma"].isin(plataformas)]
    dd = dd[VERSIONES[version](dd)]
    hh = hits[(hits["anio"] >= y0) & (hits["anio"] <= y1) & hits["plataforma"].isin(plataformas)]
    hh = hh[VERSIONES[version](hh)]
    if con_camaras:
        dd = dd[~dd["camara"]]
    else:
        hh = hh[~hh["camara"]]
    return dd, hh


def plataformas_de(ventana: str, s1: set[int]) -> tuple[list[str], str]:
    y0, y1 = VENTANAS[ventana]
    if all(y in s1 for y in range(y0, y1 + 1)):
        return ["SECOP I", "SECOP II"], "SECOP I + II"
    return ["SECOP II"], "solo SECOP II"


# ---------------------------------------------------------------- tablas
def tabla(hits, den, ventana, version, clase, plataformas, etiqueta="auto", fuerte="fuerte", seed=SEMILLA,
          con_camaras=False):
    dd, hh = filtra(den, hits, ventana, version, plataformas, con_camaras)
    hh = hh[hh[fuerte] & hh[etiqueta].isin(CLASES[clase])] if etiqueta != "manual" else \
        hh[hh["manual"].isin(CLASES[clase])]
    g = dd.groupby("departamento").agg(N=("n", "sum"), N_valor=("n_v", "sum"), valor_total=("valor", "sum"))
    g = g.drop(index=[x for x in FUERA if x in g.index])
    deps = list(g.index)
    g["k"] = hh.groupby("departamento").size().reindex(deps, fill_value=0)
    vv = hh[(hh["valor"] > 0) & (hh["valor"] <= TOPE)]
    g["valor_ia"] = vv.groupby("departamento")["valor"].sum().reindex(deps, fill_value=0)
    g["tasa_10mil"] = g["k"] / g["N"] * 1e4
    ci = [garwood(int(a), b) for a, b in zip(g["k"], g["N"])]
    g["tasa_lo"], g["tasa_hi"] = [c[0] for c in ci], [c[1] for c in ci]
    g["peso_valor_pct"] = g["valor_ia"] / g["valor_total"] * 100
    rng = np.random.default_rng(seed)
    # Puesto: bootstrap paramétrico, k* ~ Poisson(k) (sección 9; el a priori de Jeffreys queda aparte).
    sim_t = np.column_stack([rng.poisson(int(a), REPS) / b for a, b in zip(g["k"], g["N"])])
    sim_j = np.column_stack([rng.gamma(int(a) + 0.5, 1.0, REPS) / b for a, b in zip(g["k"], g["N"])])
    sim_v = np.zeros((REPS, len(deps)))
    for j, dep in enumerate(deps):
        vals = vv.loc[vv["departamento"] == dep, "valor"].to_numpy()
        if len(vals) == 0:
            continue
        cuantos = rng.poisson(len(vals), REPS)
        tot = np.repeat(np.arange(REPS), cuantos)
        idx = rng.integers(0, len(vals), cuantos.sum())
        sim_v[:, j] = np.bincount(tot, weights=vals[idx], minlength=REPS) / g["valor_total"].iloc[j] * 100
    g["peso_lo"] = np.percentile(sim_v, 2.5, axis=0)
    g["peso_hi"] = np.percentile(sim_v, 97.5, axis=0)
    g["puesto_tasa"] = g["tasa_10mil"].rank(ascending=False, method="min").astype(int)
    g["puesto_peso"] = g["peso_valor_pct"].rank(ascending=False, method="min").astype(int)
    for nombre, sim in (("tasa", sim_t), ("peso", sim_v), ("tasa_jeffreys", sim_j)):
        r = np.column_stack([puestos(sim, j) for j in range(len(deps))])
        g[f"puesto_{nombre}_lo"] = np.percentile(r, 2.5, axis=0).astype(int)
        g[f"puesto_{nombre}_hi"] = np.percentile(r, 97.5, axis=0).astype(int)
    g.insert(0, "ventana", ventana)
    g.insert(1, "version", version)
    g.insert(2, "clase", clase)
    g.insert(3, "cobertura", " + ".join(sorted(plataformas)))
    g.insert(4, "etiqueta", etiqueta if fuerte == "fuerte" else f"{etiqueta} (regla registrada)")
    g.insert(5, "camaras", "con cámaras" if con_camaras else "sin cámaras")
    return g.reset_index()


def corregida(hits, den, ventana, version, clase, plataformas, con_camaras=False):
    """Atlántico con etiquetas manuales; los demás con conteos automáticos corregidos por la matriz de
    confusión de la muestra (a priori Beta(1/2, 1/2) por etiqueta automática) y Poisson encima."""
    rng = np.random.default_rng(SEMILLA + 1)
    dd, hh = filtra(den, hits, ventana, version, plataformas, con_camaras)
    N = dd.groupby("departamento")["n"].sum().drop(list(FUERA), errors="ignore")
    deps = list(N.index)
    objetivo = set(CLASES[clase])
    muestra = hits[hits["muestra"] & hits["manual"].notna()]
    p_sim, p_med = {}, {}
    for lab in "abcd":
        m = muestra[muestra["auto"] == lab]
        si = int(m["manual"].isin(objetivo).sum())
        p_sim[lab] = rng.beta(si + 0.5, len(m) - si + 0.5, REPS)
        p_med[lab] = (si + 0.5) / (len(m) + 1)
    sim = np.zeros((REPS, len(deps)))
    punto = []
    for j, dep in enumerate(deps):
        sub = hh[hh["departamento"] == dep]
        if dep == ATL:
            kk = int(sub["manual"].isin(objetivo).sum())
            sim[:, j] = rng.poisson(kk, REPS) / N[dep]
            punto.append(kk)
            continue
        esperado = np.zeros(REPS)
        pt = 0.0
        for lab in "abcd":
            n_lab = int((sub["auto"] == lab).sum())
            esperado += n_lab * p_sim[lab]
            pt += n_lab * p_med[lab]
        sim[:, j] = rng.poisson(esperado) / N[dep]
        punto.append(pt)
    j = deps.index(ATL)
    r = puestos(sim, j)
    tasa = np.array(punto) / N.to_numpy() * 1e4
    lo, hi = garwood(int(punto[j]), N[ATL])
    return {"ventana": ventana, "version": version, "clase": clase, "cobertura": " + ".join(sorted(plataformas)),
            "camaras": "con cámaras" if con_camaras else "sin cámaras",
            "atl_k_manual": int(punto[j]), "atl_N": int(N[ATL]), "atl_tasa": float(tasa[j]), "atl_tasa_lo": lo,
            "atl_tasa_hi": hi, "mediana_otros": float(np.median(np.delete(tasa, j))),
            "puesto_puntual": int(1 + (tasa > tasa[j]).sum()), "puesto_lo": int(np.percentile(r, 2.5)),
            "puesto_hi": int(np.percentile(r, 97.5)), "n_unidades": len(deps)}


def entidades_grandes(hits) -> pd.DataFrame:
    filas = []
    for f in sorted(CRUDOS.glob("entidades_*_*.json")):
        anio = int(f.stem.split("_")[1])
        d = json.loads(f.read_text(encoding="utf-8"))
        m = pd.DataFrame(d["n"]).merge(pd.DataFrame(d["v"]), on=["nit_entidad", "departamento", "orden"], how="left")
        m["anio"] = anio
        filas.append(m)
    if not filas:
        return pd.DataFrame()
    e = pd.concat(filas, ignore_index=True)
    e["n"] = pd.to_numeric(e["n"]).fillna(0)
    e = e[(e["anio"] >= 2023) & (e["anio"] <= 2026)]
    tot = e.groupby("nit_entidad").agg(N=("n", "sum"), orden=("orden", "first"), departamento=("departamento", "first"))
    hh = hits[(hits["anio"] >= 2023) & (hits["plataforma"] == "SECOP II") & hits["fuerte"]]
    tot["k_a_auto"] = hh[hh["auto"] == "a"].groupby("nit_entidad").size().reindex(tot.index, fill_value=0)
    nombres = hits.groupby("nit_entidad")["nombre_entidad"].first()
    tot["nombre"] = nombres.reindex(tot.index)
    g = tot[(tot["N"] >= 5000) & (tot["orden"] != "Nacional")].copy()
    g["tasa_a_10mil"] = g["k_a_auto"] / g["N"] * 1e4
    g["puesto"] = g["tasa_a_10mil"].rank(ascending=False, method="min").astype(int)
    return g.sort_values("puesto")


def md(df: pd.DataFrame) -> str:
    cab = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    return cab + "\n".join("| " + " | ".join(str(x) for x in fila) + " |" for fila in df.itertuples(index=False))


# ---------------------------------------------------------------- principal
def main() -> None:
    RES.mkdir(parents=True, exist_ok=True)
    man = anonimo.restituir(pd.read_csv(RES / "etiquetas_manuales.csv", dtype={"id_contrato": str}))
    hits = aciertos_todos(man)
    d2, d1 = den_s2(), den_s1()
    dc = den_camaras()
    den = pd.concat([x for x in (d2, d1, dc) if len(x)], ignore_index=True)
    s1 = anios_s1()
    cobertura = {v: plataformas_de(v, s1)[1] for v in VENTANAS}

    # 1. Todas las combinaciones (etiqueta automática, regla revisada).
    T = []
    for v in VENTANAS:
        plats = plataformas_de(v, s1)[0]
        for s in VERSIONES:
            for c in CLASES:
                T.append(tabla(hits, den, v, s, c, plats))
        # Variantes de cobertura y de regla, solo para la clase (a) y la versión principal.
        if "SECOP I" in plats:
            T.append(tabla(hits, den, v, "principal", "a", ["SECOP II"]))
        T.append(tabla(hits, den, v, "principal", "a", plats, etiqueta="auto_reg", fuerte="fuerte_reg"))
        for c in ("a", "b", "a+b"):
            T.append(tabla(hits, den, v, "principal", c, plats, con_camaras=True))
    T = pd.concat(T, ignore_index=True)
    T.to_csv(RES / "departamentos.csv", index=False, encoding="utf-8")

    # 2. Serie anual (clase a y a+b, versión principal).
    A = []
    for y in range(2019, 2027):
        VENTANAS[str(y)] = (y, y)
        plats = ["SECOP I", "SECOP II"] if y in s1 else ["SECOP II"]
        for c in ("a", "a+b"):
            A.append(tabla(hits, den, str(y), "principal", c, plats))
    A = pd.concat(A, ignore_index=True)
    A.to_csv(RES / "departamentos_anual.csv", index=False, encoding="utf-8")
    for y in range(2019, 2027):
        VENTANAS.pop(str(y))

    # 3. Variante con etiquetas manuales en el Atlántico.
    corr = [corregida(hits, den, v, s, c, plataformas_de(v, s1)[0]) for v in VENTANAS for s in VERSIONES
            for c in ("a", "a+b")]
    corr += [corregida(hits, den, v, "principal", c, plataformas_de(v, s1)[0], con_camaras=True)
             for v in VENTANAS for c in ("a", "a+b")]
    C = pd.DataFrame(corr)
    C.to_csv(RES / "atlantico_corregido.csv", index=False, encoding="utf-8")

    # 4. Precisión.
    prec = []
    muestra = hits[hits["muestra"] & hits["manual"].notna()]
    atl_m = hits[hits["atl"] & hits["manual"].notna()]
    for grupo, sub in (("muestra fuera del Atlántico (SECOP II)", muestra),
                       ("Atlántico, entidades públicas", atl_m[~atl_m["camara"]]),
                       ("Cámara de Comercio de Barranquilla", atl_m[atl_m["camara"]])):
        for regla, fu, au in (("revisada", "fuerte", "auto"), ("registrada", "fuerte_reg", "auto_reg")):
            s = sub[sub[fu]]
            for medida, k in (("habla de IA: a, b o c", int((s["manual"] != "d").sum())),
                              ("compra o construye IA: a", int((s["manual"] == "a").sum())),
                              ("a o b", int(s["manual"].isin(["a", "b"]).sum()))):
                p, lo, hi = wilson(k, len(s))
                prec.append({"grupo": grupo, "regla": regla, "medida": medida, "k": k, "n": len(s),
                             "p": round(p, 3), "lo": round(lo, 3), "hi": round(hi, 3)})
            k = int((sub[au] == sub["manual"]).sum())
            p, lo, hi = wilson(k, len(sub))
            prec.append({"grupo": grupo, "regla": regla, "medida": "etiqueta automática = manual (todos los aciertos)",
                         "k": k, "n": len(sub), "p": round(p, 3), "lo": round(lo, 3), "hi": round(hi, 3)})
        # Exhaustividad de la regla revisada frente a la registrada, entre los que hablan de IA.
        ia = sub[sub["manual"] != "d"]
        k = int(ia["fuerte"].sum())
        p, lo, hi = wilson(k, len(ia))
        prec.append({"grupo": grupo, "regla": "revisada", "medida": "aciertos reales que la regla revisada conserva",
                     "k": k, "n": len(ia), "p": round(p, 3), "lo": round(lo, 3), "hi": round(hi, 3)})
    P = pd.DataFrame(prec)
    P.to_csv(RES / "precision.csv", index=False, encoding="utf-8")
    pd.crosstab(muestra["auto"], muestra["manual"]).to_csv(RES / "confusion_muestra.csv", encoding="utf-8")
    pd.crosstab(atl_m["auto"], atl_m["manual"]).to_csv(RES / "confusion_atlantico.csv", encoding="utf-8")

    # 5. Atlántico: lista, entidades y diez mayores (a) manuales.
    atl = hits[hits["atl"]].copy()
    # Texto del objeto solo para entidades públicas (leídos: sin nombres de personas). Los objetos de la Cámara
    # nombran a conferencistas y contratistas, así que no se copian; se consultan por la URL.
    atl["objeto"] = atl["objeto_del_contrato"].map(limpia).where(~atl["camara"], "")
    cols = ["plataforma", "id_contrato", "anio", "nombre_entidad", "nit_entidad", "valor", "tipo_de_contrato",
            "persona_servicios", "claros", "debiles", "auto", "manual", "motivo", "objeto", "urlproceso"]
    atl[cols].sort_values(["manual", "valor"], ascending=[True, False]).to_csv(
        RES / "atlantico_contratos.csv", index=False, encoding="utf-8")
    top = atl[(atl["manual"] == "a") & (atl["valor"] <= TOPE) & ~atl["camara"]].nlargest(10, "valor")
    top[["anio", "nombre_entidad", "valor", "objeto", "urlproceso", "plataforma"]].to_csv(
        RES / "atlantico_top10_a.csv", index=False, encoding="utf-8")
    camb = atl[atl["camara"]]
    resumen_camara = camb.groupby(["anio", "manual"]).agg(n=("id_contrato", "size"), valor=("valor", "sum")).reset_index()
    resumen_camara.to_csv(RES / "camara_barranquilla_por_anio.csv", index=False, encoding="utf-8")
    ent = []
    grandes = entidades_grandes(hits)
    for nit, nombre in ((DISTRITO, "Distrito de Barranquilla"), (GOBERNACION, "Gobernación del Atlántico")):
        for v in VENTANAS:
            y0, y1 = VENTANAS[v]
            sv = atl[(atl["nit_entidad"] == nit) & (atl["anio"] >= y0) & (atl["anio"] <= y1)]
            dd2 = None
            fila = {"entidad": nombre, "nit": nit, "ventana": v}
            for c in "abcd":
                fila[f"k_{c}_manual"] = int((sv["manual"] == c).sum())
            fila["valor_a_manual"] = float(sv.loc[(sv["manual"] == "a") & (sv["valor"] <= TOPE), "valor"].sum())
            fila["valor_ab_manual"] = float(sv.loc[sv["manual"].isin(["a", "b"]) & (sv["valor"] <= TOPE), "valor"].sum())
            if v == "2023-2026" and len(grandes) and nit in grandes.index:
                fila["N_secop2"] = int(grandes.loc[nit, "N"])
                fila["k_a_auto_secop2"] = int(grandes.loc[nit, "k_a_auto"])
                fila["tasa_a_manual_10mil"] = fila["k_a_manual"] / fila["N_secop2"] * 1e4
                lo, hi = garwood(fila["k_a_manual"], fila["N_secop2"])
                fila["tasa_lo"], fila["tasa_hi"] = lo, hi
                fila["puesto_auto_entre_grandes"] = int(grandes.loc[nit, "puesto"])
                fila["n_grandes"] = len(grandes)
            ent.append(fila)
    E = pd.DataFrame(ent)
    E.to_csv(RES / "entidades_atlantico.csv", index=False, encoding="utf-8")
    if len(grandes):
        grandes.to_csv(RES / "entidades_grandes_2023_2026.csv", encoding="utf-8")

    # 6. Duplicados y valores irreales.
    a_all = hits[hits["fuerte"] & (hits["auto"] == "a")]
    proc = a_all.groupby(["departamento", "proceso_de_compra"]).size()
    calidad = {
        "procesos_con_mas_de_un_contrato_a": int((proc > 1).sum()),
        "contratos_en_esos_procesos": int(proc[proc > 1].sum()),
        "aciertos_valor_irreal": int(((hits["valor"] <= 0) | (hits["valor"] > TOPE)).sum()),
        "denominador_filas_valor_irreal": float((den["n"] - den["n_v"]).sum()),
        "secop2_filas_menos_ids_distintos": float((d2["n"] - d2["n_id"]).sum()),
        "atlantico_contratos_a_por_proyecto_SENA": int(atl[(atl["manual"] == "a") &
                                                           atl["nombre_entidad"].str.contains("SENA", na=False)].shape[0]),
    }

    # 7. Tabla principal (2023-2026, versión principal) y resumen.
    def sub(v, s, c, et="auto", cob=None, cam="sin cámaras"):
        q = T[(T["ventana"] == v) & (T["version"] == s) & (T["clase"] == c) & (T["etiqueta"] == et)
              & (T["camaras"] == cam)]
        if cob:
            q = q[q["cobertura"] == cob]
        else:
            q = q[q["cobertura"] == " + ".join(sorted(plataformas_de(v, s1)[0]))]
        return q.set_index("departamento")

    v0 = "2023-2026"
    a, b, ab, c = (sub(v0, "principal", x) for x in ("a", "b", "a+b", "c"))
    tp = pd.DataFrame({
        "contratos": a["N"].astype(int),
        "IA (a)": a["k"].astype(int),
        "por 10.000 (a)": a["tasa_10mil"].round(2),
        "IC 95 % (a)": [f"{x:.2f}–{y:.2f}" for x, y in zip(a["tasa_lo"], a["tasa_hi"])],
        "puesto (a)": [f"{p} ({lo}–{hi})" for p, lo, hi in zip(a["puesto_tasa"], a["puesto_tasa_lo"], a["puesto_tasa_hi"])],
        "% del valor (a)": a["peso_valor_pct"].round(3),
        "IC 95 % valor": [f"{x:.3f}–{y:.3f}" for x, y in zip(a["peso_lo"], a["peso_hi"])],
        "puesto valor": [f"{p} ({lo}–{hi})" for p, lo, hi in zip(a["puesto_peso"], a["puesto_peso_lo"], a["puesto_peso_hi"])],
        "(b)": b["k"].astype(int),
        "por 10.000 (a+b)": ab["tasa_10mil"].round(2),
        "puesto (a+b)": [f"{p} ({lo}–{hi})" for p, lo, hi in zip(ab["puesto_tasa"], ab["puesto_tasa_lo"], ab["puesto_tasa_hi"])],
        "(c)": c["k"].astype(int),
    }).sort_values("por 10.000 (a)", ascending=False)
    tp.index.name = "departamento"
    tp.to_csv(RES / "tabla_principal.csv", encoding="utf-8")
    (RES / "tabla_principal.md").write_text(
        f"Contratos de IA por departamento, {v0}, {cobertura[v0]}, sin cámaras de comercio, regla revisada, "
        f"etiqueta automática. Puesto entre paréntesis: intervalo del 95 % por bootstrap paramétrico.\n\n"
        + md(tp.reset_index()) + "\n", encoding="utf-8")

    def atl_fila(v, s, c, et="auto", cob=None, cam="sin cámaras"):
        r = sub(v, s, c, et, cob, cam).loc[ATL]
        return {"k": int(r["k"]), "N": int(r["N"]), "tasa": round(float(r["tasa_10mil"]), 3),
                "tasa_ic": [round(float(r["tasa_lo"]), 3), round(float(r["tasa_hi"]), 3)],
                "puesto": int(r["puesto_tasa"]), "puesto_ic": [int(r["puesto_tasa_lo"]), int(r["puesto_tasa_hi"])],
                "peso_valor_pct": round(float(r["peso_valor_pct"]), 4),
                "peso_ic": [round(float(r["peso_lo"]), 4), round(float(r["peso_hi"]), 4)],
                "puesto_valor": int(r["puesto_peso"]), "puesto_valor_ic": [int(r["puesto_peso_lo"]), int(r["puesto_peso_hi"])],
                "mediana_tasa_otros": round(float(sub(v, s, c, et, cob, cam).drop(ATL)["tasa_10mil"].median()), 3)}

    res = {
        "cobertura": cobertura, "anios_secop1": sorted(s1),
        "atlantico": {f"{v}|{s}|{c}": atl_fila(v, s, c) for v in VENTANAS for s in VERSIONES for c in CLASES},
        "atlantico_solo_secop2_a": {v: atl_fila(v, "principal", "a", cob="SECOP II") for v in VENTANAS},
        "atlantico_regla_registrada_a": {v: atl_fila(v, "principal", "a", et="auto_reg (regla registrada)")
                                         for v in VENTANAS},
        "atlantico_con_camaras": {f"{v}|{c}": atl_fila(v, "principal", c, cam="con cámaras")
                                  for v in VENTANAS for c in ("a", "b", "a+b")},
        "aciertos": {"total": int(len(hits)), "claros_revisada": int(hits["fuerte"].sum()),
                     "claros_registrada": int(hits["fuerte_reg"].sum()),
                     "por_plataforma": hits.groupby("plataforma").size().to_dict(),
                     "atlantico": int(hits["atl"].sum()), "muestra": int(hits["muestra"].sum())},
        "calidad": calidad,
    }
    (RES / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("listo:", cobertura)


if __name__ == "__main__":
    main()
