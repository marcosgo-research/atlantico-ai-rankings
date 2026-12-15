"""Audit 2: look for AI purchases by the Distrito de Barranquilla and the Gobernación del Atlántico
that the protocol's search terms could miss (assistants, analytics, ALBA, bots, named products...).

Queries datos.gov.co (SECOP II jbjy-vk9h and SECOP I f789-7hwg) for the two NITs, 2023-2026,
asking only for non-personal columns. Raw answers go to a scratch directory given on the command
line (never into the repository); only ids, matched term and the audit's label are kept.

Usage: python -I src/auditoria2/secop_omitidos.py <scratch_dir> query
       python -I src/auditoria2/secop_omitidos.py <scratch_dir> show
"""
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

NITS = {"890102018": "Distrito de Barranquilla", "890102006": "Gobernacion del Atlantico"}
UA = "Mozilla/5.0 (compatible; research-client)"
TERMS = ["%ASISTENTE VIRTUAL%", "%ALBA%", "%BOT%", "%ANALITICA%", "%ANALÍTICA%", "%PREDICTIV%",
         "%CIENCIA DE DATOS%", "%BIG DATA%", "%MINERIA DE DATOS%", "%MINERÍA DE DATOS%", "%RECONOCIMIENTO%",
         "%VIDEOANAL%", "%PLACAS%", "%OCR%", "%RPA%", "%AUTOMATIZ%", "%INTELIGENTE%", "%COGNITIV%",
         "%WATSON%", "%AZURE%", "%GEMINI%", "%CLAUDE%", "%OPENAI%", "%COPILOT%", "%GPT%", "%AGENTE VIRTUAL%",
         "%OMNICANAL%", "%CONVERSACIONAL%", "%LENGUAJE NATURAL%", "%TRANSCRIPCI%", "%INTELIGENCIA ART%",
         "%MACHINE%", "%APRENDIZAJE AUTOM%", "%ALGORITM%", "%BIOMETR%", "%CHAT%", "%SOFTWARE COMO SERVICIO%",
         "%SAAS%", "%(IA)%", "%I.A%"]
DS = {"S2": ("jbjy-vk9h", ["id_contrato", "nit_entidad", "fecha_de_firma", "valor_del_contrato", "estado_contrato",
                           "proceso_de_compra", "objeto_del_contrato", "descripcion_del_proceso", "urlproceso"],
             "nit_entidad", "fecha_de_firma >= '2023-01-01T00:00:00'", ["objeto_del_contrato", "descripcion_del_proceso"]),
      "S1": ("f789-7hwg", ["uid", "nit_de_la_entidad", "nombre_entidad", "fecha_de_firma_del_contrato", "cuantia_contrato",
                           "numero_de_constancia", "detalle_del_objeto_a_contratar", "objeto_del_contrato_a_la",
                           "ruta_proceso_en_secop_i", "anno_firma_contrato"],
             "nit_de_la_entidad", "anno_firma_contrato in ('2023','2024','2025','2026')",
             ["detalle_del_objeto_a_contratar", "objeto_del_contrato_a_la"])}


def get(dataset, params, timeout=300):
    url = f"https://www.datos.gov.co/resource/{dataset}.json?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from e


def norm(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().upper()
    return re.sub(r"\s+", " ", re.sub(r"[^\w()]", " ", t))


def query(scr):
    for plat, (ds, cols, nitcol, wdate, txt) in DS.items():
        for nit in NITS:
            f = scr / f"omit_{plat}_{nit}.json"
            if f.exists():
                continue
            likes = " OR ".join(f"upper({c}) like '{t}'" for c in txt for t in TERMS)
            nitv = nit if plat == "S2" else nit
            cond = f"{nitcol} = '{nitv}'" if plat == "S2" else f"{nitcol} like '{nitv}%'"
            w = f"{cond} AND {wdate} AND ({likes})"
            rows, off = [], 0
            while True:
                p = {"$select": ", ".join(cols), "$where": w, "$limit": 5000, "$offset": off, "$order": cols[0]}
                lote = get(ds, p)
                rows += lote
                if len(lote) < 5000:
                    break
                off += 5000
            f.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
            print(plat, NITS[nit], len(rows), flush=True)
            time.sleep(2)


def show(scr):
    rx = re.compile(r"ASISTENTE VIRTUAL|\bALBA\b|\bBOTS?\b|CHATBOT|ANALITICA|PREDICTIV|CIENCIA DE DATOS|BIG DATA|"
                    r"MINERIA DE DATOS|RECONOCIMIENTO (FACIAL|DE (VOZ|PLACAS|IMAGEN))|VIDEOANAL|LECTURA DE PLACAS|"
                    r"\bOCR\b|\bRPA\b|INTELIGENTE|COGNITIV|WATSON|AZURE|GEMINI|CLAUDE|OPENAI|COPILOT\b|GPT|"
                    r"AGENTE VIRTUAL|OMNICANAL|CONVERSACIONAL|LENGUAJE NATURAL|TRANSCRIPCION AUTOMATICA|"
                    r"INTELIGENCIA ARTIFICIAL|MACHINE LEARNING|APRENDIZAJE AUTOMATICO|ALGORITM|BIOMETRI|\(IA\)|\bI A\b")
    for plat, (ds, cols, nitcol, wdate, txt) in DS.items():
        for nit in NITS:
            rows = json.loads((scr / f"omit_{plat}_{nit}.json").read_text(encoding="utf-8"))
            seen = set()
            for r in rows:
                t = " | ".join(norm(r.get(c)) for c in txt)
                hits = sorted(set(m.group(0) for m in rx.finditer(t)))
                if not hits:
                    continue
                key = (t[:200])
                rid = r.get("id_contrato") or r.get("uid")
                val = r.get("valor_del_contrato") or r.get("cuantia_contrato")
                fe = (r.get("fecha_de_firma") or r.get("fecha_de_firma_del_contrato") or r.get("anno_firma_contrato") or "")[:10]
                dup = " (same text as above)" if key in seen else ""
                seen.add(key)
                print(f"{plat}|{NITS[nit][:9]}|{rid}|{fe}|{val}|{','.join(hits)}{dup}")
                if not dup:
                    print("   ", re.sub(r"\d{6,}", "#", t[:420]))


if __name__ == "__main__":
    scr = Path(sys.argv[1])
    scr.mkdir(parents=True, exist_ok=True)
    {"query": query, "show": show}[sys.argv[2]](scr)
