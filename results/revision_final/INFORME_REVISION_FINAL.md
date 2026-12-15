# Revisión final del artículo y de la nota (2026-12-15)

Código propio en `src/revision_final/` (no importa código del repositorio); salidas en `results/revision_final/`.
Orden: `leer.py` (con `REV_TMP`), `brechas.py`, `entic_propio.py`, `anexos_entic.py`, `kappa.py`, `resto.py`,
`real_o_medicion.py`, `rondas.py`, `empleo.py`.

**Veredicto: publicable después de correcciones.** Las cifras se reproducen. La conclusión se sostiene y sale reforzada, pero
dos pasos del argumento no están demostrados como están escritos, y lo que se afirma del repositorio hoy no es cierto.

## 1. Bloqueantes

### B1. «Las tres pruebas señalan a la medición» no se sigue (`paper.tex:221-223`)

La prueba 1 compara dos encuestas con formatos distintos. Descarta el cambio real como causa de *esa* discrepancia, no de la
variación de la ECV entre años. El argumento de «al menos cuatro veces» es correcto para un cambio real que se *acumula* (paseo
aleatorio, 4 veces; tendencia, 16), pero no dice nada de un cambio real pasajero.

La comprobación que faltaba se puede hacer con los mismos datos y sale a favor. Si lo propio de la ECV en 2024 fuera real, la
ENTIC recogida en esos meses lo mostraría. En las siete actividades comunes, la brecha de la ENTIC 2024 no se asocia con el
desvío de la ECV en 2024 (correlación media −0,14; −0,33 a 0,06) y sí con la media de las otras cuatro rondas (0,43; 0,31 a
0,54). La parte real estimada del componente de 2024 es −0,39 (−1,00 a 0,26); sería 1 si todo fuera real
(`real_o_medicion.log`). Es una prueba exploratoria y debe decirse. Sustituir 221-223 por:

> Ninguna de las tres descarta por sí sola un cambio real pasajero. Para comprobarlo se añadió una cuarta prueba, no prevista en
> el plan. Si lo que distingue a la ronda de 2024 de la ECV fuera un cambio de los departamentos, la ENTIC recogida en esos meses
> debería mostrarlo. No lo muestra: en las siete actividades comunes, la correlación media entre la brecha de la ENTIC y el desvío
> de la ECV en 2024 es de $-0{,}14$ ($-0{,}33$ a 0,06), mientras que con la media de las otras cuatro rondas es de 0,43 (0,31 a
> 0,54). Como máximo, en torno a una cuarta parte de ese desvío sería cambio real. La prueba solo existe para 2024. En conjunto, la
> medición aparece como causa principal. Una parte menor puede ser cambio real que se acumula: el exceso pasa de 8,6 veces la
> varianza muestral entre rondas separadas por un año a 13,2 entre las separadas por cuatro, cuando un cambio acumulado lo
> multiplicaría al menos por cuatro.

### B2. «Incluye el cero en las dos encuestas» es frágil en la ENTIC (`paper.tex:41-42, 117, 127, 233-234`)

- La fila de la ENTIC mezcla dos errores: el intervalo muestral usa el factor 1,45 (error 1,25) y el realista, 1,11. Con 1,25
  sería −0,9 a 12,2.
- Su intervalo realista es 2,6 veces el muestral, no las 3,4 que anuncia el resumen.
- Con κ = 2,6, el menor de las nueve, sería de 0,4 a 11,0 y *excluiría* el cero. Hace falta κ ≥ 2,9.
- El supuesto sí se puede comprobar en parte. La discrepancia de la propia IA entre encuestas, en los 33 departamentos, tiene un
  exceso de 15,8 veces la varianza muestral (9,2 a 22,2), parecido al 19,8 de las demás, y una desviación no muestral de 4,6 puntos
  (`resto.log`). Repartida según el error muestral de cada encuesta, da −2,1 a 13,4 (ENTIC) y −8,2 a 2,7 (ECV).

En la Tabla 1, columna realista: `$-2{,}1$ a 13,4` y `$-8{,}2$ a 2,7`. En su nota (117-118):

> El intervalo realista añade al muestral la discrepancia no muestral entre las dos encuestas en la propia IA, repartida según el
> error muestral de cada una.

Sustituir en 233-234 desde «Si la IA varía» hasta «otra ronda.» por:

