"""Filtra los candidatos de SECOP II, aplica la clasificación automática (a/b/c/d) y prepara la revisión
manual. Ver docs/datos_secop.md, secciones 4 y 5.

Uso: python -I src/secop/clasifica.py
Lee data/raw/secop/cand_*.json; escribe data/raw/secop/aciertos.csv (con texto, fuera de git) y
data/raw/secop/revision_*.csv (para la lectura manual; fuera de git porque algunos objetos nombran personas).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from terminos import aciertos, aciertos_estrictos, normaliza, posicion  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
CRUDOS = RAIZ / "data" / "raw" / "secop"
RES = RAIZ / "results" / "secop"
SEMILLA = 20261215
N_MUESTRA = 250
ATL = "Atlántico"
PERSONA = {"Cédula de Ciudadanía", "Cédula de Extranjería", "Pasaporte", "Permiso por Protección Temporal",
           "Permiso especial de permanencia", "Tarjeta de Identidad", "Registro Civil"}
SERV_PERSONALES = "Servicios profesionales y apoyo a la gestión"

# Señales para la clasificación automática (sobre texto normalizado).
# Señales para la clasificación automática (sobre texto normalizado). Versión 2 (2026-12-15): ajustada
# solo con aciertos de fuera del Atlántico y fuera de la muestra; ver docs/datos_secop.md, sección 9.
B = (r"\b(?:CAPACITA|FORMACION|FORMAR\b|FORMATIV|CURSOS?\b|DIPLOMADO|TALLER|SEMINARIO|CONFERENCI|"
     r"FORO\b|CONGRESO|FERIA\b|BOOTCAMP|HACKAT|SENSIBILIZ|PROMOCION|PROMOVER|DIVULGA|SOCIALIZA|ENSENANZA|"
     r"ENSENAR|ALFABETIZ|ESTUDIANTES|DOCENTES|MAESTROS|COLEGIOS|INSTITUCIONES EDUCATIVAS|CATEDRA|PEDAGOG|"
     r"BECAS?\b|ACADEMIA|ENTRENAMIENTO EN|COMPETENCIAS|APROPIACION|ESTUDIO SOBRE|POLITICA PUBLICA|"
     r"GOBERNANZA|ETICA|USO RESPONSABLE|GUIA\b|ROBOTICA EDUCATIVA|SEMILLEROS?|OLIMPIADA|"
     r"CONCURSO|RETOS?\b|CAMPAMENTO|PROGRAMAS? ACADEMIC|REGISTRO CALIFICADO|LABORATORIOS? DE LA FACULTAD|"
     r"INSTRUCTOR|FOMENTA|BUENAS PRACTICAS|DISENO CURRICULAR|AGENDA)")
A = (r"\b(?:ADQUISICION|ADQUIRIR|COMPRA|LICENCI|SUSCRIPCION|SOFTWARE|PLATAFORMA|DESARROLL|IMPLEMENT|"
     r"SOLUCION|HERRAMIENTA|SISTEMA|MODELO|CHAT ?BOT|ASISTENTE|ALGORITMO|AUTOMATIZ|AUTOMATIC|ANALITICA|NUBE\b|API\b|"
     r"INTEGRACION|INTEGRAR|PILOTO|PROTOTIPO|APLICACION|CAMARAS|VIDEOVIGILANCIA|RECONOCIMIENTO|DETECCION|"
     r"PREDICCION|PREDICTIV|CLASIFICACION AUTOMATICA|ENTRENAMIENTO DE|DESPLIEGUE|DESPLEGAR|ARQUITECTURA|"
     r"COMPONENTE|ETIQUETADO|PROCESAMIENTO|SERVICIO DE|SERVICIOS DE|DISENO)")
# Otros temas que, si aparecen varios junto a la IA, indican una lista de temas (no se cuenta analítica).
LISTA = (r"\b(?:BIG DATA|BLOCKCHAIN|CADENA DE BLOQUES|INTERNET DE LAS COSAS|IOT|TRANSFORMACION DIGITAL|"
         r"CUARTA REVOLUCION|4RI|REALIDAD VIRTUAL|REALIDAD AUMENTADA|COMPUTACION EN LA NUBE|CIBERSEGURIDAD|"
         r"METAVERSO|ROBOTICA|TECNOLOGIAS EMERGENTES|INDUSTRIA 4 0|OFIMATICA|PROGRAMACION DE SOFTWARE|"
         r"DISENO WEB|GOBIERNO DIGITAL|SEGURIDAD INFORMATICA|COMPETENCIAS DIGITALES|DATOS ABIERTOS|PETI)\b")
MEDIO = (r"\b(?:MEDIANTE|HACIENDO USO DE|CON EL USO DE|UTILIZANDO|USANDO|"
         r"APOYAD[OA]S? EN|APOYANDOSE EN|CON APOYO DE|CON AYUDA DE|INCORPORANDO|ARTICULANDO|"
         r"A TRAVES DE (?:HERRAMIENTAS|EL USO|LAS HERRAMIENTAS)|ASISTID[OA] POR)\b")
# La IA está en el nombre de un proyecto, programa, línea o grupo, no en lo que se contrata.
NOMBRE = (r"\b(?:PROYECTO|PROGRAMA|LINEA|GRUPO|NODO|MACROPROYECTO|INICIATIVA)\b(?: (?:DE INVESTIGACION|"
          r"DENOMINADO|TITULADO|LLAMADO|DE TICS?|DE ARQUITECTURA INSTITUCIONAL TI))?")
# Verbos de compra o construcción al inicio del objeto.
INICIO_A = (r"^(?:\S+ ){0,6}(?:ADQUI|COMPRA|LICENCI|SUSCRIP|RENOVA|PROVEER|SUMINISTR|"
            r"CONTRATAR (?:EL|LA|LOS|UN|UNA) (?:SERVICIO|SOLUCION|PLATAFORMA|SISTEMA))")


def limpia(texto: str | None) -> str:
    """Texto para guardar en results: sin cifras de 6 o más dígitos (posibles documentos)."""
    if not texto:
        return ""
    t = re.sub(r"\d[\d\.\-]{5,}\d", "[núm]", texto)
    return re.sub(r"\s+", " ", t).strip()


def carga() -> pd.DataFrame:
    filas = []
    for f in sorted(CRUDOS.glob("cand_*_*.json")):
        filas.extend(json.loads(f.read_text(encoding="utf-8")))
    df = pd.DataFrame(filas)
    df["valor"] = pd.to_numeric(df["valor_del_contrato"], errors="coerce")
    df["anio"] = df["fecha_de_firma"].str[:4].astype(int)
    df = df.sort_values("ultima_actualizacion").drop_duplicates("id_contrato", keep="last")
    df["persona_servicios"] = (df["justificacion_modalidad_de"].eq(SERV_PERSONALES)
                               & df["tipodocproveedor"].isin(PERSONA))
    df["nacional"] = df["orden"].eq("Nacional")
    df["urlproceso"] = df["urlproceso"].map(lambda u: u.get("url") if isinstance(u, dict) else u)
    return df


def etiqueta_auto(obj: str, desc: str, persona: bool, en_obj: bool) -> str:
    """Reglas fijas, iguales para todos los departamentos. obj y desc ya normalizados; en_obj dice si
    el término claro está en el objeto (si no, se usa la descripción)."""
    texto = obj if en_obj else desc
    p = posicion(texto)
    if p < 0:
        return "c"
    antes, ventana = texto[max(0, p - 200): p], texto[max(0, p - 120): p + 160]
    if len(set(re.findall(LISTA, texto))) >= 2:
        return "c"
    if re.search(MEDIO + r"(?:\s\S+){0,6}\s?$", antes) and not re.search(INICIO_A, texto):
        return "c"
    if re.search(r"\bPROYECTO DE INVESTIGACION\b", texto[max(0, p - 300): p]) and not re.search(INICIO_A, texto):
        return "c"
    if re.search(NOMBRE + r"(?:\s\S+){0,8}\s?$", antes) and (persona or re.search(r"\bAPOY|\bMARCO DE", antes)):
        return "c"
    if re.search(B, ventana):
        return "b"
    if re.search(INICIO_A, texto):
        return "a"
    if persona and p >= 200 and not re.search(A, texto[max(0, p - 70): p]):
        return "c"
    if re.search(A, ventana):
        return "a"
    return "c"


def main() -> None:
    df = carga()
    df["obj_n"] = df["objeto_del_contrato"].map(normaliza)
    df["desc_n"] = df["descripcion_del_proceso"].map(normaliza)
    res = [aciertos(o + " | " + d) for o, d in zip(df["obj_n"], df["desc_n"])]
    df["claros_reg"] = ["; ".join(c) for c, _ in res]
    df["debiles_reg"] = ["; ".join(w) for _, w in res]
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
    df = df[(df["anio"] >= 2019)]
    df["atl"] = df["departamento"].eq(ATL)

    # Muestra de evaluación: se fija antes de ajustar reglas (semilla fija, marco = aciertos fuera del Atlántico).
    marco = df.loc[~df["atl"]].sort_values("id_contrato")
    rng = np.random.default_rng(SEMILLA)
    idx = rng.choice(len(marco), size=min(N_MUESTRA, len(marco)), replace=False)
    df["muestra"] = df["id_contrato"].isin(marco.iloc[np.sort(idx)]["id_contrato"])

    cols = ["id_contrato", "departamento", "nombre_entidad", "nit_entidad", "orden", "anio", "valor",
            "tipo_de_contrato", "persona_servicios", "claros", "debiles", "fuerte", "auto", "claros_reg",
            "fuerte_reg", "auto_reg", "muestra", "atl",
            "proceso_de_compra", "estado_contrato", "codigo_de_categoria_principal", "urlproceso"]
    df[cols + ["objeto_del_contrato", "descripcion_del_proceso"]].to_csv(
        CRUDOS / "aciertos.csv", index=False, encoding="utf-8")
    RES.mkdir(parents=True, exist_ok=True)
    for nombre, sub in (("atlantico", df[df["atl"]]), ("muestra", df[df["muestra"]])):
        r = sub[cols].copy()
        r["objeto"] = sub["objeto_del_contrato"].map(limpia)
        r["descripcion"] = sub["descripcion_del_proceso"].map(limpia)
        r.sort_values(["anio", "id_contrato"]).to_csv(CRUDOS / f"revision_{nombre}.csv", index=False,
                                                       encoding="utf-8")
    print("aciertos:", len(df), "fuertes (registrada/revisada):", int(df["fuerte_reg"].sum()),
          int(df["fuerte"].sum()), "Atlántico:", int(df["atl"].sum()),
          "muestra:", int(df["muestra"].sum()))


if __name__ == "__main__":
    main()
