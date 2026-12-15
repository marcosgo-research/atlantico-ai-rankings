"""Audit step 4: the Anthropic Economic Index part (src/brecha.py::aei, results/aei_colombia.csv).

Checks: what usage_pct means for ISO 3166-2 regions; not-classified regions; region coverage per
period; leave-one-out log-log fits with prediction intervals; binomial error of the work share from
the published counts; rank uncertainty; period comparability; Claude share per AI user (ENTIC).
Writes results/auditoria/aei_*.csv.
"""
import io
import re

import numpy as np
import openpyxl
import pandas as pd
from scipy import stats

from comun import RAW, OUT, ATL, cargar, media

ISO = {"AMA": 91, "ANT": 5, "ARA": 81, "ATL": 8, "BOL": 13, "BOY": 15, "CAL": 17, "CAQ": 18, "CAS": 85,
       "CAU": 19, "CES": 20, "CHO": 27, "COR": 23, "CUN": 25, "DC": 11, "GUA": 94, "GUV": 95, "HUI": 41,
       "LAG": 44, "MAG": 47, "MET": 50, "NAR": 52, "NSA": 54, "PUT": 86, "QUI": 63, "RIS": 66, "SAN": 68,
       "SAP": 88, "SUC": 70, "TOL": 73, "VAC": 76, "VAU": 97, "VID": 99}   # ISO 3166-2:CO -> DIVIPOLA


def leer_co(f):
    buf = io.StringIO()
    with open(f, encoding="utf-8") as fh:
        buf.write(fh.readline())
        for line in fh:
            if ",CO" in line[:40] or line.startswith("CO") or ",COL," in line[:40]:
                buf.write(line)
    buf.seek(0)
    a = pd.read_csv(buf, dtype={"geo_id": str})
    g = a["geo_id"].fillna("")
    a = a[(g == "CO") | (g == "COL") | g.str.startswith("CO-")].copy()
    a.loc[a["geo_id"] == "COL", "geo_id"] = "CO"     # June-2026 release labels the country with ISO-3
    return a


def tabla():
    filas, todos_geo = [], set()
    for f in sorted((RAW / "aei").glob("*.csv")):
        a = leer_co(f)
        todos_geo |= set(a["geo_id"].unique())
        if "facet" in a:
            cs = a[a["facet"] == "country-state"]
            if cs.empty:
                print(f.name, ": no Colombian regions")
                continue
            per = cs["date_start"].iloc[0]
            nat = a[(a["geo_id"] == "CO") & (a["facet"] == "country") & (a["variable"] == "usage_count")]["value"].iloc[0]
            u = cs.pivot_table(index="geo_id", columns="variable", values="value")
            uc = a[(a["facet"] == "use_case") & (a["variable"] == "use_case_count")].pivot_table(
                index="geo_id", columns="cluster_name", values="value")
            for g, r in u.iterrows():
                c = uc.loc[g] if g in uc.index else None
                filas.append(dict(periodo=per, geo_id=g, usage_pct=r["usage_pct"], usage_count=r["usage_count"],
                                  n_nacional=nat, n_work=None if c is None else c.get("work"),
                                  n_usecase=None if c is None else c.sum(),
                                  n_coursework=None if c is None else c.get("coursework")))
            cn = uc.loc["CO"]
            filas.append(dict(periodo=per, geo_id="CO", usage_pct=100.0, usage_count=nat, n_nacional=nat,
                              n_work=cn["work"], n_usecase=cn.sum(), n_coursework=cn["coursework"]))
            print(f.name, per, "sum of regional usage_pct:", round(u["usage_pct"].sum(), 2),
                  "regions:", len(u), "| regional count / national:", u["usage_count"].sum(), "/", nat)
        else:
            ov = a[a["category_name"] == "overall"]
            for per, g in ov.groupby("date_start"):
                p = g.pivot_table(index="geo_id", columns="metric_id", values="value")
                if "CO" in p.index:
                    filas.append(dict(periodo=per, geo_id="CO", usage_pct=100.0,
                                      use_case_work_pct=p.loc["CO", "use_case_work_pct"],
                                      use_case_coursework_pct=p.loc["CO", "use_case_coursework_pct"]))
                    print(f.name, per, "Colombia share of global usage (%):", p.loc["CO", "usage_pct"])
                    p = p.drop(index="CO")
                for gid, r in p.iterrows():
                    filas.append(dict(periodo=per, geo_id=gid, usage_pct=r.get("usage_pct"),
                                      use_case_work_pct=r.get("use_case_work_pct"),
                                      use_case_coursework_pct=r.get("use_case_coursework_pct")))
                print(f.name, per, "sum of regional usage_pct:", round(p["usage_pct"].sum(), 2), "regions:", len(p))
    print("all Colombian geo_ids seen:", sorted(todos_geo))
    t = pd.DataFrame(filas)
    m = t["n_usecase"].notna()
    t.loc[m, "use_case_work_pct"] = 100 * t.loc[m, "n_work"] / t.loc[m, "n_usecase"]
    t.loc[m, "use_case_coursework_pct"] = 100 * t.loc[m, "n_coursework"] / t.loc[m, "n_usecase"]
    return t