> En la propia IA, la discrepancia entre las dos encuestas en los 33 departamentos tiene un exceso de 15,8 veces la varianza
> muestral (9,2 a 22,2), parecido al de las demás actividades. Con esa discrepancia, los dos intervalos realistas incluyen el cero y
> se solapan entre $-2{,}1$ y $+2{,}7$ puntos (Tabla~\ref{tab:ia}). Contiene también el cambio real de un año, que no se puede
> separar sin otra ronda. Si en su lugar se supone que la IA varía como la actividad más estable de las nueve ($\kappa=2{,}6$), el
> intervalo de la ENTIC excluiría el cero por poco (0,4 a 11,0).

Resumen, 41-43: «El error realista de una brecha de la ECV es unas 3,4 veces el muestral. En la IA, al contar la discrepancia entre
las dos encuestas, los dos intervalos incluyen el cero.» *Abstract*: «Once the disagreement between the two surveys is counted, both
AI intervals include zero.»

### B3. El repositorio no contiene «el código de descarga y estimación» completo (`paper.tex:277`, `README.md`)

- Sin guion de descarga: ENTIC 2024 (la fuente principal), su anexo, PIB, datos de Anthropic, `anex-TICH-2025.xlsx`
  (`SOURCES.md` lo atribuye a `descargar_ecv.sh`, que no lo baja) y los formularios y manuales de la prueba 2.
- `a2_armonizado.py:52`, `a2_conglomerados.py:95` y `a3_coincidencia.py:80` leen `data/raw/ecv_previas/entic.pkl`, que ningún guion
  crea. El «+5,6 y −2,8» y los «12 departamentos» no se pueden rehacer. Cambio: `o = entic.cargar()` en los tres.
- Dependencias sin declarar: `scipy`, `pyarrow`, `statsmodels`, `scikit-learn` y el programa `unzip` (algunos ZIP usan Deflate64).
  Cambio: `uv add scipy pyarrow statsmodels scikit-learn` y nombrar `unzip` en el README.
- `SOURCES.md` no lista ECV 2021 a 2024 ni EMICRON. No hay licencias, `CITATION.cff` ni dirección del repositorio.
- El README no da el orden. Propuesta, una vez creado `src/descargar_entic.sh` (catálogo 909, descarga 24705, y los anexos):

```bash
bash src/descargar_entic.sh; bash src/descargar_ecv.sh
bash src/auditoria3/descargar_ecv_previas.sh; bash src/fiabilidad/descargar_bienes.sh
uv run --locked python src/brecha.py
uv run --locked python src/replica_ecv.py validar
uv run --locked python src/replica_ecv.py estimar
uv run --locked python src/fiabilidad/ecv_items.py 2021 2022 2023 2024 2025
for s in entic_items analisis prueba1 internet resumen; do uv run --locked python src/fiabilidad/$s.py; done
uv run --locked python paper/figs/figuras.py
```

`analisis.py` necesita además dos CSV de `results/auditoria3/` que ya están en git. La cadena no se ejecutó entera en esta
revisión. Las figuras sí se regeneran desde un clon limpio.

## 2. Importantes

**I1. Hay otras dos rondas de la ENTIC y no se dice (`paper.tex:269-271`).** El DANE publicó ENTIC Hogares 2020 y 2021 con el mismo
cuadro por departamento. En cinco actividades con igual enunciado, la ENTIC se parece a sí misma entre 2021 y 2024 (correlación
corregida 0,59; 0,33 a 0,76) lo mismo que a la ECV del mismo año (0,55; 0,29 a 0,76), y entre sus rondas varía 10,3 veces la varianza
muestral publicada. Sustituir desde «Solo se usó una ronda» hasta «sería el mismo.» por:

> El análisis principal usa una ronda de la ENTIC. Con los cuadros publicados de 2020 y 2021, en cinco actividades con el mismo
> enunciado, la ENTIC coincide consigo misma entre 2021 y 2024 (correlación corregida de 0,59) tanto como con la ECV de 2024 (0,55).
> Eso no apunta a un orden estable propio de cada encuesta, aunque son proporciones sin ajustar.

**I2. Cómo se eligieron las nueve actividades y qué se sabía (`paper.tex:187, 191`).** Seis se eligieron porque el Atlántico salía
por debajo en las dos encuestas, y tres como comparación (`PREREGISTRO_9_4.md`). El valor de κ («2 a 4 veces») ya se conocía al
fijar las tres pruebas (`prerregistro.md:7-9`). Las otras cinco actividades comunes dan 2,9 a 3,4. Añadir tras 187:

> Las nueve se eligieron en una fase anterior, en parte por el resultado del Atlántico. Las otras cinco actividades comunes a las
> cinco rondas dan valores de 2,9 a 3,4.

