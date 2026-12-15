"""Pruebas exploratorias (no fijadas de antemano) sobre la brecha de uso de IA.

Uso: uv run --locked python src/robustez.py
1) códigos de variables contra cifras publicadas; 2) capitales; 3) las 31 actividades en internet;
4) solo cabeceras; 5) sin los departamentos con valores atípicos.
"""
import numpy as np
import pandas as pd

import brecha as b

t = b.leer_entic()
cab = (b.RAW / "entic" / "BASE DEFINITIVA ENTIC HOGARES 2024.csv").open(encoding="latin-1").readline()
crudo = pd.read_csv(b.RAW / "entic" / "BASE DEFINITIVA ENTIC HOGARES 2024.csv",
                    sep=";" if cab.count(";") > 3 else ",", encoding="latin-1", dtype=str)
crudo.columns = [c.replace("ï»¿", "").strip().lower() for c in crudo.columns]
for k in range(1, 32):
    t[f"a{k}"] = (pd.to_numeric(crudo[f"iv10r{k}c1"], errors="coerce") == 1).astype(float)

m = lambda g, v: 100 * np.average(g[v], weights=g["w"])
u = t[t["internet"] == 1]
print("1) sexo (publicado H 19,7 / M 16,5):", {s: round(m(g, "ia"), 1) for s, g in u.groupby("sexo")})
print("   zona cabecera (publicado 20,4):", round(m(u[u["zona"] == 1], "ia"), 1))
print("   Atlántico H (publicado 25,3):", round(m(u[(u["dep"] == 8) & (u["sexo"] == 1)], "ia"), 1))
d = t[t["edad"].between(15, 64)].reset_index(drop=True)
print("   uso por educación:", {int(k): round(m(g, "ia"), 1) for k, g in d.groupby("educ")})
print("   edad media por actividad:", d.groupby("activ")["edad"].mean().round(0).to_dict())
print("   uso por ingreso:", {int(k): round(m(g, "ia"), 1) for k, g in d.groupby("ingreso")})

DEFT = 1.45
def brecha_en(d, y, dentro, fuera):
    x = b.matriz(d, False); yv, w = d[y].to_numpy(), d["w"].to_numpy()
    p = b.pred(x[dentro], b.logit(x[fuera], yv[fuera], w[fuera]))
    return 100 * np.average(yv[dentro], weights=w[dentro]), 100 * np.average(p, weights=w[dentro]), \
        100 * b.ee_hogar(yv[dentro] - p, w[dentro], d.loc[dentro, "hogar"]) * DEFT

caps = d[(d["mun"] % 1000 == 1) & (d["zona"] == 1)].reset_index(drop=True)
for y in ("ia", "ia_tareas"):
    c = caps if y == "ia" else caps[caps["activ"] == 1].reset_index(drop=True)
    r = []
    for k in sorted(c["dep"].unique()):
        e = (c["dep"] == k).to_numpy(); o, p, s = brecha_en(c, y, e, ~e)
        r.append([b.NOMBRE[int(k)], int(e.sum()), o, p, o - p, s])
    r = pd.DataFrame(r, columns=["capital de", "n", "obs", "esp", "brecha", "ee"]).sort_values("brecha", ascending=False).reset_index(drop=True)
    r.index += 1
    r.round(3).to_csv(b.OUT / f"capitales_{y}.csv")
    print(f"\n2) capitales, {y}"); print(r.round(1).to_string())

print("\n3) 31 actividades: brecha y puesto del Atlántico")
# Dejar fuera un departamento: un paso de Newton desde el ajuste completo, con gradiente y hessiano por
# departamento. Se contrasta abajo con el ajuste exacto de results/brecha_entic.csv (actividad 30).
X, W, DEP = b.matriz(d, False), d["w"].to_numpy() / d["w"].mean(), d["dep"].to_numpy()
R = np.full(X.shape[1], 1e-3); R[0] = 0
r = []
for k in range(1, 32):
    Y = d[f"a{k}"].to_numpy(); b0 = b.logit(X, Y, W); P = b.pred(X, b0)
    H, G = {}, {}
    for dd in np.unique(DEP):
        e = DEP == dd
        H[dd] = (X[e] * (W[e] * P[e] * (1 - P[e]))[:, None]).T @ X[e]; G[dd] = X[e].T @ (W[e] * (Y[e] - P[e]))
    HT, g = sum(H.values()) + np.diag(R), []
    for dd in np.unique(DEP):
        e = DEP == dd
        p = b.pred(X[e], b0 + np.linalg.solve(HT - H[dd], -G[dd]))
        if dd == 8:
            ee = 100 * b.ee_hogar(Y[e] - p, W[e], d.loc[e, "hogar"]) * DEFT  # razón de diseño de la pregunta de IA
        o, q = 100 * np.average(Y[e], weights=W[e]), 100 * np.average(p, weights=W[e]); g.append((int(dd), o, q, o - q))
    g = pd.DataFrame(g, columns=["dep", "obs", "esp", "brecha"]); g["puesto"] = g["brecha"].rank(ascending=False)
    if k == 30:
        ex = pd.read_csv(b.OUT / "brecha_entic.csv").query("medida=='uso' and variante=='A'").set_index("dep")["brecha"]
        print("   diferencia máxima con el ajuste exacto (pp):", round((g.set_index("dep")["brecha"] - ex).abs().max(), 3))
    a = g[g["dep"] == 8].iloc[0]; r.append([k, a["obs"], a["esp"], a["brecha"], ee, int(a["puesto"])])
r = pd.DataFrame(r, columns=["act", "obs", "esp", "brecha", "ee", "puesto"]); r.round(3).to_csv(b.OUT / "actividades_atlantico.csv", index=False)
print(r.round(1).to_string(index=False)); print("mediana puesto:", r["puesto"].median(), "brechas positivas:", (r["brecha"] > 0).sum())

e = (d["dep"] == 8).to_numpy()
print("\n4) solo cabeceras:", np.round(brecha_en(d, "ia", e & (d["zona"] == 1).to_numpy(), ~e & (d["zona"] == 1).to_numpy()), 2))
raros = d["dep"].isin([41, 88, 91, 94, 97, 99, 27, 47]).to_numpy()
print("5) ajuste sin los 8 de brecha más negativa:", np.round(brecha_en(d, "ia", e, ~e & ~raros), 2))
