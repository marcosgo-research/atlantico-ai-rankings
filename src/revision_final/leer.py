"""Lectura propia de la ECV y la ENTIC para la revision final (no importa codigo del repositorio).
Uso: python -I src/revision_final/leer.py 2021 2022 2023 2024 2025 entic  -> pickles en el directorio dado en REV_TMP."""
import io, os, subprocess, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
RAIZ = Path(__file__).resolve().parents[2]; TMP = Path(os.environ["REV_TMP"])
KEY = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]

def leer(y, mod, cols):
    f = (RAIZ / "data/raw/ecv2025" if y == 2025 else RAIZ / f"data/raw/ecv_previas/{y}") / f"{mod}.zip"
    z = zipfile.ZipFile(f); n = next(i for i in z.namelist() if i.lower().endswith(".csv"))
    try: h = z.open(n)
    except NotImplementedError:
        h = subprocess.Popen(["unzip", "-p", str(f), "*.csv", "*.CSV"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    h = io.BufferedReader(h, 1 << 20) if not isinstance(h, io.BufferedReader) else h
    cab = h.readline().decode("latin-1").replace("ï»¿", "").replace("\ufeff", "").strip()
    sep = ";" if cab.count(";") > cab.count(",") else ","
    nom = [c.strip().strip('"').upper() for c in cab.split(sep)]
    partes = [c for c in pd.read_csv(h, sep=sep, header=None, names=nom, usecols=[c for c in nom if c in cols], dtype=str,
                                      encoding="latin-1", chunksize=60000)]
    d = pd.concat(partes, ignore_index=True)
    for c in d: d[c] = pd.to_numeric(d[c].str.strip().str.strip('"').str.replace(",", ".", regex=False), errors="coerce").astype("float64" if c in ("DIRECTORIO","FEX_C","I_HOGAR") else "float32")
    return d

def ecv(y):
    d = leer(y, "composicion", KEY + ["FEX_C", "P6020", "P6040"])
    d = d[d.P6040 >= 5]  # 5+ para proporciones publicadas
    t = leer(y, "tic", KEY + ["P1084"] + [f"P1083S{k}" for k in range(1, 22)]); d = d.merge(t, on=KEY, how="left"); del t
    e = leer(y, "educacion", KEY + ["P8586", "P8587", "P1088"]); d = d.merge(e, on=KEY, how="left"); del e
    t = leer(y, "trabajo", KEY + ["P6240", "P6435"]); d = d.merge(t, on=KEY, how="left"); del t
    s = leer(y, "servicios", ["DIRECTORIO", "SECUENCIA_ENCUESTA", "I_HOGAR"]).rename(columns={"SECUENCIA_ENCUESTA": "SECUENCIA_P"})
    d = d.merge(s, on=["DIRECTORIO", "SECUENCIA_P"], how="left")
    v = leer(y, "vivienda", ["DIRECTORIO", "P1_DEPARTAMENTO", "P1_MUNICIPIO", "CLASE"]); d = d.merge(v, on="DIRECTORIO", how="left")
    if y > 2021:
        g = leer(y, "diseno", ["DIRECTORIO", "MPIO", "SEGMENTO", "ESTRATO2020"]).drop_duplicates("DIRECTORIO"); d = d.merge(g, on="DIRECTORIO", how="left")
    if y == 2021: d["MPIO"] = np.nan  # sin archivo de diseno en 2021: el municipio no se usa
    if "MPIO" not in d:
        if "P1_MUNICIPIO" not in d:
            m = leer(y, "municipio", ["DIRECTORIO", "P1_MUNICIPIO"]).drop_duplicates("DIRECTORIO"); d = d.merge(m, on="DIRECTORIO", how="left")
        d["MPIO"] = d.P1_DEPARTAMENTO * 1000 + d.P1_MUNICIPIO
    d.to_pickle(TMP / f"ecv{y}.pkl"); print(y, len(d), d.columns.tolist(), flush=True)

def entic():
    f = RAIZ / "data/raw/entic/BASE DEFINITIVA ENTIC HOGARES 2024.csv"
    q = {"uuid", "fex_c", "p1r1c1", "p2r1c1", "p3r1c1", "iii4r1c1", "iii7r1c1", "iii10r1c1", "iii14r1c1", "iii15r1c1", "ii4r1c1"} | {f"iv10r{k}c1" for k in range(1, 32)}
    L = lambda c: c.replace("ï»¿", "").replace("\ufeff", "").strip().lower()
    d = pd.concat([c for c in pd.read_csv(f, sep=";", encoding="latin-1", dtype=str, usecols=lambda c: L(c) in q, chunksize=40000)], ignore_index=True)
    d.columns = [L(c) for c in d.columns]
    for c in d:
        if c != "uuid": d[c] = pd.to_numeric(d[c].str.replace(",", ".", regex=False), errors="coerce")
    d["uuid"] = pd.factorize(d.uuid)[0]; d.to_pickle(TMP / "entic.pkl"); print("entic", len(d), flush=True)

if __name__ == "__main__":
    for a in sys.argv[1:]: entic() if a == "entic" else ecv(int(a))