En 191: «Se fijaron tres pruebas antes de calcularlas, cuando el valor de $\kappa$ en las nueve actividades ya se conocía.»

**I3. Contratos: el rango es demasiado estrecho (`paper.tex:245-247`).** La propia auditoría avisa de que el intervalo se queda corto
y de que las decisiones razonables llevan de 2 a 23 (`INFORME_AUDITORIA2.md:121-124`). Es el error que el artículo critica. También
se excluye la Cámara de Comercio sin decirlo. Texto:

> En contratación \citep{secop}, las entidades públicas del departamento, sin contar la Cámara de Comercio, firmaron entre 11 y unos
> 17 contratos para comprar o desarrollar IA de 2023 a 2026, según cómo se clasifiquen los dudosos. En contratos de IA por cada
> 10.000 firmados quedan hacia el puesto 9 de 33, pero según el criterio de clasificación y el denominador el puesto va de 2 a 23.

**I4. La nota afirma más que el artículo (`nota_alcaldia.tex:70-72`).** «Compran poca IA» es un juicio que el artículo no hace y que
choca con «hacia la mitad o algo por encima». Texto:

> \item \textbf{Sí se puede decir} que las entidades públicas del departamento, sin la Cámara de Comercio, firmaron entre 11 y unos
> 17 contratos para comprar o desarrollar IA de 2023 a 2026. Su puesto frente a otros departamentos cambia mucho según cómo se cuente.

**I5. «Multiplicar el margen por tres o cuatro» (`paper.tex:252-253`, `nota:78`).** Se estimó en brechas ajustadas y con un error de
diseño propio. Comprobado ahora en proporciones brutas: factor 3,0 entre los 15 y los 64 años, 3,2 en usuarios de 5 y más, y 2,9 a
3,4 con los márgenes *publicados* de la ENTIC 2020, 2021 y 2024. El consejo vale, mejor como «por tres». El anexo de la ECV publica el
margen del total, no el de la proporción. Texto:

> Cuando solo hay una ronda, multiplicar por tres el margen publicado de una proporción da una idea más realista de la incertidumbre.
> El factor se comprobó también en proporciones sin ajustar (de 2,9 a 3,4).

En la nota: «multiplicarlo por tres es más realista».

**I6. Las 26 rondas y el «tercio correcto» (`paper.tex:253-257, 273`).** Son simulaciones, no frecuencias observadas. El corte tiene
ruido de simulación (25 a 27) y oculta un rango de 6 a 35 entre actividades. Textos:

> En una simulación con los parámetros estimados, una ronda sitúa a un departamento en su tercio correcto en torno a la mitad de las
> veces (47 a 62\,\% según la actividad). Al azar sería un tercio y, sin el error no muestral, alrededor de tres cuartas partes.

> Con los parámetros medianos harían falta unas 25 para acertar el tercio de un departamento típico con probabilidad de 0,8, y entre 6
> y 35 según la actividad.

En 273, «de las 25 rondas».

**I7. El apéndice no enumera todas las lecturas retiradas (`paper.tex:286-303`).** Añadir:

> \item \textbf{La IA como excepción entre los usos digitales.} En la ENTIC, el Atlántico quedaba por debajo de lo esperado en 23 de 31
> actividades, con la venta en línea en el puesto 31. La ECV contradijo la lectura sobre ventas. No se usa.
> \item \textbf{Uso de Claude por encima de lo que predice el PIB.} Con 9 a 23 regiones, el intervalo de predicción incluye la igualdad
> en todos los periodos. Se retiró.
> \item \textbf{Menor uso de IA en ocupaciones expuestas.} En la ECV es 6,3 puntos menor de lo esperado. Es el mismo déficit general de
> esa encuesta y hereda su duda.

**I8. Deriva del empleo sin informar (`paper.tex:243-245`).** Añadir: «Por año, la diferencia pasa de $+0{,}011$ en 2023 a $-0{,}085$ en
2026, un descenso que no se distingue del azar (p de 0,22 para la tendencia).»

**I9. El orden entre reglas y resultados no siempre consta en git.** En las demás pruebas, el commit de la regla precede al del
resultado (00:17 y 00:22; 09:11 y 09:35; 11:06 y 11:23). El plan 10.1 es de las 12:42, pero `prerregistro.md`, con los controles y los
umbrales, entró en el mismo commit que los resultados (14:38). Solo lo respalda la fecha del archivo (13:15; la primera salida es de las
13:28). Publicar con un `git init` nuevo borraría toda esa prueba: conservar el historial. Añadir en 191: «El detalle de las pruebas se
registró junto con los resultados, de modo que su orden solo consta en las fechas de los archivos.»

