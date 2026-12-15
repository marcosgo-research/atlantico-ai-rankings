"""Cuestionario identico/cambiado, controles e IA, con formula propia; educacion superior (control) desde los microdatos."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, str(Path(__file__).resolve().parent)); RA = Path(__file__).resolve().parents[2]; O = RA / "results/revision_final"; A = [2021, 2022, 2023, 2024, 2025]
from brechas import TMP, dummies, newton, predictores, upm, var_dis, var_hog
rng = np.random.default_rng(11); IX = np.vstack([np.arange(33), rng.integers(0, 33, (2000, 33))]); ci = lambda v: f"{v[0]:.2f} ({np.percentile(v[1:], 2.5):.2f} a {np.percentile(v[1:], 97.5):.2f})"
t = pd.concat([pd.read_csv(O / f"brechas_{y}.csv") for y in A]); t = t[t.edades == "15-64"]; IT = ["info", "correo", "nube", "buscar_trabajo", "tramites", "trabajar", "video", "vender", "banca"]
def mat(t, it, g, d, h):
    q = t[t.item == it]; P = lambda c: q.pivot(index="dep", columns="anio", values=c)[A]; G, D, H = P(g), P(d), P(h); D[2021] = H[2021] * (D[[2022, 2023, 2024]] / H[[2022, 2023, 2024]]).median(axis=1); return G.to_numpy(), D.to_numpy()
def kap(G, S): C = G - G.mean(0); s = ((C - C.mean(1, keepdims=True)) ** 2).sum() / ((len(G) - 1) * 4) - (S ** 2).mean(); return np.sign(s) * abs(s) ** .5 / (S ** 2).mean() ** .5
I, Cc = [], []
for it in IT:
    G, S = mat(t, it, "brecha", "ed_brecha", "eh_brecha")
    for a in range(4):
        v = [(lambda d, s: (d.var(ddof=1) - s) / s)(G[i, a + 1] - G[i, a], (S[i, a] ** 2 + S[i, a + 1] ** 2).mean()) for i in IX]; (I if a == 2 or (a == 0 and it != "trabajar") else Cc).append(v)
print("cuestionario identico", len(I), ci(np.mean(I, 0)), "| cambiado", len(Cc), ci(np.mean(Cc, 0)))
o = pd.concat([pd.read_csv(RA / f"results/fiabilidad/por_anio/ecv_brechas_{y}.csv") for y in A]); CT = ["educ_sup", "nevera", "lavadora", "estufa", "aire_acond", "carro", "acueducto", "alcantarillado", "piso_tierra", "apartamento"]
K = {c: [kap(*[m[i] for m in mat(o, c, "brecha", "ee_diseno", "ee_hogar")]) for i in IX] for c in CT}; print("controles (brechas del repositorio, formula propia): mediana", ci(np.median(list(K.values()), 0)), {c: round(v[0], 2) for c, v in K.items()})
K2 = {c: kap(*mat(o, c, "brecha", "ee_diseno", "ee_hogar")) for c in ("comprar", "educacion", "redes", "descargas", "medios")}; print("otras cinco actividades comunes", {c: round(v, 2) for c, v in K2.items()}, "mediana de las 14", round(np.median(list(K2.values()) + [kap(*mat(o, c, "brecha", "ee_diseno", "ee_hogar")) for c in IT]), 2))
e = pd.read_csv(O / "entic_brechas.csv").query("item=='ia'").set_index("dep").sort_index(); f = pd.read_csv(RA / "results/fiabilidad/entic_factor_diseno.csv").set_index("dep").factor; e["ee"] = e.eh * f; c = t[(t.item == "ia")].set_index("dep").sort_index()
d, se, sc = (e.brecha - c.brecha).to_numpy(), e.ee.to_numpy(), c.ed_brecha.to_numpy(); r = [((d[i].var(ddof=1) - (se[i] ** 2 + sc[i] ** 2).mean()) / (se[i] ** 2 + sc[i] ** 2).mean()) for i in IX]; nm = d.var(ddof=1) - (se ** 2 + sc ** 2).mean()
print("IA, ENTIC 2024 frente a ECV 2025: exceso/muestral", ci(r), "| DE no muestral de la discrepancia", round(nm ** .5, 2)); pe = (se ** 2).mean() / ((se ** 2).mean() + (sc ** 2).mean())
for nom, b, ee, p in (("ENTIC", e.brecha[8], 1.248, pe), ("ECV", c.brecha[8], c.ed_brecha[8], 1 - pe)): s = np.sqrt(ee ** 2 + p * nm); print(f"   {nom}: brecha {b:.2f}, intervalo con la discrepancia propia de la IA {b - 1.96 * s:.1f} a {b + 1.96 * s:.1f}")
F = []
for y in A:
    D = pd.read_pickle(TMP / f"ecv{y}.pkl"); x = D[D.P6040.between(35, 64)].reset_index(drop=True); x["hog"] = x.DIRECTORIO * 10 + x.SECUENCIA_P; P = predictores(x); yv = P.ed.isin([7, 9, 11, 12, 13]).to_numpy(float); X = dummies(P.drop(columns="ed")); w = (x.FEX_C / x.FEX_C.mean()).to_numpy(); dep = x.P1_DEPARTAMENTO.astype(int).to_numpy(); b = newton(X, yv, w, np.zeros(X.shape[1]), 30); u = upm(x) if y > 2021 else None
    for j in np.unique(dep):
        s = dep == j; p = 1 / (1 + np.exp(-X[s] @ newton(X[~s], yv[~s], w[~s], b, 1))); ws = w[s] / w[s].sum(); g = ws @ (yv[s] - p); v = ws * (yv[s] - p - g)
        F.append(dict(anio=y, item="educ_sup", dep=j, brecha=100 * g, eh=100 * var_hog(v, x.hog.to_numpy()[s]) ** .5, ed=100 * var_dis(v, x.ESTRATO2020.to_numpy()[s], u[s]) ** .5 if y > 2021 else np.nan))
    print(y, flush=True)
F = pd.DataFrame(F); F.to_csv(O / "educ_sup.csv", index=False); G, S = mat(F, "educ_sup", "brecha", "ed", "eh"); print("educacion superior desde microdatos: kappa", ci([kap(G[i], S[i]) for i in IX]))
