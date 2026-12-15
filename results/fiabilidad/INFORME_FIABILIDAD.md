# ¿Cambio real, cambio de cuestionario o ruido? Las tres pruebas de la sección 10.1

2026-12-15. Especificación fijada antes de calcular en `prerregistro.md`. Código en `src/fiabilidad/`, cifras en
`results/fiabilidad/`, descargas en `data/raw/ecv_previas/` (no versionado). Las brechas de las nueve actividades
reproducen las de la auditoría 3 (diferencia máxima 0,0001 puntos en la brecha y 0,0002 en el error; `analisis.log`), y
la descomposición reconstruida da las mismas cifras que `results/auditoria3/b_descomposicion.csv`.

## Veredicto

En la misma época, la discrepancia entre ENTIC 2024 y ECV 2024 sobre las brechas departamentales tiene una varianza no
muestral de unas 20 veces la varianza muestral conjunta (en desviación, unas 4,4 veces el error conjunto), y los controles que casi no cambian, procesados con el mismo código, quedan cerca
del error muestral. Según la lectura fijada en 10.1, **domina la medición**: (1) es mucho mayor que el error conjunto y
(3) sale limpio, aunque por poco. La afirmación central se sostiene. Conviene cambiar "de 2 a 4 veces" por "unas 3
veces" y añadir el resultado de las dos encuestas en el mismo año, que es el que excluye el cambio real.

| Prueba | Resultado principal (IC 95 %, bootstrap de departamentos) | Lectura |
|---|---|---|
| 1. Mismo año, dos encuestas | Exceso de varianza de la discrepancia ENTIC−ECV: 19,8 veces la varianza muestral conjunta (13,7 a 22,8); correlación corregida por atenuación 0,13 (−0,02 a 0,28) | Mucho mayor que el error; mayor que el cambio de la ECV entre años seguidos (8,5 y 10,7 veces) |
| 2. Mismo cuestionario | Pares idénticos 9,5 veces la varianza muestral (7,1 a 11,7); pares cambiados 7,7 (6,2 a 9,0); razón 0,82 (0,63 a 1,08) | El cuestionario no explica la variación |
| 3. Control negativo | κ mediano 0,96 (0,73 a 1,18) en diez controles frente a 3,29 (2,91 a 3,60) en lo digital; diferencia 2,33 (1,89 a 2,72) | Limpio según la regla (κ ≤ 1 y Q/gl ≤ 2), en el borde |
| 4. Incertidumbre | Error realista de una brecha de una ronda: 3,4 veces el muestral (3,1 a 3,7). Una ronda acierta el tercio del departamento en el 49 % de los casos (azar: 33 %) | Una ronda no ordena departamentos con fiabilidad |

κ = desviación del componente anual no muestral / error muestral medio.

## Prueba 1. ENTIC 2024 frente a ECV 2024 (18 a 64 años)

**Fechas de campo** (catálogo DANE 909 y 861): ENTIC, del 19-07-2024 al 24-12-2024; ECV, desde el 05-08-2024. El catálogo
da como fin de la ECV el 30-11-2025, imposible porque la base se produjo el 04-04-2025: es casi seguro el 30-11-2024.
Las dos recolecciones se solapan de agosto a noviembre de 2024, así que entre ellas no cabe cambio real apreciable.

**Error de ENTIC.** Los microdatos reproducen las 396 proporciones publicadas del cuadro Mod. 4-7 que se usaron (diferencia
máxima 0,05 puntos). El error publicado es 1,13 veces el error por hogar (mediana de los departamentos; 0,88 a 1,35;
Atlántico 1,28). Para que el exceso desapareciera, el error de ENTIC tendría que ser 5,9 veces mayor que el que publica
el DANE (mediana de los 11 ítems; `prueba1.csv`, `entic_calibracion.csv`).

**Resultado** (mediana de 11 ítems equivalentes; `prueba1.csv`):

