"""Parte A2: mismos predictores y misma codificación de ingreso en ENTIC 2024 y ECV 2025.

Predictores comunes: sexo × 5 años de edad; educación en 9 grupos; zona (CLASE); actividad principal en 5 grupos;
posición en el empleo (mismos códigos); ingreso del hogar en los tramos de ENTIC (ECV: I_HOGAR llevado a esos tramos,
en pesos corrientes). Además, comparaciones en bruto (sin modelo).
Salida: results/auditoria3/a2_armonizado.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecv_anual as E  # noqa: E402
import entic  # noqa: E402

TRAMOS = [200_000, 1_300_000, 2_600_000, 4_000_000, 8_000_000, 10_000_000]


def educ_h(v):
    m = {1: 0, 2: 0, 3: 1, 4: 2, 5: 3, 6: 4, 8: 4, 7: 5, 9: 5, 10: 6, 11: 7}
    return v.map(lambda x: m.get(int(x), 8) if pd.notna(x) else np.nan)


def activ_h(v):
    return v.map(lambda x: int(x) if x in (1, 2, 3, 4) else 5)


def x_comun(e):
    c = pd.DataFrame(index=e.index)
    c["sxe"] = e["sexo"].astype(int).astype(str) + "_" + (e["edad"] // 5).astype(int).astype(str)
    for k in ("educ_h", "zona", "activ_h", "posic", "ing_h"):
        c[k] = e[k].astype("Float64").astype(str)
    return np.column_stack([np.ones(len(e)), pd.get_dummies(c.astype("category"), drop_first=True).to_numpy(float)])


def brecha_atl(e, y):
    e = e.reset_index(drop=True)
    x = x_comun(e)
    yv, w, s = e[y].to_numpy(float), e["w"].to_numpy(float), (e["dep"] == E.ATL).to_numpy()
    b = E.logit(x[~s], yv[~s], w[~s])
    p = E.pred(x[s], b)
    res = yv[s] - p
    u = w[s] * (res - np.average(res, weights=w[s])) / w[s].sum()
    return (100 * np.average(yv[s], weights=w[s]), 100 * np.average(p, weights=w[s]),
            100 * np.average(res, weights=w[s]), 100 * E.ee_hogar(u, e.loc[s, "hogar"]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    o = pd.read_pickle(E.RAIZ / "data/raw/ecv_previas/entic.pkl")
    o = o[o["edad"].between(15, 64) & o["dep"].notna()].copy()
    o["educ_h"], o["activ_h"], o["posic"] = educ_h(o["educ"]), activ_h(o["activ"]), o["posic"].fillna(0)
    o["ing_h"] = o["ingreso"]
    o["info"], o["video"], o["diario"] = o["info_bienes"], o["ver_videos_musica"], (o["frec_internet"] == 1).astype(float)
    d = E.base(pd.read_pickle(E.RAIZ / "data/raw/ecv_previas/p2025.pkl"))
    d["educ_h"], d["activ_h"] = educ_h(d["educ"]), activ_h(d["activ"])
    d["ing_h"] = 1 + np.searchsorted(np.array(TRAMOS), d["I_HOGAR"].fillna(0).to_numpy(), side="left")
    d["diario"] = (d["P1084"] == 1).astype(float)
    filas = []
    for nom, base in (("ENTIC 2024", o), ("ECV 2025", d)):
        for sub, q in (("15-64", base), ("internautas", base[base["internet"] == 1]), ("uso diario", base[base["diario"] == 1])):
            a, n = q[q["dep"] == E.ATL], q
            pa, pn = 100 * np.average(a["ia"], weights=a["w"]), 100 * np.average(n["ia"], weights=n["w"])
            filas.append((nom, "bruto IA", sub, pa, pn, pa / pn, np.nan, np.nan))
            print(f"{nom} IA {sub:12s} Atlántico {pa:5.1f} | país {pn:5.1f} | razón {pa / pn:.2f}")
        for y in ("ia", "info", "correo", "nube", "buscar_trabajo", "tramites", "trabajar", "video"):
            q = base[base["edad"] >= 18] if (nom == "ENTIC 2024" and y in ("buscar_trabajo", "tramites")) else base
            ob, es, br, ee = brecha_atl(q, y)
            filas.append((nom, "brecha armonizada", y, ob, es, np.nan, br, ee))
            print(f"{nom} armonizado {y:15s} obs {ob:5.1f} esp {es:5.1f} brecha {br:+5.1f} (ee hogar {ee:.2f})")
    pd.DataFrame(filas, columns=["encuesta", "tipo", "medida", "atlantico_u_obs", "pais_u_esp", "razon", "brecha",
                                 "ee_hogar"]).round(3).to_csv(E.RAIZ / "results/auditoria3/a2_armonizado.csv", index=False)


if __name__ == "__main__":
    main()