**I10. Referencias.**
- `306-307`: el título citado es el de arXiv:1812.05507. El 1708.02428 está registrado como «An improvement of Tukey's HSD with
  application to ranking institutions». Cambiar número y dirección a 1812.05507, que contiene la frase atribuida.
- No se citan los microdatos. Añadir DANE, ECV 2021 a 2025 (catálogos 734, 793, 827, 861 y 905), ENTIC 2024 (909), GEIH y EMICRON.
- `316`: «2025a» sin «2025b». Poner 2025.
- `152`: falta apoyo para el efecto de la lista. Smyth et al. (2006), «Comparing check-all and forced-choice question formats in web
  surveys», *Public Opinion Quarterly* 70(1), 66-77, doi:10.1093/poq/nfj007. Datos comprobados en Crossref; leerlo antes de citarlo.

**I11. Un archivo público sí trae una fecha (`paper.tex:227-228`).** La ECV 2023 incluye `FECHA_CARGA` en el módulo de vivienda (41 días,
de octubre de 2023 a enero de 2024). Texto: «no incluyen quién entrevistó, la fecha de la entrevista (la ronda de 2023 trae solo una fecha
de carga) ni quién respondió el módulo».

**I12. Datos que no conviene publicar.** `results/auditoria3/a2_conglomerados.log:21,24` contiene la ruta local con el usuario de Windows:
borrar ese rastreo. `results/auditoria2/secop_ciego_ids.csv`, `secop_comparacion.csv`, `secop_muestra_autoa_*.csv` y
`results/secop/etiquetas_manuales.csv` llevan números de contrato de personas naturales con notas sobre su trabajo, y con el número se llega al
nombre en SECOP. Sustituirlo por un índice en esos contratos. No se hallaron nombres, cédulas ni claves; el único correo es el del autor.

## 3. Menores

- **M1 (`195-196`).** La ficha de la ECV 2025 repite las mismas fechas. Texto: «La ficha del catálogo mezcla fechas de dos rondas: inicio el 5 de
  agosto de 2024 y el 5 de agosto de 2025, y cierre el 30 de noviembre de 2025. El cierre de la ECV 2024 no consta; la base se produjo en abril de
  2025.»
- **M2 (`166-167`).** Añadir: «Con solo error muestral serían unos 7.»
- **M3 (`194-202`).** Avisar de que las brechas de la ENTIC son más dispersas, lo que explica entre el 5 y el 26 % del exceso (`resumen_apoyo.csv`).
- **M4 (`243-244`).** Decir que se omite el cuarto trimestre de 2022 y que 2026 llega al tercero.
- **M5 (`23-26, 276`).** Añadir el ORCID que pide `autoria-articulos` y la dirección del repositorio.
- **M6 (`nota:60-61, 69`).** «cómo se pregunta, se aplica o se responde la encuesta». Los 0,14 puntos logarítmicos son un 15 %, no un 14 %.
- **M7.** Figura 3: una línea de la cuadrícula tacha «Actividades en internet». Figura 1: «Valle del Cauca» y «Bogotá» pisan barras. Poner fondo
  blanco a los rótulos.
- **M8 (`213`).** Se analizó también la proporción de mujeres, excluida de antemano porque los factores de expansión la fijan. Decirlo.
- **M9 (`21`).** Título de 22 palabras. Alternativa: «Tercero o vigésimo cuarto: el puesto del Atlántico en uso de IA depende de la encuesta».
- **M10.** `README.md` abre con la pregunta inicial. Abrirlo con la afirmación central.

Estilo: sin guiones largos ni vocabulario de la lista. El resumen tiene unas 200 palabras, adecuado. El PDF coincide con el `.tex` recompilado.

## 4. Dudas del revisor

- B1 usa un solo año y poblaciones algo distintas (15 a 64 en la ECV, 18 a 64 en la ENTIC). El signo es claro; «una cuarta parte» es aproximado.
- B2: repartir la discrepancia según el error muestral es una convención. Con otro reparto cambian los extremos.
- I1: la composición común infla esas correlaciones. Sirven para comparar encuestas entre sí, no para medir acuerdo en las brechas.
- I12: son registros públicos. Es cautela, no certeza de infracción.
- Opcional: ponderando las dos brechas por su error realista, la media es 0 ± 4,5 puntos. Daría una cota útil a la Alcaldía, pero mezcla niveles
  distintos (18,3 y 9,5 % esperados).
