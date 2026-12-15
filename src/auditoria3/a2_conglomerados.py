"""Parte A2: ¿hay agrupamiento de respuestas (encuestador o segmento) más allá de lo plausible?

ECV 2025: por segmento (unos 10 hogares, normalmente un mismo encuestador). ENTIC 2024: por municipio y por hogar
(no trae segmento). Para cada departamento: correlación intraclase (ANOVA) de la respuesta entre internautas de 15 a
64 años, frente a la que daría la composición: se simula la respuesta con las probabilidades de un logístico con
efectos de departamento y los predictores de la especificación, independientes dentro del conglomerado.
Salida: results/auditoria3/a2_conglomerados.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecv_anual as E  # noqa: E402

OUT = E.RAIZ / "results/auditoria3"
R = 200
rng = np.random.default_rng(20261215)


def icc(y, dep, cl):
    """ICC ANOVA por departamento (sin ponderar). Devuelve Series dep -> icc."""
    t = pd.DataFrame({"y": y, "d": dep, "c": cl})
    g = t.groupby(["d", "c"])["y"].agg(["sum", "count"]).reset_index()
    out = {}
    for k, gg in g.groupby("d"):
        n, s = gg["count"].to_numpy(float), gg["sum"].to_numpy(float)
        N, J = n.sum(), len(n)
        if J < 2:
            continue
        m = s.sum() / N
        ssb = (s ** 2 / n).sum() - N * m ** 2
        ssw = s.sum() - (s ** 2 / n).sum()  # y binaria: sum y^2 = sum y
        msb, msw = ssb / (J - 1), ssw / (N - J)
        n0 = (N - (n ** 2).sum() / N) / (J - 1)
        out[k] = (msb - msw) / (msb + (n0 - 1) * msw) if msb + (n0 - 1) * msw > 0 else np.nan
    return pd.Series(out)


def ceros(y, dep, cl, minimo=5):
    """Conglomerados con al menos `minimo` internautas y ningún sí."""
    t = pd.DataFrame({"y": y, "d": dep, "c": cl}).groupby(["d", "c"])["y"].agg(["sum", "count"])
    t = t[t["count"] >= minimo]
    return (t["sum"] == 0).groupby(level=0).sum()


def analizar(e, items, cl, nombre, extra_x=None):
    u = e[e["internet"] == 1].reset_index(drop=True)
    x = E.diseno_x(u) if extra_x is None else extra_x(u)
    dd = pd.get_dummies(u["dep"].astype(int).astype("category"), drop_first=True).to_numpy(float)
    x = np.column_stack([x, dd])
    filas = []
    for it in items:
        y = u[it].to_numpy(float)
        b = E.logit(x, y, u["w"].to_numpy(float))
        p = E.pred(x, b)
        obs = icc(y, u["dep"].to_numpy(), u[cl].to_numpy())
        z0 = ceros(y, u["dep"].to_numpy(), u[cl].to_numpy())
        sim, simz = [], []
        for _ in range(R):
            ys = (rng.random(len(p)) < p).astype(float)
            sim.append(icc(ys, u["dep"].to_numpy(), u[cl].to_numpy()))
            simz.append(ceros(ys, u["dep"].to_numpy(), u[cl].to_numpy()))
        sim, simz = pd.concat(sim, axis=1), pd.concat(simz, axis=1).fillna(0)
        for k in obs.index:
            filas.append((nombre, it, int(k), E.NOMBRE[int(k)], u.loc[u["dep"] == k, cl].nunique(),
                          int((u["dep"] == k).sum()), 100 * np.average(y[u["dep"] == k], weights=u.loc[u["dep"] == k, "w"]),
                          obs[k], sim.loc[k].mean(), (sim.loc[k] >= obs[k]).mean(),
                          z0.get(k, 0), simz.loc[k].mean() if k in simz.index else 0.0,
                          (simz.loc[k] >= z0.get(k, 0)).mean() if k in simz.index else np.nan))
        print(nombre, it, "hecho", flush=True)
    return pd.DataFrame(filas, columns=["encuesta", "item", "dep", "nombre", "conglomerados", "n_internautas", "pct",
                                        "icc", "icc_nulo", "p_icc", "cong_sin_si", "cong_sin_si_nulo", "p_ceros"])


def x_entic(u):
    c = pd.DataFrame(index=u.index)
    c["sxe"] = u["sexo"].astype(int).astype(str) + "_" + (u["edad"] // 5).astype(int).astype(str)
    for k in ("educ", "zona", "activ", "posic", "ingreso"):
        c[k] = u[k].fillna(0).astype(int).astype(str)
    return np.column_stack([np.ones(len(u)), pd.get_dummies(c.astype("category"), drop_first=True).to_numpy(float)])


def main():
    d = pd.read_pickle(E.RAIZ / "data/raw/ecv_previas/p2025.pkl")
    e = E.base(d)
    marc = [n for n in E.ACT if n != "otro"]
    e["ninguna"] = ((e[marc].sum(axis=1) == 0) & (e["internet"] == 1)).astype(float)
    e["seg"] = e["SEGMENTO"]
    t1 = analizar(e, ["ia", "info", "nube", "correo", "video", "ninguna"], "seg", "ECV 2025, segmento")
    e["hog"] = e["hogar"]
    t2 = analizar(e, ["ia", "info"], "hog", "ECV 2025, hogar")
    o = pd.read_pickle(E.RAIZ / "data/raw/ecv_previas/entic.pkl")
    o = o[o["edad"].between(15, 64)].copy()
    o["info"], o["mpio_s"] = o["info_bienes"], o["mpio"]
    t3 = analizar(o, ["ia", "info", "nube", "correo"], "mpio_s", "ENTIC 2024, municipio", x_entic)
    t4 = analizar(o, ["ia", "info"], "hogar", "ENTIC 2024, hogar", x_entic)
    t = pd.concat([t1, t2, t3, t4])
    t.round(4).to_csv(OUT / "a2_conglomerados.csv", index=False)
    for (enc, it), g in t.groupby(["encuesta", "item"]):
        g = g.assign(exceso=g["icc"] - g["icc_nulo"])
        a = g[g["dep"] == E.ATL].iloc[0]
        print(f"{enc:24s} {it:8s} ATL pct={a.pct:5.1f} icc={a.icc:.3f} nulo={a.icc_nulo:.3f} p={a.p_icc:.3f} "
              f"| exceso puesto {int(g['exceso'].rank(ascending=False)[g['dep'] == E.ATL].iloc[0])}/{len(g)} "
              f"| mediana exceso {g['exceso'].median():.3f} | deps p<0.01: {(g['p_icc'] < 0.01).sum()} "
              f"| ceros ATL {a.cong_sin_si:.0f} vs {a.cong_sin_si_nulo:.1f} (p={a.p_ceros:.3f})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
