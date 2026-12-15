# Datos GEIH para H4 (huella en el empleo)

Panel ocupación × ciudad × mes (y × trimestre) de la Gran Encuesta Integrada de Hogares (GEIH), marco
2018, para poner a prueba más adelante si las ocupaciones expuestas a la IA generativa en Barranquilla
A. M. cambiaron desde noviembre de 2022 frente a las menos expuestas y frente a otras ciudades.
**Aquí no se estima ningún efecto.** El panel no lleva la exposición unida: el cruce está aparte y los
únicos números por grupo de exposición son del periodo previo (antes de noviembre de 2022).

Construido el 2026-12-15.

## 1. Cómo se reconstruye

Todo se ejecuta desde la raíz del repositorio. `pyarrow` no está en `pyproject.toml` (no se tocó ese
archivo); se añade al vuelo con `--with pyarrow`. Si se va a usar a menudo, conviene declararlo.

```
python -I src/geih/descargar.py data/raw/geih/zips                       # 60 zip, 4,6 GB, reanudable
python -I src/geih/exposicion_oit.py data/raw/geih/oit/wp140_index.html data/processed/geih/exposicion_oit_isco08.csv
uv run --locked --with pyarrow python -I src/geih/procesar.py data/raw/geih/zips data/processed/geih
uv run --locked --with pyarrow python -I src/geih/panel.py data/processed/geih/ocupados_persona.parquet data/processed/geih
uv run --locked --with pyarrow python -I src/geih/cruce_exposicion.py data/processed/geih/exposicion_oit_isco08.csv data/processed/geih/ocupados_persona.parquet data/processed/geih
uv run --locked python -I src/geih/validar.py data/processed/geih/agregados_area_mes.csv data/raw/geih/publicado/anex-GEIH-oct2026.xlsx data/processed/geih/validacion_dane.csv
uv run --locked python -I src/geih/tabla_validacion.py data/processed/geih/validacion_dane.csv data/processed/geih/validacion_seleccion.csv
uv run --locked --with pyarrow python -I src/geih/potencia_pre.py data/processed/geih/ocupados_persona.parquet data/processed/geih/cruce_ciuo_exposicion.csv data/processed/geih
uv run --locked --with pyarrow python -I src/geih/rupturas.py data/processed/geih/ocupados_persona.parquet data/processed/geih/cruce_ciuo_exposicion.csv data/processed/geih/rupturas_mensual.csv
```

Los zip descargados se tratan como datos no confiables: se guardan tal cual en `data/raw/geih/zips/`
(ignorada por git), nunca se descomprimen ni se ejecuta nada de ellos; `procesar.py` lee los CSV
dentro del zip. `data/raw/geih/zips/manifiesto.csv` guarda URL, tamaño y SHA-256 de cada archivo.

El servidor del DANE devuelve un byte de menos cuando se pide un rango abierto (`Range: bytes=N-`);
con el final explícito (`bytes=N-<tamaño>`) devuelve lo correcto. `descargar.py` lo tiene en cuenta y
exige que cada archivo tenga el tamaño anunciado.

Los demás archivos de `data/raw/geih/` se bajaron a mano (User-Agent genérico) el 2026-12-15:
`docs/` (documentación del catálogo 900 y diccionarios de los catálogos 701 y 771, URL
`https://microdatos.dane.gov.co/index.php/catalog/<catálogo>/download/<id>` con los id de §2),
`publicado/anex-GEIH-oct2026.xlsx`, `oit/` (§6) y `ciuo/CIUO_08_AC_2015_07_21.pdf` (§5).

Los zip no tienen un formato único, y `procesar.py` lo resuelve sin tocar los datos: 2021 viene en dos
zip semestrales; 11 meses de 2022-2024 traen los CSV dentro de un `CSV.zip` anidado (se lee en memoria);
los separadores son `;` o `,`, con coma decimal en unos meses y separador de miles entre comillas en
septiembre de 2021; los nombres de archivo varían («No ocupado.CSV» en marzo de 2024, «Capítulos de
características generales…» en abril de 2026, espacios duros). El script falla si falta un mes, si un
mes no tiene los cuatro módulos o si una variable clave trae un valor no numérico. Usa 3 procesos.

## 2. Fuente, meses y marco muestral

| Pieza | Dónde | Licencia o condiciones |
|---|---|---|
| GEIH 2021, marco 2018 (encuesta paralela, dos zip semestrales) | microdatos.dane.gov.co, catálogo 701, descargas 22829 y 22661 | microdatos anonimizados de uso público del DANE |
| GEIH 2022 a 2026, un zip por mes | catálogos 771 (2022), 782 (2023), 819 (2024), 853 (2025), 900 (2026) | ídem |
| Documentación | catálogo 900: guía de uso (24792), diccionario 2026 (24734), cambio de variables entre marcos (24733), control de cambios del formulario 2022-2026 (24732), metodología (24526) | ídem |
| Cifras publicadas para validar | https://www.dane.gov.co/files/operaciones/GEIH/anex-GEIH-oct2026.xlsx | ídem |