| Comparación | Exceso / varianza muestral conjunta | Corr. corregida | Spearman | Techo de Spearman | DE no muestral (pp) |
|---|---|---|---|---|---|
| ENTIC 2024 vs ECV 2024 | 19,8 (13,7 a 22,8) | 0,13 (−0,02 a 0,28) | 0,13 | 0,94 | 6,6 |
| ECV 2023 vs ECV 2024 | 10,7 (6,8 a 13,6) | 0,30 (0,09 a 0,44) | 0,27 | 0,91 | 4,1 |
| ECV 2024 vs ECV 2025 | 8,5 (5,6 a 9,5) | 0,52 (0,32 a 0,63) | 0,41 | 0,93 | 3,6 |

La discrepancia entre encuestas en el mismo año supera al cambio de la ECV de un año a otro en 9,1 (2,3 a 13,6) y 11,3
(5,7 a 15,6) unidades. Con solo error muestral, el Spearman esperado sería 0,94; el observado es 0,13. Los ítems no
equivalentes, que quedan fuera, dan lo mismo o más (obtener información 19,8; su versión armonizada 30,0; video 24,9),
salvo redes sociales, cuyo orden se repite (correlación corregida 0,85).

**Escala y composición.** ENTIC tiene brechas más dispersas (DE verdadera 1,3 a 2,1 veces la de la ECV). Aun si las
dos encuestas ordenaran igual, esa diferencia de escala explicaría entre el 5 % y el 26 % del exceso (`resumen_apoyo.csv`).
Cada encuesta tiene su propio modelo, así que un efecto de redacción que dependa de edad, sexo, educación, zona, empleo o
ingreso queda absorbido. Lo no modelado explica poco: con región Caribe, antiguos territorios nacionales, uso de internet y
proporción urbana, el R² mediano es 0,21 (el azar daría 0,125) y solo vender (p = 0,009) y trabajar en línea (p = 0,042)
pasan de p = 0,05 (`prueba1_composicion.csv`). Hay un patrón: el coeficiente del Caribe es negativo en los 11 ítems
(−2,2 a −7,5 puntos), es decir, ENTIC sitúa al Caribe más abajo que la ECV. *Inferencia:* una diferencia de operación
por región entre las dos encuestas; no se puede comprobar sin datos de quién encuestó.

## Prueba 2. Mismo cuestionario, años seguidos

Tabla completa con citas en `cuestionario_pares.csv`, instrucciones del manual en `manual_I6_comparacion.csv` y
`manual_I6_diferencias_seccion.txt`. En los cinco años la pregunta es "¿Para cuáles de los siguientes servicios o
actividades utiliza... internet?", de selección múltiple, y las nueve opciones ocupan la misma posición (1, 2, 5, 7, 10,
11, 12, 13 y 14). Cambian: la lista (15 opciones en 2021-2022; 18 en 2023-2024, con llamadas, opinar y subir contenido;
21 en 2025, con consulta educativa, gestiones médicas e IA); "Trabajar?" pasa a "Trabajar como requisito dentro de su
empleo o actividad económica de independiente" en 2022; "Televisión, videos..." pasa a "Ver televisión, videos..." en
2023; y en 2021 el capítulo TIC traía antes una batería de habilidades que desaparece en 2022. Las instrucciones del
manual para las nueve opciones no cambian entre años, salvo el título de esas dos opciones.

| Definición | Pares idénticos | Pares cambiados | Cambiados / idénticos |
|---|---|---|---|
| Principal (enunciado, lista, orden, instrucciones): 17 frente a 19 pares | 9,48 (7,08 a 11,65) | 7,74 (6,16 a 9,01) | 0,82 (0,63 a 1,08) |
| Amplia (además, el capítulo previo): 9 frente a 27 | 11,34 (7,30 a 15,44) | 7,64 (6,22 a 8,73) | 0,67 (0,49 a 1,03) |

