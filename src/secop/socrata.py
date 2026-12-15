"""Cliente mínimo para la API Socrata de datos.gov.co (SECOP II).

Solo pide las columnas que se le indican. Nunca se piden nombres de personas, números de documento
ni cuentas bancarias: ver docs/datos_secop.md. Cada respuesta se guarda en disco antes de seguir, así
que una descarga cortada se reanuda donde quedó.
"""
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://www.datos.gov.co/resource/{id}.json"
UA = "Mozilla/5.0 (compatible; research-client)"
RAIZ = Path(__file__).resolve().parents[2]
CACHE = RAIZ / "data" / "raw" / "secop" / "cache"

# Columnas que nunca se piden (datos personales). Se comprueba en cada consulta.
PROHIBIDAS = {
    "documento_proveedor", "proveedor_adjudicado", "nombre_representante_legal",
    "identificaci_n_representante_legal", "tipo_de_identificaci_n_representante_legal",
    "nacionalidad_representante_legal", "domicilio_representante_legal", "g_nero_representante_legal",
    "nombre_del_banco", "tipo_de_cuenta", "n_mero_de_cuenta", "nombre_ordenador_del_gasto",
    "n_mero_de_documento_ordenador_del_gasto", "tipo_de_documento_ordenador_del_gasto",
    "nombre_supervisor", "n_mero_de_documento_supervisor", "tipo_de_documento_supervisor",
    "nombre_ordenador_de_pago", "n_mero_de_documento_ordenador_de_pago",
    "tipo_de_documento_ordenador_de_pago", "codigo_proveedor", "nom_raz_social_contratista",
}


def _comprueba(params: dict) -> None:
    sel = params.get("$select", "")
    if not sel:
        raise ValueError("toda consulta debe nombrar sus columnas en $select")
    texto = sel + " " + params.get("$where", "") + " " + params.get("$group", "")
    for c in PROHIBIDAS:
        if re.search(rf"\b{c}\b", texto):
            raise ValueError(f"columna personal pedida: {c}")


def consulta(params: dict, dataset: str = "jbjy-vk9h", reintentos: int = 4, timeout: int = 100):
    """Una consulta, con tiempo máximo por intento y pocos reintentos."""
    _comprueba(params)
    url = BASE.format(id=dataset) + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    ultimo = None
    esperas_429 = 0
    i = 0
    while i < reintentos:
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace")[:300]
            if e.code == 400:
                raise RuntimeError(f"consulta inválida: {cuerpo}") from e
            if e.code == 429 and esperas_429 < 4:
                esperas_429 += 1
                print("  demasiadas consultas; espera 30 s", flush=True)
                time.sleep(30)
                continue
            ultimo = f"HTTP {e.code} {cuerpo}"
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            ultimo = repr(e)
        i += 1
        print(f"  reintento {i}: {ultimo[:200]}", flush=True)
        if i < reintentos:
            time.sleep(8 * i)
    raise RuntimeError(f"la API no respondió: {ultimo}")


def guardada(nombre: str, params: dict, dataset: str = "jbjy-vk9h", **kw):
    """Consulta con caché en disco: si ya está guardada, no se repite."""
    _comprueba(params)
    CACHE.mkdir(parents=True, exist_ok=True)
    clave = hashlib.sha1(json.dumps([dataset, params], sort_keys=True).encode()).hexdigest()[:10]
    f = CACHE / f"{nombre}_{clave}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    datos = consulta(params, dataset=dataset, **kw)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    tmp.replace(f)
    return datos


def paginada(nombre: str, params: dict, orden: str, pagina: int = 5000, dataset: str = "jbjy-vk9h", **kw):
    """Todas las filas, por páginas guardadas una a una, con orden estable."""
    filas, offset = [], 0
    while True:
        p = dict(params, **{"$order": orden, "$limit": pagina, "$offset": offset})
        lote = guardada(f"{nombre}_p{offset // pagina:04d}", p, dataset=dataset, **kw)
        filas.extend(lote)
        if len(lote) < pagina:
            return filas
        offset += pagina
