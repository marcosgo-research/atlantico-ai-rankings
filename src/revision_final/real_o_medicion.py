"""Dos pruebas que cierran huecos del argumento (revision final; EXPLORATORIAS, hechas despues de ver los resultados).
A. Si lo propio de la ronda 2024 de la ECV fuera cambio real (aunque fuera pasajero), la ENTIC recogida en esos meses deberia mostrarlo.
   parte_real = cov(ENTIC 2024, desvio ECV 2024) / varianza no muestral anual de la ECV. Todo real -> 1 ; todo medicion -> 0.
B. ¿Se repite el orden de la ENTIC entre sus rondas? Proporciones brutas publicadas, usuarios de internet de 5+ (ENTIC 2020, 2021, 2024; ECV 2021, 2024)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); O = Path(__file__).resolve().parents[2] / "results/revision_final"; rng = np.random.default_rng(3); IX = np.vstack([np.arange(33), rng.integers(0, 33, (4000, 33))])
T = pd.concat([pd.read_csv(O / f"brechas_{y}.csv") for y in range(2021, 2026)]); t = T[T.edades == "15-64"]; e = pd.read_csv(O / "entic_brechas.csv")
A = [2021, 2022, 2023, 2024, 2025]; OT = [0, 1, 2, 4]
def ci(v): v = np.asarray(v); return f"{v[0]:.2f} ({np.percentile(v[1:], 2.5):.2f} a {np.percentile(v[1:], 97.5):.2f})"
c = lambda a, b: np.corrcoef(a, b)[0, 1]; R = {k: [] for k in ("con_2024", "con_media_otros", "con_desvio_2024", "parte_real", *[f"con_{y}" for y in A])}
for it in ["correo", "nube", "buscar_trabajo", "tramites", "trabajar", "vender", "banca"]:
    q = t[t.item == it]; G = q.pivot(index="dep", columns="anio", values="brecha")[A].to_numpy(); D = q.pivot(index="dep", columns="anio", values="ed_brecha")[A]; H = q.pivot(index="dep", columns="anio", values="eh_brecha")[A]
    D[2021] = H[2021] * (D[[2022, 2023, 2024]] / H[[2022, 2023, 2024]]).median(axis=1); S = D.to_numpy(); E = e[(e.item == it)].set_index("dep").brecha.sort_index().to_numpy(); L = {k: [] for k in R}
    for i in IX:
        g = G[i] - G[i].mean(0); x = E[i] - E[i].mean(); m = g[:, OT].mean(1); u = g[:, 3] - m
        su2 = ((g - g.mean(1, keepdims=True)) ** 2).sum() / (32 * 4) - (S[i] ** 2).mean()
        L["con_2024"].append(c(x, g[:, 3])); L["con_media_otros"].append(c(x, m)); L["con_desvio_2024"].append(c(x, u)); L["parte_real"].append((x @ u / 32) / su2)
        for j, y in enumerate(A): L[f"con_{y}"].append(c(x, g[:, j]))
    for k in R: R[k].append(L[k])
    print(f"{it:15s} parte real {ci(L['parte_real'])} | corr con el desvio de 2024 {ci(L['con_desvio_2024'])}")
print("A. Media de las siete actividades comunes:"); [print(f"   {k:18s} {ci(np.mean(v, 0))}") for k, v in R.items()]; print("   parte real, mediana:", ci(np.median(R["parte_real"], 0)))
n = pd.read_csv(O / "entic_rondas.csv"); ITB = ["correo", "buscar_trabajo", "tramites", "vender", "banca"]
def serie(f, y, it):
    if f == "ENTIC": q = n[(n.anio == y) & (n.item == it)].set_index("dep").sort_index(); return q.prop.to_numpy(), q.ee.to_numpy()
    q = t[(t.anio == y) & (t.item == it)].set_index("dep").sort_index()
    if y > 2021: return q.obs5.to_numpy(), q.ed_5.to_numpy()
    r = t[(t.item == it) & t.anio.isin([2022, 2023, 2024])].assign(r=lambda d: d.ed_5 / d.eh_5).groupby("dep").r.median().sort_index(); return q.obs5.to_numpy(), (q.eh_5 * r).to_numpy()
print("\nB. Proporciones brutas, usuarios de 5+, cinco actividades con el mismo enunciado (mediana): exceso/varianza muestral | correlacion corregida")
for a, b in ((("ENTIC", 2020), ("ENTIC", 2021)), (("ENTIC", 2021), ("ENTIC", 2024)), (("ENTIC", 2020), ("ENTIC", 2024)), (("ECV", 2021), ("ECV", 2024)), (("ECV", 2021), ("ECV", 2022)), (("ENTIC", 2021), ("ECV", 2021)), (("ENTIC", 2024), ("ECV", 2024))):
    r, k = [], []
    for it in ITB:
        (x, ex), (y, ey) = serie(*a, it), serie(*b, it); rr, kk = [], []
        for i in IX[:2001]:
            s = (ex[i] ** 2 + ey[i] ** 2).mean(); rr.append(((x[i] - y[i]).var(ddof=1) - s) / s); kk.append(np.cov(x[i], y[i])[0, 1] / np.sqrt(max(x[i].var(ddof=1) - (ex[i] ** 2).mean(), 1e-6) * max(y[i].var(ddof=1) - (ey[i] ** 2).mean(), 1e-6)))
        r.append(rr); k.append(kk)
    print("  ", a, b, ci(np.median(r, 0)), "|", ci(np.median(k, 0)))