**Meses cubiertos: enero de 2021 a octubre de 2026 (70 meses).** Octubre de 2026 es el último mes
publicado el 2026-12-15. El catálogo 701 también trae los meses de 2021 con el marco 2005 (archivos de
~6 MB); no se usan.

Qué dice el DANE sobre los marcos (citas textuales):

- Guía de acceso y uso de bases anonimizadas de la GEIH (ANA-GEIH-GUI-001, v. 02, agosto de 2026),
  p. 3: «en 2021 comenzó la recolección de la GEIH marco 2018 en paralelo con la GEIH marco 2005. En
  diciembre de 2021 finalizó la recolección en paralelo y, a partir de enero de 2022, la información de
  mercado laboral es proporcionada por la GEIH marco 2018.»
- Ficha DDI del catálogo 900 (antecedentes): «A partir de enero de 2021, los resultados de mercado
  laboral se producen con la información recolectada por la GEIH marco 2018.» Y también: «en el mes de
  enero de 2022, se inició la recolección de información de la GEIH con el total de mejoras
  incorporadas.»
- Guía, p. 14: «A partir de 2021: se deben usar los factores basados en el Marco Muestral de la GEIH
  2018 [...] (FEX_C_18).»

Es decir: desde enero de 2021 todos los meses comparten el marco muestral del censo de 2018, el factor
`FEX_C18` y la codificación CIUO-08 A.C. El marco 2005 (hasta diciembre de 2021) usaba otro marco y otra
clasificación de ocupaciones, y no se mezcla. Enero de 2021 es el primer mes comparable. Pero 2021 fue
una encuesta paralela y el formulario completo empezó en enero de 2022 (ver §8, rupturas).

## 3. Ciudades

Guía, p. 9: «Si se desea calcular información para cada una de las ciudades incluidas en la encuesta se
recomienda el uso de la variable AREA [...] En las bases del nuevo marco de la GEIH (Marco 2018) para los
años 2021 y 2022 se encuentran las 24 ciudades. A partir del 2023 ya se encuentran incluidas las 32
ciudades y las 5 ciudades intermedias.»

El diccionario de datos 2026 (DSO-GEIH-DDT-001) codifica `AREA` («Identificador de las area
metropolitana») así: 05 Medellín A.M., 08 Barranquilla A.M., 11 Bogotá, 13 Cartagena, 15 Tunja, 17
Manizales A.M., 18 Florencia, 19 Popayán, 20 Valledupar, 23 Montería, 27 Quibdó, 41 Neiva, 44 Riohacha,
47 Santa Marta, 50 Villavicencio, 52 Pasto, 54 Cúcuta A.M., 63 Armenia, 66 Pereira A.M., 68 Bucaramanga
A.M., 70 Sincelejo, 73 Ibagué, 76 Cali A.M. y 88 San Andrés. Las **23 ciudades** del DANE son esas sin San
Andrés. Desde 2023 aparecen además 81, 85, 86, 91, 94, 95, 97 y 99 (capitales de la Amazonia y la
Orinoquia); los códigos de las 23 no cambian. Según la ficha DDI, el área metropolitana de Barranquilla
es «Barranquilla - Soledad». `AREA` vale vacío fuera de esos dominios.

**Regla usada: ciudad = `AREA` con `CLASE == 1`.** En enero-abril de 2021, y solo en las 10 ciudades
menores (15, 18, 19, 20, 27, 41, 44, 47, 63, 70), los archivos marcan con el código de la ciudad también
registros de `CLASE == 2` (centro poblado y rural del municipio): 867 ocupados en esos cuatro meses. Las
cifras publicadas no los incluyen: con ellos, Popayán da 127,95 mil ocupados en enero-marzo de 2021
frente a 109,12 publicados; sin ellos da 109,12. En ningún otro mes hay registros de `CLASE == 2` con
código de ciudad, así que la regla solo cambia esos cuatro meses. Barranquilla A. M. no tiene ninguno.

## 4. Factor de expansión

Guía, §4.3.4, p. 13: «el factor de expansión para la GEIH marco 2018 se encuentra como "FEX_C_18"»
(en los archivos, `FEX_C18`). «El factor de expansión se modifica de acuerdo con la información que se
necesite, para datos trimestrales se debe dividir en 3, para datos semestrales se divide en 6, para
información anual se divide en 12 y para datos mensuales no se deben hacer cambios, ya que este factor
esta mensual».

