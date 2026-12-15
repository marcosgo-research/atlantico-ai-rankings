"""Construye las bases procesadas de la GEIH marco 2018 (enero de 2021 en adelante).

Uso: python -I src/geih/procesar.py <carpeta_zips> <carpeta_salida>

Lee los CSV *dentro* de los zip descargados por descargar.py (no descomprime nada en
disco ni ejecuta nada de ellos) y escribe en <carpeta_salida>:

- ocupados_persona.parquet: una fila por persona ocupada de 15 años o más, todos los
  meses, sin identificadores directos (ver docs/datos_geih.md para el diccionario).
- agregados_area_mes.csv: población total, PET, ocupados, desocupados y n por mes y
  dominio AREA. Solo totales, para validar contra las cifras publicadas.
- diagnostico_mensual.csv: tamaños de muestra y faltantes por mes (totales, sin
  desagregar por ocupación).

Reglas tomadas de la documentación del DANE (citas en docs/datos_geih.md):
- Factor de expansión mensual FEX_C18; para trimestres se divide entre 3.
- PET: 15 años y más; ocupados = OCI == 1 con P6040 >= 15.
- Ciudad: variable AREA (códigos DIVIPOLA de departamento de la ciudad, con área
  metropolitana donde existe: 08 = Barranquilla A.M., que incluye Soledad).
- Llave de unión entre módulos: DIRECTORIO, SECUENCIA_P, ORDEN.
"""
import hashlib
import io
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

CIUDADES_23 = {
    "05": "Medellín A.M.", "08": "Barranquilla A.M.", "11": "Bogotá D.C.", "13": "Cartagena",
    "15": "Tunja", "17": "Manizales A.M.", "18": "Florencia", "19": "Popayán", "20": "Valledupar",
    "23": "Montería", "27": "Quibdó", "41": "Neiva", "44": "Riohacha", "47": "Santa Marta",
    "50": "Villavicencio", "52": "Pasto", "54": "Cúcuta A.M.", "63": "Armenia", "66": "Pereira A.M.",
    "68": "Bucaramanga A.M.", "70": "Sincelejo", "73": "Ibagué", "76": "Cali A.M.",
}
LLAVE = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]
MODULOS = {  # nombre normalizado del archivo -> columnas que se leen
    "caracteristicas": LLAVE + ["HOGAR", "MES", "PER", "PERIODO", "CLASE", "AREA", "DPTO", "FEX_C18",
                                "P3271", "P6040", "P3042", "P6090", "P6100"],
    "ocupados": LLAVE + ["OCI", "P6430", "OFICIO_C8", "RAMA2D_R4", "RAMA4D_R4", "P6800", "P6850",
                         "P7045", "INGLABO", "P6500", "P6750", "P6920", "P6440", "P6450", "P3069",
                         "P3045S1", "FEX_C18"],
    "fuerza": LLAVE + ["FT", "FFT", "PET"],
    "noocupados": LLAVE + ["DSI"],
}


