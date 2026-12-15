"""Paso de validación: reproduce cifras publicadas por el DANE (anexos de 24 ciudades) con los microdatos.

Uso: python -I src/emicron/validar.py data/raw/emicron results/emicron
Escribe results/emicron/validacion_completa.csv (todas las ciudades, indicadores y años) y
results/emicron/validacion.csv (24 ciudades y Barranquilla A. M.), y results/emicron/factor_diseno.csv.
"""
import sys
import unicodedata
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BAQ, CIUDAD, construir, media_ee  # noqa: E402

ANEXO = {2025: "anex-EMICRON-24Ciudades-2025.xlsx", 2024: "anex-Ciudades-EMICRON-2024.xlsx",
         2023: "anex-EMICRON-24Ciudades-2023.xlsx", 2022: "Anexo_24_ciudades_2022-actualizado-abr2023.xlsx"}
# indicador: (hoja, comienzo de la etiqueta de fila, función que da (y, dominio) sobre la base)
INDICADORES = {
    "patron": ("A1.10_24C", "patr", lambda d: (d["patron"], None)),
    "mujer": ("A1.12_24C", "mujer", lambda d: (d["sexo"] == 2, None)),
    "comercio": ("B.1_24C", "comercio", lambda d: (d["grupos4"] == 3, None)),
    "vivienda": ("D.1_24C", "en la vivienda", lambda d: (d["sitio"] == 1, None)),
    "una_persona": ("E.2_24C", "1 persona", lambda d: (d["personas"] == 1, None)),
    "web": ("G.7_24C", "si", lambda d: (d["web"], None)),
    "redes": ("G.8_24C", "si", lambda d: (d["redes"], None)),
    "internet": ("G.9_24C", "si", lambda d: (d["internet"], None)),
    "venta_linea_si_internet": ("G.14_24C", "vender", lambda d: (d["venta_linea"], d["internet"] == 1)),
    "compra_linea_si_internet": ("G.14_24C", "comprar", lambda d: (d["compra_linea"], d["internet"] == 1)),
}


def norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower().strip()
    return " ".join(s.split())


CODIGO = {norm(v).split()[0]: k for k, v in CIUDAD.items()}


def bloque(ws, etiqueta: str, porcentaje: bool):
    """Fila de la tabla de porcentaje (o de cantidad) cuya etiqueta empieza por `etiqueta`.
    Devuelve {código de ciudad (0 = 24 ciudades): (estimación, semiamplitud del IC 95 %)}."""
    filas = list(ws.iter_rows(values_only=True))
    cab = [i for i, r in enumerate(filas) if len(r) > 1 and r[0] is None and r[1] == "Total"]
    assert len(cab) == 2, cab
    h = cab[1] if porcentaje else cab[0]
    titulo = " ".join(norm(filas[k][0]) for k in range(h - 5, h) if filas[k][0])
    assert ("distribuc" in titulo or "porcentaje" in titulo) == porcentaje, titulo
    k = h + 1
    while k < len(filas) and filas[k][0] is not None:
        if norm(filas[k][0]).startswith(etiqueta):
            break
        k += 1
    else:
        raise KeyError(etiqueta)
    fila, out = filas[k], {}
    for j in range(1, len(filas[h]), 5):
        nombre = filas[h][j]
        if not nombre:
            continue
        c = 0 if norm(nombre) == "total" else CODIGO[norm(nombre).split()[0]]
        out[c] = (float(fila[j]), float(fila[j + 3]))
    assert len(out) == 25, len(out)
    return out


def main(raiz, salida):
    raiz, salida = Path(raiz), Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    filas = []
    for anio, f in ANEXO.items():
        d = construir(raiz, anio)
        wb = openpyxl.load_workbook(raiz / "publicado" / f, read_only=True, data_only=True)
        # número de micronegocios (cuadro G.9, fila Total, tabla de cantidad)
        pub = bloque(wb["G.9_24C"], "total", porcentaje=False)
        for c in [0] + sorted(CIUDAD):
            e = d if c == 0 else d[d["area"] == c]
            filas.append([anio, "n_micronegocios", c, pub[c][0], pub[c][1] / 1.96, e["w"].sum(), np.nan])
        for ind, (hoja, etq, fn) in INDICADORES.items():
            pub = bloque(wb[hoja], etq, porcentaje=True)
            for c in [0] + sorted(CIUDAD):
                e = d if c == 0 else d[d["area"] == c]
                y, dom = fn(e)
                if dom is not None:
                    e, y = e[dom.to_numpy()], y[dom.to_numpy()]
                m, ee = media_ee(np.asarray(y, float), e["w"], e["conglomerado"],
                                 e["area"] if c == 0 else None)
                filas.append([anio, ind, c, pub[c][0], pub[c][1] / 1.96, 100 * m, 100 * ee])
    t = pd.DataFrame(filas, columns=["anio", "indicador", "area", "publicado", "ee_publicado", "propio", "ee_propio"])
    t["ciudad"] = t["area"].map({0: "24 ciudades", **CIUDAD})
    t["diferencia"] = t["propio"] - t["publicado"]
    t["razon_ee"] = t["ee_publicado"] / t["ee_propio"]
    t.to_csv(salida / "validacion_completa.csv", index=False, float_format="%.4f")
    sel = t[t["area"].isin([0, BAQ])]
    sel.to_csv(salida / "validacion.csv", index=False, float_format="%.4f")
    # factor de diseño por año: mediana, en las 24 ciudades, de error publicado / error propio (proporciones)
    p = t[(t["area"] != 0) & (t["indicador"] != "n_micronegocios")]
    fd = p.groupby("anio")["razon_ee"].agg(["median", "mean", "min", "max", "count"]).reset_index()
    fd.to_csv(salida / "factor_diseno.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220)
    print(t.groupby(["anio", "indicador"])["diferencia"].agg(lambda s: s.abs().max()).unstack(0).round(4))
    print(fd)
    print(sel.round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