Guía, §5.1, p. 17: la población en edad de trabajar es de 15 años y más, y «IF P6040<15 THEN OCI=.».
Aquí, ocupado = `OCI == 1` y `P6040 >= 15`.

Llave entre módulos (guía, p. 13): `DIRECTORIO` (vivienda), `SECUENCIA_P` (hogar) y `ORDEN` (persona).
Los archivos públicos **no traen el segmento** (la unidad de muestreo de 10 viviendas) ni el estrato de
diseño. El identificador más fino de conglomerado disponible es la vivienda.

## 5. Ocupación

La ficha DDI del catálogo 900 dice: «se realiza la codificación de las respuestas relacionadas con las
preguntas que indagan por la ocupación, el oficio o labor desempeñados haciendo uso de la Clasificación
Internacional Uniforme de Ocupaciones (CIUO Rev. 8 A.C.)». El diccionario 2026 define `OFICIO_C8` como
«Oficio», dominio «Oficios CIUO - 08 - A.C.». Está confirmado en los datos: `OFICIO_C8` existe, con 4
dígitos, en el módulo Ocupados de los 70 meses, también en 2021.

La CIUO-08 A.C. (DANE, 2015, https://www.dane.gov.co/files/sen/nomenclatura/ciuo/CIUO_08_AC_2015_07_21.pdf,
guardada en `data/raw/geih/ciuo/`) tiene 449 grupos primarios frente a 436 de la CIUO-08 de la OIT. La
tabla 2 del documento indica 13 cambios de estructura en grupos primarios, «únicamente [...] en los
grandes grupos 7, 8 y 9». La estructura los nombra: «7313 Se desagrega en 7361, 7362 y 7363 por
adaptación»; 7317 en 7341, 7342, 7351 y 7352; 7318 en 7331, 7332, 7333 y 7370; 7319 en 7391, 7392, 7393 y
7399; 8322 en 8323 y 8324; 9623 en 9625 y 9626. Los demás códigos de 4 dígitos coinciden con la CIUO-08.

## 6. Exposición a la IA generativa (OIT, 2025)

- **Fuente:** Gmyrek, P., Berg, J., Kamiński, K., Konopczyński, F., Ładna, A., Nafradi, B., Rosłaniec, K. y
  Troszyński, M. (2025). *Generative AI and Jobs: A Refined Global Index of Occupational Exposure*. ILO
  Working Paper 140. Anexo 1, tabla A1, «Exposure by 4-digit ISCO-08 occupation».
- **URL:** versión web https://webapps.ilo.org/static/english/intserv/working-papers/wp140/index.html
  (de ahí se lee la tabla) y PDF https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf. Copias en
  `data/raw/geih/oit/` (SHA-256 del HTML `c9a6356f…ffd0fb4`, del PDF `9077761c…d363ee9`).
- **Licencia:** «Attribution 4.0 International (CC BY 4.0)», según la página de derechos del documento.
  Se puede redistribuir citando la fuente.
- **Contenido:** 427 grupos primarios de la CIUO-08 con media y desviación estándar de las puntuaciones
  de sus tareas (publicadas con 2 decimales) y un gradiente: Not Exposed (231), Minimal Exposure (84),
  Gradient 1 (17), Gradient 2 (44), Gradient 3 (38), Gradient 4 (13). Faltan 9 de los 436 grupos de la
  CIUO-08: los tres de Fuerzas Militares (0110, 0210, 0310) y seis «no clasificados en otros grupos»
  (1439, 3139, 3435, 5249, 7319, 8189).
- **Archivo:** `data/processed/geih/exposicion_oit_isco08.csv` (`src/geih/exposicion_oit.py`).

Regla de gradientes (tabla 5 del documento): Gradient 4 si μ ≥ 0,6 y μ − σ ≥ 0,5; Gradient 3 si
0,5 ≤ μ < 0,6 y μ + σ ≥ 0,5; Gradient 2 si 0,4 ≤ μ < 0,5 y μ + σ ≥ 0,5; Gradient 1 si μ < 0,4 y
μ + σ ≥ 0,5; Minimal Exposure si μ < 0,5 y μ + σ > 0,4; si no, Not Exposed.

**Cruce** (`src/geih/cruce_exposicion.py`, salida `cruce_ciuo_exposicion.csv`), en este orden:
1. *directo*: el código de `OFICIO_C8` está en la tabla A1;
2. *desagregacion_ac*: es uno de los 19 códigos que la CIUO-08 A.C. crea al partir 7313, 7317, 7318,
   7319, 8322 y 9623 (§5); recibe la puntuación del grupo de origen;
