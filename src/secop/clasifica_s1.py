"""Aplica a SECOP I las mismas reglas de búsqueda y clasificación que a SECOP II (fijadas en
src/secop/clasifica.py y src/secop/terminos.py). Ver docs/datos_secop.md, sección 9.

Uso: python -I src/secop/clasifica_s1.py
Lee data/raw/secop/s1_cand_*.json; escribe data/raw/secop/aciertos_s1.csv y
data/raw/secop/revision_atlantico_s1.csv (para la lectura manual; fuera de git).
"""
import json
import sys
import unicodedata
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clasifica import ATL, CRUDOS, RES, etiqueta_auto, limpia  # noqa: E402
from terminos import aciertos, aciertos_estrictos, normaliza  # noqa: E402

PERSONA_S1 = {"Cédula de Ciudadanía", "Nit de Persona Natural", "Cédula de Extranjería", "Pasaporte",
              "Tarjeta de Identidad", "Nuip"}


def _llave(x: str) -> str:
    x = unicodedata.normalize("NFKD", x or "")
    return "".join(c for c in x if not unicodedata.combining(c)).lower().replace(".", "").strip()


# Nombres de departamento de SECOP I -> SECOP II.
_S2 = ["Amazonas", "Antioquia", "Arauca", "Atlántico", "Bolívar", "Boyacá", "Caldas", "Caquetá", "Casanare",
       "Cauca", "Cesar", "Chocó", "Córdoba", "Cundinamarca", "Guainía", "Guaviare", "Huila", "La Guajira",
       "Magdalena", "Meta", "Nariño", "Norte de Santander", "Putumayo", "Quindío", "Risaralda",
       "San Andrés, Providencia y Santa Catalina", "Santander", "Sucre", "Tolima", "Valle del Cauca", "Vaupés",
       "Vichada"]
MAPA = {_llave(d): d for d in _S2}
MAPA.update({_llave("Bogotá D.C."): "Distrito Capital de Bogotá", _llave("Bogotá"): "Distrito Capital de Bogotá",
             _llave("Distrito Capital de Bogotá"): "Distrito Capital de Bogotá"})


def departamento(x: str) -> str:
    return MAPA.get(_llave(x), "No Definido")


def es_persona(tipo: str, modalidad: str, doc: str) -> bool:
    return (tipo or "") == "Prestación de Servicios" and (modalidad or "").startswith("Contratación Directa") \
        and (doc or "") in PERSONA_S1


def main() -> None:
    filas = []
    for f in sorted(CRUDOS.glob("s1_cand_*.json")):
        filas.extend(json.loads(f.read_text(encoding="utf-8")))
    df = pd.DataFrame(filas)
    if df.empty:
        print("sin candidatos de SECOP I")
        return
    df = df.drop_duplicates("uid")
    df = df.drop_duplicates(["nit_de_la_entidad", "numero_de_constancia", "numero_de_contrato"])
    df["departamento"] = df["departamento_entidad"].map(departamento)
    df["anio"] = pd.to_numeric(df["anno_firma_contrato"], errors="coerce").astype("Int64")
    df["valor"] = pd.to_numeric(df["cuantia_contrato"], errors="coerce")
    df["persona_servicios"] = [es_persona(t, m, d) for t, m, d in
                               zip(df["tipo_de_contrato"], df["modalidad_de_contratacion"],
                                   df["tipo_identifi_del_contratista"])]
    df["orden"] = df["orden_entidad"].fillna("")
    df["id_contrato"] = "S1-" + df["uid"].astype(str)
    df["objeto_del_contrato"] = df["objeto_del_contrato_a_la"].fillna("")
    df["descripcion_del_proceso"] = df["detalle_del_objeto_a_contratar"].fillna("")
    df["obj_n"] = df["objeto_del_contrato"].map(normaliza)
    df["desc_n"] = df["descripcion_del_proceso"].map(normaliza)
    reg = [aciertos(o + " | " + d) for o, d in zip(df["obj_n"], df["desc_n"])]
    df["claros_reg"] = ["; ".join(c) for c, _ in reg]
    df["debiles_reg"] = ["; ".join(w) for _, w in reg]
    df = df[(df["claros_reg"] != "") | (df["debiles_reg"] != "")].copy()
    ro = [aciertos_estrictos(t) for t in df["objeto_del_contrato"]]
    rd = [aciertos_estrictos(t) for t in df["descripcion_del_proceso"]]
    df["claros"] = ["; ".join(dict.fromkeys(a[0] + b[0])) for a, b in zip(ro, rd)]
    df["debiles"] = ["; ".join(dict.fromkeys(a[1] + b[1])) if not (a[0] or b[0]) else "" for a, b in zip(ro, rd)]
    df["en_obj"] = [bool(a[0]) for a in ro]
    df["fuerte"] = df["claros"] != ""
    df["fuerte_reg"] = df["claros_reg"] != ""
    df["auto"] = [etiqueta_auto(o, d, p, e) if f else "d" for o, d, p, e, f in
                  zip(df["obj_n"], df["desc_n"], df["persona_servicios"], df["en_obj"], df["fuerte"])]
    en_obj_reg = [bool(aciertos(o)[0]) for o in df["obj_n"]]
    df["auto_reg"] = [etiqueta_auto(o, d, p, e) if f else "d" for o, d, p, e, f in
                      zip(df["obj_n"], df["desc_n"], df["persona_servicios"], en_obj_reg, df["fuerte_reg"])]
    df["atl"] = df["departamento"].eq(ATL)
    df["muestra"] = False
    df["nombre_entidad"] = df["nombre_entidad"]
    df["nit_entidad"] = df["nit_de_la_entidad"].astype(str)
    df["tipo_de_contrato"] = df["tipo_de_contrato"]
    df["urlproceso"] = df["ruta_proceso_en_secop_i"].map(lambda u: u.get("url") if isinstance(u, dict) else u)
    df["proceso_de_compra"] = df["numero_de_constancia"]
    df["estado_contrato"] = df["estado_del_proceso"]
    df["codigo_de_categoria_principal"] = df["id_clase"]
    df["plataforma"] = "SECOP I"
    cols = ["id_contrato", "departamento", "nombre_entidad", "nit_entidad", "orden", "anio", "valor",
            "tipo_de_contrato", "persona_servicios", "claros", "debiles", "fuerte", "auto", "claros_reg",
            "fuerte_reg", "auto_reg", "muestra", "atl", "proceso_de_compra", "estado_contrato",
            "codigo_de_categoria_principal", "urlproceso", "plataforma"]
    df[cols + ["objeto_del_contrato", "descripcion_del_proceso"]].to_csv(CRUDOS / "aciertos_s1.csv", index=False,
                                                                         encoding="utf-8")
    a = df[df["atl"]]
    r = a[cols].copy()
    r["objeto"] = a["objeto_del_contrato"].map(limpia)
    r["descripcion"] = a["descripcion_del_proceso"].map(limpia)
    r.sort_values(["anio", "id_contrato"]).to_csv(CRUDOS / "revision_atlantico_s1.csv", index=False, encoding="utf-8")
    print("SECOP I aciertos:", len(df), "claros (revisada):", int(df["fuerte"].sum()), "Atlántico:", len(a),
          "años:", sorted(df["anio"].dropna().unique().tolist()))


if __name__ == "__main__":
    main()
