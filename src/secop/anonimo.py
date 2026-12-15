"""Los números de contrato no se publican junto a notas sobre el trabajo de una persona: se guarda una clave derivada.

clave(id) la calcula; restituir(tabla) recupera los números a partir de las descargas locales (data/raw/secop).
"""
import hashlib
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[2] / "data/raw/secop"


def clave(s):
    return "k" + hashlib.sha256(str(s).encode()).hexdigest()[:14]


def restituir(t, col="id_contrato"):
    ids = set()
    for f in RAW.glob("aciertos*.csv"):
        ids |= set(pd.read_csv(f, dtype=str, usecols=["id_contrato"])["id_contrato"].dropna())
    inv = {clave(i): i for i in ids}
    t = t.copy(); t[col] = t[col].map(lambda v: inv.get(v, v))
    return t


def ocultar(t, col="id_contrato"):
    t = t.copy(); t[col] = t[col].map(lambda v: v if str(v).startswith("k") else clave(v))
    return t