3. *imputado_subgrupo*: código sin puntuación propia cuyo subgrupo de 3 dígitos sí tiene grupos
   puntuados: (a) grupos de la CIUO-08 que la OIT no puntuó (los «no clasificados en otros grupos», y
   7391-7399, que vienen de 7319) y (b) códigos que aparecen en la GEIH pero no están ni en la CIUO-08 ni
   en el documento de la CIUO-08 A.C. (2313, 2344, 2349, 3349, 4111, 5130, 5210, 5237, 5239, 5323, 6212,
   7210, 7414, 8145, 9511, 9522). Recibe la media simple de la media y de la DE de los grupos puntuados
   del subgrupo, y el gradiente se recalcula con la regla. Si el subgrupo tiene un solo grupo (411 →
   4110, 513 → 5131-5132, 951 → 9510) es, en la práctica, su puntuación;
4. *sin_dato*: Fuerzas Militares y códigos fuera de la clasificación.

**Grupos de exposición, fijados antes de mirar ningún desenlace:**
- `grupo_a` (principal): alta = gradientes 1 a 4 (las ocupaciones que la OIT llama «Exposed»); baja =
  Not Exposed; media = Minimal Exposure (fuera de la comparación alta − baja).
- `grupo_b` (más estricto): alta = gradientes 3 y 4; baja = Not Exposed; media = el resto.

## 7. Archivos procesados

Todos en `data/processed/geih/`. Los `.parquet` están en `.gitignore` de esa carpeta: se regeneran con
los scripts.

| Archivo | Filas | Tamaño |
|---|---|---|
| `ocupados_persona.parquet` | 2.119.302 (70 meses; 1.434.519 en las 23 ciudades; 72.362 en Barranquilla A. M.) | 89 MB |
| `panel_ocupacion_ciudad_trimestre.parquet` | 161.317 (24 trimestres, 32 dominios; 141.219 en las 23 ciudades, 477 códigos) | 17 MB |
| `panel_ocupacion_ciudad_mes.parquet` | 321.862 (70 meses) | 31 MB |

**`ocupados_persona.parquet`**: una fila por persona ocupada de 15 años o más (`OCI == 1`,
`P6040 >= 15`), en todo el país, todos los meses. No lleva nombres, documentos, direcciones ni textos
libres (el módulo Ocupados trae campos de texto abierto, como `P3044`, que no se leen). `DIRECTORIO` no
se guarda: se reemplaza por un resumen criptográfico (BLAKE2b de 8 bytes) de mes + `DIRECTORIO`
(+ `SECUENCIA_P` para el hogar). El resumen es determinista y no secreto: sirve para agrupar, no para
ocultar el origen, que ya es un microdato anonimizado de uso público.

| Columna | Origen | Nota |
|---|---|---|
| `anio`, `mes`, `periodo` (AAAA-MM), `trimestre` (AAAATn) | `PER`, `MES` | |
| `area`, `ciudad`, `en_23_ciudades` | `AREA` | `area` vacía fuera de los dominios de ciudad |
| `clase`, `dpto` | `CLASE` (1 cabecera, 2 resto), `DPTO` | |
| `id_vivienda`, `id_hogar` | `DIRECTORIO`, `SECUENCIA_P` | conglomerado más fino disponible; los ids cambian cada mes |
| `fex_c18` | `FEX_C18` | mensual; dividir entre 3 para trimestres |
| `sexo`, `edad`, `educ_nivel` | `P3271` (1 hombre, 2 mujer), `P6040`, `P3042` (1 ninguno … 13 doctorado, 99 no sabe) | |
| `salud_afiliado`, `salud_regimen` | `P6090`, `P6100` | |
| `posicion` | `P6430` | 1 empleado particular, 2 gobierno, 3 doméstico, 4 cuenta propia, 5 patrón, 6 familiar sin remuneración, 7 jornalero, 8 otro |
| `oficio_c8` | `OFICIO_C8` | CIUO-08 A.C., 4 dígitos, texto con ceros a la izquierda |
| `rama2d`, `rama4d` | `RAMA2D_R4`, `RAMA4D_R4` | CIIU Rev. 4 A.C. |
| `horas_normales`, `horas_semana_pasada`, `horas_secundario` | `P6800`, `P6850`, `P7045` | empleo principal; secundario aparte |
| `ingreso_laboral` | `INGLABO` | ingreso laboral mensual calculado por el DANE |
| `ingreso_asalariado`, `ganancia_independiente` | `P6500`, `P6750` | componentes declarados; los códigos 98 y 99 («no sabe», «no informa»), usados hasta febrero de 2022, se pasan a faltante |
| `cotiza_pension`, `formal_pension` | `P6920` | `formal_pension` = 1 si cotiza o ya es pensionado, 0 si no cotiza: aproximación, no la definición oficial de informalidad del DANE |
| `contrato`, `contrato_escrito`, `tamano_empresa`, `registro_camara` | `P6440`, `P6450`, `P3069`, `P3045S1` | |

