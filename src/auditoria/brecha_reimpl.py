"""Audit step 1b: the main gap reimplemented from scratch with statsmodels (no code from src/brecha.py).

Spec (docs/plan_investigacion.md sec. 8): people 15-64; non-internet users count as "no AI"; weighted
logit fitted without the department and applied to it, for all 33; predictors sex x 5-year age band,
education level, zone, main activity, occupational position, household income; variant B adds
"used internet". Work measure: AI for academic/professional/work tasks, people whose main activity
was working. SE: household-clustered linearised SE x (DANE margin / household margin, Atlantico).
Writes results/auditoria/brecha_reimpl.csv and prints the comparison with results/brecha_entic.csv.
"""
import time

import numpy as np
import pandas as pd

from comun import ROOT, OUT, ATL, DEP, cargar, media, ee_lin

# activity and position are merged into one factor: position is only asked when activity == working,
# so separate activity and position dummies are exactly collinear. Same column space, no collinearity.
FACT = ["sxe", "educ", "clase", "actpos", "ingreso"]
C_L2 = 1e4   # L2 term of 1/(2*1e4) on coefficients with weights scaled to mean 1: negligible (n ~ 1e5)


def base(d):
    d = d[d["edad"].between(15, 64)].copy()
    d["sxe"] = d["sexo"].astype(int).astype(str) + "_" + (d["edad"] // 5 * 5).astype(int).astype(str)
    d["posic"] = d["posic"].fillna(0).astype(int)
    d["actpos"] = np.where(d["activ"] == 1, "t" + d["posic"].astype(str), "a" + d["activ"].astype(int).astype(str))
    return d.reset_index(drop=True)


def diseno(d, fact):
    return pd.get_dummies(d[fact].astype(str), drop_first=True).to_numpy(float)


class Logit:
    """Weighted logistic regression by Newton-Raphson with an unpenalised intercept and an L2 term
    alpha/2*||b||^2 on the other coefficients (weights scaled to mean 1). Same objective as
    sklearn LogisticRegression(alpha=1/C_L2), checked to 1e-5 against sklearn and statsmodels GLM."""

    def __init__(self, b):
        self.b = b

    def predict_proba(self, X):
        p = 1 / (1 + np.exp(-np.clip(X @ self.b[1:] + self.b[0], -35, 35)))
        return np.column_stack([1 - p, p])


def ajustar(X, y, w, b0=None, alpha=1 / C_L2, tol=1e-9, it=60):
    Xc = np.column_stack([np.ones(len(X)), X])
    w = w / w.mean()
    pen = np.full(Xc.shape[1], alpha)
    pen[0] = 0.0
    b = np.zeros(Xc.shape[1]) if b0 is None else np.array(b0, float)
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(Xc @ b, -35, 35)))
        g = Xc.T @ (w * (y - p)) - pen * b
        H = (Xc * (w * p * (1 - p))[:, None]).T @ Xc + np.diag(pen)
        step = np.linalg.solve(H, g)
        b += step
        if np.abs(step).max() < tol:
            return Logit(b)
    raise RuntimeError("Newton did not converge")


def brechas(d, y, extra=(), deft=1.0, guardar_modelo=False, fact=None):
    X = diseno(d, (fact or FACT) + list(extra))
    yv, w = d[y].to_numpy(), d["w"].to_numpy()
    filas, modelos = [], {}
    b_full = ajustar(X, yv, w).b
    for k in sorted(d["dep"].unique()):
        e = (d["dep"] == k).to_numpy()
        r = ajustar(X[~e], yv[~e], w[~e], b0=b_full)
        p = r.predict_proba(X[e])[:, 1]
        res = yv[e] - p
        g = d[e]
        obs, esp = media(yv[e], w[e]), media(p, w[e])
        filas.append(dict(dep=int(k), nombre=DEP[int(k)], n=int(e.sum()), observado=100 * obs,
                          esperado=100 * esp, brecha=100 * (obs - esp),
                          ee_hogar=100 * ee_lin(res, w[e], g["hog"]),
                          ee_vivienda=100 * ee_lin(res, w[e], g["viv"]),
                          ee_municipio=100 * ee_lin(res, w[e], g["munk"])))
        if guardar_modelo and k == ATL:
            modelos["X"], modelos["fit"], modelos["e"] = X, r, e
    t = pd.DataFrame(filas)
    t["ee"] = t["ee_hogar"] * deft
    t["ic_inf"], t["ic_sup"] = t["brecha"] - 1.96 * t["ee"], t["brecha"] + 1.96 * t["ee"]
    t["puesto"] = t["brecha"].rank(ascending=False).astype(int)
    return (t, modelos) if guardar_modelo else t


def deft_atlantico(d):
    """DANE published IC for Atlantico (AI use, internet users 5+) / own household-clustered IC."""
    u = d[(d["edad"] >= 5) & (d["usa_internet"] == 1) & (d["dep"] == ATL)]
    se_h = 100 * ee_lin(u["ia"], u["w"], u["hog"])
    return 3.0 / 1.96 / se_h, se_h


def main(parte=None):
    """parte = 'uso_A', 'uso_B', 'uso_laboral_A', 'uso_laboral_B' runs and saves one chunk;
    parte = 'combinar' (or None after all chunks exist) merges them and compares with the repo."""
    t0 = time.time()
    if parte != "combinar":
        todo = cargar()
        deft, se_h = deft_atlantico(todo)
        print(f"deft Atlantico = {deft:.4f} (household SE {se_h:.4f}); repo resumen.json says 1.4482", flush=True)
        d = base(todo)
        emp = d[d["activ"] == 1].reset_index(drop=True)
        print("n 15-64:", len(d), " employed:", len(emp), " Atlantico:", (d.dep == ATL).sum(), (emp.dep == ATL).sum(), flush=True)
        for nom, b, y in (("uso", d, "ia"), ("uso_laboral", emp, "ia_trab")):
            for var, extra in (("A", ()), ("B", ("usa_internet",))):
                if parte not in (None, f"{nom}_{var}"):
                    continue
                t = brechas(b, y, extra, deft).assign(medida=nom, variante=var)
                t.round(4).to_csv(OUT / f"brecha_reimpl_{nom}_{var}.csv", index=False)
                print(f"{nom} {var} done {time.time() - t0:.0f}s", flush=True)
        if parte is not None:
            return
    t = pd.concat([pd.read_csv(OUT / f"brecha_reimpl_{n}_{v}.csv") for n in ("uso", "uso_laboral") for v in "AB"])
    t.to_csv(OUT / "brecha_reimpl.csv", index=False)
    rep = pd.read_csv(ROOT / "results" / "brecha_entic.csv")
    m = t.merge(rep, on=["dep", "medida", "variante"], suffixes=("", "_repo"))
    for (me, va), g in m.groupby(["medida", "variante"]):
        print(f"{me} {va}: max|gap diff| {np.abs(g.brecha - g.brecha_repo).max():.4f} pp; "
              f"max|exp diff| {np.abs(g.esperado - g.esperado_repo).max():.4f}; max|ee diff| "
              f"{np.abs(g.ee - g.ee_repo).max():.4f}; ranks equal: "
              f"{(g.puesto == g.puesto_repo).all()}; SD of gaps {g.brecha.std():.2f}")
    cols = ["medida", "variante", "observado", "esperado", "brecha", "ee", "ic_inf", "ic_sup", "puesto",
            "observado_repo", "esperado_repo", "brecha_repo", "ee_repo", "puesto_repo",
            "ee_hogar", "ee_vivienda", "ee_municipio"]
    print(m[m.dep == ATL][cols].round(3).to_string(index=False))


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
