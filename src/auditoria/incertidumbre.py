"""Audit step 2: is household-clustered SE x 1.45 adequate for the Atlantico gap?

Needs results/auditoria/dane_margenes.csv and reproduccion_anexo.csv (reproduce.py) and
brecha_reimpl.csv (brecha_reimpl.py). Writes results/auditoria/incertidumbre_*.csv.
"""
import numpy as np
import pandas as pd
from scipy import stats

from brecha_reimpl import base, diseno, ajustar, FACT
from comun import OUT, ATL, cargar, media, ee_lin


def razones():
    m = pd.read_csv(OUT / "dane_margenes.csv")
    m = m[pd.to_numeric(m["dominio"], errors="coerce").notna()].copy()
    m["dominio"] = m["dominio"].astype(int)
    m["r_ic"] = m["se_pub_ic"] / m["se_hogar"]
    m["r_cve"] = m["se_pub_cve"] / m["se_hogar"]
    m["r_muni_vs_hogar"] = m["se_municipio"] / m["se_hogar"]
    # rounding bounds of the published IC (1 decimal) and CVE (1 decimal of %)
    m["r_ic_lo"] = (m["ic_pub"] - 0.05) / 1.96 / m["se_hogar"]
    m["r_ic_hi"] = (m["ic_pub"] + 0.05) / 1.96 / m["se_hogar"]
    m["r_cve_lo"] = (m["cve_pub"] - 0.05) / 100 * m["p_pub"] / m["se_hogar"]
    m["r_cve_hi"] = (m["cve_pub"] + 0.05) / 100 * m["p_pub"] / m["se_hogar"]
    m.round(4).to_csv(OUT / "incertidumbre_razones.csv", index=False)
    tot = m[m["sexo"] == "TOTAL"]
    print("DANE/household SE ratio, AI-use item, 33 departments (TOTAL):")
    print(tot["r_ic"].describe().round(3).to_dict())
    print("  quantiles 10/25/50/75/90:", np.round(tot["r_ic"].quantile([.1, .25, .5, .75, .9]).to_numpy(), 3))
    a = m[m["dominio"] == ATL][["sexo", "p_pub", "ic_pub", "cve_pub", "se_hogar", "se_municipio",
                                "n_municipios", "r_ic", "r_ic_lo", "r_ic_hi", "r_cve", "r_cve_lo", "r_cve_hi"]]
    print(a.round(3).to_string(index=False))
    print("all 99 dept x sex cells, ratio:", m["r_ic"].describe().round(3).to_dict())
    print("rank of Atlantico ratio among 33:", int(tot["r_ic"].rank(ascending=False)[tot["dominio"] == ATL].iloc[0]))
    # item-specific ratios from Mod.4-10 (2-decimal ICs): same department, four other AI items
    r = pd.read_csv(OUT / "reproduccion_anexo.csv")
    r = r[r["tabla"].str.startswith("Mod.4-10") & (r["sexo"] == "TOTAL")].copy()
    r = r[pd.to_numeric(r["dominio"], errors="coerce").notna()]
    r["dominio"] = r["dominio"].astype(int)
    r["ratio"] = r["ic_pub"] / r["se_hogar_x1p96"]
    print("Mod.4-10 task items, ratio over 4 items x 33 depts:", r["ratio"].describe().round(3).to_dict())
    print("Atlantico task-item ratios:", r[r["dominio"] == ATL]["ratio"].round(3).tolist())
    return tot


def var_modelo(d, y, e):
    """Delta-method variance of the Atlantico mean prediction from estimating beta on the other
    departments (cluster-robust by household, no design inflation)."""
    X = diseno(d, FACT)
    yv, w = d[y].to_numpy(), d["w"].to_numpy()
    r = ajustar(X[~e], yv[~e], w[~e])
    Xc = np.column_stack([np.ones(len(X)), X])
    b = r.b
    p = 1 / (1 + np.exp(-Xc @ b))
    wo, Xo, po, yo = w[~e], Xc[~e], p[~e], yv[~e]
    H = (Xo * (wo * po * (1 - po))[:, None]).T @ Xo
    sc = Xo * (wo * (yo - po))[:, None]
    S = pd.DataFrame(sc).groupby(d.loc[~e, "hog"].to_numpy()).sum().to_numpy()
    meat = S.T @ S
    Hi = np.linalg.pinv(H)
    V = Hi @ meat @ Hi
    we, pe = w[e], p[e]
    g = (Xc[e] * (we * pe * (1 - pe))[:, None]).sum(0) / we.sum()
    return float(g @ V @ g)


def main():
    tot = razones()
    t = pd.read_csv(OUT / "brecha_reimpl.csv")
    d0 = cargar()
    d = base(d0)
    emp = d[d["activ"] == 1].reset_index(drop=True)
    q = tot["r_ic"].quantile([.5, .9]).to_numpy()
    filas = []
    for med, b, y in (("uso", d, "ia"), ("uso_laboral", emp, "ia_trab")):
        g = t[(t["dep"] == ATL) & (t["medida"] == med) & (t["variante"] == "A")].iloc[0]
        e = (b["dep"] == ATL).to_numpy()
        vm = 100 ** 2 * var_modelo(b, y, e)
        nmun = b.loc[e, "munk"].nunique()
        opciones = {
            "repo: hogar x 1.448": g["ee_hogar"] * 1.448,
            "hogar sin ajuste": g["ee_hogar"],
            "hogar x mediana razones 33 dptos": g["ee_hogar"] * q[0],
            "hogar x p90 razones 33 dptos": g["ee_hogar"] * q[1],
            "hogar x 1.448 + error del modelo": np.sqrt((g["ee_hogar"] * 1.448) ** 2 + 1.448 ** 2 * vm),
            f"municipio ({nmun} conglomerados, t con {nmun - 1} gl)": g["ee_municipio"],
            "vivienda x 1.448": g["ee_vivienda"] * 1.448,
        }
        for k, se in opciones.items():
            crit = stats.t.ppf(.975, nmun - 1) if k.startswith("municipio") else 1.96
            filas.append(dict(medida=med, metodo=k, brecha=g["brecha"], ee=se,
                              ic_inf=g["brecha"] - crit * se, ic_sup=g["brecha"] + crit * se,
                              z=g["brecha"] / se))
        print(f"{med}: model-uncertainty SD (pp) = {np.sqrt(vm):.3f}; municipality/household ratio for "
              f"the gap residual = {g['ee_municipio'] / g['ee_hogar']:.3f}")
    o = pd.DataFrame(filas)
    o.round(3).to_csv(OUT / "incertidumbre_atlantico.csv", index=False)
    print(o.round(2).to_string(index=False))
    # Atlantico municipalities in sample, share of weight
    a = d[d["dep"] == ATL]
    print("Atlantico 15-64 by municipality (share of weight, n):")
    print(a.groupby("munk").agg(peso=("w", "sum"), n=("w", "size")).assign(
        peso=lambda x: (x.peso / x.peso.sum()).round(3)).sort_values("peso", ascending=False).to_string())


if __name__ == "__main__":
    main()