**`panel_ocupacion_ciudad_trimestre.parquet`** y **`panel_ocupacion_ciudad_mes.parquet`**
(`src/geih/panel.py`): una fila por periodo × `area` × `oficio_c8` con al menos un ocupado en la
muestra, para los dominios de ciudad. Columnas: `n` (personas sin ponderar), `n_hogares`, `empleo`
(suma de `fex_c18` dividida entre los meses del periodo presentes: 3 en un trimestre completo; el último
trimestre, 2026T4, solo tiene octubre), `horas_media` (horas normales, entre quienes reportan > 0),
`ingreso_media` y `log_ingreso_media` (entre quienes tienen `ingreso_laboral` > 0),
`formal_pension_tasa`, y las sumas ponderadas con que se calculan (`peso_*`, `suma_*`) para poder
reagregar sin volver a la base por persona. La exposición no va unida.

Otros: `agregados_area_mes.csv` (totales por mes y dominio para validar), `diagnostico_mensual.csv`,
`rupturas_mensual.csv`, `validacion_dane.csv`, `tasa_cruce.csv`, `potencia_pre_*.csv`.

## 8. Rupturas documentadas por el DANE

Del «Control de cambios formulario GEIH 2022-2026» (catálogo 900, descarga 24732) y de la ficha DDI:

1. **2021 frente a 2022.** 2021 es la encuesta paralela; «en el mes de enero de 2022, se inició la
   recolección de información de la GEIH con el total de mejoras incorporadas». El control de cambios
   anota en 2022-I los cambios del rediseño frente al formulario del marco 2005 (ajustes en Fuerza de
   trabajo «para mejorar la precisión del concepto de empleo, haciendo referencia al trabajo que se
   realiza a cambio de remuneración o beneficios», preguntas nuevas sobre ingresos de independientes, el
   capítulo «No ocupados»). Los archivos de 2021 ya traen «No ocupados» y esas variables, así que buena
   parte del rediseño ya estaba en la encuesta paralela; la documentación no dice qué cambió exactamente
   entre 2021 y 2022. En los datos se ve al menos el tratamiento del ingreso (§12). Es una frontera
   **dentro** del periodo previo.
2. **Octubre de 2022 (etapas 2210-2212): pregunta nueva de remuneración.** Se ingresa en Fuerza de
   trabajo la pregunta 2A, «¿La persona recibió remuneración en dinero o en especie a cambio de este
   trabajo? Tenga en cuenta: Si la persona responde No, regrese a pregunta H2 para marcar otra opción de
   respuesta.» En 2023 se ajusta: «Se elimina nota: Nota: Si la persona responde No, debe continuar con
   el flujo.» Es el filtro que separa a quien trabaja a cambio de pago de quien no: **entra en octubre
   de 2022, un mes antes del corte de noviembre de 2022, y se ajusta en enero de 2023**.
3. **Enero de 2023.** Formulario único anual; módulos de formación para el trabajo y de trabajo
   infantil todos los meses; se agregan 8 capitales (`AREA` 81 a 99), sin tocar las 23.
4. **2026.** Ocho preguntas nuevas «en periodo de prueba» en Ocupados (tipo de contrato, tipo de pago,
   local, herramientas y vehículo de independientes).
5. **Factores de expansión.** Según la metodología (2026), los factores se calibran con las
   proyecciones de población del CNPV 2018 por sexo y edad; «las ciudades, áreas metropolitanas y
   ciudades intermedias se calibran con el promedio anual». El nivel de empleo de cada ciudad sigue a la
   proyección de población; una revisión de proyecciones movería niveles, no la brecha en logaritmos
   entre ocupaciones de una misma ciudad.

## 9. Validación contra cifras publicadas

`src/geih/validar.py` recalcula, desde los microdatos, todos los trimestres móviles de enero-marzo de
2021 a agosto-octubre de 2026 (66) para las 23 ciudades, sus totales de 23, 13 y 10 ciudades (26
dominios) y 8 indicadores (población total, PET, fuerza de trabajo, ocupados, desocupados, TGP, TO, TD),
y los compara con la hoja «Total 23 ciudades A.M. Trim» del anexo de la GEIH publicado en noviembre de
2026 (valores sin redondear). Resultado (`validacion_dane.csv`): **13.728 comparaciones, todas con
diferencia absoluta menor que 0,003** (miles de personas o puntos porcentuales). La mayor diferencia en
ocupados es 0,002 miles (2 personas, total 23 ciudades, enero-marzo de 2021). Al redondear a un decimal
coinciden el 99,91 %; las 13 restantes caen justo en la frontera de redondeo (p. ej. 419,75000).

