"""Independent loader for the audit (does not import or copy src/brecha.py).

Variable codes were checked against the printed DANE questionnaire
(Cuestionario-ENTIC-H-2024.pdf), not against the repository:
  p1r1c1 departamento, p2r1c1 municipio, p3r1c1 clase (1 cabecera, 2 centro poblado, 3 rural disperso)
  fex_c  factor de expansion
  uid_encuesta = vivienda (53,343), uuid = hogar (53,570), uuid_1 = persona
  ii1r1c2  estrato para tarifa (I.1)           ii3r1c1  personas en el hogar (II.1)
  ii4r1c1  ingreso mensual del hogar (II.2, 7 tramos)
  iii4r1c1 sexo (III.4)   iii7r1c1 edad (III.5)   iii10r1c1 nivel educativo (III.7, 17 codigos)
  iii13r1c1 autorreconocimiento etnico (III.10)
  iii14r1c1 actividad principal semana pasada (III.11; 1 trabajando, 3 estudiando...)
  iii15r1c1 posicion ocupacional (III.12, solo si III.11 = 1)
  iv5r1c1  frecuencia de uso de internet (IV.4; 5 = no utiliza -> salta a IV.19)
  iv10rKc1 actividades en internet ultimos 12 meses (IV.10), K=30 herramientas de IA
  iv11arKc1 para que uso IA (IV.11A), K=2 tareas academicas, profesionales o laborales basicas
Run with: uv run --no-project --with pandas --with numpy --with statsmodels --with openpyxl
          --with scikit-learn --with scipy python -I src/auditoria/<script>.py
Optional env var AUDIT_CACHE=<file.pkl> caches the parsed subset outside the repository.
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "results" / "auditoria"
ENTIC = RAW / "entic" / "BASE DEFINITIVA ENTIC HOGARES 2024.csv"
ANEXO = RAW / "dane" / "anex-ENTICHogares-2024.xlsx"
ATL = 8

DEP = {5: "Antioquia", 8: "Atlántico", 11: "Bogotá", 13: "Bolívar", 15: "Boyacá", 17: "Caldas",
       18: "Caquetá", 19: "Cauca", 20: "Cesar", 23: "Córdoba", 25: "Cundinamarca", 27: "Chocó",
       41: "Huila", 44: "La Guajira", 47: "Magdalena", 50: "Meta", 52: "Nariño", 54: "Norte de Santander",
       63: "Quindío", 66: "Risaralda", 68: "Santander", 70: "Sucre", 73: "Tolima", 76: "Valle del Cauca",
       81: "Arauca", 85: "Casanare", 86: "Putumayo", 88: "San Andrés", 91: "Amazonas", 94: "Guainía",
       95: "Guaviare", 97: "Vaupés", 99: "Vichada"}

NUM = ["p1r1c1", "p2r1c1", "p3r1c1", "ii1r1c2", "ii3r1c1", "ii4r1c1", "iii4r1c1", "iii7r1c1",
       "iii10r1c1", "iii13r1c1", "iii14r1c1", "iii15r1c1", "iv5r1c1"] + \
      [f"iv10r{k}c1" for k in range(1, 32)] + [f"iv11ar{k}c1" for k in range(1, 5)]


def cargar() -> pd.DataFrame:
    cache = os.environ.get("AUDIT_CACHE")
    if cache and Path(cache).exists():
        return pd.read_pickle(cache)
    with ENTIC.open(encoding="latin-1") as fh:
        cab = fh.readline().rstrip("\n\r").split(";")
    nombres = {c.replace("ï»¿", "").strip().lower(): c for c in cab}
    usar = NUM + ["fex_c", "uid_encuesta", "uuid"]
    raw = pd.read_csv(ENTIC, sep=";", encoding="latin-1", dtype=str, usecols=[nombres[c] for c in usar])
    raw.columns = [c.replace("ï»¿", "").strip().lower() for c in raw.columns]
    d = pd.DataFrame({c: pd.to_numeric(raw[c], errors="coerce") for c in NUM})
    d["w"] = raw["fex_c"].str.replace(",", ".", regex=False).astype(float)
    # anonymous survey keys, recoded to integers so no identifier leaves this function
    d["viv"] = pd.factorize(raw["uid_encuesta"])[0]
    d["hog"] = pd.factorize(raw["uuid"])[0]
    d = d.rename(columns={"p1r1c1": "dep", "p2r1c1": "mun", "p3r1c1": "clase", "ii1r1c2": "estrato",
                          "ii3r1c1": "tam_hogar", "ii4r1c1": "ingreso", "iii4r1c1": "sexo",
                          "iii7r1c1": "edad", "iii10r1c1": "educ", "iii13r1c1": "etnia",
                          "iii14r1c1": "activ", "iii15r1c1": "posic", "iv5r1c1": "frec_int"})
    d["usa_internet"] = d["frec_int"].between(1, 4).astype(int)
    d["ia"] = (d["iv10r30c1"] == 1).astype(float)          # non-users of internet -> 0
    d["ia_trab"] = ((d["iv10r30c1"] == 1) & (d["iv11ar2c1"] == 1)).astype(float)
    d["munk"] = d["dep"] * 1000 + d["mun"] % 1000 if d["mun"].max() < 1000 else d["mun"]
    if cache:
        d.to_pickle(cache)
    return d


def media(v, w):
    return float(np.sum(w * v) / np.sum(w))


def ee_lin(v, w, cl, estr=None):
    """Linearised SE of a weighted mean (ratio estimator), with-replacement clusters, optional strata."""
    v, w, cl = np.asarray(v, float), np.asarray(w, float), np.asarray(cl)
    m = media(v, w)
    z = w * (v - m) / w.sum()
    if estr is None:
        estr = np.zeros(len(v), int)
    tot = pd.DataFrame({"z": z, "c": cl, "h": np.asarray(estr)}).groupby(["h", "c"])["z"].sum().reset_index()
    var = 0.0
    for _, g in tot.groupby("h"):
        n = len(g)
        if n > 1:
            var += n / (n - 1) * np.sum((g["z"] - g["z"].mean()) ** 2)
    return float(np.sqrt(var))
