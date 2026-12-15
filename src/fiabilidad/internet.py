"""Prueba 4d, complemento (exploratorio, no prerregistrado como regla): ¿el componente anual común a las actividades
de un departamento-año es un cambio en el uso de internet?

Brecha de "usa internet" (15-64, mismo modelo y error) en cada ECV 2021-2025; correlación de su componente anual
con el de cada actividad, y correlación media entre actividades antes y después de quitar el de internet.
Las correlaciones son en bruto (sin descontar la covarianza muestral entre "internet" y cada actividad).
Uso: python -I src/fiabilidad/internet.py  ->  results/fiabilidad/internet_brechas.csv, internet_firma.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analisis as A  # noqa: E402
import ecv_items as V  # noqa: E402

OUT = V.OUT


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    f = OUT / "internet_brechas.csv"
    if f.exists():
        ti = pd.read_csv(f)
    else:
        partes = []
        for y in A.ANIOS:
            e = V.cargar(y)
            t, _ = V.brechas(e, ["internet"], etiqueta=f"{y} ")
            partes.append(t.assign(anio=y))
        ti = pd.concat(partes)
        ti.round(5).to_csv(f, index=False)
    t, _ = A.cargar()
    ti = ti.assign(ee=ti["ee_diseno"])
    t = pd.concat([t, ti[t.columns.intersection(ti.columns)]], ignore_index=True)
    R = {}
    for it in A.PRINC + ["internet"]:
        G, S, _ = A.matrices(t, it)
        if it == "internet":
            S = np.where(np.isnan(S), np.nanmedian(S), S)
        Gc = G - G.mean(0)
        R[it] = (Gc - Gc.mean(1)[:, None]).ravel()
    filas = [dict(item=it, corr_con_internet=np.corrcoef(R[it], R["internet"])[0, 1]) for it in A.PRINC]
    def media_corr(Rs):
        its = list(Rs)
        return np.mean([np.corrcoef(Rs[a], Rs[b])[0, 1] for i, a in enumerate(its) for b in its[i + 1:]])
    bruto = media_corr({k: R[k] for k in A.PRINC})
    resid = {}
    for k in A.PRINC:
        X = np.column_stack([np.ones_like(R["internet"]), R["internet"]])
        resid[k] = R[k] - X @ np.linalg.lstsq(X, R[k], rcond=None)[0]
    parcial = media_corr(resid)
    filas.append(dict(item="media entre las 9 (bruta)", corr_con_internet=bruto))
    filas.append(dict(item="media entre las 9 (sin el componente de internet)", corr_con_internet=parcial))
    out = pd.DataFrame(filas)
    out.round(4).to_csv(OUT / "internet_firma.csv", index=False)
    print(out.round(3).to_string(index=False))
    g, s, deps = A.matrices(t, "internet")
    print("Atlántico, brecha de uso de internet por año:", dict(zip(A.ANIOS, np.round(g[deps == 8][0], 2))))


if __name__ == "__main__":
    main()