Selección fijada de antemano (`validacion_seleccion.csv`):

| Dominio | Trimestre | Indicador | Publicado | Reproducido |
|---|---|---|---|---|
| Barranquilla A.M. | ene-mar 2021 | Ocupados (miles) | 773,659 | 773,659 |
| Barranquilla A.M. | oct-dic 2022 | Ocupados (miles) | 910,027 | 910,027 |
| Barranquilla A.M. | ene-mar 2023 | Ocupados (miles) | 884,872 | 884,872 |
| Barranquilla A.M. | jul-sep 2025 | Ocupados (miles) | 933,299 | 933,299 |
| Barranquilla A.M. | ago-oct 2026 | Ocupados (miles) | 881,396 | 881,396 |
| Barranquilla A.M. | ene-mar 2021 | TD (%) | 15,220 | 15,220 |
| Barranquilla A.M. | oct-dic 2022 | TD (%) | 11,151 | 11,151 |
| Barranquilla A.M. | jul-sep 2025 | TD (%) | 9,641 | 9,641 |
| Barranquilla A.M. | ago-oct 2026 | TO (%) | 54,132 | 54,132 |
| Total 23 ciudades | ene-mar 2021 | Ocupados (miles) | 10.207,339 | 10.207,341 |
| Total 23 ciudades | oct-dic 2022 | Ocupados (miles) | 11.756,368 | 11.756,368 |
| Total 23 ciudades | ene-mar 2023 | TD (%) | 12,302 | 12,302 |
| Total 23 ciudades | jul-sep 2025 | TO (%) | 60,564 | 60,564 |
| Total 23 ciudades | ago-oct 2026 | Ocupados (miles) | 12.579,375 | 12.579,375 |

Para que salga así hizo falta una corrección, la regla de §3: con los registros rurales que en
enero-abril de 2021 llevan código de ciudad, las 10 ciudades menores y los totales de 23 y 10 ciudades no
cuadraban en los cuatro trimestres móviles que tocan esos meses (Popayán, enero-marzo de 2021: 127,95
frente a 109,12 mil ocupados). Barranquilla A. M. y las 13 áreas cuadraban desde el principio.

## 10. Cobertura del cruce con la OIT

`tasa_cruce.csv` (porcentaje de ocupados de 15 años y más; es cobertura, no un resultado):

| Muestra | n | Directo | Desagregación A.C. | Imputado por subgrupo | Sin dato | Con puntuación |
|---|---|---|---|---|---|---|
| Barranquilla A.M., ene-2021 a oct-2022, sin ponderar | 23.358 | 96,63 | 2,89 | 0,37 | 0,12 | 99,88 |
| Barranquilla A.M., ene-2021 a oct-2022, ponderado | | 96,72 | 2,76 | 0,38 | 0,15 | 99,85 |
| 23 ciudades, ene-2021 a oct-2022, sin ponderar | 476.147 | 96,18 | 3,01 | 0,54 | 0,27 | 99,73 |
| 23 ciudades, ene-2021 a oct-2022, ponderado | | 96,18 | 2,94 | 0,60 | 0,28 | 99,72 |
| Nacional, todos los meses, sin ponderar | 2.119.302 | 96,42 | 2,89 | 0,53 | 0,16 | 99,84 |
| Nacional, todos los meses, ponderado | | 96,43 | 2,92 | 0,52 | 0,12 | 99,88 |

Coincidencia exacta código a código con la tabla de la OIT: 96,2 % a 96,7 %. Con la desagregación
documentada de la CIUO-08 A.C. sube a 99,1 %-99,5 %, y con la imputación por subgrupo a 99,7 %-99,9 %.
Los 34 códigos sin dato son las Fuerzas Militares (0110, 0210, 0310: 2.759 personas en todo el
periodo; la OIT no las puntúa), `0000` (ocupación sin codificar: 535 personas, 364 de ellas en 2021) y 30
códigos sueltos fuera de la clasificación, que parecen códigos de rama de actividad (4721, 8541, 6201…)
escritos en el campo de ocupación; cada uno aparece en una sola persona. No hay meses con los campos de
ocupación y rama cambiados.

## 11. Hechos del periodo previo para la potencia (solo antes de noviembre de 2022)

