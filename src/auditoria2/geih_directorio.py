"""Check whether GEIH dwellings (DIRECTORIO) recur across months/years (audit 2).
Reads only the DIRECTORIO, AREA and CLASE columns of the household module inside the
zips, never extracts files. Prints only counts.
Usage: python -I src/auditoria2/geih_directorio.py <zipdir>
"""
import io, sys, zipfile
from pathlib import Path
import pandas as pd

def dirs(zp):
    z = zipfile.ZipFile(zp)
    names = [i.filename for i in z.infolist() if i.filename.lower().endswith('.csv') and 'hogar y la vivienda' in i.filename.lower()]
    if not names:
        inner = [i.filename for i in z.infolist() if i.filename.lower().endswith('csv.zip')]
        z = zipfile.ZipFile(io.BytesIO(z.read(inner[0])))
        names = [i.filename for i in z.infolist() if i.filename.lower().endswith('.csv') and 'hogar y la vivienda' in i.filename.lower()]
    raw = z.read(names[0])
    head = raw[:2000].decode('latin-1')
    sep = ';' if head.count(';') > head.count(',') else ','
    d = pd.read_csv(io.BytesIO(raw), sep=sep, usecols=lambda c: c.upper() in ('DIRECTORIO', 'AREA', 'CLASE'), dtype=str, encoding='latin-1')
    d.columns = [c.upper() for c in d.columns]
    d = d[(d['AREA'].fillna('').str.lstrip('0') == '8') & (d['CLASE'].str.strip() == '1')]
    return set(d['DIRECTORIO'].str.strip())

zd = Path(sys.argv[1])
months = ['2022-01', '2022-02', '2022-03', '2022-04', '2023-01', '2023-03', '2024-03', '2025-03']
S = {}
for m in months:
    f = [p for p in zd.glob(f'{m}_*.zip')][0]
    S[m] = dirs(f)
    print(m, 'Barranquilla dwellings', len(S[m]), flush=True)
for a in months:
    print(a, [len(S[a] & S[b]) for b in months])
