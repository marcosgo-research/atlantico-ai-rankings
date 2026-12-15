"""Audit step 1a: reproduce every AI figure DANE publishes in the annex from the microdata.

Mod.4-7: % of internet users aged 5+ who used AI tools, national / area / 33 departments x sex,
         with published IC+- (95%) and CVE; also the published count of internet users.
Mod.4-10: among AI users, % using AI for each of 4 task types, by department x sex (2-decimal IC).
Writes results/auditoria/reproduccion_anexo.csv and results/auditoria/dane_margenes.csv.
"""
import unicodedata

import numpy as np
import openpyxl
import pandas as pd

from comun import ANEXO, OUT, DEP, cargar, media, ee_lin

NOM2COD = {"AMAZONAS": 91, "ANTIOQUIA": 5, "ARAUCA": 81, "ATLANTICO": 8, "BOLIVAR": 13, "BOYACA": 15,
           "CALDAS": 17, "CAQUETA": 18, "CASANARE": 85, "CAUCA": 19, "CESAR": 20, "CHOCO": 27,
           "CORDOBA": 23, "CUNDINAMARCA": 25, "GUAINIA": 94, "GUAVIARE": 95, "HUILA": 41,
           "LA GUAJIRA": 44, "MAGDALENA": 47, "META": 50, "NARINO": 52, "NORTE DE SANTANDER": 54,
           "PUTUMAYO": 86, "QUINDIO": 63, "RISARALDA": 66, "SANTANDER": 68, "SUCRE": 70, "TOLIMA": 73,
           "VALLE DEL CAUCA": 76, "VAUPES": 97, "VICHADA": 99}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper().strip()
    return s


def cod(s):
    s = norm(s)
    if s.startswith("BOGOTA"):
        return 11
    if s.startswith("SAN ANDRES"):
        return 88
    return NOM2COD.get(s)


def filas_anexo(hoja, fila0):
    wb = openpyxl.load_workbook(ANEXO, data_only=True, read_only=True)
    rows = list(wb[hoja].iter_rows(values_only=True))
    out, grupo, nombre = [], None, None
    for r in rows[fila0:]:
        if r[0]:
            grupo = norm(r[0])
        if r[1]:
            nombre = norm(r[1])
        if r[2] is None or r[3] is None:
            continue
        sexo = norm(r[2])
        if grupo.startswith("TOTAL NACIONAL"):
            dom = "NACIONAL"
        elif grupo.startswith("AREA"):
            dom = "CABECERA" if nombre.startswith("CABECERA") else "RURAL"
        else:
            dom = cod(nombre)
        out.append((dom, sexo, r))
    return out


def f(x):
    if x is None:
        return np.nan
    if isinstance(x, str):
        x = x.strip().replace("%", "")
        return float(x) if x else np.nan
    return float(x)


def main():
    d = cargar()
    u = d[(d["edad"] >= 5) & (d["usa_internet"] == 1)]
    filas, marg = [], []

    def sub(dom, sexo, base):
        g = base
        if dom == "NACIONAL":
            pass
        elif dom == "CABECERA":
            g = g[g["clase"] == 1]
        elif dom == "RURAL":
            g = g[g["clase"] != 1]
        else:
            g = g[g["dep"] == dom]
        if sexo == "HOMBRES":
            g = g[g["sexo"] == 1]
        elif sexo == "MUJERES":
            g = g[g["sexo"] == 2]
        return g

    for dom, sexo, r in filas_anexo("Mod.4-7", 14):
        g = sub(dom, sexo, u)
        p = 100 * media(g["ia"], g["w"])
        se_h = 100 * ee_lin(g["ia"], g["w"], g["hog"])
        se_m = 100 * ee_lin(g["ia"], g["w"], g["munk"])
        pub, ic, cve = f(r[183]), f(r[184]), f(r[185])
        filas.append(dict(tabla="Mod.4-7 uso IA (% internautas 5+)", dominio=dom, sexo=sexo,
                          publicado=pub, reproducido=round(p, 3), dif=round(p - pub, 3),
                          internautas_pub=f(r[3]), internautas_rep=round(g["w"].sum())))
        marg.append(dict(dominio=dom, nombre=DEP.get(dom, dom), sexo=sexo, n=len(g), p_pub=pub, p_rep=p,
                         ic_pub=ic, cve_pub=cve, se_pub_ic=ic / 1.96, se_pub_cve=cve / 100 * pub,
                         se_hogar=se_h, se_municipio=se_m, n_municipios=g["munk"].nunique(),
                         n_hogares=g["hog"].nunique()))
    ia = u[u["ia"] == 1]
    for dom, sexo, r in filas_anexo("Mod.4-10", 15):
        g = sub(dom, sexo, ia)
        for k in range(1, 5):
            j = 9 + 6 * (k - 1)
            v = (g[f"iv11ar{k}c1"] == 1).astype(float)
            p = 100 * media(v, g["w"])
            pub = f(r[j])
            filas.append(dict(tabla=f"Mod.4-10 tarea IA {k} (% usuarios IA)", dominio=dom, sexo=sexo,
                              publicado=pub, reproducido=round(p, 3), dif=round(p - pub, 3),
                              ic_pub=f(r[j + 1]),
                              se_hogar_x1p96=round(196 * ee_lin(v, g["w"], g["hog"]), 3)))
    t = pd.DataFrame(filas)
    t.to_csv(OUT / "reproduccion_anexo.csv", index=False)
    pd.DataFrame(marg).to_csv(OUT / "dane_margenes.csv", index=False)
    for tab, g in t.groupby("tabla"):
        ok = g["dif"].abs()
        print(f"{tab}: n={len(g)}  max|dif|={ok.max():.3f}  >0.05: {(ok > 0.05).sum()}  "
              f">0.5: {(ok > 0.5).sum()}")
    g = t[t["tabla"].str.startswith("Mod.4-7")]
    print("internautas: max rel dif", (g["internautas_rep"] / g["internautas_pub"] - 1).abs().max())
    print(t[(t["dominio"] == 8)].to_string(index=False))


if __name__ == "__main__":
    main()
