"""Audit 2, H4 attacks (all EXPLORATORY, none pre-specified).

1. Quarterly event study of log(high/low) employment and hours, Barranquilla minus mean of the 22.
2. Alternative comparators: employment-weighted mean, Caribbean cities, the 12 other metro areas,
   and a synthetic control on de-meaned pre-period quarters, each with placebo-in-space inference.
3. Variants: excluding unpaid family workers, direct crosswalk matches only, Minimal counted as low,
   2022T4 in the post period, continuous ILO score, and subgroups (clerical ISCO 4, professionals
   ISCO 2, technicians ISCO 3, ages 15-24 / 15-28 / 29+, women, men, informal, formal).

Usage: uv run --locked --with pyarrow python -I src/auditoria2/huella_ataques.py [eventos|comparadores|variantes]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import huella_rep as H  # the audit's own re-implementation

OUT = H.OUT
BAQ = H.BAQ
CARIBE = ["13", "47", "20", "23", "70", "44"]
AREAS13 = ["05", "11", "76", "68", "17", "52", "66", "54", "73", "23", "13", "50"]  # 13 metro areas minus B


def load():
    d = H.load(extra_cols=("sexo", "posicion", "formal_pension"))
    cr = pd.read_csv(H.CRUCE, dtype={"oficio_c8": str})[["oficio_c8", "metodo", "media", "gradiente"]]
    d = d.merge(cr, on="oficio_c8", how="left")
    d["isco1"] = d["oficio_c8"].str[0]
    return d


def ratio_q(d, col="grupo_a", y="empleo"):
    """log(high/low) per city x quarter, no variance (for the event study / SC)."""
    s = d[d[col].isin(["alta", "baja"])]
    if y == "empleo":
        t = s.groupby(["area", "trimestre", col])["fex_c18"].sum().unstack(col)
        return np.log(t["alta"] / t["baja"]).unstack("trimestre")
    s = s[s[y] > 0]
    s = s.assign(wy=s["fex_c18"] * s[y])
    t = s.groupby(["area", "trimestre", col])[["wy", "fex_c18"]].sum()
    m = (t["wy"] / t["fex_c18"]).unstack(col)
    return np.log(m["alta"] / m["baja"]).unstack("trimestre")


def eventos(d):
    rows = []
    for y in ("empleo", "horas_normales"):
        r = ratio_q(d, "grupo_a", y)
        qs = sorted(r.columns)
        pre_mean = r[H.PRE].mean(axis=1)
        rel = r.sub(pre_mean, axis=0)  # each city's change vs its own pre mean
        for q in qs:
            col = rel[q]
            gaps = {a: col[a] - col.drop(a).mean() for a in col.index}
            g = pd.Series(gaps)
            rows.append(dict(resultado=y, trimestre=q, efecto_baq=g[BAQ],
                             p05_ciudades=g.drop(BAQ).quantile(0.05), p95_ciudades=g.drop(BAQ).quantile(0.95),
                             rango_baq=int((g.abs() >= abs(g[BAQ])).sum())))
    e = pd.DataFrame(rows)
    e.to_csv(OUT / "huella_eventos.csv", index=False)
    # pre-trend slope test for Barranquilla vs each city's own slope
    pre = e[e["trimestre"].isin(H.PRE)]
    for y, g in pre.groupby("resultado"):
        x = np.arange(len(g))
        print(y, "pre slope of B gap per quarter:", round(np.polyfit(x, g["efecto_baq"], 1)[0], 4))
    print(e.round(3).to_string())
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
        for ax, (y, g) in zip(axs, e.groupby("resultado")):
            x = np.arange(len(g))
            ax.fill_between(x, g["p05_ciudades"], g["p95_ciudades"], color="#d9d9d9", label="5-95% de las 22 otras")
            ax.plot(x, g["efecto_baq"], "o-", color="#1f4e79", ms=3, label="Barranquilla A.M.")
            ax.axhline(0, color="k", lw=0.6)
            k = list(g["trimestre"]).index("2022T4")
            ax.axvline(k, color="#b22222", lw=0.8, ls="--")
            ax.set_xticks(x[::4]); ax.set_xticklabels(list(g["trimestre"])[::4], fontsize=7)
            ax.set_title({"empleo": "log(empleo alta/baja)", "horas_normales": "log(horas alta/baja)"}[y], fontsize=9)
        axs[0].legend(fontsize=7, frameon=False)
        fig.tight_layout(); fig.savefig(OUT / "huella_eventos.svg"); plt.close(fig)
    except Exception as exc:  # figure is optional
        print("figure skipped:", exc)


def comparadores(d):
    rows = []
    emp_pre = d[d["trimestre"].isin(H.PRE)].groupby("area")["fex_c18"].sum()
    for y in ("empleo", "horas_normales"):
        ch = {}
        for a, g in d.groupby("area"):
            ch[a] = H.city_change(g, "grupo_a", y, H.PRE, H.POST)
        c = pd.DataFrame(ch, index=["change", "var"]).T
        allc = c["change"]

        def contrast(treated, donors, weights=None):
            dd = allc[donors]
            w = np.ones(len(dd)) / len(dd) if weights is None else weights[donors] / weights[donors].sum()
            return allc[treated] - (dd * w).sum()

        others = [a for a in allc.index if a != BAQ]
        specs = {
            "media simple (repo)": (others, None),
            "media ponderada por empleo": (others, emp_pre),
            "ciudades del Caribe (6)": (CARIBE, None),
            "otras 12 areas metropolitanas": (AREAS13, None),
        }
        for name, (don, wts) in specs.items():
            eff = contrast(BAQ, don, wts)
            # placebo in space: each other city vs same donor rule (excluding itself)
            plac = []
            for a in others:
                if name.startswith("media"):
                    dn = [x for x in allc.index if x != a]  # every other city, B included
                else:
                    dn = [x for x in don if x not in (a, BAQ)]  # same donor pool, minus itself
                plac.append(contrast(a, dn, wts))
            plac = np.array(plac)
            p = (np.sum(np.abs(plac) >= abs(eff)) + 1) / (len(plac) + 1)
            rows.append(dict(resultado=y, comparador=name, efecto=eff, sd_placebos=plac.std(ddof=1), p_placebo=p))
        # synthetic control on de-meaned quarterly pre series
        r = ratio_q(d, "grupo_a", y)
        rd = r.sub(r[H.PRE].mean(axis=1), axis=0)
        eff, p, wts = sc_effect(rd, BAQ)
        rows.append(dict(resultado=y, comparador="control sintetico (pre desmedido)", efecto=eff,
                         sd_placebos=np.nan, p_placebo=p,
                         pesos="; ".join(f"{k}:{v:.2f}" for k, v in wts.items() if v > 0.01)))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "huella_comparadores.csv", index=False)
    print(out.round(4).to_string())


def sc_weights(Y0, y1):
    """Non-negative weights summing to 1 minimising ||y1 - Y0 w||^2 (projected gradient)."""
    k = Y0.shape[1]
    w = np.ones(k) / k
    L = np.linalg.norm(Y0, 2) ** 2 + 1e-9
    for _ in range(20000):
        g = Y0.T @ (Y0 @ w - y1)
        w = proj_simplex(w - g / L)
    return w


def proj_simplex(v):
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    rho = np.nonzero(u * np.arange(1, len(v) + 1) > (css - 1))[0][-1]
    th = (css[rho] - 1) / (rho + 1.0)
    return np.maximum(v - th, 0)


def sc_effect(rd, treated):
    def one(t):
        donors = [a for a in rd.index if a not in (t, BAQ)] if t != BAQ else [a for a in rd.index if a != BAQ]
        Y0 = rd.loc[donors, H.PRE].to_numpy().T
        y1 = rd.loc[t, H.PRE].to_numpy()
        w = sc_weights(Y0, y1)
        synth = (rd.loc[donors].T @ w)
        gap = rd.loc[t] - synth
        pre_rmspe = np.sqrt((gap[H.PRE] ** 2).mean())
        post = gap[H.POST].mean()
        post_rmspe = np.sqrt((gap[H.POST] ** 2).mean())
        return post, post_rmspe / pre_rmspe, pd.Series(w, index=donors)
    eff, ratio, w = one(treated)
    ratios = [one(a)[1] for a in rd.index if a != treated]
    p = (np.sum(np.array(ratios) >= ratio) + 1) / (len(ratios) + 1)
    return eff, p, w.sort_values(ascending=False)


def recode(d, high, low):
    g = np.where(high, "alta", np.where(low, "baja", "otro"))
    return d.assign(gx=g)


def variantes(d):
    A = d["grupo_a"]
    base_hi, base_lo = A.eq("alta"), A.eq("baja")
    V = {}
    V["repo principal (control)"] = (d, base_hi, base_lo, H.PRE, H.POST)
    m = ~d["posicion"].isin([6])
    V["sin familiares sin remuneracion"] = (d[m], base_hi[m], base_lo[m], H.PRE, H.POST)
    m = d["metodo"].eq("directo")
    V["solo cruce directo"] = (d[m], base_hi[m], base_lo[m], H.PRE, H.POST)
    V["Minimal cuenta como baja"] = (d, base_hi, A.isin(["baja", "media"]), H.PRE, H.POST)
    V["2022T4 en el despues"] = (d, base_hi, base_lo, H.PRE, ["2022T4"] + H.POST)
    V["2022T4 en el antes"] = (d, base_hi, base_lo, H.PRE + ["2022T4"], H.POST)
    V["sin 2021 (antes 2022T1-T3)"] = (d, base_hi, base_lo, H.trims(2022, 1, 2022, 3), H.POST)
    for k, lab in (("4", "oficinistas ISCO 4"), ("2", "profesionales ISCO 2"), ("3", "tecnicos ISCO 3"), ("1", "directivos ISCO 1"), ("5", "servicios y ventas ISCO 5")):
        V[f"alta = {lab} (G1-G4)"] = (d, base_hi & d["isco1"].eq(k), base_lo, H.PRE, H.POST)
    V["alta = ISCO 4 cualquier gradiente"] = (d, d["isco1"].eq("4"), base_lo, H.PRE, H.POST)
    for (a0, a1) in ((15, 24), (15, 28), (29, 120), (25, 34)):
        m = d["edad"].between(a0, a1)
        V[f"edad {a0}-{a1}"] = (d[m], base_hi[m], base_lo[m], H.PRE, H.POST)
    for s, lab in ((2, "mujeres"), (1, "hombres")):
        m = d["sexo"].eq(s)
        V[lab] = (d[m], base_hi[m], base_lo[m], H.PRE, H.POST)
    for f, lab in ((1, "cotiza pension"), (0, "no cotiza pension")):
        m = d["formal_pension"].eq(f)
        V[lab] = (d[m], base_hi[m], base_lo[m], H.PRE, H.POST)
    rows, cities = [], []
    for name, (dd, hi, lo, pre, post) in V.items():
        x = recode(dd, hi.to_numpy(), lo.to_numpy())
        for y in ("empleo", "horas_normales"):
            ch = {a: H.city_change(g, "gx", y, pre, post) for a, g in x.groupby("area")}
            c = pd.DataFrame(ch, index=["change", "var"]).T
            e = H.effect(c)
            rows.append(dict(variante=name, resultado=y, **e))
            print(name, y, round(e["efecto"], 4), round(e["ic_inf"], 4), round(e["ic_sup"], 4), round(e["p_perm"], 3), flush=True)
    # continuous ILO score: change in employment-weighted mean exposure score
    s = d[d["media"].notna()]
    sc = s.assign(wm=s["fex_c18"] * s["media"]).groupby(["area", "trimestre"])[["wm", "fex_c18"]].sum()
    sc = (sc["wm"] / sc["fex_c18"]).unstack("trimestre")
    chg = sc[H.POST].mean(axis=1) - sc[H.PRE].mean(axis=1)
    eff = chg[BAQ] - chg.drop(BAQ).mean()
    stats = {a: chg[a] - chg.drop(a).mean() for a in chg.index}
    p = np.mean([abs(v) >= abs(eff) - 1e-12 for v in stats.values()])
    rows.append(dict(variante="puntuacion OIT media ponderada (nivel, no log)", resultado="exposicion media",
                     barranquilla=chg[BAQ], otras=chg.drop(BAQ).mean(), efecto=eff,
                     ee=np.std(list(stats.values()), ddof=1), p_perm=p))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "huella_variantes.csv", index=False)




def tendencia(d):
    """Exploratory: slope of each city's quarterly gap (vs mean of the others) over 2023T1-2026T3,
    and the 2026 mean, with the rank of Barranquilla among the 23 (placebo in space)."""
    rows = []
    for y in ("empleo", "horas_normales"):
        r = ratio_q(d, "grupo_a", y)
        rel = r.sub(r[H.PRE].mean(axis=1), axis=0)
        gaps = pd.DataFrame({a: rel.loc[a] - rel.drop(a).mean() for a in rel.index}).T  # city x quarter
        x = np.arange(len(H.POST))
        slope = gaps[H.POST].apply(lambda s: np.polyfit(x, s.to_numpy(), 1)[0] * 4, axis=1)  # per year
        last = gaps[H.trims(2026, 1, 2026, 3)].mean(axis=1)
        for name, s in (("pendiente anual 2023T1-2026T3", slope), ("media 2026T1-T3", last)):
            rows.append(dict(resultado=y, medida=name, barranquilla=s[BAQ],
                             rango_abs=int((s.abs() >= abs(s[BAQ]) - 1e-12).sum()), n=len(s),
                             p_perm=float((s.abs() >= abs(s[BAQ]) - 1e-12).mean()),
                             sd_otras=s.drop(BAQ).std(ddof=1)))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "huella_tendencia.csv", index=False)
    print(out.round(4).to_string())


if __name__ == "__main__":
    d = load()
    what = sys.argv[1:] or ["eventos", "comparadores", "variantes"]
    for w in what:
        {"eventos": eventos, "comparadores": comparadores, "variantes": variantes, "tendencia": tendencia}[w](d)
