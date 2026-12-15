"""Exploratorio, no causal (docs/datos_emicron.md, sección 5): ¿reportan más ventas los micronegocios que
venden en línea o están en redes sociales que otros parecidos, y es esa diferencia en Barranquilla A. M.
como en las demás ciudades?

Uso: python -I src/emicron/ventas_exploratorio.py data/raw/emicron results/emicron
Escribe results/emicron/ventas_exploratorio.csv (coeficiente por ciudad) y ventas_exploratorio_resumen.csv.
Mínimos cuadrados ponderados de log(ventas del mes anterior) en cada ciudad, solo ventas > 0, con rama,
tamaño, sexo, tramo de edad, sitio y antigüedad. Error por conglomerado (segmento en 2025).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BAQ, CIUDAD, construir  # noqa: E402


def mco_cl(x, y, w, g):
    """MCO ponderado con error robusto por conglomerado (CR1)."""
    xw = x * w[:, None]
    a = np.linalg.pinv(xw.T @ x)
    b = a @ (xw.T @ y)
    u = y - x @ b
    s = pd.DataFrame(xw * u[:, None]).groupby(np.asarray(g)).sum().to_numpy()
    n, k, m = len(y), x.shape[1], s.shape[0]
    v = a @ (s.T @ s) @ a * (m / (m - 1)) * ((n - 1) / (n - k))
    return b, np.sqrt(np.diag(v))


def controles(d):
    cat = pd.DataFrame({"rama": d["rama"], "tamano": d["tamano"], "sexo": d["sexo"], "edad": d["tramo_edad"],
                        "sitio": d["sitio"], "antig": d["antiguedad"]}).astype(str)
    return pd.get_dummies(cat, drop_first=True).to_numpy(float)


def main(raiz, salida):
    raiz, salida = Path(raiz), Path(salida)
    filas = []
    for anio in (2025, 2024):
        d = construir(raiz, anio)
        d = d[d["ventas"] > 0].reset_index(drop=True)
        ly = np.log(d["ventas"].to_numpy(float))
        xc = controles(d)
        for var in ("venta_linea", "redes"):
            for c in sorted(CIUDAD):
                e = (d["area"] == c).to_numpy()
                x = np.column_stack([np.ones(e.sum()), d.loc[e, var].to_numpy(float), xc[e]])
                keep = np.r_[True, True, x[:, 2:].std(axis=0) > 0]  # quita categorías vacías en la ciudad
                x = x[:, keep]
                b, ee = mco_cl(x, ly[e], d.loc[e, "w"].to_numpy(float), d.loc[e, "conglomerado"].to_numpy())
                # diferencia bruta (sin controles), para comparar
                b0, ee0 = mco_cl(x[:, :2], ly[e], d.loc[e, "w"].to_numpy(float), d.loc[e, "conglomerado"].to_numpy())
                filas.append([anio, var, c, CIUDAD[c], int(e.sum()), int(d.loc[e, var].sum()),
                              b0[1], ee0[1], b[1], ee[1]])
    t = pd.DataFrame(filas, columns=["anio", "variable", "area", "ciudad", "n", "n_si", "bruta", "ee_bruta",
                                     "ajustada", "ee_ajustada"])
    t.to_csv(salida / "ventas_exploratorio.csv", index=False, float_format="%.4f")
    res = []
    for (anio, var), g in t.groupby(["anio", "variable"]):
        b, o = g[g["area"] == BAQ].iloc[0], g[g["area"] != BAQ]
        for col in ("bruta", "ajustada"):
            vo = o[col].var(ddof=1)
            tau2 = max(0.0, vo - (o["ee_" + col] ** 2).mean())
            delta = b[col] - o[col].mean()
            ee = np.sqrt(b["ee_" + col] ** 2 + tau2 + vo / len(o))
            res.append(dict(anio=anio, variable=var, medida=col, n_baq=b["n"], n_si_baq=b["n_si"],
                            baq=b[col], ee_baq=b["ee_" + col], media_otras=o[col].mean(),
                            mediana_otras=o[col].median(), tau=np.sqrt(tau2), delta=delta, delta_inf=delta - 1.96 * ee,
                            delta_sup=delta + 1.96 * ee,
                            puesto=int((g[col] > b[col]).sum() + 1),
                            ciudades_positivas=int((g[col] > 0).sum())))
    r = pd.DataFrame(res)
    r.to_csv(salida / "ventas_exploratorio_resumen.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220)
    print(r.round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
