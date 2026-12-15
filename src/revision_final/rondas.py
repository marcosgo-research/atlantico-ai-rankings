"""Simulacion propia de '26 rondas' y 'tercio correcto la mitad de las veces', por actividad y con los parametros medianos."""
import numpy as np, pandas as pd
d = pd.read_csv("results/fiabilidad/descomposicion.csv").query("grupo=='digital'").set_index("item"); rng = np.random.default_rng(99)
def p(ss, su, e, R, n=20000):
    s = rng.normal(0, ss, (n, 33)); o = s + rng.normal(0, np.sqrt((su ** 2 + e ** 2) / R), (n, 33)); t = lambda x: x.argsort(1).argsort(1) // 11
    return (t(s) == t(o)).mean()
P = {k: tuple(r[["sd_estable", "sd_anual", "ee_medio"]]) for k, r in d.iterrows()}; P["mediana"] = tuple(d[["sd_estable", "sd_anual", "ee_medio"]].median())
for k, v in P.items():
    R = next((r for r in range(1, 80) if p(*v, r, 4000) >= .8), None); print(k, [round(x, 2) for x in v], "una ronda", round(p(*v, 1), 2), "cinco", round(p(*v, 5), 2), "rondas para 0,8:", R, "| sin error no muestral, una ronda", round(p(v[0], 0, v[2], 1), 2))