`src/geih/potencia_pre.py` lee del parquet únicamente los meses anteriores a 2022-11 (filtro en la
lectura y comprobación explícita) y usa los 7 trimestres completos 2021T1-2022T3. **Ninguna cifra de
este apartado mira meses posteriores, y no se ha calculado ninguna cifra posterior por grupo de
exposición.** Archivos: `potencia_pre_barranquilla_trimestral.csv` y `potencia_pre_resumen.csv`.

**Ocupados encuestados en Barranquilla A. M. por trimestre** (sin ponderar; grupos de `grupo_a`):

| Trimestre | Total | Alta (G1-G4) | Media (Minimal) | Baja (Not Exposed) | Sin dato | Alta estricta (G3-G4, `grupo_b`) |
|---|---|---|---|---|---|---|
| 2021T1 | 2.996 | 1.048 | 406 | 1.529 | 13 | 251 |
| 2021T2 | 3.130 | 1.061 | 485 | 1.582 | 2 | 256 |
| 2021T3 | 2.944 | 1.016 | 491 | 1.436 | 1 | 258 |
| 2021T4 | 3.275 | 1.100 | 483 | 1.683 | 9 | 272 |
| 2022T1 | 3.426 | 1.174 | 514 | 1.737 | 1 | 284 |
| 2022T2 | 3.231 | 1.105 | 480 | 1.645 | 1 | 271 |
| 2022T3 | 3.227 | 1.132 | 491 | 1.604 | 0 | 265 |

En empleo ponderado, el grupo alto es el 33-36 % de los ocupados de Barranquilla A. M., el medio el
13-17 % y el bajo el 50-52 %.

**Variabilidad entre trimestres de las brechas alta − baja** (en logaritmos; empleo = ocupados
ponderados; horas = horas normales medias; ingreso = `INGLABO` medio entre quienes tienen > 0):

| Grupos | Resultado | Serie | Media de la brecha | DE entre trimestres | DE del cambio trimestral | Error de muestreo de una brecha trimestral (bootstrap de viviendas) | Efecto mínimo detectable aprox. |
|---|---|---|---|---|---|---|---|
| A | empleo | Barranquilla | −0,379 | 0,031 | 0,050 | 0,051 | 0,040 |
| A | empleo | Barranquilla − resto 22 | −0,154 | 0,056 | 0,092 | | 0,072 |
| A | horas | Barranquilla | 0,024 | 0,022 | 0,032 | 0,017 | 0,028 |
| A | horas | Barranquilla − resto 22 | −0,007 | 0,019 | 0,029 | | 0,025 |
| A | ingreso | Barranquilla | 0,269 | 0,047 | 0,064 | 0,055 | 0,060 |
| A | ingreso | Barranquilla − resto 22 | −0,134 | 0,051 | 0,077 | | 0,066 |
| B | empleo | Barranquilla | −1,807 | 0,072 | 0,091 | 0,084 | 0,092 |
| B | empleo | Barranquilla − resto 22 | −0,428 | 0,068 | 0,090 | | 0,087 |
| B | horas | Barranquilla | 0,038 | 0,018 | 0,033 | 0,018 | 0,023 |
| B | horas | Barranquilla − resto 22 | 0,030 | 0,015 | 0,022 | | 0,019 |
| B | ingreso | Barranquilla | 0,611 | 0,065 | 0,106 | 0,076 | 0,083 |
| B | ingreso | Barranquilla − resto 22 | 0,040 | 0,059 | 0,067 | | 0,076 |

Cómo leerlo:
- «Barranquilla − resto 22» es la serie que importa para el diseño: la brecha de Barranquilla menos la
  de las otras 22 ciudades juntas, por trimestre.
- El efecto mínimo detectable es 2,8 × DE × √(1/7 + 1/15): 80 % de potencia, 5 % a dos colas, 7
  trimestres previos y 15 posteriores completos (2023T1-2026T3), con ruido trimestral independiente. Es
  una cota optimista: no tiene en cuenta autocorrelación ni tendencias propias, y la DE sale de solo 7
  trimestres (6 grados de libertad). Con esos supuestos, el diseño principal detectaría cambios
  relativos de unos 7 puntos logarítmicos en empleo, 2,5 en horas y 6,6 en ingreso.
- El error de muestreo por bootstrap de viviendas (0,051 en la brecha de empleo) es mayor que la DE
  observada entre trimestres (0,031). El bootstrap ignora la calibración de los factores a totales de
  población (que reduce la varianza de los totales) y el conglomerado real (el segmento, que la
  aumenta); los dos sesgos van en sentidos contrarios. La DE entre trimestres es la cifra más
  directa para la potencia.
- Grupo B (G3-G4) tiene solo ~250-285 ocupados encuestados por trimestre en Barranquilla.

