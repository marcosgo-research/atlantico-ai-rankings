"""Texto del manual de recolección de la ECV (2021-2025) para la pregunta I6 (actividades en internet).

El PDF está a dos columnas; se separan por la columna vacía más común de cada página y se lee la izquierda y luego la
derecha. Para cada opción se extrae su viñeta ("· Opción: ...") y se compara entre años seguidos, sin espacios ni
guiones de corte. Salida: results/fiabilidad/manual_I6.txt (texto por año) y manual_I6_comparacion.csv.
Uso: python -I src/fiabilidad/manuales.py
"""
import difflib
import re
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DOC = RAIZ / "data/raw/ecv_previas/docs"
OUT = RAIZ / "results/fiabilidad"
VINETA = {"info": "Obtener información", "correo": "Enviar o recibir correos", "banca": "Banca electrónica",
          "tramites": "Trámites con entidades del gobierno", "video": "elevisión", "buscar_trabajo": "Buscar trabajo",
          "nube": "Servicios en la nube", "vender": "Vender productos", "trabajar": "Trabajar"}


def columnas(lineas):
    """Separa un bloque de líneas a dos columnas por la posición con más líneas en blanco en ella."""
    mejor, pm = -1, 60
    for p in range(44, 72):
        c = sum(1 for l in lineas if len(l) <= p or l[p - 1:p + 1] == "  ")
        if c > mejor:
            mejor, pm = c, p
    izq = [l[:pm].rstrip() for l in lineas]
    der = [l[pm:].strip() for l in lineas]
    return izq + der


def texto_manual(y):
    raw = (DOC / f"u_manual{y}.txt").read_text(encoding="utf-8", errors="ignore")
    paginas = raw.split("\f") if "\f" in raw else [raw]
    out = []
    for p in paginas:
        out += columnas(p.splitlines())
    t = "\n".join(out)
    t = re.sub(r"-\n\s*", "", t)  # palabras cortadas
    t = re.sub(r"\s+", " ", t)
    # pies de página y notas al pie que el PDF intercala en el texto
    t = re.sub(r"\d{1,3} MANUAL DE RECOLECCI\S* Y CONCEPTOS B\S*SICOS \d{4}", " ", t)
    t = re.sub(r"\d{1,3} ENCUESTA NACIONAL DE CALIDAD DE VIDA - ECV \d{4}", " ", t)
    t = re.sub(r"\d{1,2} Decreto 1151 de 2008, art\S*culo 2\.", " ", t)
    return re.sub(r"\s+", " ", t)


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def main():
    seccion, filas = {}, []
    for y in range(2021, 2026):
        t = texto_manual(y)
        i = t.find("servicios o actividades utiliza")
        j = t.find("principal razón por la que", i)
        s = t[i - 40:j + 60] if i >= 0 else ""
        seccion[y] = s
    txt = []
    for y, s in seccion.items():
        txt.append(f"\n######## {y} ({len(s)} caracteres)\n{s}")
    (OUT / "manual_I6.txt").write_text("\n".join(txt), encoding="utf-8")
    vin = {}
    for y, s in seccion.items():
        partes = re.split(r"\s·\s|\s\d{1,2}\.\s(?=[A-ZÁÉÍÓÚ])", s)
        for k, clave in VINETA.items():
            cand = [p for p in partes if clave.lower() in p[:80].lower()]
            if k == "trabajar":
                cand = [p for p in cand if p.lower().startswith("trabajar")]
            vin[(y, k)] = cand[0].strip() if cand else ""
    for k in VINETA:
        for y in range(2022, 2026):
            a, b = vin[(y - 1, k)], vin[(y, k)]
            r = difflib.SequenceMatcher(None, norm(a), norm(b)).ratio() if a and b else float("nan")
            sa, sb = a.split(), b.split()
            dif = [f"{op}: '{' '.join(sa[i1:i2])}' -> '{' '.join(sb[j1:j2])}'" for op, i1, i2, j1, j2 in
                   difflib.SequenceMatcher(None, sa, sb).get_opcodes() if op != "equal"]
            filas.append((k, f"{y - 1}-{y}", norm(a) == norm(b), round(r, 3), " | ".join(dif)[:900], a, b))
    c = pd.DataFrame(filas, columns=["actividad", "par", "manual_identico", "similitud", "diferencias", "texto_antes",
                                     "texto_despues"])
    c.to_csv(OUT / "manual_I6_comparacion.csv", index=False, encoding="utf-8")
    print(c[["actividad", "par", "manual_identico", "similitud", "diferencias"]].to_string(index=False, max_colwidth=160))


if __name__ == "__main__":
    main()
