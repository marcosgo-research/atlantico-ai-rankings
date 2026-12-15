"""Paso 1 del plan: recuperar de los microdatos cifras que el DANE ya publicó.

Uso: python -I src/reproduce_entic.py <ENTIC csv>
Esperado (boletín ENTIC Hogares 2024): nacional 18,0; Bogotá 25,2; Santander 25,0;
Quindío 24,7; Atlántico 23,8 (% de internautas de 5 y más años que usaron IA).
"""
import csv
import sys
from collections import defaultdict

ESPERADO = {"00": 18.0, "11": 25.2, "68": 25.0, "63": 24.7, "08": 23.8}

peso, usa, n = defaultdict(float), defaultdict(float), defaultdict(int)
p1_distintos, filas_p1, vacios = set(), defaultdict(int), 0
with open(sys.argv[1], encoding="latin-1", newline="") as fh:
    sep = ";" if fh.readline().count(";") > 3 else ","
    fh.seek(0)
    r = csv.reader(fh, delimiter=sep)
    cab = [c.replace("ï»¿", "").strip() for c in next(r)]
    col = {c.lower(): i for i, c in enumerate(cab)}
    for f in r:
        d = f[col["p1r1c1"]].strip()
        p1_distintos.add(d)
        filas_p1[d.zfill(2)] += 1
        v = f[col["iv10r30c1"]].strip()
        if v not in {"1", "2"}:
            vacios += 1
            continue
        w = float(f[col["fex_c"]].replace(",", "."))
        for k in ("00", d.zfill(2)):
            peso[k] += w
            usa[k] += w * (v == "1")
            n[k] += 1

print("valores de p1r1c1:", len(p1_distintos), sorted(p1_distintos)[:40])
print("filas sin respuesta a IV10.30:", vacios)
print("filas totales del Atlántico (08):", filas_p1["08"])
for k, e in ESPERADO.items():
    if peso[k]:
        print(f"{k}: {100 * usa[k] / peso[k]:.1f}  (publicado {e}; n={n[k]})")
    else:
        print(f"{k}: sin filas")
print("columnas desde iii1 hasta iii19 y finales:")
print([c for c in cab if c.lower().startswith(("p1", "p2", "p3", "iii"))], cab[-15:])
