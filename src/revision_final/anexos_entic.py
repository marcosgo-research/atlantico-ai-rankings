"""Prueba que el articulo deja abierta: ¿se repite el orden departamental de la ENTIC en otra ronda?
Proporciones brutas publicadas por el DANE (cuadro Mod. 4-7, usuarios de internet de 5+) de las ENTIC 2020, 2021 y 2024.
Origen: https://www.dane.gov.co/files/investigaciones/boletines/entic/ (Anexos_ENTIC_hogares_2020.xlsx como an20.xlsx; anexos_entic_hogares_2021.xlsx como an21.xlsx)
Uso: REV_TMP=<carpeta con an20.xlsx y an21.xlsx> python -I src/revision_final/anexos_entic.py -> results/revision_final/entic_rondas.csv"""
import os, sys, unicodedata
from pathlib import Path
import numpy as np, openpyxl, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); TMP = Path(os.environ["REV_TMP"])
N = lambda s: unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().strip()
DEP = {"AMAZONAS": 91, "ANTIOQUIA": 5, "ARAUCA": 81, "ATLANTICO": 8, "BOGOTA": 11, "BOLIVAR": 13, "BOYACA": 15, "CALDAS": 17, "CAQUETA": 18, "CASANARE": 85,
       "CAUCA": 19, "CESAR": 20, "CHOCO": 27, "CORDOBA": 23, "CUNDINAMARCA": 25, "GUAINIA": 94, "GUAVIARE": 95, "HUILA": 41, "LA GUAJIRA": 44, "MAGDALENA": 47,
       "META": 50, "NARINO": 52, "NORTE DE SANTANDER": 54, "PUTUMAYO": 86, "QUINDIO": 63, "RISARALDA": 66, "SAN ANDRES": 88, "SANTANDER": 68, "SUCRE": 70,
       "TOLIMA": 73, "VALLE": 76, "VAUPES": 97, "VICHADA": 99}
PAL = {"correo": "CORREOS", "comprar": "COMPRAR", "vender": "VENDER", "banca": "BANCARIAS", "educacion": "EDUCACION Y APRENDIZAJE", "buscar_trabajo": "BUSCAR EMPLEO",
       "tramites": "TRAMITES CON ENTIDADES", "opinar": "OPINIONES SOBRE", "subir": "SUBIR CONTENIDO", "info": "SOBRE BIENES O SERVICIOS",
       "video16": "VER EN LINEA IMAGENES", "tv": "VER TELEVISION", "wikis": "WIKIS", "periodicos": "PERIODICOS"}
F = []
for y, f in ((2020, TMP / "an20.xlsx"), (2021, TMP / "an21.xlsx"), (2024, Path("data/raw/dane/anex-ENTICHogares-2024.xlsx"))):
    R = list(openpyxl.load_workbook(f, read_only=True, data_only=True)["Mod.4-7"].iter_rows(values_only=True)); cab = [N(v) if v else "" for v in R[11]]
    d4 = 4 if y == 2020 else 3
    for r in R[14:]:
        if not r[1] or N(r[2]) != "TOTAL": continue
        k = next((c for n, c in DEP.items() if N(r[1]).startswith(n)), None)
        if k is None: continue
        for it, p in PAL.items():
            j = next((j for j, v in enumerate(cab) if (v.startswith(p) if it in ("educacion", "buscar_trabajo", "subir", "tv") else p in v)), None)
            if j is None: continue
            num = lambda v: float(str(v).replace(",", ".").replace("%", "")) if v not in (None, "", "-") else np.nan
            v = num(r[j + d4]); m = (num(r[j + d4 + 2]) - num(r[j + d4 + 1])) / 2 if y == 2020 else num(r[j + d4 + 1])
            F.append((y, it, k, v, m / 1.96))
t = pd.DataFrame(F, columns=["anio", "item", "dep", "prop", "ee"]).drop_duplicates(["anio", "item", "dep"]); t.to_csv("results/revision_final/entic_rondas.csv", index=False)
print(t.groupby(["anio", "item"]).dep.nunique().unstack(0)); print(t[(t.dep == 8)].pivot(index="item", columns="anio", values="prop").round(1))
def par(a, b):
    sm = (a.ee ** 2 + b.ee ** 2).mean(); D = (a.prop - b.prop); ta = a.prop.var() - (a.ee ** 2).mean(); tb = b.prop.var() - (b.ee ** 2).mean()
    return dict(razon=(D.var() - sm) / sm, corr_corr=a.prop.cov(b.prop) / np.sqrt(ta * tb), spearman=a.prop.rank().corr(b.prop.rank()))
for y1, y2 in ((2020, 2021), (2021, 2024), (2020, 2024)):
    q = pd.DataFrame({it: par(*[t[(t.item == it) & (t.anio == y)].set_index("dep").sort_index() for y in (y1, y2)]) for it in PAL}).T; print("\nENTIC", y1, y2); print(q.round(2)); print("mediana", q.median().round(2).to_dict())
