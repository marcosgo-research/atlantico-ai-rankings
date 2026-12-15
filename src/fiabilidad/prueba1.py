"""Prueba 1 de la sección 10.1: mismo año (2024), dos encuestas (ENTIC y ECV), 18 a 64 años.

Lee results/fiabilidad/entic_brechas.csv (src/fiabilidad/entic_items.py) y calcula las brechas de la ECV 2023, 2024 y
2025 en 18-64 con el mismo código (src/fiabilidad/ecv_items.py). Especificación: results/fiabilidad/prerregistro.md.
Uso: python -I src/fiabilidad/prueba1.py [--sin-ecv]   (--sin-ecv reutiliza ecv_brechas_1864.csv)
Salida: results/fiabilidad/ecv_brechas_1864.csv, prueba1.csv, prueba1_composicion.csv, atlantico_puestos.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecv_items as V  # noqa: E402

RAIZ = V.RAIZ
OUT = V.OUT
ATL = 8
B = 2000
RNG = np.random.default_rng(1215)
PRINC = ["correo", "nube", "comprar", "vender", "banca", "educacion", "buscar_trabajo", "tramites", "trabajar",
         "opinar", "subir"]
# ítem ENTIC -> ítem ECV (los señalados no son equivalentes)
SENAL = {"info": "info", "info_arm": "info", "video_arm": "video", "redes_arm": "redes"}
CARIBE = {8, 13, 20, 23, 44, 47, 70, 88}
TERRIT = {91, 94, 95, 97, 99, 81, 85, 86}


def ecv_1864(anios):
    partes = []
    for y in anios:
        e = V.cargar(y)
        if "opinar" not in e:  # intermedio creado antes de añadir estas columnas: se rehace
            (RAIZ / f"data/raw/ecv_previas/fiab_{y}.pkl").unlink()
            e = V.cargar(y)
        e = e[e["edad"] >= 18].reset_index(drop=True)
        t, _ = V.brechas(e, PRINC + ["info", "video", "redes"], etiqueta=f"{y} 18-64 ")
        partes.append(t.assign(anio=y, edades="18-64"))
    t = pd.concat(partes)
    t["ee"] = t["ee_diseno"]
    t.round(5).to_csv(OUT / "ecv_brechas_1864.csv", index=False)
    return t


def vec(t, item, **f):
    q = t[t["item"] == item]
    for k, v in f.items():
        q = q[q[k] == v]
    q = q.set_index("dep").sort_index()
    return q["brecha"].to_numpy(float), q["ee"].to_numpy(float), q.index.to_numpy()


def spear(a, b):
    return pd.Series(a).rank().corr(pd.Series(b).rank())


def comparar(g1, e1, g2, e2, nsim=2000):
    """Exceso de varianza de la diferencia centrada, correlación corregida por atenuación, Spearman y su techo."""
    idxs = np.vstack([np.arange(len(g1)), RNG.integers(0, len(g1), size=(B, len(g1)))])
    exc, rat, dis = [], [], []
    for ix in idxs:
        d = g1[ix] - g2[ix]
        sm = (e1[ix] ** 2 + e2[ix] ** 2).mean()
        v = d.var(ddof=1) - sm
        t1 = g1[ix].var(ddof=1) - (e1[ix] ** 2).mean()
        t2 = g2[ix].var(ddof=1) - (e2[ix] ** 2).mean()
        exc.append(v); rat.append(v / sm)
        dis.append(np.cov(g1[ix], g2[ix])[0, 1] / np.sqrt(max(t1, 1e-9) * max(t2, 1e-9)))
    exc, rat, dis = map(np.asarray, (exc, rat, dis))
    # techo de Spearman: mismas brechas verdaderas (g2 encogida por su fiabilidad), escala de cada encuesta, + ruido
    t1 = max(g1.var(ddof=1) - (e1 ** 2).mean(), 1e-6)
    t2 = max(g2.var(ddof=1) - (e2 ** 2).mean(), 1e-6)
    lam = t2 / (t2 + e2 ** 2)
    v = lam * (g2 - g2.mean())
    z = (v - v.mean()) / v.std(ddof=1)
    sim1 = z * np.sqrt(t1) + RNG.normal(0, 1, (nsim, len(z))) * e1
    sim2 = z * np.sqrt(t2) + RNG.normal(0, 1, (nsim, len(z))) * e2
    r1 = np.argsort(np.argsort(sim1, 1), 1)
    r2 = np.argsort(np.argsort(sim2, 1), 1)
    techo = np.array([np.corrcoef(r1[i], r2[i])[0, 1] for i in range(nsim)])
    sm = (e1 ** 2 + e2 ** 2).mean()
    d = g1 - g2
    m_eq = np.sqrt(max(d.var(ddof=1) - (e2 ** 2).mean(), 0) / (e1 ** 2).mean())
    p = lambda a: (np.percentile(a[1:], 2.5), np.percentile(a[1:], 97.5))
    return dict(dif_nivel=d.mean(), var_dif=d.var(ddof=1), muestral_conjunto=sm, exceso=exc[0],
                exceso_lo=p(exc)[0], exceso_hi=p(exc)[1], sd_no_muestral=np.sign(exc[0]) * np.sqrt(abs(exc[0])),
                razon=rat[0], razon_lo=p(rat)[0], razon_hi=p(rat)[1], corr_corregida=dis[0], corr_corregida_lo=p(dis)[0],
                corr_corregida_hi=p(dis)[1], spearman=spear(g1, g2), techo_spearman=np.median(techo),
                techo_spearman_p2_5=np.percentile(techo, 2.5), escala_sd_verdadera=np.sqrt(t1 / t2),
                multiplicador_ee_que_anula=m_eq, boot_razon=rat, boot_corr=dis)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    te = pd.read_csv(OUT / "entic_brechas.csv")
    tc = pd.read_csv(OUT / "ecv_brechas_1864.csv") if "--sin-ecv" in sys.argv else ecv_1864([2023, 2024, 2025])
    filas = []
    comps = [("ENTIC 2024 vs ECV 2024", lambda it: (vec(te, it, edades="18-64"), vec(tc, SENAL.get(it, it), anio=2024))),
             ("ECV 2023 vs ECV 2024", lambda it: (vec(tc, it, anio=2023), vec(tc, it, anio=2024))),
             ("ECV 2024 vs ECV 2025", lambda it: (vec(tc, it, anio=2024), vec(tc, it, anio=2025)))]
    boots = {}
    for nom, f in comps:
        for it in PRINC + (list(SENAL) if nom.startswith("ENTIC") else ["info", "video", "redes"]):
            (g1, e1, d1), (g2, e2, d2) = f(it)
            assert (d1 == d2).all() and len(d1) == 33
            r = comparar(g1, e1, g2, e2)
            boots[(nom, it)] = (r.pop("boot_razon"), r.pop("boot_corr"))
            filas.append(dict(comparacion=nom, item=it, principal=it in PRINC, **r))
    res = pd.DataFrame(filas)
    # Mediana de los 11 ítems principales, con bootstrap conjunto (mismos remuestreos por ítem: mismo RNG por llamada no;
    # se usa la mediana de los percentiles de cada ítem como resumen y la mediana de las réplicas por posición)
    for nom, _ in comps:
        R = np.vstack([boots[(nom, it)][0] for it in PRINC])
        C = np.vstack([boots[(nom, it)][1] for it in PRINC])
        mr, mc = np.median(R, 0), np.median(C, 0)
        q = res[(res["comparacion"] == nom) & res["principal"]]
        res.loc[len(res)] = dict(comparacion=nom, item="mediana 11", principal=True, razon=mr[0],
                                 razon_lo=np.percentile(mr[1:], 2.5), razon_hi=np.percentile(mr[1:], 97.5),
                                 corr_corregida=mc[0], corr_corregida_lo=np.percentile(mc[1:], 2.5),
                                 corr_corregida_hi=np.percentile(mc[1:], 97.5), spearman=q["spearman"].median(),
                                 techo_spearman=q["techo_spearman"].median(),
                                 sd_no_muestral=q["sd_no_muestral"].median(), exceso=q["exceso"].median(),
                                 multiplicador_ee_que_anula=q["multiplicador_ee_que_anula"].median())
    res.round(4).to_csv(OUT / "prueba1.csv", index=False)
    pd.set_option("display.width", 250)
    cols = ["comparacion", "item", "dif_nivel", "sd_no_muestral", "razon", "razon_lo", "razon_hi", "corr_corregida",
            "corr_corregida_lo", "corr_corregida_hi", "spearman", "techo_spearman", "escala_sd_verdadera",
            "multiplicador_ee_que_anula"]
    print(res[cols].round(2).to_string(index=False))
    # Diferencia ENTIC-ECV frente a ECV-ECV en la razón de exceso (mediana de 11), con bootstrap pareado por posición
    me = np.median(np.vstack([boots[("ENTIC 2024 vs ECV 2024", it)][0] for it in PRINC]), 0)
    for nom in ("ECV 2023 vs ECV 2024", "ECV 2024 vs ECV 2025"):
        mo = np.median(np.vstack([boots[(nom, it)][0] for it in PRINC]), 0)
        print(f"razón de exceso mediana ENTIC−ECV menos {nom}: {me[0] - mo[0]:.2f} "
              f"(remuestreos independientes: {np.percentile(me[1:] - mo[1:], 2.5):.2f} a {np.percentile(me[1:] - mo[1:], 97.5):.2f})")
    # Composición no modelada
    e24 = V.cargar(2024)
    e24 = e24[e24["edad"] >= 18]
    cov = e24.groupby("dep").apply(lambda q: pd.Series({"internet": np.average(q["internet"], weights=q["w"]),
                                                         "urbano": np.average(q["zona"] == 1, weights=q["w"])}),
                                   include_groups=False).sort_index()
    cov["caribe"] = cov.index.isin(CARIBE).astype(float)
    cov["territorios"] = cov.index.isin(TERRIT).astype(float)
    X = np.column_stack([np.ones(33), cov[["internet", "urbano", "caribe", "territorios"]].to_numpy()])
    comp = []
    for it in PRINC:
        (g1, _, _), (g2, _, _) = vec(te, it, edades="18-64"), vec(tc, it, anio=2024)
        d = g1 - g2
        d = d - d.mean()
        r2 = lambda y: 1 - ((y - X @ np.linalg.lstsq(X, y, rcond=None)[0]) ** 2).sum() / (y ** 2).sum()
        r0 = r2(d)
        perm = np.array([r2(d[RNG.permutation(33)]) for _ in range(B)])
        beta = np.linalg.lstsq(X, d, rcond=None)[0]
        comp.append(dict(item=it, r2=r0, p_perm=(perm >= r0).mean(), b_internet=beta[1], b_urbano=beta[2],
                         b_caribe=beta[3], b_territorios=beta[4]))
    comp = pd.DataFrame(comp)
    comp.round(4).to_csv(OUT / "prueba1_composicion.csv", index=False)
    print(comp.round(3).to_string(index=False))
    print("R² mediano:", round(comp["r2"].median(), 3), "| esperado por azar con 4 regresores y 33 casos ≈ 0,125")
    # Puestos del Atlántico en ENTIC (18-64 y la IA en 15-64), con el kappa mediano de la ECV
    dsc = pd.read_csv(OUT / "descomposicion.csv")
    kbar = float(dsc[dsc["grupo"] == "digital"]["kappa"].median())
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import analisis as A  # noqa: E402
    filas = []
    for it, ed in [(i, "18-64") for i in PRINC + list(SENAL)] + [("ia", "15-64")]:
        g, e, deps = vec(te, it, edades=ed)
        ix = int(np.where(deps == ATL)[0][0])
        e2 = e ** 2
        ee_m = np.sqrt(e2.mean())
        su = kbar * ee_m
        tau2 = max(g.var(ddof=1) - e2.mean(), 0.01)
        ss = np.sqrt(max(tau2 - su ** 2, 0.01))
        lo1, _, hi1 = A.rango_puesto(g, e2, np.sqrt(tau2), 0.0, ix)
        lo2, me2, hi2 = A.rango_puesto(g, e2, ss, su, ix)
        se_r = np.sqrt(e2[ix] + su ** 2)
        obs = int((g > g[ix]).sum() + 1)
        filas.append(dict(encuesta="ENTIC", anio=2024, item=it, edades=ed, brecha=g[ix], ee_muestral=e[ix],
                          ee_realista=se_r, ic_muestral_lo=g[ix] - 1.96 * e[ix], ic_muestral_hi=g[ix] + 1.96 * e[ix],
                          ic_realista_lo=g[ix] - 1.96 * se_r, ic_realista_hi=g[ix] + 1.96 * se_r, puesto=obs, n_deps=33,
                          puesto_muestral_lo=lo1, puesto_muestral_hi=hi1, puesto_estable_med=me2,
                          puesto_estable_lo=lo2, puesto_estable_hi=hi2,
                          tercio_observado=["superior", "medio", "inferior"][min((obs - 1) // 11, 2)],
                          supuesto=("no equivalente a la ECV; " if it in SENAL else "")
                          + f"sd no muestral = kappa mediano ECV ({kbar:.2f}) × ee medio ENTIC del ítem"))
    pe = pd.DataFrame(filas)
    pc = pd.read_csv(OUT / "atlantico_puestos_ecv.csv")
    todo = pd.concat([pc, pe], ignore_index=True)
    etiqueta = {"info": "Obtener información", "info_arm": "Obtener información (ENTIC 1+13+26)", "correo": "Correo",
                "nube": "Nube", "buscar_trabajo": "Buscar trabajo", "tramites": "Trámites con el Estado",
                "trabajar": "Trabajar en línea (requisito)", "video": "Video y entretenimiento",
                "video_arm": "Video y entretenimiento (ENTIC 16+21)", "vender": "Vender", "banca": "Banca",
                "comprar": "Comprar", "educacion": "Educación", "opinar": "Opinar sobre productos",
                "subir": "Subir contenido", "redes_arm": "Redes sociales (ENTIC 2+5)", "ia": "Inteligencia artificial"}
    todo.insert(3, "etiqueta", todo["item"].map(etiqueta))
    todo.insert(4, "grupo", ["IA" if i == "ia" else ("actividad principal ECV" if e == "ECV" else
                             ("no equivalente entre encuestas" if i in SENAL else "equivalente ENTIC-ECV"))
                             for i, e in zip(todo["item"], todo["encuesta"])])
    todo.round(3).to_csv(OUT / "atlantico_puestos.csv", index=False)
    print(pe[["item", "edades", "brecha", "ee_muestral", "ic_realista_lo", "ic_realista_hi", "puesto",
              "puesto_muestral_lo", "puesto_muestral_hi", "puesto_estable_lo", "puesto_estable_hi"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
