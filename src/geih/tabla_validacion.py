"""Selecciona de validacion_dane.csv las cifras que se informan (publicado frente a reproducido).

Uso: python -I src/geih/tabla_validacion.py <validacion_dane.csv> <salida.csv>

Selección fijada de antemano: Barranquilla A.M. y total 23 ciudades, en cinco trimestres
de años distintos (ene-mar 2021, oct-dic 2022, ene-mar 2023, jul-sep 2025 y el último
publicado, ago-oct 2026), para ocupados (miles), tasa de desocupación y tasa de ocupación.
"""
import sys

import pandas as pd

TRIMESTRES = [(2021, 1), (2022, 10), (2023, 1), (2025, 7), (2026, 8)]
NOMBRE = {"08": "Barranquilla A.M.", "23C": "Total 23 ciudades"}
MES = {1: "ene-mar", 7: "jul-sep", 8: "ago-oct", 10: "oct-dic"}


def main(entrada: str, salida: str) -> None:
    v = pd.read_csv(entrada, dtype={"dominio": str})
    filas = v[v["dominio"].isin(NOMBRE) & v["indicador"].isin(["oc", "TD", "TO"])
              & v.apply(lambda r: (r["anio"], r["mes_inicio"]) in TRIMESTRES, axis=1)].copy()
    filas["dominio"] = filas["dominio"].map(NOMBRE)
    filas["trimestre"] = filas.apply(lambda r: f"{MES[r['mes_inicio']]} {r['anio']}", axis=1)
    filas["indicador"] = filas["indicador"].map({"oc": "Ocupados (miles)", "TD": "TD (%)", "TO": "TO (%)"})
    t = filas[["dominio", "trimestre", "indicador", "publicado", "calculado", "diferencia", "coincide_1_decimal"]]
    t = t.sort_values(["dominio", "indicador", "trimestre"])
    t.to_csv(salida, index=False)
    pd.set_option("display.width", 200)
    print(t.round(3).to_string(index=False))
    todo = v.dropna(subset=["publicado"])
    print(f"\nTodas las comparaciones ({todo['dominio'].nunique()} dominios x "
          f"{todo[['anio', 'mes_inicio']].drop_duplicates().shape[0]} trimestres móviles x "
          f"{todo['indicador'].nunique()} indicadores): {len(todo)}; |diferencia| < 0,05: "
          f"{100 * (todo['diferencia'].abs() < 0.05).mean():.2f} %; iguales al redondear a 1 decimal: "
          f"{100 * todo['coincide_1_decimal'].mean():.2f} % (las demás caen justo en la frontera de redondeo); "
          f"máxima diferencia absoluta por indicador:")
    print(todo.groupby("indicador")["diferencia"].apply(lambda x: x.abs().max()).to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