- Fuje et al. se comprobó por el resumen que devuelve la búsqueda (media de 7, máximo de 16), no en el PDF.

## 5. Cifras

«Recalculada» significa con código propio desde los microdatos; «archivo», contra el CSV o el informe del repositorio.

| Afirmación | Dónde | Fuente | Estado |
|---|---|---|---|
| 23,8 y 18,0 %; cuarto tras Bogotá, Santander y Quindío; 1 de agosto de 2025 | §1, nota | boletín, microdatos | Recalculada (23,83 y 18,04) y leída en el boletín |
| ECV 2025: 6,8 y 8,5 %; el cuadro C.6 omite la IA; primera vez que se pregunta | §1 | microdatos, anexo, formularios | 6,8 recalculada; 8,5 archivo; resto leído en las fuentes |
| «preguntas comparables» y contraste con la ECV | §1 | metodología de la ENTIC | Cita exacta |
| 98.195 y 3.676; 153.239 y 5.541 | §2 | microdatos, `brechas_ecv.csv` | ENTIC recalculada; ECV archivo |
| 680 cifras; ENTIC por departamento y sexo | §2 | `validacion.csv`, `reproduccion_anexo.csv` | Archivo: 680 de 680; diferencia máxima de 0,05 |
| ENTIC +5,7 (3,2 a 8,1), puesto 3; ECV −2,7 (−4,1 a −1,4), puesto 24 | Tabla 1, nota | microdatos | Recalculadas: 5,68 y −2,75, mismos puestos |
| Realistas −0,8 a 12,1 y −7,3 a 1,8 | Tabla 1, §6 | `atlantico_puestos.csv`, `intervalo_realista.csv` | Coinciden con el archivo; ver B2 |
| 1,45; +5,6 y −2,8 | §2 | `resumen.json`, `a2_armonizado.csv` | Archivo |
| Spearman 0,36; Risaralda de 25 a 1; Quindío de 1 a 15 | §2 | `estabilidad_2024_2025.csv` | Archivo, correlación recalculada |
| 31 y 21 actividades; 17,6 a 8,5 % | §3 | formularios, microdatos | Verificadas; 17,56 recalculada |
| Puestos de la Figura 2 | Figura 2, nota | microdatos | Recalculados: 44 de 45 iguales (buscar trabajo 2022, 15 en vez de 14) |
| Unos 16 lugares | §4 | microdatos | Recalculada: 16 |
| κ de 2,6 a 3,8; mediana 3,3 (2,9 a 3,6); factor 3,4 | §4, Figura 3 | microdatos | Recalculada: 3,29 (2,84 a 3,54); igual con modelo lineal |
| 19,8 (13,7 a 22,8); 0,13 (−0,02 a 0,28); 10,7; 8,5 | §5 | microdatos, `prueba1.csv` | 19,7 y 0,13 recalculadas; resto archivo |
| 9,5 (7,1 a 11,7); 7,7 (6,2 a 9,0) | §5 | microdatos | Recalculadas: 9,47 y 7,74 |
| Controles 0,96 (0,73 a 1,18); 2,4; 1,7; 0,8 | §5 | `por_anio/`, microdatos | Mediana con fórmula propia, 0,96; educación recalculada, 0,76 |
| 8,6 y 13,2 | §5 | microdatos | Recalculadas: 8,56 y 13,19 |
| 0,33 (0,22 a 0,47); 0,05 (−0,02 a 0,14) | §5 | `firma_campo.csv` | Archivo |
| Claude, 0,80 a 0,91 en cuatro periodos | §6 | `aei_colombia.csv` | Archivo |
| Empleo −0,020 (−0,116 a 0,077); 0,14 | §6, nota | GEIH por persona | Recalculada con un mes más: −0,021 (−0,117 a 0,076); 0,138 |
| 11 a 17 contratos; puesto 9 (5 a 20) | §6, nota | `atlantico_contratos.csv`, `secop_rango.csv` | 11 contados; rango incompleto, I3 |
| 26 rondas; la mitad de las veces | §7 | simulación propia | 25 a 27; 47 a 62 %; ver I6 |
| 66,5 y 66,4 %; 115 personas; 17 puntos | Apéndice | `brechas_ecv.csv`, auditoría 3 | Archivo |
| 12 departamentos; 0,3 y 3,5 %; último de 24 | Apéndice | `a3_conteos_repositorio.csv`, `emicron/resumen.json` | Archivo |