def normal(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def modulo_de(nombre_archivo: str) -> str | None:
    base = normal(Path(nombre_archivo).stem)
    if "caracteristicasgenerales" in base:  # abril de 2026: "Capítulos de características generales..."
        return "caracteristicas"
    if base.rstrip("s") == "ocupado":
        return "ocupados"
    if base.rstrip("s") == "noocupado":  # marzo de 2024 trae "No ocupado.CSV"
        return "noocupados"
    if base.startswith("fuerzade") and base.endswith("trabajo"):  # algunos meses traen espacio duro
        return "fuerza"
    return None


def nombre_zip(info: zipfile.ZipInfo) -> str:
    # Los nombres vienen en cp437 o utf-8 según el compresor; solo se usan para agrupar.
    return info.filename


def num(s: pd.Series) -> pd.Series:
    """Convierte a número un texto ya normalizado por leer_csv (punto decimal, sin miles)."""
    return pd.to_numeric(s.astype(str).str.strip(), errors="coerce")


NUMERO = r"-?\d+(\.\d+)?"


def normaliza(s: pd.Series, sep: str) -> pd.Series:
    """Deja cada valor con punto decimal y sin separador de miles.

    Los archivos no tienen un formato único (comprobado en los 70 meses):
    - separados por coma (2021, segundo semestre): septiembre de 2021 trae números con
      separador de miles entre comillas ("2,000,000"); en un CSV con coma como separador,
      una coma dentro de un campo solo puede ser de miles, así que se quita;
    - separados por punto y coma: la coma es decimal ("69,059531129"); un punto solo es
      de miles si forma grupos de tres ("1.500.000" o "1.500,5").
    """
    s = s.str.strip()
    if sep == ",":
        return s.str.replace(",", "", regex=False)
    miles = s.str.fullmatch(r"-?\d{1,3}(\.\d{3}){2,}(,\d+)?") | s.str.fullmatch(r"-?\d{1,3}(\.\d{3})+,\d+")
    s = s.where(~miles, s.str.replace(".", "", regex=False))
    return s.str.replace(",", ".", regex=False)


def leer_csv(z: zipfile.ZipFile, miembro: str, columnas: list[str]) -> tuple[pd.DataFrame, dict[str, int]]:
    """Lee columnas de un CSV del zip; devuelve también cuántos valores no son numéricos."""
    with z.open(miembro) as fh:
        crudo = fh.read()
    primera = crudo[:20000].decode("latin-1").splitlines()[0]
    sep = ";" if primera.count(";") > primera.count(",") else ","
    buscadas = set(columnas)

    def limpia(c: str) -> str:
        return c.replace("ï»¿", "").replace("﻿", "").strip().strip('"').upper()

    df = pd.read_csv(io.BytesIO(crudo), sep=sep, dtype=str, encoding="latin-1", keep_default_na=False,
                     usecols=lambda c: limpia(c) in buscadas, low_memory=False)
    df.columns = [limpia(c) for c in df.columns]
    df = df.loc[:, ~df.columns.duplicated()]
    fallas = {}
    for c in df.columns:
        df[c] = normaliza(df[c], sep)
        malos = (df[c] != "") & (df[c] != ".") & ~df[c].str.fullmatch(NUMERO)
        if malos.any():
            fallas[c] = int(malos.sum())
    for k in LLAVE:
        df[k] = pd.to_numeric(df[k], errors="raise").astype("int64")
    return df, fallas


def meses_en_zip(z: zipfile.ZipFile) -> dict[str, dict[str, str]]:
    """Agrupa los CSV por carpeta: cada carpeta con un CSV de Características es un mes."""
    carpetas: dict[str, dict[str, str]] = {}
    for info in z.infolist():
        n = nombre_zip(info)
        if info.is_dir() or not n.lower().endswith(".csv"):
            continue
        mod = modulo_de(n)
        if mod is None:
            continue
        carpeta = n.rsplit("/", 1)[0] if "/" in n else ""
        if mod in carpetas.setdefault(carpeta, {}):
            raise RuntimeError(f"módulo {mod} repetido en {carpeta}")
        carpetas[carpeta][mod] = n
    return {c: m for c, m in carpetas.items() if "caracteristicas" in m}


def id_anonimo(anio: int, mes: int, *partes: pd.Series) -> pd.Series:
    clave = f"{anio}{mes:02d}"
    texto = partes[0].astype(str)
    for p in partes[1:]:
        texto = texto + "-" + p.astype(str)
    return texto.map(lambda t: hashlib.blake2b(f"geih|{clave}|{t}".encode(), digest_size=8).hexdigest())


def procesar_mes(z: zipfile.ZipFile, miembros: dict[str, str], etiqueta: str):
    faltan = {"ocupados", "fuerza", "noocupados"} - set(miembros)
    if faltan:
        raise RuntimeError(f"{etiqueta}: faltan módulos {faltan}")
    car, f1 = leer_csv(z, miembros["caracteristicas"], MODULOS["caracteristicas"])
    oc, f2 = leer_csv(z, miembros["ocupados"], MODULOS["ocupados"])
    ft, f3 = leer_csv(z, miembros["fuerza"], MODULOS["fuerza"])
    no, f4 = leer_csv(z, miembros["noocupados"], MODULOS["noocupados"])
    fallas = {f"{m}.{c}": n for m, f in (("car", f1), ("oc", f2), ("ft", f3), ("no", f4)) for c, n in f.items()}
    criticas = [k for k in fallas if k.split(".")[1] in ("FEX_C18", "P6040", "OCI", "DSI", "AREA", "OFICIO_C8")]
    if criticas:
        raise RuntimeError(f"{etiqueta}: valores no numéricos en {[(k, fallas[k]) for k in criticas]}")

    mes = num(car["MES"]).dropna().astype(int).unique()
    if "PER" in car:
        anio = num(car["PER"]).dropna().astype(int).unique()
    else:
        anio = num(car["PERIODO"].str[:4]).dropna().astype(int).unique()
    if len(mes) != 1 or len(anio) != 1:
        raise RuntimeError(f"{etiqueta}: MES {mes} o año {anio} no únicos")
    anio, mes = int(anio[0]), int(mes[0])

    for d, nombre in ((car, "car"), (oc, "oc"), (ft, "ft"), (no, "no")):
        if d.duplicated(LLAVE).any():
            raise RuntimeError(f"{etiqueta}: llave duplicada en {nombre}")

    car["fex"] = num(car["FEX_C18"])
    car["edad"] = num(car["P6040"])
    # Dominio de ciudad = AREA con CLASE 1 (cabecera). En enero-abril de 2021 los archivos de
    # las 10 ciudades menores marcan con su AREA también registros de CLASE 2 (resto rural del
    # municipio); el DANE no los cuenta: sin ellos se reproduce su cifra publicada. En ningún
    # otro mes hay registros de CLASE 2 con AREA de ciudad, así que la regla no cambia nada más.
    clase = num(car["CLASE"])
    car["area"] = car["AREA"].str.strip().replace("", np.nan).str.zfill(2).where(clase == 1)
    p = car.merge(oc[LLAVE + ["OCI"]], on=LLAVE, how="left").merge(
        no[LLAVE + ["DSI"]], on=LLAVE, how="left").merge(ft[LLAVE + ["FT"]], on=LLAVE, how="left")
    for c in ("OCI", "DSI", "FT"):
        p[c] = num(p[c]).fillna(0)
    adulto = p["edad"] >= 15
    p["oc"] = ((p["OCI"] == 1) & adulto).astype(int)
    p["ds"] = ((p["DSI"] == 1) & adulto).astype(int)
    p["pet"] = adulto.astype(int)
    p["ft_flag"] = ((p["FT"] == 1) & adulto).astype(int)

    g = p.assign(area=p["area"].fillna("resto"))
    agg = g.groupby("area").apply(lambda d: pd.Series({
        "pob_total": d["fex"].sum(), "pet": (d["fex"] * d["pet"]).sum(), "oc": (d["fex"] * d["oc"]).sum(),
        "ds": (d["fex"] * d["ds"]).sum(), "ft_variable": (d["fex"] * d["ft_flag"]).sum(),
        "n_personas": len(d), "n_ocupados": d["oc"].sum()}), include_groups=False).reset_index()
    agg.insert(0, "anio", anio)
    agg.insert(1, "mes", mes)

    # Ocupados de 15 años y más, con sus características
    o = oc[num(oc["OCI"]) == 1].drop(columns=["OCI"]).rename(columns={"FEX_C18": "FEX_C18_oc"})
    o = o.merge(car, on=LLAVE, how="inner", validate="one_to_one")
    o = o[o["edad"] >= 15].copy()
    if (o["fex"] - num(o["FEX_C18_oc"])).abs().max() > 1e-6:
        raise RuntimeError(f"{etiqueta}: el factor de Ocupados no coincide con el de Características")

    ofi = o["OFICIO_C8"].str.strip().replace({"": np.nan, ".": np.nan})
    ofi = ofi.where(ofi.isna(), ofi.str.split(".").str[0].str.zfill(4))
    out = pd.DataFrame({
        "anio": anio, "mes": mes,
        "periodo": f"{anio}-{mes:02d}",
        "trimestre": f"{anio}T{(mes - 1) // 3 + 1}",
        "area": o["area"].values,
        "ciudad": o["area"].map(CIUDADES_23).values,
        "en_23_ciudades": o["area"].isin(CIUDADES_23).values,
        "clase": num(o["CLASE"]).astype("Int8").values,
        "dpto": o["DPTO"].str.strip().str.zfill(2).values,
        "id_vivienda": id_anonimo(anio, mes, o["DIRECTORIO"]).values,
        "id_hogar": id_anonimo(anio, mes, o["DIRECTORIO"], o["SECUENCIA_P"]).values,
        "fex_c18": o["fex"].values,
        "sexo": num(o["P3271"]).astype("Int8").values,
        "edad": o["edad"].astype("Int16").values,
        "educ_nivel": num(o["P3042"]).astype("Int8").values,
        "salud_afiliado": num(o["P6090"]).astype("Int8").values,
        "salud_regimen": num(o.get("P6100", pd.Series(np.nan, index=o.index))).astype("Int8").values,
        "posicion": num(o["P6430"]).astype("Int8").values,
        "oficio_c8": ofi.values,
        "rama2d": o["RAMA2D_R4"].str.strip().replace("", np.nan).values,
        "rama4d": o["RAMA4D_R4"].str.strip().replace("", np.nan).values,
        "horas_normales": num(o["P6800"]).values,
        "horas_semana_pasada": num(o["P6850"]).values,
        "horas_secundario": num(o["P7045"]).values if "P7045" in o else np.nan,
        "ingreso_laboral": num(o["INGLABO"]).values,
        # En 2021 y enero-febrero de 2022, P6500 y P6750 codifican "no sabe" / "no informa" como
        # 98 y 99 (en esos meses INGLABO queda vacío); no son pesos y se pasan a faltante.
        "ingreso_asalariado": num(o["P6500"]).mask(num(o["P6500"]).isin([98, 99])).values,
        "ganancia_independiente": num(o["P6750"]).mask(num(o["P6750"]).isin([98, 99])).values,
        "cotiza_pension": num(o["P6920"]).astype("Int8").values,
        "contrato": num(o["P6440"]).astype("Int8").values,
        "contrato_escrito": num(o["P6450"]).astype("Int8").values,
        "tamano_empresa": num(o["P3069"]).astype("Int8").values if "P3069" in o else pd.NA,
        "registro_camara": num(o["P3045S1"]).astype("Int8").values if "P3045S1" in o else pd.NA,
    })
    cp = out["cotiza_pension"]
    out["formal_pension"] = pd.Series(np.where(cp.isin([1, 3]), 1, np.where(cp == 2, 0, np.nan))).astype("Int8").values

    diag = {
        "anio": anio, "mes": mes, "carpeta": etiqueta,
        "n_personas": len(car), "n_ocupados_15mas": len(out),
        "n_ocupados_23c": int(out["en_23_ciudades"].sum()),
        "n_ocupados_baq": int((out["area"] == "08").sum()),
        "pct_sin_oficio": 100 * out["oficio_c8"].isna().mean(),
        "pct_sin_ingreso": 100 * out["ingreso_laboral"].isna().mean(),
        "pct_sin_horas": 100 * out["horas_normales"].isna().mean(),
        "areas": " ".join(sorted(car["area"].dropna().unique())),
        "columnas_faltantes_ocupados": " ".join(c for c in MODULOS["ocupados"] if c not in oc.columns),
        "valores_no_numericos": " ".join(f"{k}={v}" for k, v in fallas.items()),
    }
    return out, agg, diag


def fuentes(z: zipfile.ZipFile, nombre: str):
    """El zip y, si los hay, los zip de CSV anidados dentro (11 meses de 2022-2024 vienen así:
    'CSV.zip' junto a 'DTA.zip' y 'SAV.zip'). Se leen en memoria; nada se escribe en disco."""
    yield nombre, z
    for info in z.infolist():
        base = normal(Path(info.filename).stem)
        if info.filename.lower().endswith(".zip") and base.startswith("csv"):
            if info.file_size > 300e6:
                raise RuntimeError(f"{nombre}: zip anidado demasiado grande ({info.file_size} bytes)")
            yield f"{nombre}>{info.filename}", zipfile.ZipFile(io.BytesIO(z.read(info)))


def procesar_zip(zp: Path) -> list:
    res = []
    with zipfile.ZipFile(zp) as z:
        for nombre, fuente in fuentes(z, zp.name):
            for carpeta, miembros in sorted(meses_en_zip(fuente).items()):
                res.append(procesar_mes(fuente, miembros, f"{nombre}:{carpeta}"))
    if not res:
        raise RuntimeError(f"{zp.name}: no se encontró ningún mes")
    return res


def main(zips: Path, salida: Path, procesos: int = 3) -> None:
    from concurrent.futures import ProcessPoolExecutor

    salida.mkdir(parents=True, exist_ok=True)
    personas, agregados, diags = [], [], []
    with ProcessPoolExecutor(max_workers=procesos) as ex:
        for zp, res in zip(sorted(zips.glob("*.zip")), ex.map(procesar_zip, sorted(zips.glob("*.zip")))):
            for out, agg, diag in res:
                personas.append(out)
                agregados.append(agg)
                diags.append(diag)
                print(f"{diag['anio']}-{diag['mes']:02d}: {diag['n_personas']} personas, "
                      f"{diag['n_ocupados_15mas']} ocupados ({zp.name})", flush=True)
    per = pd.concat(personas, ignore_index=True)
    dup = per.groupby(["anio", "mes"]).size()
    meses = sorted(set(zip(per["anio"], per["mes"])))
    if len(meses) != len(diags):
        raise RuntimeError("hay meses repetidos entre archivos")
    esperados = [(a, m) for a in range(meses[0][0], meses[-1][0] + 1) for m in range(1, 13)
                 if (a, m) >= meses[0] and (a, m) <= meses[-1]]
    if meses != esperados:
        raise RuntimeError(f"faltan meses: {sorted(set(esperados) - set(meses))}")
    per = per.sort_values(["anio", "mes", "area", "id_hogar"], kind="stable").reset_index(drop=True)
    per.to_parquet(salida / "ocupados_persona.parquet", index=False)
    pd.concat(agregados, ignore_index=True).to_csv(salida / "agregados_area_mes.csv", index=False)
    pd.DataFrame(diags).sort_values(["anio", "mes"]).to_csv(salida / "diagnostico_mensual.csv", index=False)
    print(f"ocupados_persona.parquet: {len(per)} filas, {len(dup)} meses "
          f"({meses[0][0]}-{meses[0][1]:02d} a {meses[-1][0]}-{meses[-1][1]:02d})")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
