"""Cuarta prueba (no prevista en el plan; propuesta en la revisión final) e intervalos realistas de la IA.

Uso: uv run --locked python src/fiabilidad/cuarta_prueba.py
A) Si lo que distingue a la ronda 2024 de la ECV fuera cambio real, la ENTIC recogida en esos meses lo mostraría.
B) Discrepancia no muestral de la propia IA entre ENTIC 2024 y ECV 2025, repartida según el error muestral de cada una.
Escribe cuarta_prueba.csv, ia_intervalo.csv e ia_exceso.csv en results/fiabilidad/.
"""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("results")
ITEMS = ["correo", "nube", "buscar_trabajo", "tramites", "trabajar", "vender", "banca"]
rng = np.random.default_rng(2026)
IDX = [np.arange(33)] + [rng.integers(0, 33, 33) for _ in range(4000)]
ecv = pd.read_csv(R / "auditoria3/b_brechas_todas_ee.csv")
ent = pd.read_csv(R / "fiabilidad/entic_brechas.csv")


def corr(a, b):
    return np.corrcoef(a, b)[0, 1]


filas = {"desvio de la ECV 2024": [], "media de las otras cuatro rondas": [], "parte real del desvio": []}
for it in ITEMS:
    g = ecv[ecv["actividad"] == it].pivot(index="dep", columns="anio", values="brecha")
    s = ecv[ecv["actividad"] == it].pivot(index="dep", columns="anio", values="ee").to_numpy()
    x = ent[(ent["item"] == it) & (ent["edades"] == "18-64")].set_index("dep")["brecha"].reindex(g.index).to_numpy()
    G, otras = g.to_numpy(), [list(g.columns).index(y) for y in (2021, 2022, 2023, 2025)]
    r24 = list(g.columns).index(2024); v = {k: [] for k in filas}
    for i in IDX:
        q = G[i] - G[i].mean(axis=0); m = q[:, otras].mean(axis=1); d = q[:, r24] - m
        res = q - q.mean(axis=1, keepdims=True); var_anual = (res**2).sum() / (32 * 4) - (s[i] ** 2).mean()
        v["desvio de la ECV 2024"].append(corr(x[i], d)); v["media de las otras cuatro rondas"].append(corr(x[i], m))
        v["parte real del desvio"].append(np.cov(x[i], d)[0, 1] / var_anual)
    for k in filas:
        filas[k].append(v[k])
t = []
for k, v in filas.items():
    m = np.mean(v, axis=0); t.append((k, m[0], *np.percentile(m[1:], [2.5, 97.5])))
t = pd.DataFrame(t, columns=["ENTIC 2024 frente a", "valor", "ic_inf", "ic_sup"])
t.round(4).to_csv(R / "fiabilidad/cuarta_prueba.csv", index=False); print(t.round(2).to_string(index=False))

e = ent[(ent["item"] == "ia") & (ent["edades"] == "15-64")].set_index("dep").sort_index()
c = ecv[(ecv["actividad"] == "ia") & (ecv["anio"] == 2025)].set_index("dep").sort_index()
d, ve, vc = (e["brecha"] - c["brecha"]).to_numpy(), (e["ee"] ** 2).to_numpy(), (c["ee"] ** 2).to_numpy()
raz = [((d[i].var(ddof=1) - (ve + vc)[i].mean()) / (ve + vc)[i].mean()) for i in IDX]
nm = d.var(ddof=1) - (ve + vc).mean(); parte = ve.mean() / (ve.mean() + vc.mean())
ee_e = pd.read_csv(R / "brecha_entic.csv").query("medida=='uso' and variante=='A' and dep==8")["ee"].iloc[0]
k = 2.61  # menor kappa de las nueve actividades (descomposicion.csv, vender)
o = []
for n, b, s, p in (("ENTIC 2024", e["brecha"][8], ee_e, parte), ("ECV 2025", c["brecha"][8], c["ee"][8], 1 - parte)):
    h, hk = 1.96 * np.sqrt(s**2 + p * nm), 1.96 * np.sqrt(s**2 + (k * (e if "ENTIC" in n else c)["ee"].mean()) ** 2)
    o.append((n, b, s, b - h, b + h, b - hk, b + hk))
o = pd.DataFrame(o, columns=["fuente", "brecha", "ee", "realista_inf", "realista_sup", "kmin_inf", "kmin_sup"])
o.round(3).to_csv(R / "fiabilidad/ia_intervalo.csv", index=False)
pd.DataFrame([dict(medida="IA, ENTIC 2024 frente a ECV 2025: exceso / varianza muestral", valor=raz[0], ic_inf=np.percentile(raz[1:], 2.5),
                   ic_sup=np.percentile(raz[1:], 97.5))]).round(2).to_csv(R / "fiabilidad/ia_exceso.csv", index=False)
print(f"IA: exceso / varianza muestral {raz[0]:.1f} ({np.percentile(raz[1:], 2.5):.1f} a {np.percentile(raz[1:], 97.5):.1f})")
print(o.round(2).to_string(index=False))
