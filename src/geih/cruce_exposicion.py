"""Cruce CIUO-08 A.C. (OFICIO_C8 de la GEIH) -> CIUO-08 (ISCO-08) -> exposición OIT 2025.

Uso: python -I src/geih/cruce_exposicion.py <exposicion_oit_isco08.csv> <ocupados_persona.parquet> <carpeta_salida>

Escribe:
- cruce_ciuo_exposicion.csv: una fila por código OFICIO_C8 observado, con el código
  ISCO-08 usado, el método de cruce, la puntuación OIT y los grupos de exposición.
- tasa_cruce.csv: porcentaje de ocupados (sin ponderar y ponderado) según método de
  cruce. Es cobertura del cruce, no un resultado: no se mira ningún desenlace.

Métodos, en orden:
1. directo: el código CIUO-08 A.C. existe tal cual en la tabla A1 de la OIT.
2. desagregacion_ac: código creado por la adaptación colombiana al partir un grupo
   primario de la CIUO-08; se le asigna el grupo de origen. Fuente: DANE (2015),
   CIUO-08 A.C., estructura: "7313 Se desagrega en 7361, 7362 y 7363 por adaptación",
   y así 7317, 7318, 7319, 8322 y 9623 (ver DESAGREGA).
3. imputado_subgrupo: código sin puntuación propia cuyo subgrupo de 3 dígitos sí tiene
   grupos puntuados: (a) grupos de la CIUO-08 que la OIT no puntuó (los "no clasificados
   en otros grupos" 1439, 3139, 3435, 5249, 7319, 8189) y (b) códigos que aparecen en la
   GEIH pero no están ni en la CIUO-08 ni en el documento de la CIUO-08 A.C. (p. ej. 4111,
   5130, 9511, 2313). Recibe la media simple de la media y de la DE de los grupos
   puntuados del mismo subgrupo; el gradiente se recalcula con la regla de la tabla 5.
   Cuando el subgrupo tiene un solo grupo (411 -> 4110, 951 -> 9510) es su puntuación.
4. sin_dato: sin puntuación (Fuerzas Militares 0110/0210/0310, que la OIT no puntúa, o
   códigos fuera de la clasificación).

Grupos fijados antes de mirar ningún desenlace:
- grupo_a: alta = gradientes 1 a 4 ("Exposed" en la OIT); baja = "Not Exposed";
  media = "Minimal Exposure".
- grupo_b: alta = gradientes 3 y 4; baja = "Not Exposed"; media = el resto.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DESAGREGA = {"7313": ["7361", "7362", "7363"], "7317": ["7341", "7342", "7351", "7352"],
             "7318": ["7331", "7332", "7333", "7370"], "7319": ["7391", "7392", "7393", "7399"],
             "8322": ["8323", "8324"], "9623": ["9625", "9626"]}
AC_A_ISCO = {hijo: padre for padre, hijos in DESAGREGA.items() for hijo in hijos}
ORDEN = {"Not Exposed": 0, "Minimal Exposure": 1, "Gradient 1": 2, "Gradient 2": 3, "Gradient 3": 4, "Gradient 4": 5}
CORTE_PRE = "2022-11"  # primer mes del periodo posterior


def gradiente(mu: float, sd: float) -> str:
    """Regla de la tabla 5 de Gmyrek et al. (2025)."""
    if mu >= 0.6 and mu - sd >= 0.5:
        return "Gradient 4"
    if 0.5 <= mu < 0.6 and mu + sd >= 0.5:
        return "Gradient 3"
    if 0.4 <= mu < 0.5 and mu + sd >= 0.5:
        return "Gradient 2"
    if mu < 0.4 and mu + sd >= 0.5:
        return "Gradient 1"
    if mu < 0.5 and mu + sd > 0.4:
        return "Minimal Exposure"
    return "Not Exposed"


def grupos(g: str | float) -> tuple[str, str]:
    if not isinstance(g, str):
        return "sin_dato", "sin_dato"
    a = "alta" if g.startswith("Gradient") else ("baja" if g == "Not Exposed" else "media")
    b = "alta" if g in ("Gradient 3", "Gradient 4") else ("baja" if g == "Not Exposed" else "media")
    return a, b


def main(oit_csv: Path, parquet: Path, salida: Path) -> None:
    oit = pd.read_csv(oit_csv, dtype={"isco08": str}).set_index("isco08")
    regla = oit.apply(lambda r: gradiente(r["media"], r["de"]), axis=1)
    coinciden = (regla == oit["gradiente"]).mean()
    print(f"la regla de la tabla 5 reproduce el gradiente publicado en {100 * coinciden:.1f} % "
          f"de las {len(oit)} ocupaciones (las puntuaciones publicadas están redondeadas a 2 decimales)")

    p = pd.read_parquet(parquet, columns=["periodo", "area", "oficio_c8", "fex_c18"])
    codigos = sorted(p["oficio_c8"].dropna().unique())
    filas = []
    for c in codigos:
        isco = AC_A_ISCO.get(c, c)
        metodo = "desagregacion_ac" if c in AC_A_ISCO else "directo"
        if isco in oit.index:
            r = oit.loc[isco]
            mu, sd, g, nom = r["media"], r["de"], r["gradiente"], r["ocupacion_en"]
        else:
            hermanos = oit[oit.index.str[:3] == isco[:3]]
            if len(hermanos) and isco[0] != "0":
                metodo, mu, sd = "imputado_subgrupo", hermanos["media"].mean(), hermanos["de"].mean()
                g, nom = gradiente(mu, sd), f"(media de {len(hermanos)} grupos de {isco[:3]})"
            else:
                metodo, mu, sd, g, nom = "sin_dato", np.nan, np.nan, np.nan, ""
        ga, gb = grupos(g)
        filas.append({"oficio_c8": c, "isco08": isco, "metodo": metodo, "media": mu, "de": sd,
                      "gradiente": g, "gradiente_ord": ORDEN.get(g, np.nan), "grupo_a": ga, "grupo_b": gb,
                      "ocupacion_en": nom})
    cruce = pd.DataFrame(filas)
    cruce.to_csv(salida / "cruce_ciuo_exposicion.csv", index=False)
    print(cruce["metodo"].value_counts().to_string())
    print("códigos sin dato:", cruce.loc[cruce["metodo"] == "sin_dato", "oficio_c8"].tolist())

    p = p.merge(cruce[["oficio_c8", "metodo"]], on="oficio_c8", how="left")
    p["metodo"] = p["metodo"].fillna("sin_codigo")
    tablas = []
    for nombre, filtro in {
        "todo_pre (2021-01 a 2022-10), nacional": p["periodo"] < CORTE_PRE,
        "todo_pre, 23 ciudades": (p["periodo"] < CORTE_PRE) & p["area"].notna(),
        "todo_pre, Barranquilla A.M.": (p["periodo"] < CORTE_PRE) & (p["area"] == "08"),
        "todos los meses, nacional": pd.Series(True, index=p.index),
        "todos los meses, Barranquilla A.M.": p["area"] == "08",
    }.items():
        d = p[filtro]
        t = pd.DataFrame({"pct_sin_ponderar": 100 * d["metodo"].value_counts(normalize=True),
                          "pct_ponderado": 100 * d.groupby("metodo")["fex_c18"].sum() / d["fex_c18"].sum()})
        t["muestra"] = nombre
        t["n"] = len(d)
        tablas.append(t.reset_index(names="metodo"))
    tasa = pd.concat(tablas, ignore_index=True)
    tasa.to_csv(salida / "tasa_cruce.csv", index=False)
    print(tasa.round(3).to_string(index=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
