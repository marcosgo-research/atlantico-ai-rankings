"""SECOP I (datos.gov.co f789-7hwg): denominadores y candidatos, para completar la cobertura de SECOP II.
Ver docs/datos_secop.md, secciones 2 y 9. SECOP I y SECOP II son plataformas distintas: un contrato está
en una o en otra, así que sumarlas no cuenta dos veces.

Uso:
  python -I src/secop/secop1.py denominadores 2024
  python -I src/secop/secop1.py candidatos 2024
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from socrata import RAIZ, guardada, paginada  # noqa: E402

DS = "f789-7hwg"
SALIDA = RAIZ / "data" / "raw" / "secop"
TEXTO = ["detalle_del_objeto_a_contratar", "objeto_del_contrato_a_la"]
COLUMNAS = [
    "uid", "anno_firma_contrato", "orden_entidad", "nivel_entidad", "nombre_entidad", "nit_de_la_entidad",
    "departamento_entidad", "municipio_entidad", "modalidad_de_contratacion", "estado_del_proceso",
    "tipo_de_contrato", "tipo_identifi_del_contratista", "numero_de_constancia", "numero_de_contrato",
    "detalle_del_objeto_a_contratar", "objeto_del_contrato_a_la", "fecha_de_firma_del_contrato",
    "cuantia_contrato", "ruta_proceso_en_secop_i", "id_clase",
]
GRUPO = "departamento_entidad, orden_entidad, tipo_de_contrato, modalidad_de_contratacion, tipo_identifi_del_contratista"


def denominadores(y: int) -> None:
    w = f"anno_firma_contrato='{y}'"
    n = guardada(f"s1den_n_{y}", {"$select": f"{GRUPO}, count(*) as n", "$where": w, "$group": GRUPO,
                                  "$limit": 50000}, dataset=DS, timeout=400, reintentos=1)
    v = guardada(f"s1den_v_{y}", {"$select": f"{GRUPO}, count(*) as n_v, sum(cuantia_contrato) as valor",
                                  "$where": f"{w} AND cuantia_contrato > 0 AND cuantia_contrato <= 1000000000000",
                                  "$group": GRUPO, "$limit": 50000}, dataset=DS, timeout=400, reintentos=1)
    (SALIDA / f"s1_denominadores_{y}.json").write_text(json.dumps({"n": n, "v": v}, ensure_ascii=False),
                                                       encoding="utf-8")
    print(y, "grupos", len(n), "filas", sum(int(r["n"]) for r in n))


def candidatos(y: int) -> None:
    from descarga import AMPLIOS
    partes = [f"upper({c}) like '{p.replace(chr(39), chr(39) * 2)}'" for c in TEXTO for p in AMPLIOS]
    filas = paginada(f"s1cand_{y}", {"$select": ", ".join(COLUMNAS),
                                     "$where": f"anno_firma_contrato='{y}' AND (" + " OR ".join(partes) + ")"},
                     orden="uid", pagina=5000, dataset=DS, timeout=400, reintentos=1)
    (SALIDA / f"s1_cand_{y}.json").write_text(json.dumps(filas, ensure_ascii=False), encoding="utf-8")
    print(y, "candidatos amplios SECOP I:", len(filas))


def camaras() -> None:
    """Contratos de cámaras de comercio en SECOP I por departamento y año (para quitarlos del denominador)."""
    w = ("(upper(nombre_entidad) like '%CAMARA DE COMERCIO%' OR upper(nombre_entidad) like '%CÁMARA DE COMERCIO%') "
         "AND anno_firma_contrato in ('2019','2020','2021','2022','2023','2024','2025','2026')")
    g = "departamento_entidad, anno_firma_contrato, nombre_entidad"
    n = guardada("s1cam_n", {"$select": f"{g}, count(*) as n", "$where": w, "$group": g, "$limit": 50000},
                 dataset=DS, timeout=400, reintentos=1)
    v = guardada("s1cam_v", {"$select": f"{g}, count(*) as n_v, sum(cuantia_contrato) as valor",
                             "$where": f"{w} AND cuantia_contrato > 0 AND cuantia_contrato <= 1000000000000",
                             "$group": g, "$limit": 50000}, dataset=DS, timeout=400, reintentos=1)
    (SALIDA / "s1_camaras.json").write_text(json.dumps({"n": n, "v": v}, ensure_ascii=False), encoding="utf-8")
    print("cámaras: grupos", len(n), "filas", sum(int(r["n"]) for r in n))


if __name__ == "__main__":
    if sys.argv[1] == "camaras":
        camaras()
        sys.exit()
    tipo, *anios = sys.argv[1:]
    for a in anios:
        if (SALIDA / f"s1_{'denominadores' if tipo == 'denominadores' else 'cand'}_{a}.json").exists():
            continue
        try:
            {"denominadores": denominadores, "candidatos": candidatos}[tipo](int(a))
        except RuntimeError as e:
            print(a, "sin terminar:", str(e)[:100], flush=True)
