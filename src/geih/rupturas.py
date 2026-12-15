"""Busca rupturas en la serie SIN mirar desenlaces por grupo de exposición.

Uso: python -I src/geih/rupturas.py <ocupados_persona.parquet> <cruce_ciuo_exposicion.csv> <salida.csv>

Por mes, solo para las 23 ciudades, calcula indicadores neutros respecto de la exposición:
tamaño de muestra, faltantes de ingreso y horas, número de códigos de ocupación distintos,
porcentaje de códigos sin puntuación OIT, uso de los códigos que la CIUO-08 A.C. parte
(si aparecen códigos "padre" que deberían haberse desagregado), y la proporción de
trabajadores familiares sin remuneración (P6430 = 6), afectada por la pregunta de
remuneración que el DANE añadió en octubre de 2022. Ninguna cifra se cruza con el
grupo de exposición.
"""
import sys
from pathlib import Path

import pandas as pd

PADRES = ["7313", "7317", "7318", "7319", "8322", "9623"]


def main(parquet: Path, cruce_csv: Path, salida: Path) -> None:
    p = pd.read_parquet(parquet, columns=["periodo", "en_23_ciudades", "area", "oficio_c8", "fex_c18",
                                          "posicion", "ingreso_laboral", "horas_normales"])
    p = p[p["en_23_ciudades"]]
    cruce = pd.read_csv(cruce_csv, dtype={"oficio_c8": str})
    sin_dato = set(cruce.loc[cruce["metodo"] == "sin_dato", "oficio_c8"])
    g = p.groupby("periodo")
    w = p["fex_c18"]
    out = pd.DataFrame({
        "n_ocupados_23c": g.size(),
        "n_ocupados_baq": p[p["area"] == "08"].groupby("periodo").size(),
        "pct_ingreso_faltante": 100 * g["ingreso_laboral"].apply(lambda s: s.isna().mean()),
        "pct_ingreso_cero": 100 * g["ingreso_laboral"].apply(lambda s: (s == 0).mean()),
        "pct_horas_faltantes": 100 * g["horas_normales"].apply(lambda s: s.isna().mean()),
        "codigos_distintos": g["oficio_c8"].nunique(),
        "pct_sin_codigo_o_sin_dato": 100 * g["oficio_c8"].apply(lambda s: (s.isna() | s.isin(sin_dato)).mean()),
        "usa_codigos_padre_ac": g["oficio_c8"].apply(lambda s: int(s.isin(PADRES).sum())),
        "pct_pond_familiar_sin_remuneracion": 100 * (w * (p["posicion"] == 6)).groupby(p["periodo"]).sum()
        / w.groupby(p["periodo"]).sum(),
    })
    out.to_csv(salida)
    pd.set_option("display.width", 200)
    print(out.round(2).to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
