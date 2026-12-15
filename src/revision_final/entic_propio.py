"""ENTIC 2024: recalculo propio de la brecha de IA (15-64) y de los 11 items (18-64). No importa codigo del repositorio."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from brechas import dummies, newton, var_hog, TMP, OUT
I = {"ia": 30, "correo": 3, "nube": 4, "comprar": 7, "vender": 8, "banca": 9, "educacion": 11, "buscar_trabajo": 12, "tramites": 14, "trabajar": 31, "opinar": 23, "subir": 28}
D = pd.read_pickle(TMP / "entic.pkl"); D = D[D.p1r1c1.notna()]
u = D[D.iv10r30c1.notna()]
for k in (8, 11, 68, 63): q = u[u.p1r1c1 == k]; print(k, "usuarios 5+ con IA:", round(100 * np.average(q.iv10r30c1 == 1, weights=q.fex_c), 2))
print("pais:", round(100 * np.average(u.iv10r30c1 == 1, weights=u.fex_c), 2))
r = sorted([(100 * np.average(g.iv10r30c1 == 1, weights=g.fex_c), int(k)) for k, g in u.groupby("p1r1c1")], reverse=True)[:6]; print("orden bruto:", r)
F = []
for lo, its in ((15, ["ia"]), (18, [k for k in I if k != "ia"])):
    d = D[D.iii7r1c1.between(lo, 64)].reset_index(drop=True)
    P = pd.DataFrame({"sxe": d.iii4r1c1 * 100 + d.iii7r1c1 // 5, "ed": d.iii10r1c1, "z": d.p3r1c1, "a": d.iii14r1c1, "p": d.iii15r1c1.fillna(0), "i": d.ii4r1c1})
    X = dummies(P); w = (d.fex_c / d.fex_c.mean()).to_numpy(); dep = d.p1r1c1.to_numpy().astype(int); print(lo, "n", len(d), "Atl", (dep == 8).sum())
    for it in its:
        y = (d[f"iv10r{I[it]}c1"] == 1).to_numpy(float); b = newton(X, y, w, np.zeros(X.shape[1]), 40)
        if it == "ia": print("pais 15-64", round(100 * np.average(y, weights=w), 2))
        for j in np.unique(dep):
            s = dep == j; p = 1 / (1 + np.exp(-X[s] @ newton(X[~s], y[~s], w[~s], b, 3))); ws = w[s] / w[s].sum(); res = y[s] - p; g = ws @ res
            F.append(dict(edades=f"{lo}-64", item=it, dep=j, obs=100 * ws @ y[s], esp=100 * ws @ p, brecha=100 * g, eh=100 * var_hog(ws * (res - g), d.uuid.to_numpy()[s]) ** .5))
        print(it, flush=True)
t = pd.DataFrame(F); t["puesto"] = t.groupby(["edades", "item"]).brecha.rank(ascending=False); t.round(6).to_csv(OUT / "entic_brechas.csv", index=False)
print(t[(t.dep == 8)].round(2).to_string()); print(t[(t.item == "ia")].sort_values("puesto").head(8).round(2).to_string())
