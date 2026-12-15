"""Paso 4 (H4): cambio en las ocupaciones expuestas a IA de Barranquilla A. M. frente a las otras 22 ciudades.

Uso: uv run --locked --with pyarrow python src/huella.py potencia   (solo meses anteriores a nov. 2022)
     uv run --locked --with pyarrow python src/huella.py estimar    (después de fijar la especificación)
Especificación: docs/plan_investigacion.md, sección 8, "especificación de H4".
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

GEIH, OUT = Path("data/processed/geih"), Path("results/huella")
BAQ = "08"
PRE = [f"2021T{k}" for k in (1, 2, 3, 4)] + ["2022T1", "2022T2", "2022T3"]
POST = [f"{a}T{k}" for a in (2023, 2024, 2025) for k in (1, 2, 3, 4)] + ["2026T1", "2026T2", "2026T3"]
COL = ["periodo", "trimestre", "area", "ciudad", "en_23_ciudades", "id_vivienda", "fex_c18", "oficio_c8",
       "horas_normales", "ingreso_laboral", "edad"]


def leer(solo_pre):
    f = [("periodo", "<", "2022-11")] if solo_pre else None
    d = pd.read_parquet(GEIH / "ocupados_persona.parquet", columns=COL, filters=f)
    if solo_pre:
        assert d["periodo"].max() < "2022-11"
    d = d[d["en_23_ciudades"] & d["trimestre"].isin(PRE if solo_pre else PRE + POST)]
    c = pd.read_csv(GEIH / "cruce_ciuo_exposicion.csv", dtype={"oficio_c8": str})
    return d.merge(c[["oficio_c8", "grupo_a", "grupo_b"]], on="oficio_c8", how="left")


def brecha(d, y, grupo):
    """log(alta) - log(baja) y su varianza linealizada con conglomerado = vivienda."""
    w = d["fex_c18"].to_numpy()
    u = np.zeros(len(d))
    g = 0.0
    for s, n in ((1, "alta"), (-1, "baja")):
        e = (d[grupo] == n).to_numpy()
        if y == "empleo":
            t = w[e].sum(); g += s * np.log(t); u[e] += s * w[e] / t
        else:
            v = d[y].to_numpy(float); e = e & (v > 0)
            t = np.average(v[e], weights=w[e]); g += s * np.log(t)
            u[e] += s * w[e] * (v[e] - t) / (w[e].sum() * t)
    return g, float((pd.Series(u).groupby(d["id_vivienda"].to_numpy()).sum() ** 2).sum())


def cambios(d, y, grupo, antes, despues):
    r = []
    for a, g in d.groupby("area"):
        b0, v0 = brecha(g[g["trimestre"].isin(antes)], y, grupo)
        b1, v1 = brecha(g[g["trimestre"].isin(despues)], y, grupo)
        r.append((a, g["ciudad"].iloc[0], b1 - b0, v0 + v1))
    return pd.DataFrame(r, columns=["area", "ciudad", "cambio", "var"])


def contraste(t):
    """Barranquilla menos la media de las otras 22, con la dispersión entre ciudades en el error."""
    b, o = t[t["area"] == BAQ].iloc[0], t[t["area"] != BAQ]
    m = o["cambio"].mean()
    tau2 = max(0.0, o["cambio"].var(ddof=1) - o["var"].mean())
    ee = np.sqrt(b["var"] + tau2 + o["cambio"].var(ddof=1) / len(o))
    # permutación: cada ciudad frente a la media de las demás, en unidades de su propio error
    z = []
    for i in range(len(t)):
        r = t.drop(t.index[i]); vr = r["cambio"].var(ddof=1)
        z.append(abs(t["cambio"].iloc[i] - r["cambio"].mean())
                 / np.sqrt(t["var"].iloc[i] + max(0.0, vr - r["var"].mean()) + vr / len(r)))
    z = np.array(z)
    p = float((z >= z[(t["area"] == BAQ).to_numpy()][0] - 1e-12).mean())
    return dict(barranquilla=b["cambio"], otras=m, efecto=b["cambio"] - m, ee=ee, ee_muestreo=np.sqrt(b["var"]),
                tau=np.sqrt(tau2), ic_inf=b["cambio"] - m - 1.96 * ee, ic_sup=b["cambio"] - m + 1.96 * ee, p_perm=p)


def potencia():
    d, r = leer(True), []
    a, b = PRE[:3], PRE[4:]  # mismos tres trimestres de 2021 y 2022
    for g in ("grupo_a", "grupo_b"):
        for y in ("empleo", "horas_normales"):
            t = cambios(d, y, g, a, b)
            c = contraste(t)
            esc = np.sqrt((1 / len(PRE) + 1 / len(POST)) / (1 / 3 + 1 / 3))
            ee = np.sqrt((c["ee_muestreo"] * esc) ** 2 + c["tau"] ** 2)
            r.append(dict(grupo=g, resultado=y, placebo_efecto=c["efecto"], placebo_ee=c["ee"], placebo_p=c["p_perm"],
                          tau_previo=c["tau"], ee_muestreo_previsto=c["ee_muestreo"] * esc,
                          emd_sin_tau=2.8 * c["ee_muestreo"] * esc, emd=2.8 * ee))
    r = pd.DataFrame(r); r.round(5).to_csv(OUT / "potencia.csv", index=False); print(r.round(4).to_string(index=False))


def estimar():
    d, r, ciudades = leer(False), [], []
    v = {"principal": (PRE, POST)}
    v |= {f"solo {a}": (PRE, [q for q in POST if q.startswith(str(a))]) for a in (2023, 2024, 2025, 2026)}
    v["base 2022"] = (PRE[4:], POST)
    v["placebo 2021-2022"] = (PRE[:3], PRE[4:])
    v["mismos trimestres 1-3"] = ([q for q in PRE if q[-1] != "4"], [q for q in POST if q[-1] != "4"])
    for nom, (a, b) in v.items():
        for g in ("grupo_a", "grupo_b"):
            for y in ("empleo", "horas_normales", "ingreso_laboral"):
                if y == "ingreso_laboral":
                    if "placebo" in nom:
                        continue
                    a1 = ["2022T2", "2022T3"]  # único tramo previo con ingreso comparable
                else:
                    a1 = a
                t = cambios(d, y, g, a1, b)
                r.append(dict(version=nom, grupo=g, resultado=y, **contraste(t)))
                if nom == "principal":
                    ciudades.append(t.assign(grupo=g, resultado=y))
    j = d[d["edad"].between(15, 28)]
    for g in ("grupo_a", "grupo_b"):
        r.append(dict(version="15 a 28 años", grupo=g, resultado="empleo", **contraste(cambios(j, "empleo", g, PRE, POST))))
    r = pd.DataFrame(r); r.round(5).to_csv(OUT / "efectos.csv", index=False)
    c = pd.concat(ciudades); c.round(6).to_csv(OUT / "cambios_por_ciudad.csv", index=False)
    print(r.round(3).to_string(index=False))
    u = pd.read_csv("results/capitales_ia.csv")
    import brecha as br
    u["area"] = u["capital de"].map({n: f"{k:02d}" for k, n in br.NOMBRE.items()})
    rng = np.random.default_rng(8)
    for y in ("empleo", "horas_normales"):
        m = c[(c["grupo"] == "grupo_a") & (c["resultado"] == y)].merge(u[["area", "brecha"]], on="area")
        x, z = m["cambio"].rank().to_numpy(), m["brecha"].rank().to_numpy()
        rho = np.corrcoef(x, z)[0, 1]
        n = [np.corrcoef(x, rng.permutation(z))[0, 1] for _ in range(5000)]
        print(f"uso de IA en la capital y cambio en {y}: n={len(m)}, rho={rho:.2f}, p={np.mean(np.abs(n) >= abs(rho)):.2f}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    {"potencia": potencia, "estimar": estimar}[sys.argv[1]]()
