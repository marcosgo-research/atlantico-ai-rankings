"""Base de análisis de EMICRON: un registro por micronegocio de las 24 ciudades, con lo que usan los demás scripts.

La codificación está fijada en docs/datos_emicron.md, sección 5.
"""
import numpy as np
import pandas as pd

from leer import BAQ, CLAVES, CIUDAD, modulo, num

RESULTADOS = {"venta_linea": "P1006_7", "internet": "P2524", "web": "P2532", "redes": "P1559",
              "compra_linea": "P1006_6"}


def construir(raiz, anio: int, solo_ciudades: bool = True) -> pd.DataFrame:
    i = modulo(raiz, anio, "identificacion")
    t = modulo(raiz, anio, "tic")
    s = modulo(raiz, anio, "sitio")
    e = modulo(raiz, anio, "emprendimiento")
    v = modulo(raiz, anio, "ventas")
    d = i.merge(t[CLAVES + ["P2524", "P2532", "P1559", "P1006_6", "P1006_7"]], on=CLAVES, validate="1:1")
    d = d.merge(s[CLAVES + ["P3053"]], on=CLAVES, validate="1:1")
    d = d.merge(e[CLAVES + ["P639"]], on=CLAVES, validate="1:1")
    d = d.merge(v[CLAVES + ["VENTAS_MES_ANTERIOR"]], on=CLAVES, validate="1:1")
    assert len(d) == len(i)
    d["area"] = num(d["AREA"])
    if solo_ciudades:
        d = d[d["area"].notna()].copy()
        d["area"] = d["area"].astype(int)
        assert set(d["area"]) == set(CIUDAD), sorted(set(d["area"]))
    d["w"] = num(d["F_EXP"])
    assert d["w"].notna().all() and (d["w"] > 0).all()
    # resultados: 1 = Sí; 0 = No o vacío por el salto de G9 (sin internet)
    for k, c in RESULTADOS.items():
        x = num(d[c])
        assert x.isin([1, 2]).sum() + x.isna().sum() == len(x), (anio, c)
        if c.startswith("P1006"):
            assert (x.isna() == (num(d["P2524"]) == 2)).all(), (anio, c)  # vacío si y solo si no tiene internet
        else:
            assert x.notna().all(), (anio, c)
        d[k] = (x == 1).astype(float)
    # predictores
    rama = num(d["GRUPOS12"]).astype(int)
    d["rama"] = rama.where(rama != 13, 12)
    d["grupos4"] = num(d["GRUPOS4"]).astype(int)
    tam = 1 + sum(num(d[c]).fillna(0) for c in ["P3032_1", "P3032_2", "P3032_3"])
    assert tam.between(1, 9).all(), tam.describe()
    d["personas"] = tam
    d["tamano"] = tam.clip(upper=4).astype(int)
    d["sexo"] = num(d["P35"]).astype(int)
    edad = num(d["P241"])
    assert edad.notna().all() and (edad >= 18).all()
    d["edad"] = edad
    d["tramo_edad"] = pd.cut(edad, [17, 24, 34, 44, 54, 64, 200], labels=False).astype(int)
    d["patron"] = (num(d["P3033"]) == 1).astype(int)
    d["sitio"] = num(d["P3053"]).astype(int)
    d["antiguedad"] = num(d["P639"]).fillna(0).astype(int)
    d["ventas"] = num(d["VENTAS_MES_ANTERIOR"])
    d["conglomerado"] = (d["SEGMENTO"] if "SEGMENTO" in d else d["DIRECTORIO"].astype(str)).astype(str)
    d["anio"] = anio
    return d.reset_index(drop=True)


def media_ee(y, w, grupo, estrato=None):
    """Media ponderada y error linealizado por conglomerado último (grupo), con estratos si se dan.

    Varianza = suma por estrato de n_h/(n_h-1) * suma_i (z_hi - media_h(z))^2, con z_hi = suma en el
    conglomerado de w*(y - media). Sin estrato, un solo estrato.
    """
    y, w = np.asarray(y, float), np.asarray(w, float)
    m = np.sum(w * y) / np.sum(w)
    z = pd.DataFrame({"z": w * (y - m), "g": np.asarray(grupo),
                      "h": 0 if estrato is None else np.asarray(estrato)}).groupby(["h", "g"])["z"].sum()
    v = 0.0
    for _, zh in z.groupby(level=0):
        n = len(zh)
        if n > 1:
            v += n / (n - 1) * float(np.sum((zh - zh.mean()) ** 2))
    return m, float(np.sqrt(v) / np.sum(w))


__all__ = ["BAQ", "CIUDAD", "RESULTADOS", "construir", "media_ee"]