def pib():
    wb = openpyxl.load_workbook(RAW / "dane" / "pib_dep.xlsx", data_only=True, read_only=True)
    rows = list(wb["Cuadro 3"].iter_rows(values_only=True))
    head = next(r for r in rows if r and "DEPARTAMENTOS" in [str(v) for v in r])
    hs = [str(v) for v in head]
    j, jc = hs.index("2025pr"), hs.index("DEPARTAMENTOS")
    print("PIB sheet header:", [h for h in hs if h != "None"][:6], "...", hs[j])
    return {int(r[jc - 1]): float(r[j]) for r in rows
            if str(r[jc - 1] or "").strip().isdigit() and isinstance(r[j], (int, float))}


def main():
    t = tabla()
    t["dep"] = t["geo_id"].str[3:].map(ISO)
    nc = t[t["geo_id"] == "CO-not_classified"][["periodo", "usage_pct"]]
    print("not_classified share of national usage by period:", nc.round(2).to_dict("records"))
    t = t[t["geo_id"] != "CO-not_classified"]
    d = cargar()
    a = d[d["edad"].between(15, 64)]
    pob = a.groupby("dep")["w"].sum()
    parte = pob / pob.sum()
    a25 = d[d["edad"].between(25, 64)]
    sup = a.groupby("dep").apply(lambda g: media(g["educ"].isin([7, 9, 11, 12, 13, 14, 15, 16, 17]), g["w"]),
                                 include_groups=False)
    sup25 = a25.groupby("dep").apply(lambda g: media(g["educ"].isin([7, 9, 11, 12, 13, 14, 15, 16, 17]), g["w"]),
                                     include_groups=False)
    ia_users = a.groupby("dep").apply(lambda g: (g["w"] * g["ia"]).sum(), include_groups=False)
    ia_share = ia_users / ia_users.sum()
    ppc = pib()
    r = t[t["geo_id"] != "CO"].copy()
    r["indice"] = r["usage_pct"] / 100 / r["dep"].map(parte)
    r["claude_por_usuario_ia"] = r["usage_pct"] / 100 / r["dep"].map(ia_share)
    r["lpib"], r["lsup"], r["lsup25"] = np.log(r["dep"].map(ppc)), np.log(r["dep"].map(sup)), np.log(r["dep"].map(sup25))
    out = []
    rng = np.random.default_rng(7)
    for per, g in r.groupby("periodo"):
        g = g.reset_index(drop=True)
        i = np.where(g["dep"] == ATL)[0][0]
        dc = np.where(g["dep"] == 11)[0][0]
        ind_sin_dc = (g.loc[i, "usage_pct"] / (100 - g.loc[dc, "usage_pct"])) / (parte[ATL] / (1 - parte[11]))
        row = dict(periodo=per, n_regiones=len(g), indice_atl=g.loc[i, "indice"],
                   indice_bogota=g.loc[dc, "indice"], indice_atl_sin_bogota=ind_sin_dc,
                   puesto_indice=int(g["indice"].rank(ascending=False)[i]),
                   claude_por_usuario_ia_atl=g.loc[i, "claude_por_usuario_ia"],
                   puesto_claude_por_usuario_ia=int(g["claude_por_usuario_ia"].rank(ascending=False)[i]))
        ly = np.log(g["indice"].to_numpy())
        for nom in ("lpib", "lsup", "lsup25"):
            x = g[nom].to_numpy()
            m = np.arange(len(g)) != i
            X = np.column_stack([np.ones(m.sum()), x[m]])
            b, res, *_ = np.linalg.lstsq(X, ly[m], rcond=None)
            dfree = m.sum() - 2
            s2 = np.sum((ly[m] - X @ b) ** 2) / dfree
            x0 = np.array([1, x[i]])
            se_pred = np.sqrt(s2 * (1 + x0 @ np.linalg.inv(X.T @ X) @ x0))
            e = ly[i] - x0 @ b
            tcrit = stats.t.ppf(.95, dfree)
            row[f"razon_{nom}"] = np.exp(e)
            row[f"razon_{nom}_ip90"] = f"{np.exp(e - tcrit * se_pred):.2f}-{np.exp(e + tcrit * se_pred):.2f}"
            row[f"t_{nom}"] = e / se_pred
            row[f"r2_{nom}"] = 1 - s2 * dfree / np.sum((ly[m] - ly[m].mean()) ** 2)
            row[f"pendiente_{nom}"] = b[1]
        if g["usage_count"].notna().all():
            # binomial error of the regional usage share itself (count / national count)
            row["ee_usage_pct_atl"] = 100 * np.sqrt(g.loc[i, "usage_pct"] / 100 * (1 - g.loc[i, "usage_pct"] / 100) / g.loc[i, "n_nacional"])
        w = g[g["use_case_work_pct"].notna()].reset_index(drop=True)
        j = np.where(w["dep"] == ATL)[0][0]
        row["n_con_trabajo"] = len(w)
        row["trabajo_atl"] = w.loc[j, "use_case_work_pct"]
        row["puesto_trabajo"] = int(w["use_case_work_pct"].rank(ascending=False)[j])
        nat = t[(t["periodo"] == per) & (t["geo_id"] == "CO")]
        if len(nat) and w["n_usecase"].notna().all():
            pn = nat["use_case_work_pct"].iloc[0]
            n = w.loc[j, "n_usecase"]
            p = w.loc[j, "use_case_work_pct"] / 100
            se = np.sqrt(p * (1 - p) / n)
            row.update(trabajo_nacional=pn, n_atl=n, ee_trabajo_atl=100 * se,
                       ic95_trabajo_atl=f"{100 * (p - 1.96 * se):.1f}-{100 * (p + 1.96 * se):.1f}",
                       z_atl_vs_nacional=(100 * p - pn) / (100 * se),
                       coursework_atl=w.loc[j, "use_case_coursework_pct"],
                       coursework_nacional=nat["use_case_coursework_pct"].iloc[0])
            P = w["use_case_work_pct"].to_numpy() / 100
            N = w["n_usecase"].to_numpy().astype(int)
            sims = rng.binomial(N[None, :].repeat(5000, 0), P[None, :].repeat(5000, 0)) / N
            rk = (-sims).argsort(1).argsort(1)[:, j] + 1
            row["puesto_trabajo_ic90"] = f"{np.percentile(rk, 5):.0f}-{np.percentile(rk, 95):.0f}"
        else:
            row.update(trabajo_nacional=nat["use_case_work_pct"].iloc[0] if len(nat) else np.nan,
                       coursework_atl=w.loc[j, "use_case_coursework_pct"],
                       coursework_nacional=nat["use_case_coursework_pct"].iloc[0] if len(nat) else np.nan,
                       nota="sin conteos publicados: no hay error muestral calculable")
        out.append(row)
    o = pd.DataFrame(out)
    o.round(4).to_csv(OUT / "aei_atlantico.csv", index=False)
    r.round(5).to_csv(OUT / "aei_regiones.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 50)
    print(o.round(3).T.to_string())
    car = r[r["dep"].isin([8, 13, 20, 23, 44, 47, 70])].pivot_table(index="geo_id", columns="periodo",
                                                                      values="claude_por_usuario_ia")
    print("Claude share / ENTIC AI-user share, Caribbean departments:\n", car.round(2).to_string())


if __name__ == "__main__":
    main()
