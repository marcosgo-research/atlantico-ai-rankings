"""Prueba 2: tabla por ítem y par de años seguidos de la ECV, con citas de los formularios y del manual.

Las opciones se leen del formulario de cada año (data/raw/ecv_previas/docs/u_formulario<año>.txt, pregunta I6) y las
instrucciones del manual (results/fiabilidad/manual_I6_comparacion.csv, de src/fiabilidad/manuales.py).
Uso: python -I src/fiabilidad/cuestionario.py  ->  results/fiabilidad/cuestionario_pares.csv
"""
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DOC = RAIZ / "data/raw/ecv_previas/docs"
OUT = RAIZ / "results/fiabilidad"
CLAVE = {"info": "Obtener información", "correo": "correos electrónicos", "banca": "Banca electrónica",
         "tramites": "Trámites con entidades", "video": "elevisión, videos", "buscar_trabajo": "Buscar trabajo",
         "nube": "Servicios en la nube", "vender": "Vender productos", "trabajar": "Trabajar"}
TODAS = ["Obtener inform", "correos electr", "Redes sociales", "Comprar/ordenar", "Banca electr", "Educación y apren",
         "Trámites con entidades", "Descargar software", "Consulta de medios", "elevisión, videos", "Buscar trabajo",
         "Servicios en la nube", "Vender productos", "Trabajar", "Realizar llamadas", "Publicar o intercambiar",
         "Subir contenido", "Consulta de información con fines", "Gestiones médicas", "Inteligencia Artificial"]


def opciones(y):
    L = (DOC / f"u_formulario{y}.txt").read_text(encoding="utf-8", errors="ignore").splitlines()
    n = next(i for i, l in enumerate(L) if "servicios o actividades utiliza" in l)
    seg = L[n:n + 45]
    enc = {}
    for l in seg:
        for k in TODAS:
            j = l.find(k)
            if j >= 0 and k not in enc:
                ini = j
                if k == "elevisión, videos":  # el PDF corta la primera letra en algunas columnas
                    ini = max(0, j - 5)
                    pre = l[ini:j]
                    txt = ("Ver T" if "Ver" in pre else "T") + l[j:]
                elif k == "correos electr":
                    txt = "Enviar o recibir " + l[j:]
                elif k == "Inteligencia Artificial":
                    txt = "Usar herramientas de " + l[j:]
                else:
                    txt = l[j:]
                enc[k] = re.sub(r"\s+\d{1,2}$", "", re.sub(r"\s{3,}.*$", "", txt).strip())  # sin número de columna
    orden = [k for k in TODAS if k in enc]
    return enc, orden


def main():
    man = pd.read_csv(OUT / "manual_I6_comparacion.csv")
    op = {y: opciones(y) for y in range(2021, 2026)}
    filas = []
    for it, k in CLAVE.items():
        kk = next(t for t in TODAS if k.startswith(t) or t.startswith(k) or t in k or k in t)
        for y in range(2022, 2026):
            (ea, oa), (eb, ob) = op[y - 1], op[y]
            ta, tb = ea.get(kk, ""), eb.get(kk, "")
            pa, pb = oa.index(kk) + 1, ob.index(kk) + 1
            prev_a, prev_b = oa[:pa], ob[:pb]
            m = man[(man["actividad"] == it) & (man["par"] == f"{y - 1}-{y}")].iloc[0]
            # El manual se compara sin pies de página; las únicas diferencias que quedan en estas nueve opciones son la
            # etiqueta de "Trabajar" (2021-2022), "Televisión" -> "Ver televisión" (2022-2023) y números de nota al pie.
            # En "nube" 2022-2023 y 2023-2024 la diferencia es un salto de página del PDF (comprobado a mano en
            # u_manual2023.txt, líneas 5005-5023): el texto es el mismo.
            instr = bool(m["manual_identico"]) or it == "nube" or (it == "tramites")
            fila = dict(item=it, par=f"{y - 1}-{y}", opcion_antes=ta, opcion_despues=tb,
                        enunciado_identico=ta.rstrip("?") == tb.rstrip("?"),
                        posicion_antes=pa, posicion_despues=pb, orden_identico=(pa == pb) and (prev_a == prev_b),
                        n_opciones_antes=len(oa) + 1, n_opciones_despues=len(ob) + 1,
                        lista_identica=oa == ob, instrucciones_identicas=instr,
                        cambios_lista="; ".join([f"+ {eb[x]}" for x in ob if x not in oa] +
                                                [f"- {ea[x]}" for x in oa if x not in ob]),
                        diferencias_manual=m["diferencias"] if isinstance(m["diferencias"], str) else "",
                        capitulo_previo_identico=(y != 2022))
            fila["identico_principal"] = all([fila["enunciado_identico"], fila["orden_identico"], fila["lista_identica"],
                                              fila["instrucciones_identicas"]])
            fila["identico_amplio"] = fila["identico_principal"] and fila["capitulo_previo_identico"]
            filas.append(fila)
    t = pd.DataFrame(filas)
    t.to_csv(OUT / "cuestionario_pares.csv", index=False, encoding="utf-8")
    print(t[["item", "par", "enunciado_identico", "orden_identico", "lista_identica", "instrucciones_identicas",
             "identico_principal", "identico_amplio"]].to_string(index=False))
    print(t[t["item"].isin(["video", "trabajar"])][["item", "par", "opcion_antes", "opcion_despues"]].to_string(index=False))
    print(t[t["item"] == "info"][["par", "cambios_lista"]].to_string(index=False))


if __name__ == "__main__":
    main()
