"""Audit step 3: attacks on the Atlantico gap. Run one section at a time:
  python ataques.py ruido      between-department noise, random effects, rank uncertainty
  python ataques.py campo      field-team / interviewer artefacts (31 internet activities, Huila vs Tolima)
  python ataques.py forma      functional form (interactions, LPM, boosting, reweighting)
  python ataques.py pool       reference-pool choice
  python ataques.py omitidas   omitted variables and sub-populations (stratum, ethnicity, age 25-64...)
  python ataques.py laboral    validity of the work measure
Each writes results/auditoria/ataque_<section>.csv.
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LinearRegression

from brecha_reimpl import base, diseno, ajustar, FACT
from comun import OUT, ATL, DEP, ENTIC, cargar, media, ee_lin

DEFT = 1.448


def gap(d, y, fact, train, apply_):
    X = diseno(d, fact)
    yv, w = d[y].to_numpy(), d["w"].to_numpy()
    r = ajustar(X[train], yv[train], w[train])
    p = r.predict_proba(X[apply_])[:, 1]
    o, e = media(yv[apply_], w[apply_]), media(p, w[apply_])
    se = ee_lin(yv[apply_] - p, w[apply_], d.loc[apply_, "hog"]) * DEFT
    return 100 * o, 100 * e, 100 * (o - e), 100 * se


def extras(d0):
    """Household access variables (II.4 items 4-6 computer/tablet, II.7 home internet), read by position."""
    with ENTIC.open(encoding="latin-1") as fh:
        cab = fh.readline().rstrip("\n\r").split(";")
    nom = {c.replace("ï»¿", "").strip().lower(): c for c in cab}
    cols = ["ii7r4c1", "ii7r5c1", "ii7r6c1", "ii10r1c1"]
    x = pd.read_csv(ENTIC, sep=";", encoding="latin-1", dtype=str, usecols=[nom[c] for c in cols])
    x.columns = [c.lower() for c in x.columns]
    x = x.apply(pd.to_numeric, errors="coerce")
    assert len(x) == len(d0)
    d0 = d0.copy()
    d0["computador"] = ((x["ii7r4c1"] == 1) | (x["ii7r5c1"] == 1) | (x["ii7r6c1"] == 1)).astype(int).to_numpy()
    d0["internet_hogar"] = (x["ii10r1c1"] == 1).astype(int).to_numpy()
    return d0


# ------------------------------------------------------------------ ruido
def ruido():
    t = pd.read_csv(OUT / "brecha_reimpl.csv")
    raz = pd.read_csv(OUT / "incertidumbre_razones.csv")
    raz = raz[raz["sexo"] == "TOTAL"].set_index("dominio")["r_ic"]
    out = []
    rng = np.random.default_rng(20261215)
    for (me, va), g in t.groupby(["medida", "variante"]):
        g = g.copy()
        g["se_dep"] = g["ee_hogar"] * g["dep"].map(raz)          # each department's own DANE ratio
        y, s = g["brecha"].to_numpy(), g["se_dep"].to_numpy()
        wts = 1 / s**2
        mu_fe = np.sum(wts * y) / wts.sum()
        Q = np.sum(wts * (y - mu_fe) ** 2)
        tau2 = max(0, (Q - (len(y) - 1)) / (wts.sum() - np.sum(wts**2) / wts.sum()))   # DerSimonian-Laird
        ws = 1 / (s**2 + tau2)
        mu = np.sum(ws * y) / ws.sum()
        tau = np.sqrt(tau2)
        i = np.where(g["dep"].to_numpy() == ATL)[0][0]
        shrink = tau2 / (tau2 + s**2)
        post_m, post_v = mu + shrink * (y - mu), shrink * s**2
        # rank uncertainty: (a) sampling only; (b) posterior of true gaps
        sims_a = y + rng.standard_normal((20000, len(y))) * s
        sims_b = post_m + rng.standard_normal((20000, len(y))) * np.sqrt(post_v)
        ra = (-sims_a).argsort(1).argsort(1)[:, i] + 1
        rb = (-sims_b).argsort(1).argsort(1)[:, i] + 1
        # leave-Atlantico-out predictive check: is Atlantico's gap outside the spread of the others?
        oth = np.delete(np.arange(len(y)), i)
        wo = 1 / (s[oth] ** 2 + tau2)
        mu_o = np.sum(wo * y[oth]) / wo.sum()
        z_pred = (y[i] - mu_o) / np.sqrt(tau2 + s[i] ** 2)
        out.append(dict(medida=me, variante=va, sd_brechas=y.std(ddof=1), se_mediana=np.median(s),
                        tau=tau, mu=mu, brecha_atl=y[i], se_atl=s[i], z_vs_cero=y[i] / s[i],
                        p_bonferroni_33=min(1, 33 * 2 * stats.norm.sf(abs(y[i] / s[i]))),
                        z_vs_dispersion=z_pred, p_predictiva=2 * stats.norm.sf(abs(z_pred)),
                        eb_atl=post_m[i], eb_sd=np.sqrt(post_v[i]),
                        puesto=int((-y).argsort().argsort()[i] + 1),
                        puesto_ic90_muestreo=f"{np.percentile(ra, 5):.0f}-{np.percentile(ra, 95):.0f}",
                        p_top3_muestreo=(ra <= 3).mean(),
                        puesto_ic90_posterior=f"{np.percentile(rb, 5):.0f}-{np.percentile(rb, 95):.0f}",
                        p_tercio_inferior=(ra >= 23).mean()))
    o = pd.DataFrame(out)
    o.round(4).to_csv(OUT / "ataque_ruido.csv", index=False)
    print(o.round(3).T.to_string())


# ------------------------------------------------------------------ campo
def campo():
    """Approximate gaps for all 31 internet activities, all departments, from one pooled fit per
    activity (in-sample; validated against leave-one-out on the AI item)."""
    d = base(cargar())
    X = diseno(d, FACT)
    w = d["w"].to_numpy()
    deps = sorted(d["dep"].unique())
    filas = []
    for k in range(1, 32):
        y = (d[f"iv10r{k}c1"] == 1).astype(float).to_numpy()
        r = ajustar(X, y, w, tol=1e-6)
        p = r.predict_proba(X)[:, 1]
        print("item", k, flush=True)
        for dep in deps:
            e = (d["dep"] == dep).to_numpy()
            filas.append(dict(item=k, dep=int(dep), obs=100 * media(y[e], w[e]), esp=100 * media(p[e], w[e])))
    t = pd.DataFrame(filas)
    t["brecha"] = t["obs"] - t["esp"]
    t["puesto"] = t.groupby("item")["brecha"].rank(ascending=False)
    t["z"] = t.groupby("item")["brecha"].transform(lambda s: (s - s.mean()) / s.std())
    t.round(4).to_csv(OUT / "ataque_campo_items.csv", index=False)
    piv = t.pivot(index="dep", columns="item", values="z")
    otros = piv.drop(columns=30).mean(1)
    res = pd.DataFrame({"nombre": [DEP[i] for i in piv.index], "z_ia": piv[30], "z_media_otros30": otros,
                        "puesto_ia": t[t.item == 30].set_index("dep")["puesto"],
                        "puesto_mediano_otros": t[t.item != 30].groupby("dep")["puesto"].median()})
    lr = LinearRegression().fit(res[["z_media_otros30"]], res["z_ia"])
    res["z_ia_residual"] = res["z_ia"] - lr.predict(res[["z_media_otros30"]])
    # response-style indicators among internet users 15-64: number of 'yes' out of 31, all-no share
    u = d[d["usa_internet"] == 1]
    si = (u[[f"iv10r{k}c1" for k in range(1, 32)]] == 1).sum(1)
    res["items_si_medio"] = si.groupby(u["dep"]).apply(lambda s: np.average(s, weights=u.loc[s.index, "w"]))
    res["pct_solo_1a3_si"] = (si <= 3).groupby(u["dep"]).apply(
        lambda s: 100 * np.average(s, weights=u.loc[s.index, "w"]))
    res = res.sort_values("z_ia", ascending=False)
    res.round(3).to_csv(OUT / "ataque_campo.csv")
    print(f"cross-department corr(z_ia, mean z of other 30 items) = {np.corrcoef(res.z_ia, res.z_media_otros30)[0, 1]:.3f}; "
          f"slope {lr.coef_[0]:.2f}")
    print(res.round(2).to_string())
    a = t[t.dep == ATL].sort_values("item")
    print("Atlantico, rank on each of the 31 items:", a["puesto"].astype(int).tolist())
    print("items where Atlantico is top-5:", int((a["puesto"] <= 5).sum()), "of 31; positive gaps:",
          int((a["brecha"] > 0).sum()))
    for dep in (41, 73):
        b = t[t.dep == dep].sort_values("item")
        print(DEP[dep], "ranks:", b["puesto"].astype(int).tolist())
    # variant C: AI gap holding constant the number of OTHER internet activities reported
    d["n_otros"] = (d[[f"iv10r{k}c1" for k in range(1, 32) if k != 30]] == 1).sum(1).clip(upper=20)
    e = (d["dep"] == ATL).to_numpy()
    for lab, fact in (("A (spec)", FACT), ("C: + n other activities (0-20+)", FACT + ["n_otros"])):
        print(lab, np.round(gap(d, "ia", fact, ~e, e), 2))
    u = d[d["usa_internet"] == 1].reset_index(drop=True)
    e = (u["dep"] == ATL).to_numpy()
    print("internet users only, A:", np.round(gap(u, "ia", FACT, ~e, e), 2),
          " C:", np.round(gap(u, "ia", FACT + ["n_otros"], ~e, e), 2))


# ------------------------------------------------------------------ forma
def forma():
    d = base(cargar())
    e = (d["dep"] == ATL).to_numpy()
    w = d["w"].to_numpy()
    d["educ6"] = pd.cut(d["educ"], [0, 3, 4, 5, 9, 11, 17], labels=False)
    d["edad10"] = (d["edad"] // 10).astype(int)
    for a, b in (("educ6", "edad10"), ("educ6", "sexo"), ("clase", "ingreso"), ("educ6", "ingreso"),
                 ("educ6", "clase"), ("actpos", "sexo")):
        d[f"{a}x{b}"] = d[a].astype(str) + "_" + d[b].astype(str)
    out = []
    for med, y in (("uso", "ia"),):
        out.append(("logit spec (A)",) + gap(d, y, FACT, ~e, e))
        inter = FACT + ["educ6xedad10", "educ6xsexo", "clasexingreso", "educ6xingreso", "educ6xclase", "actposxsexo"]
        out.append(("logit + 6 interacciones",) + gap(d, y, inter, ~e, e))
        X = diseno(d, FACT)
        yv = d[y].to_numpy()
        lp = LinearRegression().fit(X[~e], yv[~e], sample_weight=w[~e])
        p = lp.predict(X[e])
        out.append(("MCO lineal (LPM)", 100 * media(yv[e], w[e]), 100 * media(p, w[e]),
                    100 * (media(yv[e], w[e]) - media(p, w[e])), np.nan))
        Z = d[["sexo", "edad", "educ", "clase", "activ", "posic", "ingreso"]].to_numpy(float)
        hgb = HistGradientBoostingClassifier(max_iter=400, learning_rate=0.05, max_leaf_nodes=31,
                                             categorical_features=[0, 3, 4, 5], random_state=1)
        hgb.fit(Z[~e], yv[~e], sample_weight=w[~e] / w[~e].mean())
        p = hgb.predict_proba(Z[e])[:, 1]
        out.append(("gradient boosting (edad continua)", 100 * media(yv[e], w[e]), 100 * media(p, w[e]),
                    100 * (media(yv[e], w[e]) - media(p, w[e])), np.nan))
        # DFL reweighting: weight the other departments by the odds of being Atlantico given X
        ps = ajustar(diseno(d, FACT), e.astype(float), w)
        pr = ps.predict_proba(diseno(d, FACT))[:, 1]
        wo = w[~e] * pr[~e] / (1 - pr[~e])
        esp = media(yv[~e], wo)
        out.append(("reponderacion DFL (propension)", 100 * media(yv[e], w[e]), 100 * esp,
                    100 * (media(yv[e], w[e]) - esp), np.nan))
        ess = wo.sum() ** 2 / np.sum(wo**2)
        print(f"DFL effective sample size of reweighted others: {ess:.0f}")
    o = pd.DataFrame(out, columns=["modelo", "observado", "esperado", "brecha", "ee"])
    o.round(3).to_csv(OUT / "ataque_forma.csv", index=False)
    print(o.round(2).to_string(index=False))


# ------------------------------------------------------------------ pool
def pool():
    d = base(cargar())
    emp = d[d["activ"] == 1].reset_index(drop=True)
    grupos = {
        "todos los demas (spec)": None,
        "sin Bogota": [11],
        "sin Huila": [41],
        "sin los 8 de brecha mas negativa (repo)": [41, 88, 91, 94, 97, 99, 27, 47],
        "sin los 9 dptos de la Amazonia/Orinoquia/islas": [81, 85, 86, 88, 91, 94, 95, 97, 99],
        "solo Caribe (Bol, Ces, Cor, LaG, Mag, Suc, SAI)": "caribe",
        "solo dptos con capital > 500 mil hab (Ant, Bog, Val, San, Bol, Cun, Ris)": "grandes",
    }
    car = [13, 20, 23, 44, 47, 70, 88]
    gra = [5, 11, 76, 68, 13, 25, 66]
    out = []
    for med, b, y in (("uso", d, "ia"), ("uso_laboral", emp, "ia_trab")):
        e = (b["dep"] == ATL).to_numpy()
        for k, v in grupos.items():
            if v is None:
                tr = ~e
            elif v == "caribe":
                tr = b["dep"].isin(car).to_numpy()
            elif v == "grandes":
                tr = b["dep"].isin(gra).to_numpy()
            else:
                tr = ~e & ~b["dep"].isin(v).to_numpy()
            out.append((med, k) + gap(b, y, FACT, tr, e))
        # only urban (cabecera) on both sides
        u = (b["clase"] == 1).to_numpy()
        out.append((med, "solo cabeceras, ambos lados") + gap(b, y, FACT, ~e & u, e & u))
    o = pd.DataFrame(out, columns=["medida", "referencia", "observado", "esperado", "brecha", "ee"])
    o["ic_inf"], o["ic_sup"] = o["brecha"] - 1.96 * o["ee"], o["brecha"] + 1.96 * o["ee"]
    o.round(3).to_csv(OUT / "ataque_pool.csv", index=False)
    print(o.round(2).to_string(index=False))


# ------------------------------------------------------------------ omitidas
def omitidas():
    d0 = extras(cargar())
    d = base(d0)
    d["estrato_c"] = d["estrato"].fillna(-1).astype(int)
    d["etnia_c"] = d["etnia"].fillna(-1).astype(int)
    d["tam_c"] = d["tam_hogar"].clip(upper=8).fillna(-1).astype(int)
    e = (d["dep"] == ATL).to_numpy()
    a = d[e]
    print("Atlantico vs rest, weighted shares: estrato 1-2 %.1f vs %.1f; afro/indigena %.1f vs %.1f; computer %.1f vs %.1f; home internet %.1f vs %.1f" % (
        100 * media(a.estrato_c.isin([1, 2]), a.w), 100 * media(d[~e].estrato_c.isin([1, 2]), d[~e].w),
        100 * media(a.etnia_c.isin([1, 5]), a.w), 100 * media(d[~e].etnia_c.isin([1, 5]), d[~e].w),
        100 * media(a.computador, a.w), 100 * media(d[~e].computador, d[~e].w),
        100 * media(a.internet_hogar, a.w), 100 * media(d[~e].internet_hogar, d[~e].w)))
    out = []
    specs = [("A (spec)", FACT), ("+ estrato tarifa", FACT + ["estrato_c"]), ("+ etnia", FACT + ["etnia_c"]),
             ("+ tamano hogar", FACT + ["tam_c"]), ("+ estrato + etnia + tamano", FACT + ["estrato_c", "etnia_c", "tam_c"]),
             ("+ computador en hogar (mediador)", FACT + ["computador"]),
             ("+ internet en hogar (mediador)", FACT + ["internet_hogar"]),
             ("+ todo lo anterior + usa internet", FACT + ["estrato_c", "etnia_c", "tam_c", "computador", "internet_hogar", "usa_internet"])]
    for k, f in specs:
        out.append(("15-64", k) + gap(d, "ia", f, ~e, e))
    sub = d[d["edad"].between(25, 64)].reset_index(drop=True)
    es = (sub["dep"] == ATL).to_numpy()
    out.append(("25-64 (fuera de edad escolar tipica)", "A (spec)") + gap(sub, "ia", FACT, ~es, es))
    sub = d[d["activ"] != 3].reset_index(drop=True)
    es = (sub["dep"] == ATL).to_numpy()
    out.append(("15-64 sin estudiantes (activ != 3)", "A (spec)") + gap(sub, "ia", FACT, ~es, es))
    sub = d[d["edad"].between(15, 24)].reset_index(drop=True)
    es = (sub["dep"] == ATL).to_numpy()
    out.append(("15-24", "A (spec)") + gap(sub, "ia", FACT, ~es, es))
    # Barranquilla vs rest of Atlantico (municipality 8001)
    for lab, m in (("Atlantico: Barranquilla", d["munk"] == 8001), ("Atlantico: resto", (d["munk"] != 8001) & (d["dep"] == ATL))):
        m = m.to_numpy() & e
        out.append((lab, "A (spec)") + gap(d, "ia", FACT, ~e, m))
    o = pd.DataFrame(out, columns=["poblacion", "especificacion", "observado", "esperado", "brecha", "ee"])
    o.round(3).to_csv(OUT / "ataque_omitidas.csv", index=False)
    print(o.round(2).to_string(index=False))


# ------------------------------------------------------------------ laboral
def laboral():
    d = base(cargar())
    emp = d[d["activ"] == 1].reset_index(drop=True)
    e = (emp["dep"] == ATL).to_numpy()
    out = [("ocupados: uso de IA (cualquier fin)",) + gap(emp, "ia", FACT, ~e, e),
           ("ocupados: IA para tareas acad/prof/lab (spec H3)",) + gap(emp, "ia_trab", FACT, ~e, e)]
    u = emp[emp["ia"] == 1].reset_index(drop=True)
    eu = (u["dep"] == ATL).to_numpy()
    out.append(("ocupados usuarios de IA: % que la usa para tareas (condicional)",) + gap(u, "ia_trab", FACT, ~eu, eu))
    o = pd.DataFrame(out, columns=["medida", "observado", "esperado", "brecha", "ee"])
    print(o.round(2).to_string(index=False))
    # does the item discriminate work from study? national shares among AI users by main activity
    ia = d[d["ia"] == 1]
    sh = ia.groupby("activ").apply(lambda g: pd.Series({"n": len(g), "pct_tareas": 100 * media(g["ia_trab"], g["w"])}),
                                   include_groups=False)
    print("national, AI users 15-64: % answering 'academic/professional/work tasks' by main activity\n", sh.round(1))
    t = pd.read_csv(OUT / "brecha_reimpl.csv")
    a = t[t.variante == "A"].pivot(index="dep", columns="medida", values="brecha")
    print("corr across 33 depts of general vs work gap:", round(np.corrcoef(a["uso"], a["uso_laboral"])[0, 1], 3))
    o.round(3).to_csv(OUT / "ataque_laboral.csv", index=False)
    sh.round(3).to_csv(OUT / "ataque_laboral_por_actividad.csv")


if __name__ == "__main__":
    {"ruido": ruido, "campo": campo, "forma": forma, "pool": pool, "omitidas": omitidas,
     "laboral": laboral}[sys.argv[1]]()
