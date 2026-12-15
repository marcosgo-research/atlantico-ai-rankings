"""Leer el CSV de un ZIP del DANE sin extraer los .sav/.dta. Si el ZIP usa Deflate64, se lee con `unzip -p`."""
import io
import subprocess
import zipfile

import pandas as pd


def nombre_csv(ruta):
    with zipfile.ZipFile(ruta) as z:
        return next(n for n in z.namelist() if n.lower().endswith(".csv"))


def abrir(ruta):
    n = nombre_csv(ruta)
    z = zipfile.ZipFile(ruta)
    try:
        return z.open(n)
    except NotImplementedError:  # Deflate64
        z.close()
        out = subprocess.run(["unzip", "-p", str(ruta), "*.csv", "*.CSV"], capture_output=True).stdout
        return io.BytesIO(out)


def cabecera(ruta, nbytes=3000):
    with abrir(ruta) as h:
        raw = h.read(nbytes)
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            pass


def leer(ruta, cols):
    """Columnas pedidas (las que existan), como números; coma o punto decimal."""
    t, enc = cabecera(ruta)
    sep = ";" if t.splitlines()[0].count(";") >= t.splitlines()[0].count(",") else ","
    limpia = lambda c: c.replace("\ufeff", "").replace("ï»¿", "").strip().strip('"').upper()
    with abrir(ruta) as h:
        d = pd.read_csv(h, sep=sep, encoding=enc, dtype=str, usecols=lambda c: limpia(c) in cols, low_memory=False)
    d.columns = [limpia(c) for c in d.columns]
    for c in d.columns:
        d[c] = pd.to_numeric(d[c].str.strip().str.replace(",", ".", regex=False), errors="coerce")
    return d
