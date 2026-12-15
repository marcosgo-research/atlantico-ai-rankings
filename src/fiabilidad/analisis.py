"""Pruebas 2, 3 y 4 de la sección 10.1 (results/fiabilidad/prerregistro.md) sobre las brechas de src/fiabilidad/ecv_items.py.

Uso: python -I src/fiabilidad/analisis.py
Salidas en results/fiabilidad/: descomposicion.csv, heterogeneidad.csv, pares_cambio.csv, prueba2_grupos.csv,
variograma.csv, firma_campo.csv, rondas.csv, intervalo_realista.csv, atlantico_puestos.csv (este último lo completa
prueba1.py con ENTIC), analisis.log (todo lo impreso).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
OUT = RAIZ / "results/fiabilidad"
ATL = 8
ANIOS = [2021, 2022, 2023, 2024, 2025]
PRINC = ["info", "correo", "nube", "buscar_trabajo", "tramites", "trabajar", "video", "vender", "banca"]
SECUN = ["comprar", "educacion", "redes", "descargas", "medios"]
CONTROLES = ["educ_sup", "nevera", "lavadora", "estufa", "aire_acond", "carro", "acueducto", "alcantarillado",
             "piso_tierra", "apartamento"]
CALIB = ["mujer"]
B = 2000
RNG = np.random.default_rng(20261215)
# Prueba 2: clasificación fijada en el prerregistro (definición principal y amplia)
PARES = [(2021, 2022), (2022, 2023), (2023, 2024), (2024, 2025)]


def identico(item, par, amplia=False):
    if par == (2023, 2024):
        return True
    if par == (2021, 2022):
        return (not amplia) and item != "trabajar"
    return False


def cargar():
    t = pd.concat([pd.read_csv(OUT / "por_anio" / f"ecv_brechas_{y}.csv") for y in ANIOS])
    c = pd.concat([pd.read_csv(OUT / "por_anio" / f"ecv_covarianzas_{y}.csv") for y in ANIOS])
    # 2021 sin diseño: error por hogar × mediana de la razón diseño/hogar del departamento e ítem en 2022-2024
    raz = (t[t["anio"].between(2022, 2024)].assign(r=lambda q: q["ee_diseno"] / q["ee_hogar"])
           .groupby(["dep", "item"])["r"].median().rename("razon").reset_index())
    t = t.merge(raz, on=["dep", "item"], how="left")
    t["ee"] = np.where(t["anio"] == 2021, t["ee_hogar"] * t["razon"], t["ee_diseno"])
    c = c.merge(raz.rename(columns={"item": "item_i", "razon": "ri"}), on=["dep", "item_i"], how="left") \
         .merge(raz.rename(columns={"item": "item_j", "razon": "rj"}), on=["dep", "item_j"], how="left")
    c["cov"] = np.where(c["anio"] == 2021, c["cov_hogar"] * np.sqrt(c["ri"] * c["rj"]), c["cov_diseno"])
    return t, c


def matrices(t, item):
    g = t[t["item"] == item].pivot(index="dep", columns="anio", values="brecha").reindex(columns=ANIOS)
    s = t[t["item"] == item].pivot(index="dep", columns="anio", values="ee").reindex(columns=ANIOS)
    return g.to_numpy(float), s.to_numpy(float), g.index.to_numpy()


def piezas(G, S):
    """Cantidades por departamento para la descomposición (se reutilizan en el bootstrap)."""
    K, T = G.shape
    Gc = G - G.mean(0)
    rm = Gc.mean(1)
    W = ((Gc - rm[:, None]) ** 2).sum(1) / (T - 1)
    S2 = S ** 2
    return dict(K=K, T=T, Gc=Gc, rm=rm, W=W, S2m=S2.mean(1), S2=S2)


def descomp(p, idx=None):
    i = np.arange(p["K"]) if idx is None else idx
    K, T = p["K"], p["T"]
    su2 = K / (K - 1) * p["W"][i].mean() - p["S2m"][i].mean()
    ss2 = p["rm"][i].var(ddof=1) - ((max(su2, 0) + p["S2m"][i]) / T).mean()
    ee = np.sqrt(p["S2m"][i].mean())
    return su2, ss2, ee


def raiz(v):
    return np.sign(v) * np.sqrt(np.abs(v))


def tabla_descomp(t, items, grupo):
    filas, boots = [], {}
    idxs = RNG.integers(0, 33, size=(B, 33))
    for it in items:
        G, S, deps = matrices(t, it)
        if np.isnan(G).any() or np.isnan(S).any():
            print("  faltan datos:", it, np.isnan(G).sum(), np.isnan(S).sum())
            continue
        p = piezas(G, S)
        su2, ss2, ee = descomp(p)
        bs = np.array([descomp(p, ix) for ix in idxs])
        boots[it] = bs
        kap = raiz(bs[:, 0]) / bs[:, 2]
        # Heterogeneidad: Q por departamento con pesos 1/e²
        w = 1 / p["S2"]
        gh = (w * p["Gc"]).sum(1) / w.sum(1)
        Q = ((p["Gc"] - gh[:, None]) ** 2 * w).sum(1)
        qa = Q[deps == ATL][0]
        tau2 = G.var(0, ddof=1).mean() - (S ** 2).mean()
        filas.append(dict(grupo=grupo, item=it, nacional_medio=t[(t["item"] == it)]["nacional"].mean(),
                          sd_estable=raiz(ss2), sd_estable_lo=np.percentile(raiz(bs[:, 1]), 2.5),
                          sd_estable_hi=np.percentile(raiz(bs[:, 1]), 97.5),
                          sd_anual=raiz(su2), sd_anual_lo=np.percentile(raiz(bs[:, 0]), 2.5),
                          sd_anual_hi=np.percentile(raiz(bs[:, 0]), 97.5),
                          ee_medio=ee, ee_medio_lo=np.percentile(bs[:, 2], 2.5), ee_medio_hi=np.percentile(bs[:, 2], 97.5),
                          kappa=raiz(su2) / ee, kappa_lo=np.percentile(kap, 2.5), kappa_hi=np.percentile(kap, 97.5),
                          parte_anual=max(su2, 0) / (max(su2, 0) + max(ss2, 0)),
                          fiab_una_ronda=max(ss2, 0) / (max(ss2, 0) + max(su2, 0) + ee ** 2),
                          tau_anual=np.sqrt(max(tau2, 0)),
                          Q_mediana=np.median(Q), Q_gl=np.median(Q) / 4, prop_Q_sobre_p95=(Q > 9.4877).mean(),
                          Q_atl=qa, puesto_Q_atl=int((Q > qa).sum() + 1)))
    return pd.DataFrame(filas), boots


def prueba2(t, items):
    filas = []
    pz = {}
    for it in items:
        G, S, _ = matrices(t, it)
        Gc = G - G.mean(0)
        pz[it] = (Gc, S ** 2)
    idxs = np.vstack([np.arange(33), RNG.integers(0, 33, size=(B, 33))])
    res = {}
    for it, (Gc, S2) in pz.items():
        for a, b in [(i, j) for i in range(5) for j in range(i + 1, 5)]:
            D = Gc[:, b] - Gc[:, a]
            sm = S2[:, a] + S2[:, b]
            V = np.array([D[ix].var(ddof=1) - sm[ix].mean() for ix in idxs])
            Ms = np.array([sm[ix].mean() for ix in idxs])
            res[(it, ANIOS[a], ANIOS[b])] = (V, Ms)
            rho = pd.Series(Gc[:, a]).rank().corr(pd.Series(Gc[:, b]).rank())
            filas.append(dict(item=it, anio1=ANIOS[a], anio2=ANIOS[b], lag=b - a, var_dif=D.var(ddof=1), muestral=sm.mean(),
                              no_muestral=V[0], razon=V[0] / sm.mean(), razon_lo=np.percentile(V[1:] / Ms[1:], 2.5),
                              razon_hi=np.percentile(V[1:] / Ms[1:], 97.5), spearman=rho,
                              identico=identico(it, (ANIOS[a], ANIOS[b])) if b - a == 1 else np.nan,
                              identico_amplio=identico(it, (ANIOS[a], ANIOS[b]), True) if b - a == 1 else np.nan))
    pares = pd.DataFrame(filas)
    # Grupos (pares consecutivos): media de V/muestral en idénticos y cambiados; bootstrap conjunto de departamentos
    grupos = []
    for defn, amplia in (("principal", False), ("amplia", True)):
        idn = [(it, a, b) for it in items for a, b in PARES if identico(it, (a, b), amplia)]
        cam = [(it, a, b) for it in items for a, b in PARES if not identico(it, (a, b), amplia)]
        ri = np.mean([res[k][0] / res[k][1] for k in idn], axis=0)
        rc = np.mean([res[k][0] / res[k][1] for k in cam], axis=0)
        q = lambda v: (v[0], np.percentile(v[1:], 2.5), np.percentile(v[1:], 97.5))
        for nom, v in (("identicos", ri), ("cambiados", rc), ("cambiados/identicos", rc / ri),
                       ("cambiados-identicos", rc - ri)):
            e, lo, hi = q(v)
            grupos.append(dict(definicion=defn, medida=nom, n_pares=len(idn) if nom == "identicos" else len(cam)
                               if nom == "cambiados" else np.nan, valor=e, lo=lo, hi=hi))
    # Variograma: V(lag)/muestral, media de ítems; pendiente con bootstrap
    vg = []
    for L in range(1, 5):
        ks = [(it, ANIOS[a], ANIOS[a + L]) for it in items for a in range(5 - L)]
        v = np.mean([res[k][0] / res[k][1] for k in ks], axis=0)
        vg.append(v)
        print(f"   lag {L}: exceso/muestral {v[0]:.2f} ({np.percentile(v[1:], 2.5):.2f} a {np.percentile(v[1:], 97.5):.2f})")
    vg = np.array(vg)
    X = np.column_stack([np.ones(4), np.arange(1, 5)])
    pend = np.linalg.lstsq(X, vg, rcond=None)[0][1]
    rel = pend / vg[0]
    variog = pd.DataFrame(dict(lag=["1", "2", "3", "4"], exceso_sobre_muestral=vg[:, 0],
                               lo=np.percentile(vg[:, 1:], 2.5, axis=1), hi=np.percentile(vg[:, 1:], 97.5, axis=1)))
    variog.loc[len(variog)] = dict(lag="pendiente/lag1", exceso_sobre_muestral=rel[0], lo=np.percentile(rel[1:], 2.5),
                                   hi=np.percentile(rel[1:], 97.5))
    return pares, pd.DataFrame(grupos), variog


def firma(t, c, items_a, items_b, sd_u, nombre):
    """Correlación del componente anual entre ítems en el mismo departamento-año, descontando la covarianza muestral."""
    R, ok = {}, []
    for it in set(items_a) | set(items_b):
        G, S, deps = matrices(t, it)
        Gc = G - G.mean(0)
        R[it] = Gc - Gc.mean(1)[:, None]
    deps = matrices(t, items_a[0])[2]
    cc = c.set_index(["anio", "dep", "item_i", "item_j"])["cov"]
    filas = []
    idxs = np.vstack([np.arange(33), RNG.integers(0, 33, size=(B, 33))])
    for i in items_a:
        for j in items_b:
            if i == j or (items_a is items_b and items_a.index(j) < items_a.index(i)):
                continue
            key = lambda y, k: (y, k, i, j) if (y, k, i, j) in cc.index else (y, k, j, i)
            Cs = np.array([[cc.get(key(y, k), np.nan) for y in ANIOS] for k in deps])
            prod = (R[i] * R[j]).sum(1) / 4 * 33 / 32  # por departamento, con las mismas correcciones que σu²
            vals = np.array([(prod[ix].mean() - Cs[ix].mean()) / (sd_u[i] * sd_u[j]) for ix in idxs])
            obs = np.array([np.corrcoef(R[i][ix].ravel(), R[j][ix].ravel())[0, 1] for ix in idxs[:1]])[0]
            filas.append(dict(conjunto=nombre, item_i=i, item_j=j, corr_bruta=obs, corr_anual=vals[0],
                              lo=np.percentile(vals[1:], 2.5), hi=np.percentile(vals[1:], 97.5), boot=vals))
    f = pd.DataFrame(filas)
    m = np.mean(np.vstack(f["boot"].to_numpy()), axis=0)
    resumen = dict(conjunto=nombre, item_i="media", item_j="", corr_bruta=f["corr_bruta"].mean(), corr_anual=m[0],
                   lo=np.percentile(m[1:], 2.5), hi=np.percentile(m[1:], 97.5))
    return pd.concat([f.drop(columns="boot"), pd.DataFrame([resumen])])


def tercio(x):
    r = np.argsort(np.argsort(x, axis=-1), axis=-1)
    return np.where(r < 11, 0, np.where(r < 22, 1, 2))


def rondas(sd_s, sd_u, s2m, s_emp=None, Rmax=40, nsim=3000):
    """Probabilidad de quedar en el tercio correcto promediando R rondas (u independiente entre rondas)."""
    out = []
    K = len(s2m)
    for R in range(1, Rmax + 1):
        if s_emp is None:
            s = RNG.normal(0, sd_s, size=(nsim, K))
        else:
            s = np.broadcast_to(s_emp, (nsim, K))
        obs = s + RNG.normal(0, 1, size=(nsim, K)) * np.sqrt((sd_u ** 2 + s2m) / R)
        acierto = tercio(obs) == tercio(s)
        p_k = acierto.mean(0)
        out.append(dict(R=R, p_media=acierto.mean(), prop_deps_p80=(p_k >= 0.8).mean(),
                        p_atl=p_k[ATL_IDX] if s_emp is not None else np.nan))
    return pd.DataFrame(out)


def rango_puesto(g, e2, sd_s, sd_u, idx, nsim=4000):
    """Intervalo del puesto de la parte estable (bayes empírico) de un departamento, dada una ronda."""
    v = sd_s ** 2
    lam = v / (v + sd_u ** 2 + e2)
    m = lam * (g - g.mean())
    sd = np.sqrt(lam * (sd_u ** 2 + e2))
    sim = m + RNG.normal(0, 1, size=(nsim, len(g))) * sd
    pu = (sim > sim[:, [idx]]).sum(1) + 1
    return np.percentile(pu, 2.5), np.percentile(pu, 50), np.percentile(pu, 97.5)


ATL_IDX = None


def main():
    global ATL_IDX
    sys.stdout.reconfigure(encoding="utf-8")
    t, c = cargar()
    deps = matrices(t, "info")[2]
    ATL_IDX = int(np.where(deps == ATL)[0][0])
    print("filas:", len(t), "| ítems:", t["item"].nunique(), "| años:", sorted(t["anio"].unique()))
    # --- Comprobación previa: las nueve actividades frente a la auditoría 3
    a3 = pd.read_csv(RAIZ / "results/auditoria3/b_brechas_todas_ee.csv").rename(columns={"actividad": "item"})
    m = t[t["item"].isin(PRINC)].merge(a3[["anio", "item", "dep", "brecha", "ee"]], on=["anio", "item", "dep"],
                                       suffixes=("", "_a3"))
    print(f"Comprobación con la auditoría 3: {len(m)} filas; |dif brecha| máx {np.abs(m['brecha'] - m['brecha_a3']).max():.4f};"
          f" |dif ee| máx {np.abs(m['ee'] - m['ee_a3']).max():.4f}")
    assert len(m) == 9 * 5 * 33 and np.abs(m["brecha"] - m["brecha_a3"]).max() < 0.01
    # --- Descomposición e incertidumbre (prueba 4a) y controles (prueba 3)
    d1, b1 = tabla_descomp(t, PRINC, "digital")
    d2, b2 = tabla_descomp(t, SECUN, "digital secundario")
    d3, b3 = tabla_descomp(t, CONTROLES, "control")
    d4, _ = tabla_descomp(t, CALIB, "calibracion")
    dsc = pd.concat([d1, d2, d3, d4])
    dsc.round(4).to_csv(OUT / "descomposicion.csv", index=False)
    pd.set_option("display.width", 250)
    print(dsc[["grupo", "item", "nacional_medio", "sd_estable", "sd_anual", "sd_anual_lo", "sd_anual_hi", "ee_medio",
               "kappa", "kappa_lo", "kappa_hi", "fiab_una_ronda", "Q_mediana", "prop_Q_sobre_p95"]].round(2).to_string(index=False))
    for nom, bs in (("digital (9)", b1), ("control (10)", b3), ("digital secundario (5)", b2)):
        K = np.median(np.vstack([raiz(v[:, 0]) / v[:, 2] for v in bs.values()]), axis=0)
        k0 = np.median([raiz(descomp(piezas(*matrices(t, it)[:2]))[0]) / descomp(piezas(*matrices(t, it)[:2]))[2] for it in bs])
        print(f"kappa mediano {nom}: {k0:.2f} (bootstrap 95 %: {np.percentile(K, 2.5):.2f} a {np.percentile(K, 97.5):.2f})")
    kd = np.median(np.vstack([raiz(v[:, 0]) / v[:, 2] for v in b1.values()]), axis=0)
    kc = np.median(np.vstack([raiz(v[:, 0]) / v[:, 2] for v in b3.values()]), axis=0)
    dif = kd - kc
    print(f"kappa digital − control: {np.median(d1['kappa']) - np.median(d3['kappa']):.2f} "
          f"({np.percentile(dif, 2.5):.2f} a {np.percentile(dif, 97.5):.2f})")
    kc0 = np.median(d3["kappa"])
    qc = np.median(d3["Q_gl"])
    regla = "limpio" if (kc0 <= 1 and qc <= 2) else ("falla" if kc0 >= 2 else "intermedio")
    print(f"Regla del control negativo: kappa_c = {kc0:.2f}, mediana Q/gl = {qc:.2f} -> {regla}")
    # Exceso digital por encima del de los controles: σu² − κc²·ee²
    d1["sd_anual_sobre_control"] = raiz(d1["sd_anual"] ** 2 - (kc0 * d1["ee_medio"]) ** 2)
    d1["kappa_sobre_control"] = d1["sd_anual_sobre_control"] / (d1["ee_medio"] * np.sqrt(1 + kc0 ** 2))
    print(d1[["item", "sd_anual", "ee_medio", "kappa", "sd_anual_sobre_control", "kappa_sobre_control"]].round(2).to_string(index=False))
    # --- Prueba 2
    print("\nPrueba 2 (varianza no muestral del cambio / varianza muestral, pares de años):")
    pares, grupos, variog = prueba2(t, PRINC)
    pares.round(4).to_csv(OUT / "pares_cambio.csv", index=False)
    grupos.round(4).to_csv(OUT / "prueba2_grupos.csv", index=False)
    variog.round(4).to_csv(OUT / "variograma.csv", index=False)
    print(pares[pares["lag"] == 1][["item", "anio1", "anio2", "identico", "razon", "razon_lo", "razon_hi", "spearman"]]
          .round(2).to_string(index=False))
    print(grupos.round(2).to_string(index=False))
    print(variog.round(2).to_string(index=False))
    pc, _, _ = prueba2(t, CONTROLES)
    print("controles, pares seguidos, razón mediana:", round(pc[pc["lag"] == 1]["razon"].median(), 2))
    pc.round(4).to_csv(OUT / "pares_cambio_controles.csv", index=False)
    # Autocorrelación del componente anual (años seguidos), digital
    ac = []
    for it in PRINC:
        G, S, _ = matrices(t, it)
        Gc = G - G.mean(0)
        r = Gc - Gc.mean(1)[:, None]
        ac.append(np.mean([np.corrcoef(r[:, a], r[:, a + 1])[0, 1] for a in range(4)]))
    print("autocorrelación media de los residuos entre años seguidos (con 5 años, sin componente anual sería ≈ −0,25):",
          np.round(ac, 2), "media", round(float(np.mean(ac)), 2))
    # --- Firma de campo (prueba 4d)
    sd_u = dict(zip(dsc["item"], dsc["sd_anual"]))
    f1 = firma(t, c, PRINC, PRINC, sd_u, "digital-digital")
    # controles con covarianza muestral calculada (educ_sup va aparte) y componente anual positivo
    cf = [k for k in CONTROLES if k != "educ_sup" and sd_u[k] > 0]
    print("controles en la firma de campo:", cf)
    f2 = firma(t, c, cf, cf, sd_u, "control-control")
    f3 = firma(t, c, PRINC, cf, sd_u, "digital-control")
    fr = pd.concat([f1, f2, f3])
    fr.round(4).to_csv(OUT / "firma_campo.csv", index=False)
    print(fr[fr["item_i"] == "media"].round(3).to_string(index=False))
    # Atlántico 2024: residuos de cada ítem
    resid = []
    for it in PRINC + CONTROLES:
        G, S, _ = matrices(t, it)
        Gc = G - G.mean(0)
        r = (Gc - Gc.mean(1)[:, None])[ATL_IDX]
        resid.append([it] + list(np.round(r, 2)))
    print(pd.DataFrame(resid, columns=["item"] + ANIOS).to_string(index=False))
    # --- Rondas necesarias (prueba 4c)
    ro = []
    for it in PRINC:
        r_ = d1[d1["item"] == it].iloc[0]
        G, S, _ = matrices(t, it)
        p = piezas(G, S)
        ro.append(rondas(r_["sd_estable"], r_["sd_anual"], p["S2m"]).assign(item=it, tipo="incondicional"))
        # condicional: parte estable de cada departamento = bayes empírico con 5 rondas, reescalada a sd_estable
        v = r_["sd_estable"] ** 2
        prec = 1 / v + (1 / (r_["sd_anual"] ** 2 + p["S2"])).sum(1)
        sh = ((p["Gc"] / (r_["sd_anual"] ** 2 + p["S2"])).sum(1)) / prec
        sh = (sh - sh.mean()) / sh.std(ddof=1) * r_["sd_estable"]
        ro.append(rondas(r_["sd_estable"], r_["sd_anual"], p["S2m"], s_emp=sh).assign(item=it, tipo="condicional"))
    med = d1[["sd_estable", "sd_anual", "ee_medio"]].median()
    ro.append(rondas(med["sd_estable"], med["sd_anual"], np.full(33, med["ee_medio"] ** 2)).assign(item="mediana 9", tipo="incondicional"))
    ro = pd.concat(ro)
    ro.round(4).to_csv(OUT / "rondas.csv", index=False)
    need = ro.groupby(["item", "tipo"]).apply(lambda q: q.loc[q["p_media"] >= 0.8, "R"].min(), include_groups=False)
    print("\nRondas para P(tercio correcto) media ≥ 0,8:\n", need.unstack().to_string())
    print(ro[ro["item"] == "mediana 9"][["R", "p_media", "prop_deps_p80"]].round(3).to_string(index=False))
    # --- Intervalo realista e IA (prueba 4b)
    kbar = float(np.median(d1["kappa"]))
    ia = pd.read_csv(RAIZ / "results/auditoria3/a1_ia_2025_33.csv")
    print("\nIA ECV 2025 (auditoría 3), columnas:", list(ia.columns))
    col_ee = "ee_diseno" if "ee_diseno" in ia else "ee"
    ee_ia = np.sqrt((ia[col_ee] ** 2).mean())
    tau_ia = np.sqrt(max(ia["brecha"].var(ddof=1) - (ia[col_ee] ** 2).mean(), 0))
    a = ia[ia["dep"] == ATL].iloc[0]
    su_ia = kbar * ee_ia
    su_ia2 = np.sqrt(np.median(d1["parte_anual"])) * tau_ia
    filas = []
    for nom, su in (("kappa mediano × ee medio IA", su_ia), ("sqrt(parte anual mediana) × tau IA", su_ia2)):
        se = np.sqrt(a[col_ee] ** 2 + su ** 2)
        filas.append(dict(fuente="ECV 2025", item="ia", supuesto=nom, brecha=a["brecha"], ee_muestral=a[col_ee],
                          sd_no_muestral=su, ee_realista=se, lo=a["brecha"] - 1.96 * se, hi=a["brecha"] + 1.96 * se))
    for it in PRINC:
        r_ = d1[d1["item"] == it].iloc[0]
        for y in ANIOS:
            q = t[(t["item"] == it) & (t["anio"] == y) & (t["dep"] == ATL)].iloc[0]
            se = np.sqrt(q["ee"] ** 2 + r_["sd_anual"] ** 2)
            filas.append(dict(fuente=f"ECV {y}", item=it, supuesto="sd_anual del ítem", brecha=q["brecha"],
                              ee_muestral=q["ee"], sd_no_muestral=r_["sd_anual"], ee_realista=se,
                              lo=q["brecha"] - 1.96 * se, hi=q["brecha"] + 1.96 * se))
    ir = pd.DataFrame(filas)
    ir["factor"] = ir["ee_realista"] / ir["ee_muestral"]
    ir.round(4).to_csv(OUT / "intervalo_realista.csv", index=False)
    print(f"kappa mediano (9 digitales) = {kbar:.2f}; ee medio IA 2025 = {ee_ia:.2f}; tau IA = {tau_ia:.2f}")
    print(ir[ir["item"] == "ia"].round(2).to_string(index=False))
    print("factor realista/muestral del Atlántico, mediana por ítem:",
          ir[ir["item"] != "ia"].groupby("item")["factor"].median().round(2).to_dict())
    # --- Puestos del Atlántico (ECV); prueba1.py añade ENTIC
    pu = []
    for it in PRINC + ["ia"]:
        if it == "ia":
            g, e2 = ia["brecha"].to_numpy(), (ia[col_ee] ** 2).to_numpy()
            ix = int(np.where(ia["dep"].to_numpy() == ATL)[0][0])
            sd_s = np.sqrt(max(tau_ia ** 2 - su_ia ** 2, 0.01))
            filas_it = [(2025, g, e2, ix, sd_s, su_ia, kbar)]
        else:
            r_ = d1[d1["item"] == it].iloc[0]
            G, S, _ = matrices(t, it)
            filas_it = [(y, G[:, j], S[:, j] ** 2, ATL_IDX, r_["sd_estable"], r_["sd_anual"], r_["kappa"])
                        for j, y in enumerate(ANIOS)]
        for y, g, e2, ix, sd_s, sd_u_, kap in filas_it:
            obs = int((g > g[ix]).sum() + 1)
            lo1, me1, hi1 = rango_puesto(g, e2, np.sqrt(sd_s ** 2 + sd_u_ ** 2), 0.0, ix)
            lo2, me2, hi2 = rango_puesto(g, e2, sd_s, sd_u_, ix)
            se_r = np.sqrt(e2[ix] + sd_u_ ** 2)
            pu.append(dict(encuesta="ECV", anio=y, item=it, edades="15-64", brecha=g[ix], ee_muestral=np.sqrt(e2[ix]),
                           ee_realista=se_r, ic_muestral_lo=g[ix] - 1.96 * np.sqrt(e2[ix]),
                           ic_muestral_hi=g[ix] + 1.96 * np.sqrt(e2[ix]), ic_realista_lo=g[ix] - 1.96 * se_r,
                           ic_realista_hi=g[ix] + 1.96 * se_r, puesto=obs, n_deps=len(g),
                           puesto_muestral_lo=lo1, puesto_muestral_hi=hi1, puesto_estable_med=me2,
                           puesto_estable_lo=lo2, puesto_estable_hi=hi2,
                           tercio_observado=["superior", "medio", "inferior"][min((obs - 1) // 11, 2)],
                           supuesto="IA: kappa mediano de las 9" if it == "ia" else "componentes del ítem, ECV 2021-2025"))
    # Parte estable con las 5 rondas
    for it in PRINC:
        r_ = d1[d1["item"] == it].iloc[0]
        G, S, _ = matrices(t, it)
        p = piezas(G, S)
        v = r_["sd_estable"] ** 2
        prec = 1 / v + (1 / (r_["sd_anual"] ** 2 + p["S2"])).sum(1)
        mu = ((p["Gc"] / (r_["sd_anual"] ** 2 + p["S2"])).sum(1)) / prec
        sim = mu + RNG.normal(0, 1, size=(4000, 33)) / np.sqrt(prec)
        pu_ = (sim > sim[:, [ATL_IDX]]).sum(1) + 1
        pu.append(dict(encuesta="ECV", anio="2021-2025", item=it, edades="15-64", brecha=mu[ATL_IDX],
                       ee_muestral=np.nan, ee_realista=1 / np.sqrt(prec[ATL_IDX]), puesto=int((mu > mu[ATL_IDX]).sum() + 1),
                       n_deps=33, puesto_estable_med=np.percentile(pu_, 50), puesto_estable_lo=np.percentile(pu_, 2.5),
                       puesto_estable_hi=np.percentile(pu_, 97.5), supuesto="parte estable con 5 rondas (bayes empírico)"))
    pd.DataFrame(pu).round(3).to_csv(OUT / "atlantico_puestos_ecv.csv", index=False)
    print(pd.DataFrame(pu)[["anio", "item", "brecha", "puesto", "puesto_muestral_lo", "puesto_muestral_hi",
                            "puesto_estable_lo", "puesto_estable_hi"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
