"""Compara los totales calculados de los microdatos con las cifras publicadas por el DANE.

Uso: python -I src/geih/validar.py <agregados_area_mes.csv> <anex-GEIH-oct2026.xlsx> <salida.csv>

Fuente publicada: anexo estadístico de la GEIH, hoja "Total 23 ciudades A.M. Trim"
(series de trimestre móvil 2007-2026, valores sin redondear; poblaciones en miles).
https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-oct2026.xlsx

Un trimestre móvil = los tres meses juntos con FEX_C18 / 3, que es igual al promedio
de las tres sumas mensuales. Se comparan todas las ciudades y el total de 23 ciudades,
para todos los trimestres móviles desde enero-marzo de 2021. Solo totales: nada se
desagrega por ocupación.
"""
import sys
from pathlib import Path

import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from procesar import CIUDADES_23  # noqa: E402

MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6, "Jul": 7, "Ago": 8,
         "Sep": 9, "Oct": 10, "Nov": 11, "Dic": 12}
CONCEPTOS = {
    "Tasa Global de Participación (TGP)": "TGP", "Tasa de Ocupación (TO)": "TO",
    "Tasa de Desocupación (TD)": "TD", "Población total": "pob_total",
    "Población en edad de trabajar (PET)": "pet", "Fuerza de trabajo": "ft",
    "Población ocupada": "oc", "Población desocupada": "ds",
}
NOMBRES = {"Bogotá D.C.": "11", "Medellín A.M.": "05", "Cali A.M.": "76", "Barranquilla A.M.": "08",
           "Bucaramanga A.M.": "68", "Manizales A.M.": "17", "Pasto": "52", "Pereira A.M.": "66",
           "Cúcuta A.M.": "54", "Ibagué": "73", "Montería": "23", "Cartagena": "13",
           "Villavicencio": "50", "Tunja": "15", "Florencia": "18", "Popayán": "19", "Valledupar": "20",
           "Quibdó": "27", "Neiva": "41", "Riohacha": "44", "Santa Marta": "47", "Armenia": "63",
           "Sincelejo": "70", "Total 23 ciudades y área metropolitanas": "23C",
           "Total 13 ciudades y áreas metropolitanas": "13C", "Total 10 ciudades": "10C"}
TRECE = ["05", "08", "11", "13", "17", "23", "50", "52", "54", "66", "68", "73", "76"]


def publicado(xlsx: str) -> pd.DataFrame:
    ws = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)["Total 23 ciudades A.M. Trim"]
    filas = list(ws.iter_rows(values_only=True))
    out, bloque, columnas = [], None, None
    for i, r in enumerate(filas):
        c0 = r[0].strip() if isinstance(r[0], str) else r[0]
        siguiente = filas[i + 1][0] if i + 1 < len(filas) else None
        if isinstance(siguiente, str) and siguiente.startswith("Serie trimestral"):
            # cada bloque empieza con su título; los que no se usan cortan el anterior
            bloque, columnas = NOMBRES.get(c0), None
        elif c0 == "Concepto" and bloque:
            anios, anio = [], None
            for v in r[1:]:
                anio = int(v) if isinstance(v, (int, float)) and v else anio
                anios.append(anio)
            etiquetas = filas[i + 1][1:]
            columnas = []
            for a, e in zip(anios, etiquetas):
                if a is None or not isinstance(e, str):
                    columnas.append(None)
                    continue
                m = MESES[e.split("-")[0].strip()[:3]]
                columnas.append((a, m, e.strip()))
        elif bloque and columnas and isinstance(c0, str) and c0 in CONCEPTOS:
            for col, v in zip(columnas, r[1:]):
                if col and isinstance(v, (int, float)):
                    out.append({"dominio": bloque, "anio": col[0], "mes_inicio": col[1], "etiqueta": col[2],
                                "indicador": CONCEPTOS[c0], "publicado": float(v)})
    return pd.DataFrame(out)


def calculado(agregados: str) -> pd.DataFrame:
    a = pd.read_csv(agregados, dtype={"area": str})
    a["t"] = a["anio"] * 12 + a["mes"] - 1
    cols = ["pob_total", "pet", "oc", "ds", "ft_variable"]
    totales = []
    for nombre, areas in (("23C", list(CIUDADES_23)), ("13C", TRECE), ("10C", [c for c in CIUDADES_23 if c not in TRECE])):
        totales.append(a[a["area"].isin(areas)].groupby(["anio", "mes", "t"], as_index=False)[cols].sum()
                       .assign(area=nombre))
    a = pd.concat([a[a["area"].isin(CIUDADES_23)]] + totales, ignore_index=True)
    filas = []
    for area, d in a.groupby("area"):
        d = d.set_index("t").sort_index()
        for t0 in d.index:
            if not all(t in d.index for t in (t0, t0 + 1, t0 + 2)):
                continue
            s = d.loc[[t0, t0 + 1, t0 + 2], ["pob_total", "pet", "oc", "ds", "ft_variable"]].mean()
            ft = s["oc"] + s["ds"]
            base = {"dominio": area, "anio": t0 // 12, "mes_inicio": t0 % 12 + 1}
            vals = {"pob_total": s["pob_total"] / 1e3, "pet": s["pet"] / 1e3, "ft": ft / 1e3, "oc": s["oc"] / 1e3,
                    "ds": s["ds"] / 1e3, "TGP": 100 * ft / s["pet"], "TO": 100 * s["oc"] / s["pet"],
                    "TD": 100 * s["ds"] / ft}
            filas += [{**base, "indicador": k, "calculado": v} for k, v in vals.items()]
    return pd.DataFrame(filas)


def main(agregados: str, xlsx: str, salida: str) -> None:
    pub = publicado(xlsx)
    cal = calculado(agregados)
    m = cal.merge(pub, on=["dominio", "anio", "mes_inicio", "indicador"], how="left")
    m["diferencia"] = m["calculado"] - m["publicado"]
    # "coincide al redondeo": iguales al publicarse con 1 decimal (miles de personas o puntos %)
    m["coincide_1_decimal"] = (m["calculado"].round(1) == m["publicado"].round(1))
    m.to_csv(salida, index=False)
    sin = m["publicado"].isna().sum()
    print(f"{len(m)} comparaciones; {sin} sin cifra publicada")
    r = m.dropna(subset=["publicado"]).groupby("indicador").agg(
        n=("diferencia", "size"), max_abs=("diferencia", lambda x: x.abs().max()),
        pct_coincide=("coincide_1_decimal", "mean"))
    print(r)


if __name__ == "__main__":
    main(*sys.argv[1:4])