Cifras en múltiplos de la varianza muestral del cambio (`prueba2_grupos.csv`, por par en `pares_cambio.csv`). Los pares
idénticos tienen tanto o más exceso que los cambiados, así que el cuestionario no explica la variación. El par más
inestable, 2023-2024 (11,3), es idéntico.

**¿Cambio real?** Si el exceso fuera cambio real acumulado (tendencias distintas por departamento), crecería con la
distancia entre años. Crece algo: 8,6 veces a un año (6,9 a 10,0), 11,6 a dos, 12,2 a tres y 13,2 a cuatro (9,7 a 15,8);
pendiente de 0,17 del valor a un año por año (0,07 a 0,27; `variograma.csv`). Sin 2024 el patrón es el mismo (7,2 a un año,
11,9 a dos). La autocorrelación media de los residuos entre años seguidos es −0,03, frente a −0,25 si el componente
anual fuera independiente. Lectura: el exceso a cuatro años es solo 1,5 veces el de un año; un cambio real que se
acumulara lo multiplicaría por 4 o más, y un ruido independiente de cada ronda lo dejaría en 1. La mayor parte es propia
de cada ronda, pero una parte persiste uno o dos años y puede ser cambio real o un efecto de medición que dura. Los controles, en cambio, crecen de 0,8 a 3,0
veces con la distancia: es lo que se espera de bienes que cambian despacio, y a un año su exceso es diez veces menor.

**Hallazgo no previsto:** la ECV 2023, 2024 y 2025 visita los mismos segmentos (8.534 de unos 8.540 códigos, con el
mismo municipio y estrato en el 99 %); 2022 a 2023 fue un rediseño parcial. Los errores muestrales de esos años están
correlacionados, y restar las varianzas como si fueran independientes **subestima** el exceso de esos pares. Aun así,
dentro de 2023-2025 el exceso a un año es 9,9, mayor que el que cruza el rediseño (6,7; `resumen_apoyo.csv`).

## Prueba 3. Control negativo

Mismo código, misma población (15-64) y mismo error. Lista fijada antes de calcular (`prerregistro.md`).

| Control | κ (IC 95 %) | Q mediana (gl 4) | % de departamentos con Q > p95 |
|---|---|---|---|
| Educación superior terminada, 35-64 | 0,76 (0,50 a 0,96) | 5,1 | 24 % |
| Nevera | 1,16 (0,85 a 1,52) | 8,9 | 48 % |
| Lavadora | 1,73 (1,47 a 1,99) | 14,4 | 73 % |
| Estufa | 0,90 (0,59 a 1,23) | 6,0 | 33 % |
| Aire acondicionado | 2,42 (1,26 a 3,33) | 20,1 | 70 % |
| Carro | 0,78 (0,31 a 1,07) | 4,3 | 21 % |
| Acueducto | 1,02 (0,30 a 1,64) | 5,7 | 24 % |
| Alcantarillado | 0 (componente negativo) | 3,0 | 9 % |
| Piso de tierra | 0,76 (0,33 a 1,05) | 7,3 | 36 % |
| Apartamento | 1,21 (0,55 a 1,68) | 3,2 | 27 % |
| *Mujer, 35-64 (solo calibración)* | *0 (componente negativo)* | *2,5* | *3 %* |
| **Nueve actividades digitales** | **2,61 a 3,79; mediana 3,29** | **22,7 a 56,1** | **82 % a 100 %** |

Con solo error muestral, la mediana de Q sería 3,4 y el 5 % de los departamentos pasaría del percentil 95. Los
controles quedan en Q/gl mediano 1,45; las actividades digitales, entre 5,7 y 14,0. La proporción de mujeres varía
**menos** de lo que permite el error muestral (Q mediano 2,5), como corresponde a factores calibrados a proyecciones de
sexo y edad: no informa sobre el error no muestral y no entra en la regla.