## 12. Rupturas vistas en los datos (sin mirar desenlaces por exposición)

`src/geih/rupturas.py` (salida `rupturas_mensual.csv`) mira, mes a mes y para las 23 ciudades,
indicadores que no dependen del grupo de exposición:

1. **Ingreso faltante: ruptura en marzo de 2022, dentro del periodo previo.** El porcentaje de ocupados
   sin `INGLABO` es 10-19 % de enero de 2021 a febrero de 2022 y cae a 2-4,5 % desde marzo de 2022 (promedio
   anual: 13,5 % en 2021; 4,3 % en 2022; 3,1 % en 2023; 1,5 % en 2026). En 2021 y enero de 2022 el
   «no sabe / no informa» del salario (`P6500`) y de la ganancia (`P6750`) se codifica 98 / 99 y deja
   `INGLABO` vacío; desde febrero de 2022 esos códigos desaparecen (en `ocupados_persona.parquet` se
   pasan a faltante). Todo indica que desde 2022 el DANE completa el ingreso que antes quedaba vacío. La
   serie de ingreso de 2021 no es comparable sin más con la de 2022 en adelante: el ingreso medio de 2021
   se calcula sobre un subconjunto que excluye a quienes no respondieron. En la brecha de ingreso de
   Barranquilla no se ve un salto en 2022T2 (0,32 en 2022T1, 0,27 en 2022T2, 0,32 en 2022T3), pero con 7
   trimestres no se puede descartar.
2. **Pregunta de remuneración de octubre de 2022.** La proporción ponderada de trabajadores familiares
   sin remuneración, la categoría más expuesta a ese filtro, se mueve entre 0,74 % y 1,09 % en 2022 y
   entre 0,84 % y 1,23 % en 2023, sin salto en octubre de 2022 (0,84 %) ni en enero de 2023 (1,05 %). No
   se ve ruptura en ese total; el cambio podría aún afectar por ocupación, cosa que no se mira aquí.
3. **Codificación de la ocupación estable.** Entre 374 y 436 códigos distintos al mes, sin tendencia;
   los códigos «padre» que la CIUO-08 A.C. parte (7313, 7317, 7318, 7319, 8322, 9623) no se usan en
   ningún mes; el porcentaje sin código o sin puntuación baja de 0,2-0,7 % en 2021 a 0,1-0,2 % desde marzo
   de 2022.
4. **La muestra se achica.** Ocupados encuestados por mes: 23 ciudades, ~21.500 en 2022 frente a
   ~19.700 en 2026; Barranquilla A. M., ~1.100 en 2022 frente a ~940 en 2026 (~850-900 en agosto-octubre
   de 2026). El periodo posterior tendrá algo menos de precisión que el previo.
5. **2021 es la encuesta paralela** (§8) y tiene además el problema de `CLASE` en las 10 ciudades
   menores de enero a abril (§3), ya corregido.

Son cambios nacionales, aplicados igual en todas las ciudades; pero los dos primeros pueden pesar
distinto según la ocupación (completar el ingreso y filtrar por remuneración no son neutrales por
ocupación), y por tanto según la mezcla de ocupaciones de cada ciudad. Para H4 eso pesa así:
la ruptura de marzo de 2022 deja solo 2 trimestres «limpios» de ingreso antes del corte, y el filtro de
octubre de 2022 coincide con el corte.

## 13. Límites y lo que falta

- **Conglomerado de diseño.** Los archivos públicos no traen segmento ni estrato. Agrupar por vivienda
  subestima el error. Con una sola ciudad tratada, el error del diseño H4 debe salir de la variación entre
  ciudades y trimestres (permutación o placebo por ciudad), no de fórmulas por conglomerado.
- **Exposición fija y global.** La puntuación de la OIT es una por ocupación, igual en todos los países y
  en todo el periodo; mide exposición de tareas, no adopción. Se publica redondeada a 2 decimales: con esa
  precisión la regla de la tabla 5 reproduce el gradiente publicado en 423 de 427 ocupaciones (las 4
  restantes quedan en la frontera Minimal/Not Exposed; se usa el gradiente publicado).
- **Códigos fuera de clasificación.** Algunos códigos de `OFICIO_C8` (4111, 5130, 9511 y otros, §6) no
  están en el documento de la CIUO-08 A.C.; se imputan por subgrupo.
- **`pyarrow`** no está declarado en `pyproject.toml`; los comandos lo añaden con `--with pyarrow`.
- **No se descargó** el módulo de formación para el trabajo, ni los factores departamentales anuales
  (catálogo 789), ni los meses del marco 2005; no hacen falta para H4.
