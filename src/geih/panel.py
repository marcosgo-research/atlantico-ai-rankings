"""Panel ocupación x ciudad x trimestre (y x mes) a partir de ocupados_persona.parquet.

Uso: python -I src/geih/panel.py <ocupados_persona.parquet> <carpeta_salida>

Escribe panel_ocupacion_ciudad_trimestre.parquet y panel_ocupacion_ciudad_mes.parquet.
Una fila por (periodo, área, oficio_c8) con al menos un ocupado en la muestra.
Solo dominios AREA de ciudad (los 24 de 2021-2022 y los 32 desde 2023; la columna
en_23_ciudades marca los 23 del diseño).

Ponderación (Guía de uso de bases anonimizadas GEIH, DANE 2026, §4.3.4): FEX_C18 es
mensual; para trimestres se divide entre 3. Así "empleo" es el promedio de ocupados
del trimestre.

La exposición a la IA NO se une aquí, a propósito: el panel queda ciego. El cruce está
en cruce_ciuo_exposicion.csv y solo se une en análisis con reglas fijadas antes.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def resumir(d: pd.DataFrame, divisor: pd.Series, clave: str) -> pd.DataFrame:
    """divisor: número de meses del periodo presentes en los datos (3 en un trimestre completo)."""
    d = d.assign(w=d["fex_c18"] / d[clave].map(divisor))
    h = d["horas_normales"].where(d["horas_normales"] > 0)
    y = d["ingreso_laboral"].where(d["ingreso_laboral"] > 0)
    f = d["formal_pension"].astype("float")
    d = d.assign(
        wh=d["w"].where(h.notna(), 0.0), whx=(d["w"] * h).fillna(0.0),
        wy=d["w"].where(y.notna(), 0.0), wyx=(d["w"] * y).fillna(0.0),
        wly=(d["w"] * np.log(y)).fillna(0.0),
        wf=d["w"].where(f.notna(), 0.0), wfx=(d["w"] * f).fillna(0.0),
        hv=h.notna().astype(int), yv=y.notna().astype(int))
    g = d.groupby([clave, "area", "oficio_c8"], dropna=False)
    out = g.agg(
        ciudad=("ciudad", "first"), en_23_ciudades=("en_23_ciudades", "first"),
        n=("w", "size"), n_hogares=("id_hogar", "nunique"),
        empleo=("w", "sum"),
        n_horas=("hv", "sum"), peso_horas=("wh", "sum"), suma_horas=("whx", "sum"),
        n_ingreso=("yv", "sum"), peso_ingreso=("wy", "sum"), suma_ingreso=("wyx", "sum"),
        suma_log_ingreso=("wly", "sum"), peso_formal=("wf", "sum"), suma_formal=("wfx", "sum"),
    ).reset_index()
    out["horas_media"] = out["suma_horas"] / out["peso_horas"].replace(0, np.nan)
    out["ingreso_media"] = out["suma_ingreso"] / out["peso_ingreso"].replace(0, np.nan)
    out["log_ingreso_media"] = out["suma_log_ingreso"] / out["peso_ingreso"].replace(0, np.nan)
    out["formal_pension_tasa"] = out["suma_formal"] / out["peso_formal"].replace(0, np.nan)
    return out


def main(entrada: Path, salida: Path) -> None:
    p = pd.read_parquet(entrada)
    p = p[p["area"].notna()]
    n_meses = p.groupby("trimestre")["periodo"].nunique()
    tri = resumir(p, n_meses, "trimestre")
    tri["meses_en_trimestre"] = tri["trimestre"].map(n_meses)
    tri.to_parquet(salida / "panel_ocupacion_ciudad_trimestre.parquet", index=False)
    mes = resumir(p, pd.Series(1, index=p["periodo"].unique()), "periodo")
    mes.to_parquet(salida / "panel_ocupacion_ciudad_mes.parquet", index=False)
    print(f"trimestral: {len(tri)} filas, {tri['trimestre'].nunique()} trimestres; "
          f"mensual: {len(mes)} filas, {mes['periodo'].nunique()} meses")
    incompletos = n_meses[n_meses < 3]
    if len(incompletos):
        print("trimestres incompletos (el factor se divide entre los meses presentes):", dict(incompletos))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