Lectura: el error de diseño está bien calculado para características estables, dentro de un factor de √(1 + 0,96²) ≈ 1,4.
Lavadora y aire acondicionado pasan de 1,5, así que algo de error no muestral también existe ahí. Aun descontando lo que
muestran los controles (√(κ² − 0,96²)), el componente anual de lo digital es 2,4 a 3,7 veces el error muestral
(`analisis.log`).
Los bienes los responde el jefe de hogar o su cónyuge, no cada persona: el control valida el error muestral, pero no es
un análogo perfecto de una pregunta por persona. El control más parecido, educación superior por persona, da 0,76.

## Prueba 4. Incertidumbre, intervalo realista, rondas y firma de campo

**Descomposición con IC** (puntos porcentuales; `descomposicion.csv`):

| Actividad | DE estable | DE anual no muestral | Error muestral medio | κ | Semiancho 95 %: muestral → realista |
|---|---|---|---|---|---|
| Obtener información | 6,1 (4,3 a 7,6) | 6,0 (5,0 a 6,9) | 1,82 | 3,3 (2,8 a 3,8) | 3,6 → 12,3 |
| Correo | 5,0 (3,4 a 6,4) | 3,9 (3,2 a 4,7) | 1,29 | 3,0 (2,6 a 3,5) | 2,5 → 8,1 |
| Nube | 1,7 (0,8 a 2,3) | 2,8 (2,2 a 3,4) | 0,78 | 3,6 (3,0 a 4,2) | 1,5 → 5,7 |
| Buscar trabajo | 1,2 (0,7 a 1,6) | 1,5 (1,1 a 1,9) | 0,52 | 2,9 (2,3 a 3,5) | 1,0 → 3,2 |
| Trámites | 1,6 (0,1 a 2,6) | 2,0 (1,6 a 2,4) | 0,67 | 3,0 (2,5 a 3,4) | 1,3 → 4,1 |
| Trabajar en línea | 1,2 (0 a 1,7) | 2,2 (1,7 a 2,8) | 0,65 | 3,4 (2,8 a 4,0) | 1,3 → 4,6 |
| Video | 6,9 (4,4 a 8,7) | 6,8 (5,7 a 8,0) | 1,79 | 3,8 (3,1 a 4,5) | 3,5 → 13,7 |
| Vender | 0,8 (0,5 a 1,0) | 1,2 (0,9 a 1,5) | 0,44 | 2,6 (2,1 a 3,1) | 0,9 → 2,4 |
| Banca | 2,5 (1,3 a 3,3) | 4,1 (3,4 a 4,7) | 1,08 | 3,8 (3,2 a 4,4) | 2,1 → 8,3 |

Agrupado: el error realista de una brecha de una ronda es √(1 + κ²) = 3,4 veces el muestral (3,1 a 3,7). La fiabilidad
de una ronda para la parte estable va de 0,20 (trabajar en línea) a 0,60 (correo).

**IA del Atlántico** (supuesto: la IA se comporta como las otras actividades; `intervalo_realista.csv`,
`atlantico_puestos.csv`):

| Fuente | Brecha | IC muestral | IC realista | Puesto | Puesto, solo error muestral | Puesto de la parte estable |
|---|---|---|---|---|---|---|
| ECV 2025 | −2,7 | −4,1 a −1,4 | −7,3 a +1,8 | 24 | 17 a 30 | 4 a 33 |
| ENTIC 2024 | +5,7 | +3,5 a +7,9 | −0,8 a +12,1 | 3 | 2 a 6 | 1 a 21 |

Con el error realista los dos intervalos incluyen cero y se solapan entre −0,8 y +1,8. Con la otra forma de fijar el
componente anual (√parte anual mediana × dispersión de la IA) el de la ECV queda en −7,2 a +1,7. La discrepancia del
Atlántico entre las dos fuentes, 8,7 puntos una vez quitado el nivel de cada encuesta, equivale a 1,5 veces la
discrepancia típica entre encuestas, aunque es la tercera mayor de los 33 en IA. En la ENTIC el error de diseño de la IA
del Atlántico es 1,11 (factor del departamento); con el factor propio de esa cifra (1,45, el del repositorio) sería 1,25.

