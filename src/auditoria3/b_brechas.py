"""Parte B (plan 9.4): brecha de cada actividad en las ECV 2021 a 2025, según results/auditoria3/PREREGISTRO_9_4.md.

Uso: python -I src/auditoria3/b_brechas.py <año> [<año> ...]     (estima y agrega a b_brechas_todas.csv)
     python -I src/auditoria3/b_brechas.py resumen               (tabla del Atlántico, regla y fiabilidad)
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecv_anual as E  # noqa: E402

OUT = E.RAIZ / "results/auditoria3"
SEIS = ["info", "correo", "nube", "buscar_trabajo", "tramites", "trabajar"]
COMPARA = ["video", "vender", "banca"]
PRUEBA = {a: [2021, 2022, 2023, 2024] for a in SEIS}
PRUEBA["trabajar"] = [2022, 2023, 2024]  # en 2021 la opción era solo "Trabajar?"


def estimar(anios):
    f = OUT / "b_brechas_todas.csv"
    previo = pd.read_csv(f) if f.exists() else None
    for y in anios:
        d = pd.read_pickle(E.RAIZ / f"data/raw/ecv_previas/p{y}.pkl")
        e = E.base(d)
        print(y, "n 15-64", len(e), "| diseño faltante:",
              e[[c for c in ("ESTRATO2020", "MPIO", "SEGMENTO") if c in e]].isna().mean().round(4).to_dict(), flush=True)
        partes = []
        for a in SEIS + COMPARA + (["ia"] if y == 2025 else []):
            t = E.brechas_todas(e, a, exactos=(E.ATL,)).assign(anio=y, actividad=a,
                                                               nacional=100 * np.average(e[a], weights=e["w"]))
            partes.append(t)
            r = t[t["dep"] == E.ATL].iloc[0]
            print(f"  {a:15s} obs {r.observado:5.1f} esp {r.esperado:5.1f} brecha {r.brecha:+5.1f} "
                  f"ee {r.ee_diseno:.2f}/{r.ee_hogar:.2f} puesto {r.puesto}", flush=True)
        nuevo = pd.concat(partes)
        previo = nuevo if previo is None else pd.concat([previo[previo["anio"] != y], nuevo])
        previo.round(4).to_csv(f, index=False)


def resumen():
    t = pd.read_csv(OUT / "b_brechas_todas.csv")
    # 2021 sin diseño: error por hogar × mediana de la razón diseño/hogar del mismo departamento y actividad, 2022-2024
    raz = (t[t["anio"].between(2022, 2024)].assign(r=lambda q: q["ee_diseno"] / q["ee_hogar"])
           .groupby(["dep", "actividad"])["r"].median().rename("razon").reset_index())
    t = t.merge(raz, on=["dep", "actividad"], how="left")
    t["ee"] = np.where(t["anio"] == 2021, t["ee_hogar"] * t["razon"], t["ee_diseno"])
    t["ic_inf"], t["ic_sup"] = t["brecha"] - 1.96 * t["ee"], t["brecha"] + 1.96 * t["ee"]
    t.round(4).to_csv(OUT / "b_brechas_todas_ee.csv", index=False)
    a = t[t["dep"] == E.ATL].sort_values(["actividad", "anio"])
    cols = ["actividad", "anio", "nacional", "observado", "esperado", "brecha", "ee", "ic_inf", "ic_sup", "puesto"]
    a[cols].round(2).to_csv(OUT / "b_tabla_atlantico.csv", index=False)
    print(a[cols].round(1).to_string(index=False))
    print("\nRegla 9.4 (negativa e IC que excluye cero en todos los años de prueba):")
    reg = []
    for act in SEIS:
        q = a[(a["actividad"] == act) & a["anio"].isin(PRUEBA[act])]
        ok = bool((q["ic_sup"] < 0).all()) and len(q) == len(PRUEBA[act])
        reg.append((act, ",".join(map(str, PRUEBA[act])), int((q["ic_sup"] < 0).sum()), len(q),
                    "se confirma" if ok else "no se confirma"))
        print(f"  {act:15s} años {PRUEBA[act]}: IC bajo cero en {int((q['ic_sup'] < 0).sum())} de {len(q)} -> "
              f"{'SE CONFIRMA' if ok else 'no se confirma'}")
    pd.DataFrame(reg, columns=["actividad", "anios_prueba", "anios_ic_bajo_cero", "anios", "resultado"]).to_csv(
        OUT / "b_regla.csv", index=False)
    print("\nFiabilidad de las brechas departamentales (33 departamentos):")
    fil = []
    for act, g in t.groupby("actividad"):
        anios = sorted(g["anio"].unique())
        w = g.pivot(index="dep", columns="anio", values="brecha")
        for y1, y2 in combinations(anios, 2):
            rho = w[y1].rank().corr(w[y2].rank())
            fil.append((act, y1, y2, rho, np.nan, np.nan))
        for y in anios:
            q = g[g["anio"] == y]
            tau2 = max(0.0, q["brecha"].var() - (q["ee"] ** 2).mean())
            fil.append((act, y, y, np.nan, tau2, tau2 / (tau2 + (q["ee"] ** 2).mean())))
    f = pd.DataFrame(fil, columns=["actividad", "anio1", "anio2", "spearman", "tau2", "fiabilidad"])
    f.round(3).to_csv(OUT / "b_fiabilidad.csv", index=False)
    cons = f[f["anio2"] == f["anio1"] + 1].groupby("actividad")["spearman"].agg(["mean", "min", "max"])
    todos = f[f["anio2"] != f["anio1"]].groupby("actividad")["spearman"].mean().rename("media_todos_pares")
    fia = f[f["anio2"] == f["anio1"]].groupby("actividad")["fiabilidad"].mean().rename("fiabilidad_media")
    print(cons.join(todos).join(fia).round(2).to_string())
    # Puesto del Atlántico entre años
    print("\nPuesto del Atlántico por año:")
    print(a.pivot(index="actividad", columns="anio", values="puesto").to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    resumen() if sys.argv[1] == "resumen" else estimar([int(x) for x in sys.argv[1:]])
