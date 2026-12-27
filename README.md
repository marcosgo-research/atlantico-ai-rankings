# Tercero o vigésimo cuarto: el puesto del Atlántico en uso de inteligencia artificial depende de la encuesta

**Autor:** Marcos Elías Gómez Osorio (investigador independiente, Barranquilla, Colombia; Ingeniería de Sistemas)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25678371.svg)](https://doi.org/10.5281/zenodo.25678371)

[Artículo (PDF)](paper/paper.pdf) · [Versión de dos páginas para la Alcaldía y el público](paper/nota_alcaldia.pdf)

**Con los datos oficiales disponibles no se puede afirmar que el Atlántico tenga ventaja ni rezago en uso de IA.** Frente a personas
similares del resto del país, está 5,7 puntos por encima de lo esperado en una encuesta del DANE (ENTIC Hogares 2024, puesto 3 de 33) y
2,7 puntos por debajo en otra (Calidad de Vida 2025, puesto 24). En cinco rondas y nueve actividades en internet, la parte de las brechas
departamentales que cambia de un año a otro y no es error muestral equivale a unas 3,3 veces ese error, y la mayor parte parece venir de
la medición.

## Cambios

- **v1.1 (2026-12-27).** Ajusta a `results/fiabilidad/rondas.csv` tres cifras de la simulación de rondas: aciertos con una sola ronda (47 a
  63 %, no 47 a 62 %) y rondas necesarias (unas 26 y entre 7 y 34, no unas 25 y entre 6 y 35). Da el rango completo de contratos de IA
  (entre 11 y 20, no entre 11 y unos 17). Guarda en `results/fiabilidad/ia_exceso.csv` una cifra que solo salía en pantalla. Ninguna
  conclusión cambia.
- **v1.0 (2026-12-16).** Primera versión: [10.5281/zenodo.25292709](https://doi.org/10.5281/zenodo.25292709).

## Contenido

| Ruta | Qué hay |
|---|---|
| `paper/` | Artículo, nota de dos páginas y figuras |
| `docs/plan_investigacion.md` | Preguntas, reglas fijadas antes de mirar los datos, cambios fechados y lecturas retiradas |
| `docs/literatura.md`, `docs/plan_escritura.md`, `docs/tangentes.md` | Lecturas, plan del texto e ideas aparcadas |
| `src/brecha.py`, `src/replica_ecv.py` | Brecha de uso de IA en la ENTIC 2024 y en la ECV 2025 |
| `src/fiabilidad/`, `results/fiabilidad/` | Cambio real, cuestionario o medición |
| `src/huella.py`, `src/geih/`, `docs/datos_geih.md` | Empleo en ocupaciones expuestas |
| `src/secop/`, `docs/datos_secop.md` | Contratos públicos de IA |
| `src/emicron/`, `docs/datos_emicron.md` | Micronegocios (no se usa como evidencia) |
| `results/auditoria*/`, `results/revision_final/` | Revisiones internas; su código está en `src/` |
| `data/raw/SOURCES.md` | Origen de cada fuente. Los microdatos no se redistribuyen |

## Reproducir

Hacen falta [uv](https://docs.astral.sh/uv/), `bash`, `curl`, `unzip` y unos 8 GB libres.

```bash
bash reproducir.sh                  # descarga los datos y rehace las cifras principales y las figuras
bash reproducir.sh sin-descargas    # si los datos ya están en data/raw/
```

El empleo, los contratos y los micronegocios se rehacen por separado con las órdenes de `docs/datos_geih.md` (unos 5 GB más),
`docs/datos_secop.md` y `docs/datos_emicron.md`. Después del empleo, `src/huella.py potencia` y `src/huella.py estimar`. El artículo se
compila con `tectonic paper/paper.tex`. Las revisiones usan archivos intermedios propios y se conservan como registro.

En las tablas de etiquetas, los contratos aparecen con una clave derivada en lugar de su número, porque algunos corresponden a personas
naturales (`src/secop/anonimo.py`). Antes de publicar se aplicó esa sustitución a todo el historial de git y se quitó una ruta local de un
registro de errores. Por eso cambiaron los identificadores de los commits desde el primero afectado; el orden, las fechas y el resto del
contenido son los originales.

## Licencias y fuentes

Código: MIT (`LICENSE-CODE`). Texto, figuras y resultados: CC BY 4.0 (`LICENSE-TEXT`). `paper/figs/orx_figstyle.py` es de terceros (MIT,
alphaXiv). Los datos conservan los términos de su fuente: DANE, Colombia Compra Eficiente (Datos Abiertos), Organización Internacional del
Trabajo (CC BY 4.0) y Anthropic Economic Index (CC BY).

El análisis, la programación, la revisión y la redacción contaron con asistencia de modelos de lenguaje. El autor es responsable del
contenido. Para citar, ver `CITATION.cff`.
