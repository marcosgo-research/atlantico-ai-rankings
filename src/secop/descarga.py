"""Descarga de SECOP II para el paso 5 (ver docs/datos_secop.md).

Uso (cada orden tarda pocos minutos y guarda cada página; se puede repetir sin perder lo hecho):
  python -I src/secop/descarga.py denominadores 2023
  python -I src/secop/descarga.py entidades 2023
  python -I src/secop/descarga.py candidatos 2023
  python -I src/secop/descarga.py cobertura
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from socrata import RAIZ, guardada, paginada  # noqa: E402

SALIDA = RAIZ / "data" / "raw" / "secop"
ESTADOS_FUERA = "estado_contrato not in ('Borrador', 'Cancelado')"
VALOR_OK = "valor_del_contrato > 0 AND valor_del_contrato <= 1000000000000"

COLUMNAS = [
    "nombre_entidad", "nit_entidad", "departamento", "ciudad", "orden", "sector", "proceso_de_compra",
    "id_contrato", "referencia_del_contrato", "estado_contrato", "codigo_de_categoria_principal",
    "descripcion_del_proceso", "objeto_del_contrato", "tipo_de_contrato", "modalidad_de_contratacion",
    "justificacion_modalidad_de", "tipodocproveedor", "fecha_de_firma", "valor_del_contrato", "urlproceso",
    "ultima_actualizacion",
]

# Patrones amplios para el servidor (LIKE sobre upper()); el filtro fino se hace en local.
AMPLIOS = [
    "%ARTIFIC%", "%GPT%", "%OPENAI%", "%OPEN AI%", "%COPILOT%", "%GEMINI%",
    "%APRENDIZAJE AUTOM%", "%APRENDIZAJE DE M%QUINA%", "%APRENDIZAJE PROFUNDO%", "%MACHINE LEARNING%",
    "%DEEP LEARNING%", "%NEURONAL%", "%VISI%N POR COMPUTADO%", "%MODELO% DE LENGUAJE%",
    "%LENGUAJE NATURAL%", "%LANGUAGE MODEL%", "%LLM%", "%NLP%", "%CHATBOT%", "%CHAT BOT%",
    "%CONVERSACIONAL%", "%ASISTENTE% VIRTUAL%",
    "% IA %", "% IA,%", "% IA.%", "% IA;%", "% IA:%", "% IA)%", "%(IA%", "%\"IA%", "% IA-%", "%-IA %",
    "%/IA%", "% IA/%", "%I.A.%", "%I.A %", "% IA", "IA %",
]


def _texto_like() -> str:
    partes = []
    for campo in ("objeto_del_contrato", "descripcion_del_proceso"):
        for p in AMPLIOS:
            partes.append(f"upper({campo}) like '{p.replace(chr(39), chr(39) * 2)}'")
    return "(" + " OR ".join(partes) + ")"


def _anio(y: int) -> str:
    return f"fecha_de_firma >= '{y}-01-01T00:00:00' AND fecha_de_firma < '{y + 1}-01-01T00:00:00'"


def _mes(y: int, m: int) -> str:
    fin = f"{y + 1}-01-01" if m == 12 else f"{y}-{m + 1:02d}-01"
    return f"fecha_de_firma >= '{y}-{m:02d}-01T00:00:00' AND fecha_de_firma < '{fin}T00:00:00'"


def denominadores(y: int, mes: int | None = None) -> None:
    grupo = "departamento, orden, justificacion_modalidad_de, tipodocproveedor"
    periodo, y = (_anio(y), str(y)) if mes is None else (_mes(y, mes), f"{y}_{mes:02d}")
    base = f"{periodo} AND {ESTADOS_FUERA}"
    n = paginada(f"den_n_{y}", {"$select": f"{grupo}, count(*) as n, count(distinct id_contrato) as n_id",
                                 "$where": base, "$group": grupo}, orden=grupo)
    v = paginada(f"den_v_{y}", {"$select": f"{grupo}, count(*) as n_v, sum(valor_del_contrato) as valor",
                                 "$where": f"{base} AND {VALOR_OK}", "$group": grupo}, orden=grupo)
    (SALIDA / f"denominadores_{y}.json").write_text(json.dumps({"n": n, "v": v}, ensure_ascii=False),
                                                    encoding="utf-8")
    print(y, "grupos:", len(n), len(v), "contratos:", sum(int(r["n"]) for r in n))


def entidades(y: int, mes: int | None = None) -> None:
    grupo = "nit_entidad, departamento, orden"
    periodo, y = (_anio(y), str(y)) if mes is None else (_mes(y, mes), f"{y}_{mes:02d}")
    base = f"{periodo} AND {ESTADOS_FUERA}"
    n = paginada(f"ent_n_{y}", {"$select": f"{grupo}, count(*) as n", "$where": base, "$group": grupo},
                 orden=grupo)
    v = paginada(f"ent_v_{y}", {"$select": f"{grupo}, sum(valor_del_contrato) as valor",
                                 "$where": f"{base} AND {VALOR_OK}", "$group": grupo}, orden=grupo)
    (SALIDA / f"entidades_{y}.json").write_text(json.dumps({"n": n, "v": v}, ensure_ascii=False),
                                                encoding="utf-8")
    print(y, "entidades:", len(n))


def candidatos(y: int, mes: int | None = None) -> None:
    if mes is None:
        filtro, nombre = _anio(y), f"cand_{y}"
    else:
        filtro, nombre = _mes(y, mes), f"cand_{y}_{mes:02d}"

    def baja(nom, filt):
        return paginada(nom, {"$select": ", ".join(COLUMNAS),
                              "$where": f"{filt} AND {ESTADOS_FUERA} AND {_texto_like()}"},
                        orden="id_contrato", pagina=2000, timeout=110, reintentos=1)

    if mes is None:
        filas = baja(nombre, filtro)
    else:
        # Mes en cuatro tramos de días: cada consulta es más corta y se guarda por separado.
        fin = f"{y + 1}-01-01" if mes == 12 else f"{y}-{mes + 1:02d}-01"
        cortes = [f"{y}-{mes:02d}-01", f"{y}-{mes:02d}-08", f"{y}-{mes:02d}-16", f"{y}-{mes:02d}-24", fin]
        filas = []
        for i in range(4):
            f_i = f"fecha_de_firma >= '{cortes[i]}T00:00:00' AND fecha_de_firma < '{cortes[i + 1]}T00:00:00'"
            filas.extend(baja(f"{nombre}_t{i}", f_i))
    (SALIDA / f"{nombre}.json").write_text(json.dumps(filas, ensure_ascii=False), encoding="utf-8")
    print(nombre, "candidatos amplios:", len(filas))


def lote(tipo: str, anios: list[int], limite_s: float = 420) -> None:
    """Recorre meses de varios años y para antes del límite; lo hecho queda guardado."""
    import time
    t0 = time.time()
    for y in anios:
        for m in range(1, 13):
            pref = {"candidatos": "cand", "denominadores": "denominadores", "entidades": "entidades"}[tipo]
            if (SALIDA / f"{pref}_{y}_{m:02d}.json").exists():
                continue
            if time.time() - t0 > limite_s:
                print("límite de tiempo; se sigue en la próxima orden")
                return
            try:
                {"candidatos": candidatos, "denominadores": denominadores, "entidades": entidades}[tipo](y, m)
            except RuntimeError as e:
                print(f"{y}-{m:02d} sin terminar ({str(e)[:80]}); se reintenta en la próxima orden", flush=True)
    print("lote completo:", tipo, anios)


def cobertura() -> None:
    r = guardada("cobertura_integrado", {
        "$select": "origen, date_extract_y(fecha_de_firma_del_contrato) as y, count(*) as n",
        "$where": "fecha_de_firma_del_contrato >= '2019-01-01T00:00:00'",
        "$group": "origen, y", "$order": "origen, y"}, dataset="rpmr-utcd", timeout=200)
    (SALIDA / "cobertura_integrado.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    for x in r:
        print(x)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    orden, *args = sys.argv[1:]
    if orden == "lote":
        lote(args[0], [int(a) for a in args[1:]])
    elif orden == "candidatos":
        candidatos(int(args[0]), int(args[1]) if len(args) > 1 else None)
    elif orden == "cobertura":
        cobertura()
    else:
        f = {"denominadores": denominadores, "entidades": entidades}[orden]
        f(int(args[0]), *[int(a) for a in args[1:]])
