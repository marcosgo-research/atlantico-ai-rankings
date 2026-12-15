"""Recalculo propio de las brechas departamentales y de kappa (revision final). No importa codigo del repositorio.
Logit ponderado por Newton; dejar-uno-fuera con dos pasos de Newton. Error: linealizacion con estratos y UPM.
Ademas: lo mismo sobre PROPORCIONES BRUTAS (sin modelo), 15-64 y usuarios de internet de 5+.
Uso: REV_TMP=... python -I src/revision_final/brechas.py"""
import os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
TMP = Path(os.environ["REV_TMP"]); OUT = Path(__file__).resolve().parents[2] / "results/revision_final"
IT = {"info": 1, "correo": 2, "banca": 5, "tramites": 7, "video": 10, "buscar_trabajo": 12, "nube": 13, "vender": 14, "trabajar": 15}
OTROS = {"comprar": 4, "educacion": 6, "opinar": 17, "subir": 18, "ia": 21}

def dummies(c):
    M = [np.ones(len(c))]
    for k in c:
        v, n = pd.factorize(c[k].fillna(-9), sort=True)[0], c[k].fillna(-9).nunique()
        M += [(v == j).astype(float) for j in range(1, n)]
    return np.column_stack(M)

def newton(X, y, w, b, pasos, lam=1e-3):
    R = lam * np.eye(X.shape[1]); R[0, 0] = 0
    for _ in range(pasos):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        s = np.linalg.solve((X * (w * p * (1 - p))[:, None]).T @ X + R, X.T @ (w * (y - p)) - R @ b); b = b + s
        if abs(s).max() < 1e-7: break
    return b

def var_dis(u, h, c):
    t = pd.DataFrame({"u": u, "h": h, "c": c}).groupby(["h", "c"]).u.sum().reset_index()
    n = t.groupby("h").c.transform("size"); t.loc[n == 1, "h"] = -1
    g = t.groupby("h").u; n = g.transform("size"); d = t.u - g.transform("mean")
    ok = n > 1
    return float((d[ok] ** 2 * n[ok] / (n[ok] - 1)).sum())

def var_hog(u, hog):
    s = pd.Series(u).groupby(hog).sum(); n = len(s); return float(((s - s.mean()) ** 2).sum() * n / (n - 1))

def upm(d):
    m = d.groupby("ESTRATO2020").MPIO.transform("nunique"); return np.where(m > 1, d.MPIO.astype("float64"), d.SEGMENTO.astype("float64") + 1e9)

def predictores(d):
    q = np.sort(d.I_HOGAR.fillna(d.I_HOGAR.median()).to_numpy()); ing = d.I_HOGAR.fillna(d.I_HOGAR.median())
    o = np.argsort(ing.to_numpy(), kind="stable"); cw = np.cumsum(d.FEX_C.to_numpy()[o]) / d.FEX_C.sum(); dec = np.empty(len(d)); dec[o] = np.minimum((cw * 10).astype(int), 9)
    ed = d.P8587.where(d.P8587.notna(), d.P1088.map({1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 8, 7: 10, 8: 12}))
    return pd.DataFrame({"sxe": d.P6020 * 100 + d.P6040 // 5, "ed": ed, "z": d.CLASE, "a": d.P6240, "p": d.P6435.fillna(0), "i": dec}, index=d.index)

def tabla(y, lo=15, items=None, nombre="15-64"):
    D = pd.read_pickle(TMP / f"ecv{y}.pkl"); D["int"] = D.P1084.between(1, 4); D["hog"] = D.DIRECTORIO * 10 + D.SECUENCIA_P
    d = D[D.P6040.between(lo, 64)].reset_index(drop=True); X = dummies(predictores(d)); w = d.FEX_C.to_numpy() / d.FEX_C.mean(); dep = d.P1_DEPARTAMENTO.to_numpy().astype(int)
    dis = "ESTRATO2020" in d; c = upm(d) if dis else None; h = d.ESTRATO2020.to_numpy() if dis else None
    u5 = D[(D.P6040 >= 5) & D["int"]].reset_index(drop=True); c5 = upm(u5) if dis else None
    F, deps = [], np.unique(dep); S = {j: np.flatnonzero(dep == j) for j in deps}
    A = {j: (X[S[j]] * w[S[j], None]).T @ X[S[j]] for j in deps}; At = sum(A.values()) + 1e-6 * np.eye(X.shape[1])
    R = 1e-3 * np.eye(X.shape[1]); R[0, 0] = 0
    for nom, k in (items or IT).items():
        if f"P1083S{k}" not in d: continue
        yv = ((d[f"P1083S{k}"] == 1) & d["int"]).to_numpy(float); b = newton(X, yv, w, np.zeros(X.shape[1]), 12)
        p0 = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); q = w * p0 * (1 - p0)
        H = {j: (X[S[j]] * q[S[j], None]).T @ X[S[j]] for j in deps}; Ht = sum(H.values()) + R
        cj = {j: X[S[j]].T @ (w[S[j]] * yv[S[j]]) for j in deps}; ct = sum(cj.values())
        y5 = (u5[f"P1083S{k}"] == 1).to_numpy(float)
        for j in deps:
            s = S[j]; ws = w[s] / w[s].sum(); o = ws @ yv[s]
            bl = b - np.linalg.solve(Ht - H[j], X[s].T @ (w[s] * (yv[s] - p0[s])))  # logit, un paso sin el departamento
            p = 1 / (1 + np.exp(-np.clip(X[s] @ bl, -30, 30))); r = yv[s] - p; g = ws @ r
            rl = yv[s] - X[s] @ np.linalg.solve(At - A[j], ct - cj[j]); gl = ws @ rl  # lineal, exacto sin el departamento
            f = dict(anio=y, edades=nombre, item=nom, dep=j, obs=100 * o, esp=100 * (ws @ p), brecha=100 * g, brecha_lin=100 * gl)
            for et, v in (("brecha", ws * (r - g)), ("lin", ws * (rl - gl)), ("bruta", ws * (yv[s] - o))):
                f["eh_" + et] = 100 * var_hog(v, d.hog.to_numpy()[s]) ** .5; f["ed_" + et] = 100 * var_dis(v, h[s], c[s]) ** .5 if dis else np.nan
            m = (u5.P1_DEPARTAMENTO == j).to_numpy(); w5 = u5.FEX_C.to_numpy()[m]; w5 = w5 / w5.sum(); o5 = w5 @ y5[m]; v = w5 * (y5[m] - o5)
            f.update(obs5=100 * o5, eh_5=100 * var_hog(v, u5.hog.to_numpy()[m]) ** .5, ed_5=100 * var_dis(v, u5.ESTRATO2020.to_numpy()[m], c5[m]) ** .5 if dis else np.nan)
            F.append(f)
        print(y, nombre, nom, flush=True)
    return pd.DataFrame(F)

if __name__ == "__main__":
    for y in map(int, sys.argv[1:]):
        t = time.time(); it = dict(IT); it.update({"ia": 21} if y == 2025 else {})
        T = [tabla(y, 15, it)]
        if y == 2024: T.append(tabla(y, 18, {**IT, **OTROS}, "18-64"))
        pd.concat(T).round(6).to_csv(OUT / f"brechas_{y}.csv", index=False); print(y, round(time.time() - t), "s", flush=True)
