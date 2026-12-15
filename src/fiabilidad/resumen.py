"""Cifras de apoyo para el informe (no cambian ninguna prueba): parte de escala en la prueba 1, discrepancia de la IA del
Atlántico entre encuestas, variograma por tipo de muestra (mismos segmentos 2023-2025 o no), sexo y calibración.
Uso: python -I src/fiabilidad/resumen.py  ->  results/fiabilidad/resumen_apoyo.csv (y lo imprime)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
OUT = RAIZ / "results/fiabilidad"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba1 as P  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    te = pd.read_csv(OUT / "entic_brechas.csv")
    tc = pd.read_csv(OUT / "ecv_brechas_1864.csv")
    filas = []
    # 1. Escala: si las dos encuestas ordenaran igual los departamentos (correlación verdadera 1) pero con distinta
    #    dispersión, el exceso sería (τE − τC)². Parte del exceso observado que eso explicaría.
    for it in P.PRINC:
        (g1, e1, _), (g2, e2, _) = P.vec(te, it, edades="18-64"), P.vec(tc, it, anio=2024)
        t1 = np.sqrt(max(g1.var(ddof=1) - (e1 ** 2).mean(), 0))
        t2 = np.sqrt(max(g2.var(ddof=1) - (e2 ** 2).mean(), 0))
        exc = (g1 - g2).var(ddof=1) - (e1 ** 2 + e2 ** 2).mean()
        filas.append(dict(bloque="prueba1_escala", item=it, valor=(t1 - t2) ** 2 / exc, nota="(τE−τC)²/exceso"))
    # 2. IA del Atlántico: ENTIC 2024 (15-64) frente a ECV 2025, en unidades de la discrepancia típica entre encuestas
    p1 = pd.read_csv(OUT / "prueba1.csv")
    raz = float(p1[(p1["comparacion"] == "ENTIC 2024 vs ECV 2024") & (p1["item"] == "mediana 11")]["razon"].iloc[0])
    gE, eE, dE = P.vec(te, "ia", edades="15-64")
    ia = pd.read_csv(RAIZ / "results/auditoria3/a1_ia_2025_33.csv").sort_values("dep")
    gC, eC = ia["brecha"].to_numpy(), ia["ee_diseno"].to_numpy()
    assert (ia["dep"].to_numpy() == dE).all()
    d = (gE - gE.mean()) - (gC - gC.mean())
    k = int(np.where(dE == 8)[0][0])
    sd_tip = np.sqrt((1 + raz) * (eE[k] ** 2 + eC[k] ** 2))
    filas += [dict(bloque="ia_atlantico", item="discrepancia centrada ENTIC24−ECV25 (pp)", valor=d[k], nota=""),
              dict(bloque="ia_atlantico", item="sd típica de la discrepancia entre encuestas (pp)", valor=sd_tip,
                   nota=f"√((1+{raz:.1f})·(eE²+eC²)) del Atlántico"),
              dict(bloque="ia_atlantico", item="z", valor=d[k] / sd_tip, nota=""),
              dict(bloque="ia_atlantico", item="puesto de |discrepancia| del Atlántico entre 33",
                   valor=int((np.abs(d) > abs(d[k])).sum() + 1), nota="1 = la mayor"),
              dict(bloque="ia_atlantico", item="Spearman IA ENTIC24 vs ECV25 (33)", valor=P.spear(gE, gC), nota=""),
              dict(bloque="ia_atlantico", item="correlación corregida IA ENTIC24 vs ECV25", valor=np.cov(gE, gC)[0, 1] /
                   np.sqrt((gE.var(ddof=1) - (eE ** 2).mean()) * (gC.var(ddof=1) - (eC ** 2).mean())), nota="")]
    # 3. Variograma por tipo de par (la ECV repite los mismos segmentos en 2023, 2024 y 2025)
    for f, grupo in (("pares_cambio.csv", "digital"), ("pares_cambio_controles.csv", "control")):
        p = pd.read_csv(OUT / f)
        p["muestra"] = np.where(p["anio1"] >= 2023, "mismos segmentos 2023-25",
                                np.where(p["anio2"] >= 2023, "cruza rediseño 2022/23", "2021-22"))
        for (lag, m), g in p.groupby(["lag", "muestra"]):
            filas.append(dict(bloque=f"variograma_{grupo}", item=f"lag {lag}, {m}", valor=g["razon"].mean(),
                              nota=f"{len(g)} pares ítem-año"))
    r = pd.DataFrame(filas)
    r.round(4).to_csv(OUT / "resumen_apoyo.csv", index=False)
    print(r.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
