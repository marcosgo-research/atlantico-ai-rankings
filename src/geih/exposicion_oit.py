"""Extrae la exposición a la IA generativa por ocupación (OIT, 2025) a un CSV.

Fuente: Gmyrek, P., Berg, J., Kamiński, K., Konopczyński, F., Ładna, A., Nafradi, B.,
Rosłaniec, K. y Troszyński, M. (2025). "Generative AI and Jobs: A Refined Global Index of
Occupational Exposure". ILO Working Paper 140. Licencia CC BY 4.0.
Versión web: https://webapps.ilo.org/static/english/intserv/working-papers/wp140/index.html
PDF:         https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf

Se lee la tabla A1 del anexo 1 ("Exposure by 4-digit ISCO-08 occupation"): gradiente,
código CIUO-08 de 4 dígitos, nombre, media y desviación estándar de las puntuaciones de
tareas (redondeadas a 2 decimales en la publicación).

Uso: python -I src/geih/exposicion_oit.py <wp140_index.html> <salida.csv>
Solo analiza el HTML como texto; no ejecuta nada de él.
"""
import csv
import html
import re
import sys
from pathlib import Path

ORDEN = {"Not Exposed": 0, "Minimal Exposure": 1, "Gradient 1": 2, "Gradient 2": 3, "Gradient 3": 4, "Gradient 4": 5}


def filas(tabla: str) -> list[list[str]]:
    out = []
    for r in re.findall(r"<tr.*?</tr>", tabla, re.S):
        celdas = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)
        out.append([re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in celdas])
    return out


def main(entrada: Path, salida: Path) -> None:
    t = entrada.read_text(encoding="utf-8-sig", errors="strict")
    tablas = [tb for tb in re.findall(r"<table.*?</table>", t, re.S)
              if filas(tb)[:1] == [["Exposure", "4-digit code", "Occupation Name", "Mean", "SD"]]]
    if len(tablas) != 1:
        raise SystemExit(f"se esperaba una tabla A1, hay {len(tablas)}")
    datos = filas(tablas[0])[1:]
    vistos = set()
    with salida.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["isco08", "ocupacion_en", "gradiente", "gradiente_ord", "expuesta_oit", "media", "de"])
        for grad, cod, nom, media, de in datos:
            if not re.fullmatch(r"\d{4}", cod) or cod in vistos or grad not in ORDEN:
                raise SystemExit(f"fila inesperada: {grad, cod, nom}")
            vistos.add(cod)
            w.writerow([cod, nom, grad, ORDEN[grad], int(grad.startswith("Gradient")), float(media), float(de)])
    print(f"{len(vistos)} ocupaciones escritas en {salida}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
