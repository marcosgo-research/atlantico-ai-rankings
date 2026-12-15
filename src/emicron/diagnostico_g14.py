"""Diagnóstico añadido después de ver el resultado principal (no estaba en la especificación): ¿está
Barranquilla A. M. por debajo en todos los usos de internet de la pregunta G14, o solo en los comerciales?
Si estuviera abajo en todo, incluido lo casi universal (WhatsApp, banca), cabría sospechar de cómo se aplicó
la pregunta en la ciudad más que de los negocios.

Uso: python -I src/emicron/diagnostico_g14.py data/raw/emicron results/emicron
Escribe results/emicron/diagnostico_g14.csv: por año y uso, proporción entre negocios con internet en
Barranquilla y en las 24 ciudades, y puesto de Barranquilla (1 = la más alta) entre las 24.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BAQ, CLAVES  # noqa: E402
from leer import modulo, num  # noqa: E402

USOS = {1: "información de autoridades", 2: "banca electrónica", 3: "trámites con el gobierno", 4: "servicio al cliente",
        5: "entrega digital de productos", 6: "comprar en línea", 7: "vender en línea", 8: "aplicaciones",
        9: "correo electrónico", 10: "buscar bienes y servicios", 11: "llamadas o videoconferencias",
        12: "capacitación", 13: "mensajería (WhatsApp)"}


def main(raiz, salida):
    filas = []
    for anio in (2025, 2024, 2023, 2022):
        t = modulo(raiz, anio, "tic")
        t = t[t["AREA"].str.strip() != ""].copy()
        t["area"] = num(t["AREA"]).astype(int)
        t["w"] = num(t["F_EXP"])
        t = t[num(t["P2524"]) == 1]
        for k, nombre in USOS.items():
            y = (num(t[f"P1006_{k}"]) == 1).astype(float)
            por = (y * t["w"]).groupby(t["area"]).sum() / t["w"].groupby(t["area"]).sum()
            total = np.average(y, weights=t["w"])
            filas.append([anio, k, nombre, 100 * por[BAQ], 100 * total, 100 * por.median(),
                          int((por > por[BAQ]).sum() + 1), len(por)])
        # campos G14 en blanco entre quienes tienen internet (no debería haber)
        assert all(t[f"P1006_{k}"].str.strip().ne("").all() for k in USOS), anio
    r = pd.DataFrame(filas, columns=["anio", "item", "uso", "barranquilla", "24_ciudades", "mediana_ciudades",
                                     "puesto_baq", "n_ciudades"])
    r.to_csv(Path(salida) / "diagnostico_g14.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 200)
    print(r.round(2).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
