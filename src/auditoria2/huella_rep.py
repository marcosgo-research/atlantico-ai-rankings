"""Independent re-implementation of the H4 estimate (audit 2).

Written from the specification in docs/plan_investigacion.md (section 8) and
docs/datos_geih.md, without importing or copying src/huella.py.

Estimator, per city c and outcome y:
  r_c(P) = log(Y_high(P)) - log(Y_low(P))
  change_c = r_c(post) - r_c(pre)
  effect = change_Barranquilla - mean_{j != Barranquilla} change_j
Y = weighted employment (sum of FEX_C18) or weighted mean of hours / income
among people with a positive value.

Variance of change_c: Taylor linearisation, clusters = dwelling-month
(id_vivienda already changes every month), one stratum per month.
Between-city variance tau^2: several estimators are reported, so that the
repo's choice can be identified.

Usage: uv run --locked --with pyarrow python -I src/auditoria2/huella_rep.py
Writes results/auditoria2/huella_rep_*.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PARQ = ROOT / "data/processed/geih/ocupados_persona.parquet"
CRUCE = ROOT / "data/processed/geih/cruce_ciuo_exposicion.csv"
OUT = ROOT / "results/auditoria2"
BAQ = "08"


def trims(a0, q0, a1, q1, only_q=None):
    out = []
    for a in range(a0, a1 + 1):
        for q in range(1, 5):
            if (a, q) < (a0, q0) or (a, q) > (a1, q1):
                continue
            if only_q and q not in only_q:
                continue
            out.append(f"{a}T{q}")
    return out


PRE = trims(2021, 1, 2022, 3)
POST = trims(2023, 1, 2026, 3)


def load(extra_cols=()):
    cols = ["anio", "mes", "trimestre", "area", "en_23_ciudades", "clase", "id_vivienda",
            "fex_c18", "horas_normales", "ingreso_laboral", "oficio_c8", "edad"] + list(extra_cols)
    d = pd.read_parquet(PARQ, columns=cols)
    d = d[d["en_23_ciudades"] & (d["clase"] == 1)].copy()
    cr = pd.read_csv(CRUCE, dtype=str)[["oficio_c8", "grupo_a", "grupo_b"]]
    d = d.merge(cr, on="oficio_c8", how="left")
    d["grupo_a"] = d["grupo_a"].fillna("sin_dato")
    d["grupo_b"] = d["grupo_b"].fillna("sin_dato")
    d["mesid"] = d["anio"] * 100 + d["mes"]
    return d


def city_change(sub, grupo, resultado, pre, post):
    """Return (change, linearised variance) for one city's microdata."""
    s = sub[sub["trimestre"].isin(pre + post)]
    s = s[s[grupo].isin(["alta", "baja"])]
    s = s.assign(per=np.where(s["trimestre"].isin(post), 1, 0))
    w = s["fex_c18"].to_numpy()
    hi = (s[grupo] == "alta").to_numpy()
    per = s["per"].to_numpy()
    if resultado == "empleo":
        y = np.ones(len(s))
        keep = np.ones(len(s), bool)
    elif resultado == "horas_normales":
        y = s["horas_normales"].to_numpy().astype(float)
        keep = y > 0
    else:
        y = s["ingreso_laboral"].to_numpy()
        keep = np.nan_to_num(y, nan=0) > 0
    z = np.zeros(len(s))
    r = {}
    for p in (0, 1):
        for g in (True, False):
            m = keep & (per == p) & (hi == g)
            if resultado == "empleo":
                tot = w[m].sum()
                r[(p, g)] = np.log(tot)
                infl = w / tot
            else:
                A = (w[m] * y[m]).sum()
                B = w[m].sum()
                R = A / B
                r[(p, g)] = np.log(R)
                infl = w * (y - R) / A  # d log(A/B)
            sign = (1 if p == 1 else -1) * (1 if g else -1)
            z[m] += sign * infl[m]
    change = (r[(1, True)] - r[(1, False)]) - (r[(0, True)] - r[(0, False)])
    # clusters: dwelling-month; strata: month
    df = pd.DataFrame({"c": s["id_vivienda"].to_numpy(), "h": s["mesid"].to_numpy(), "z": z})
    zc = df.groupby(["h", "c"], sort=False)["z"].sum().reset_index()
    var = 0.0
    for _, g in zc.groupby("h"):
        n = len(g)
        if n > 1:
            var += n / (n - 1) * ((g["z"] - g["z"].mean()) ** 2).sum()
    return change, var


