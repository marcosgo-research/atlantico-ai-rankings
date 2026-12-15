"""Cámara de Comercio de Barranquilla en SECOP (docs/datos_secop.md, sección 8).

1. Como entidad contratante, por nombre, en SECOP II y SECOP I.
2. Como contratista de entidades públicas, por su NIT de persona jurídica (890102010), en SECOP II.
   Excepción acotada a la regla de columnas: el NIT de una persona jurídica se usa en el filtro y se pide el
   nombre del contratista solo para filas con tipo de documento NIT, para confirmar que el NIT es el de la
   Cámara. No se pide ni guarda ningún dato de personas naturales.

Uso: python -I src/secop/camara.py
"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import socrata  # noqa: E402
from terminos import aciertos_estrictos  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
RES = RAIZ / "results" / "secop"
NIT = "890102010"
NOMBRES = ["%CAMARA DE COMERCIO%", "%CÁMARA DE COMERCIO%", "%CAMARA COMERCIO%", "%CCB%"]


def _directa(dataset: str, params: dict, timeout: int = 250):
    url = socrata.BASE.format(id=dataset) + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": socrata.UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> None:
    out = {}
    w2 = " OR ".join(f"upper(nombre_entidad) like '{n}'" for n in NOMBRES)
    out["entidad_secop2"] = socrata.guardada("camara_ent_s2", {
        "$select": "nombre_entidad, nit_entidad, departamento, ciudad, orden, count(*) as n",
        "$where": w2, "$group": "nombre_entidad, nit_entidad, departamento, ciudad, orden"}, timeout=250)
    w1 = " OR ".join(f"upper(nombre_entidad) like '{n}'" for n in NOMBRES)
    try:
        out["entidad_secop1"] = socrata.guardada("camara_ent_s1", {
            "$select": "nombre_entidad, nit_de_la_entidad, departamento_entidad, count(*) as n",
            "$where": f"({w1}) AND anno_firma_contrato in ('2023','2024','2025','2026')",
            "$group": "nombre_entidad, nit_de_la_entidad, departamento_entidad"},
            dataset="f789-7hwg", timeout=400, reintentos=1)
    except RuntimeError as e:
        out["entidad_secop1"] = f"sin respuesta: {e}"
    out["entidad_secop2_por_nit"] = socrata.guardada("camara_nit_s2", {
        "$select": "nombre_entidad, departamento, count(*) as n", "$where": f"nit_entidad in ({NIT}, {NIT}1)",
        "$group": "nombre_entidad, departamento"}, timeout=250)
    # Como contratista (solo persona jurídica, por NIT).
    nombre = _directa("jbjy-vk9h", {
        "$select": "proveedor_adjudicado, departamento, count(*) as n",
        "$where": f"documento_proveedor in ('{NIT}', '{NIT}1', '{NIT}-1') AND tipodocproveedor = 'NIT'",
        "$group": "proveedor_adjudicado, departamento"})
    out["como_contratista_nombre_y_departamento"] = nombre
    filas = _directa("jbjy-vk9h", {
        "$select": "nombre_entidad, departamento, id_contrato, fecha_de_firma, valor_del_contrato, "
                   "objeto_del_contrato, descripcion_del_proceso, urlproceso",
        "$where": f"documento_proveedor in ('{NIT}', '{NIT}1', '{NIT}-1') AND tipodocproveedor = 'NIT'",
        "$limit": 5000, "$order": "id_contrato"})
    lista = []
    for c in filas:
        cl = list(dict.fromkeys(aciertos_estrictos(c.get("objeto_del_contrato"))[0]
                                + aciertos_estrictos(c.get("descripcion_del_proceso"))[0]))
        u = c.get("urlproceso")
        lista.append({"entidad": c.get("nombre_entidad"), "departamento": c.get("departamento"),
                      "id_contrato": c.get("id_contrato"), "anio": (c.get("fecha_de_firma") or "")[:4],
                      "valor": c.get("valor_del_contrato"), "terminos_ia": cl,
                      "url": u.get("url") if isinstance(u, dict) else u})
    out["como_contratista_contratos"] = lista
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "camara_comercio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    por_anio = {}
    for f in lista:
        por_anio.setdefault(f["anio"], [0, 0])
        por_anio[f["anio"]][0] += 1
        por_anio[f["anio"]][1] += bool(f["terminos_ia"])
    print("entidad SECOP II (nombre):", out["entidad_secop2"])
    print("entidad SECOP II (NIT):", out["entidad_secop2_por_nit"])
    print("entidad SECOP I (nombre):", out["entidad_secop1"])
    print("como contratista:", nombre)
    print("contratos como contratista por año [total, con término de IA]:", dict(sorted(por_anio.items())))


if __name__ == "__main__":
    main()