**Rondas para acertar el tercio con probabilidad 0,8** (`rondas.csv`; 33 departamentos, rondas independientes):

- Departamento típico: correo 7, obtener información 10, video 10, trámites 15, buscar trabajo 16, vender 22, banca 25,
  nube 26, trabajar en línea 34; con los parámetros medianos, 26. Con una ronda se acierta el 47 % a 63 %; con cinco, el
  61 % a 79 %.
- Atlántico, según dónde cae su parte estable: banca 2, vender 5, video 6, nube 10, correo 13, obtener información 16. En
  buscar trabajo, trámites y trabajar en línea no se llega a 0,8 ni con 40 rondas, porque está cerca del límite entre tercios.
- Son cotas por abajo: el componente anual persiste (prueba 2) y la ECV repite los segmentos, así que rondas seguidas
  aportan menos que rondas independientes.

**¿Firma del equipo de campo?** El componente anual se correlaciona entre actividades del mismo departamento-año: 0,33
(0,22 a 0,47) entre las nueve, descontada la covarianza muestral. Entre bienes y vivienda es 0,05 (−0,02 a 0,14) y entre
actividades y bienes 0,09 (0,02 a 0,17) (`firma_campo.csv`). No es el acceso a internet: al quitar el componente anual
de "usa internet" la correlación media pasa de 0,32 a 0,30 (`internet_firma.csv`, exploratorio). *Inferencia:* hay un
factor del departamento-año propio del módulo TIC (quien encuesta, quien responde por otros o cómo se lee la lista), no
del hogar ni del diseño. El Atlántico 2024 es un ejemplo: siete de las nueve actividades suben a la vez (video +10,3;
banca +10,2; trabajar +4,6). En cinco de nueve actividades el Atlántico está entre los siete departamentos más
inestables (estadístico Q).

## Qué queda sin identificar

- **La fuente del error de medición.** Ninguna base trae encuestador, fecha de entrevista ni informante del módulo TIC.
  La firma común apunta al módulo, pero no distingue quién encuesta de quién responde.
- **Si la discrepancia ENTIC−ECV es ruido o un efecto estable de cada encuesta.** Solo se usó una ronda de ENTIC. Si el
  orden de ENTIC se repitiera en sus propias rondas, las encuestas medirían cosas distintas con fiabilidad. Repetir la
  prueba con ENTIC 2023 lo resolvería.
- **Cuánto del componente persistente es cambio real.** Una parte minoritaria del exceso persiste de un año al
  siguiente (el exceso a cuatro años es 1,5 veces el de uno); puede ser cambio real o medición que dura. El cambio real
  no explica la discrepancia entre encuestas en el mismo año.
- **La IA.** Tiene una sola ronda en cada encuesta; el intervalo realista depende del supuesto de que se comporta como las
  demás actividades.

## Redacción más fuerte que se puede defender

> En cinco rondas de la ECV (2021-2025), la parte de la brecha departamental de nueve actividades en internet que cambia
> de una ronda a otra y no es error muestral tiene una desviación de unas 3,3 veces el error muestral de diseño (2,6 a 3,8
> según la actividad). Con el mismo código, características que casi no cambian (educación superior, bienes del hogar,
> servicios de la vivienda) quedan en torno a 1 vez. En el mismo periodo de campo de 2024, la ENTIC y la ECV apenas
> coinciden en qué departamentos usan internet más de lo esperado (correlación corregida 0,13), cuando el error muestral
> solo permitiría una correlación de 0,94. Por eso, el intervalo realista de la brecha de un departamento en una ronda es
> unas 3,4 veces más ancho que el margen publicado, y una sola ronda sitúa al departamento en el tercio correcto en torno a
> la mitad de las veces.

