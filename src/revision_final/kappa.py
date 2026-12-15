"""Kappa, rondas, puestos y comparaciones recalculadas a partir de brechas_<anio>.csv (revision final)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); O = Path(__file__).resolve().parents[2] / "results/revision_final"
T = pd.concat([pd.read_csv(O / f"brechas_{y}.csv") for y in range(2021, 2026)]); t = T[T.edades == "15-64"]
IT = ["info", "correo", "nube", "buscar_trabajo", "tramites", "trabajar", "video", "vender", "banca"]; A = [2021, 2022, 2023, 2024, 2025]; rng = np.random.default_rng(7)
def mat(it, g, suf):
    q = t[t.item == it]; G = q.pivot(index="dep", columns="anio", values=g)[A]; D = q.pivot(index="dep", columns="anio", values="ed_" + suf)[A]; H = q.pivot(index="dep", columns="anio", values="eh_" + suf)[A]
    D[2021] = H[2021] * (D[[2022, 2023, 2024]] / H[[2022, 2023, 2024]]).median(axis=1); return G.to_numpy(), D.to_numpy()
def kap(G, S):
    C = G - G.mean(0); K, n = G.shape; su2 = ((C - C.mean(1, keepdims=True)) ** 2).sum() / ((K - 1) * (n - 1)) - (S ** 2).mean(); ee = (S ** 2).mean() ** .5  # anova de dos vias
    ss2 = C.mean(1).var(ddof=1) - (max(su2, 0) + (S ** 2).mean()) / n; return np.sign(su2) * abs(su2) ** .5, max(ss2, 0) ** .5, ee
for nom, g, suf in (("brecha logit 15-64", "brecha", "brecha"), ("brecha lineal 15-64", "brecha_lin", "lin"), ("PROPORCION BRUTA 15-64", "obs", "bruta"), ("PROPORCION BRUTA usuarios 5+", "obs5", "5")):
    M = {it: mat(it, g, suf) for it in IT}; R = {it: kap(*M[it]) for it in IT}; k = {it: v[0] / v[2] for it, v in R.items()}; ix = rng.integers(0, 33, (1000, 33))
    b = [np.median([(lambda v: v[0] / v[2])(kap(M[it][0][i], M[it][1][i])) for it in IT]) for i in ix]; m = np.median(list(k.values()))
    print(f"\n{nom}: kappa mediano {m:.2f} ({np.percentile(b, 2.5):.2f} a {np.percentile(b, 97.5):.2f}); factor {np.sqrt(1 + m * m):.2f}", {i: round(v, 2) for i, v in k.items()}); print("  sd anual/estable/ee:", {i: tuple(round(x, 2) for x in v) for i, v in R.items()})
    # kappa dentro de 2023-2025 y solo con rondas con diseno
    print("  solo 2022-2025:", round(np.median([(lambda v: v[0] / v[2])(kap(M[i][0][:, 1:], M[i][1][:, 1:])) for i in IT]), 2))
    # variograma
    v = {L: np.mean([((lambda d, s: (d.var(ddof=1) - s) / s)(M[i][0][:, a + L] - M[i][0][:, a], (M[i][1][:, a + L] ** 2 + M[i][1][:, a] ** 2).mean())) for i in IT for a in range(5 - L)]) for L in (1, 2, 3, 4)}; print("  variograma", {a: round(x, 2) for a, x in v.items()})
q = T[(T.dep == 8)]; print(q[q.item == "ia"][["anio", "obs", "esp", "brecha", "brecha_lin", "ed_brecha"]].round(2).to_string())
r = t.copy(); r["p"] = r.groupby(["anio", "item"]).brecha.rank(ascending=False); print(r[r.dep == 8].pivot(index="item", columns="anio", values="p")); print("puesto IA", r[(r.item == "ia") & (r.dep == 8)].p.tolist())
w = r[r.item.isin(IT)].groupby(["item", "dep"]).p.agg(lambda x: x.max() - x.min()); print("recorrido mediano", w.median(), w.groupby("item").median().median())
orig = pd.concat([pd.read_csv(O.parent / f"fiabilidad/por_anio/ecv_brechas_{y}.csv").assign(anio=y) for y in A]); m = t.merge(orig, on=["anio", "item", "dep"]); print("dif max frente al repositorio: brecha", abs(m.brecha_x - m.brecha_y).max(), "ee", abs(m.ed_brecha - m.ee_diseno).max(), len(m))
# Prueba 1 con codigo propio
e = pd.read_csv(O / "entic_brechas.csv"); f = pd.read_csv(O.parent / "fiabilidad/entic_factor_diseno.csv").set_index("dep").factor; e["ee"] = e.eh * e.dep.map(f); P1 = ["correo", "nube", "comprar", "vender", "banca", "educacion", "buscar_trabajo", "tramites", "trabajar", "opinar", "subir"]
c = T[T.edades == "18-64"]; X = {}
for it in P1:
    a, b = e[(e.item == it)].set_index("dep").sort_index(), c[c.item == it].set_index("dep").sort_index(); s = (a.ee ** 2 + b.ed_brecha ** 2).mean(); d = a.brecha - b.brecha
    X[it] = ((d.var() - s) / s, a.brecha.cov(b.brecha) / np.sqrt((a.brecha.var() - (a.ee ** 2).mean()) * (b.brecha.var() - (b.ed_brecha ** 2).mean())), a.brecha.rank().corr(b.brecha.rank()))
X = pd.DataFrame(X, index=["razon", "corr", "spearman"]).T; print(X.round(2)); print("mediana prueba 1:", X.median().round(2).to_dict())
# ¿Lo propio de 2024 en la ECV aparece en la ENTIC 2024? (cambio real transitorio)
z = []
for it in [i for i in IT if i in P1]:
    a = e[e.item == it].set_index("dep").brecha.sort_index(); G = t[t.item == it].pivot(index="dep", columns="anio", values="brecha"); C = G - G.mean(); u = C[2024] - C[[2021, 2022, 2023, 2025]].mean(axis=1)
    z.append(dict(item=it, **{str(y): a.corr(G[y]) for y in A}, media_otros=a.corr(C[[2021, 2022, 2023, 2025]].mean(axis=1)), desvio_2024=a.corr(u)))
z = pd.DataFrame(z).set_index("item"); print(z.round(2)); print(z.mean().round(2).to_dict())