def tau_estimates(ch_o, v_o):
    k = len(ch_o)
    out = {}
    s2 = np.var(ch_o, ddof=1)
    out["mom"] = np.sqrt(max(0.0, s2 - v_o.mean()))
    wts = 1 / v_o
    mu = (wts * ch_o).sum() / wts.sum()
    Q = (wts * (ch_o - mu) ** 2).sum()
    t2 = (Q - (k - 1)) / (wts.sum() - (wts**2).sum() / wts.sum())
    out["dl"] = np.sqrt(max(0.0, t2))
    return out


def effect(changes: pd.DataFrame, tau_kind="mom"):
    """changes: index area, cols change, var."""
    b = changes.loc[BAQ]
    o = changes.drop(BAQ)
    k = len(o)
    eff = b["change"] - o["change"].mean()
    taus = tau_estimates(o["change"].to_numpy(), o["var"].to_numpy())
    tau = taus[tau_kind]
    ee_m = np.sqrt(b["var"])
    ee = np.sqrt(b["var"] + o["var"].sum() / k**2 + tau**2 * (1 + 1 / k))
    # permutation over the 23 cities
    allc = changes["change"]
    stats = {a: allc[a] - allc.drop(a).mean() for a in allc.index}
    p = np.mean([abs(v) >= abs(eff) - 1e-12 for v in stats.values()])
    return dict(barranquilla=b["change"], otras=o["change"].mean(), efecto=eff, ee=ee,
                ee_muestreo=ee_m, tau=tau, tau_dl=taus["dl"], tau_mom=taus["mom"],
                ic_inf=eff - 1.96 * ee, ic_sup=eff + 1.96 * ee, p_perm=p)


VERSIONS = {
    "principal": (PRE, POST, None),
    "solo 2023": (PRE, trims(2023, 1, 2023, 4), None),
    "solo 2024": (PRE, trims(2024, 1, 2024, 4), None),
    "solo 2025": (PRE, trims(2025, 1, 2025, 4), None),
    "solo 2026": (PRE, trims(2026, 1, 2026, 3), None),
    "base 2022": (trims(2022, 1, 2022, 3), POST, None),
    "placebo 2021-2022": (trims(2021, 1, 2021, 3), trims(2022, 1, 2022, 3), None),
    "mismos trimestres 1-3": (trims(2021, 1, 2022, 3, only_q=[1, 2, 3]), trims(2023, 1, 2026, 3, only_q=[1, 2, 3]), None),
    "15 a 28 años": (PRE, POST, (15, 28)),
}


def run_all(d, versions=VERSIONS, outcomes=("empleo", "horas_normales", "ingreso_laboral"),
            grupos=("grupo_a", "grupo_b")):
    rows, city_rows = [], []
    for vname, (pre, post, ages) in versions.items():
        dd = d if ages is None else d[(d["edad"] >= ages[0]) & (d["edad"] <= ages[1])]
        by = {a: g for a, g in dd.groupby("area")}
        for grupo in grupos:
            for res in outcomes:
                ch = {}
                for a, g in by.items():
                    ch[a] = city_change(g, grupo, res, pre, post)
                c = pd.DataFrame(ch, index=["change", "var"]).T
                e = effect(c)
                rows.append(dict(version=vname, grupo=grupo, resultado=res, **e))
                for a, r in c.iterrows():
                    city_rows.append(dict(version=vname, area=a, grupo=grupo, resultado=res,
                                          cambio=r["change"], var=r["var"]))
                print(vname, grupo, res, {k: round(v, 5) for k, v in e.items()}, flush=True)
    return pd.DataFrame(rows), pd.DataFrame(city_rows)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    d = load()
    only = sys.argv[1:] or None
    vers = {k: v for k, v in VERSIONS.items() if (only is None or k in only)}
    ef, ci = run_all(d, vers)
    ef.to_csv(OUT / "huella_rep_efectos.csv", index=False)
    ci.to_csv(OUT / "huella_rep_ciudades.csv", index=False)