No se debe decir que el puesto sea puro ruido: obtener información, correo, video y redes tienen una parte estable de
tamaño parecido a la anual. Tampoco que el ruido venga de los equipos de campo: es una inferencia compatible con la
firma común, no una medición.

## Desviaciones del prerregistro

1. Firma de campo de los controles: se usan ocho controles, no diez. Educación superior se estima aparte y no tiene
   covarianza muestral con el resto; alcantarillado no tiene componente anual positivo.
2. Rondas: el horizonte pasó de 15 a 40, porque con 15 casi ninguna actividad llegaba a 0,8.
3. El estadístico Q usa las brechas centradas por año (como dice el prerregistro); el de la auditoría 3 no, y da
   valores algo distintos (Atlántico, obtener información: 146,5 frente a 143,2).
4. El factor de diseño de ENTIC usa intervalos publicados redondeados a una décima, así que la razón de cada ítem es
   ruidosa; por eso se toma la mediana por departamento.
5. Añadidos exploratorios, no prerregistrados: variograma por tipo de muestra, la comprobación con "usa internet" y la
   parte de escala de la prueba 1. Ninguno cambia una regla.
6. El bootstrap de la descomposición no recalcula el centrado por año en cada réplica.

## Límites

Las brechas dependen del modelo de cada año; un cambio en cómo se miden ingreso o educación entra en el componente
anual. Los controles comparten modelo y salen cerca de 1, lo que acota ese efecto. El error de 2021 sale de la razón
diseño/hogar de 2022-2024. El bootstrap remuestrea 33 departamentos, pocos para percentiles finos. La simulación de rondas
supone normalidad y parámetros fijos.

## Archivos y ejecución

Código (`src/fiabilidad/`): `descargar_bienes.sh` (módulo de tenencia de bienes 2021-2025), `diccionarios.py`,
`manuales.py`, `cuestionario.py`, `ecv_items.py`, `entic_items.py`, `prueba1.py`, `analisis.py`, `internet.py`,
`resumen.py`. Orden: `bash src/fiabilidad/descargar_bienes.sh`; `python -I src/fiabilidad/ecv_items.py 2021 2022 2023
2024 2025`; `entic_items.py`; `analisis.py`; `prueba1.py`; `internet.py`; `resumen.py`; `manuales.py` y
`cuestionario.py` para la prueba 2.

Resultados (`results/fiabilidad/`): `prerregistro.md`; `por_anio/` (brechas y covarianzas por año); `descomposicion.csv`;
`pares_cambio.csv`, `pares_cambio_controles.csv`, `prueba2_grupos.csv`, `variograma.csv`, `cuestionario_pares.csv`,
`manual_I6*.{csv,txt}`, `diccionario_items.txt`; `prueba1.csv`, `prueba1_composicion.csv`, `entic_brechas.csv`,
`entic_calibracion.csv`, `entic_factor_diseno.csv`, `ecv_brechas_1864.csv`; `firma_campo.csv`, `internet_firma.csv`,
`internet_brechas.csv`; `rondas.csv`, `intervalo_realista.csv`; `atlantico_puestos.csv` (figura); `resumen_apoyo.csv`;
`analisis.log`, `prueba1.log`, `logs/`.

**Para la figura** (`atlantico_puestos.csv`, una fila por encuesta, año e ítem): `brecha`, `ee_muestral`, `ee_realista`,
IC muestral y realista, `puesto` observado entre 33, intervalo del puesto con solo error muestral
(`puesto_muestral_lo/hi`) y del puesto de la parte estable con el error realista (`puesto_estable_lo/med/hi`),
`tercio_observado`, `grupo` y `supuesto`. Las filas `anio = 2021-2025` dan la parte estable con las cinco rondas.
