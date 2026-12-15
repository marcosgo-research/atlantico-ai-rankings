"""Lectura de los módulos de EMICRON desde los zip del DANE, sin descomprimir en disco.

Lo usan los demás scripts de src/emicron. Cada módulo se devuelve como DataFrame con las claves
DIRECTORIO, SECUENCIA_P, SECUENCIA_ENCUESTA (un micronegocio por combinación) y las variables en texto;
la conversión a número la hace quien lo usa.
"""
import io
import zipfile
from pathlib import Path

import pandas as pd

CLAVES = ["DIRECTORIO", "SECUENCIA_P", "SECUENCIA_ENCUESTA"]
CIUDAD = {5: "Medellín A. M.", 8: "Barranquilla A. M.", 11: "Bogotá", 13: "Cartagena", 15: "Tunja",
          17: "Manizales A. M.", 18: "Florencia", 19: "Popayán", 20: "Valledupar", 23: "Montería",
          27: "Quibdó", 41: "Neiva", 44: "Riohacha", 47: "Santa Marta", 50: "Villavicencio", 52: "Pasto",
          54: "Cúcuta A. M.", 63: "Armenia", 66: "Pereira A. M.", 68: "Bucaramanga A. M.", 70: "Sincelejo",
          73: "Ibagué", 76: "Cali A. M.", 88: "San Andrés"}
BAQ = 8


def modulo(raiz: Path, anio: int, mod: str) -> pd.DataFrame:
    z = zipfile.ZipFile(Path(raiz) / str(anio) / f"{mod}.zip")
    csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]
    assert len(csvs) == 1, csvs
    raw = z.read(csvs[0])
    try:
        txt = raw.decode("utf-8")
    except UnicodeDecodeError:
        txt = raw.decode("latin-1")
    sep = ";" if txt[:2000].splitlines()[0].count(";") > txt[:2000].splitlines()[0].count(",") else ","
    d = pd.read_csv(io.StringIO(txt), sep=sep, dtype=str, keep_default_na=False)
    d.columns = [c.strip().upper() for c in d.columns]
    for c in CLAVES:
        d[c] = d[c].astype(int)
    assert not d.duplicated(CLAVES).any() or mod == "personal_ocupado", (anio, mod)
    return d


def num(s: pd.Series) -> pd.Series:
    """Texto a número; vacío -> NaN. Acepta coma decimal."""
    return pd.to_numeric(s.str.strip().str.replace(",", ".", regex=False).replace("", None), errors="coerce")
