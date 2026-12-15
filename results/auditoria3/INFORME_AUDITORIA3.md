# Auditoría 3: réplica en la ECV 2025, por qué discrepan las encuestas y prueba 9.4

2026-12-15. Auditoría adversarial, solo local. No se tocó ningún archivo existente. Código en `src/auditoria3/`,
cifras en `results/auditoria3/`, descargas en `data/raw/ecv_previas/` (no versionado). La prueba 9.4 se fijó en
`PREREGISTRO_9_4.md` antes de descargar los microdatos de 2021 a 2024. Lo demás es **exploratorio**.

## Veredicto

| Afirmación (`docs/plan_investigacion.md`) | Repositorio | Auditoría | Veredicto |
|---|---|---|---|
| ECV 2025, uso de IA 15-64: 6,8 obs., 9,5 esp., −2,7 (−4,1 a −1,4), puesto 24 (:260) | −2,748; ee 0,701 | −2,746; ee 0,701; puesto 24 (exacto) | **Se sostiene** el cálculo; **con matiz** la lectura (ver H2) |
| Nacional 15-64: 17,6 % (ENTIC) frente a 8,5 % (ECV) (:264) | 17,56 / 8,49 | 17,56 / 8,49 | **Se sostiene** |
| Se retira "el Atlántico usa IA más de lo esperado"; tampoco lo contrario (:261-262) | | mismas predictoras en ambas: +5,6 y −2,8 | **Se sostiene**: la discrepancia está ya en bruto (razón Atlántico/país 1,36 frente a 0,80) |
| Spearman 2024-2025 de las 33 brechas: 0,36 (:265) | 0,36 | 0,35 | **Se sostiene** |
| "No se debe a que otra persona responda: el 95 % contestó por sí mismo" (:266) | P6230 | P6230 es el informante del capítulo de **trabajo**; el módulo TIC no tiene variable de informante | **No se sostiene** la prueba; la conclusión queda sin probar |
| H3: +0,1 (−11,7 a +11,9; n = 115), "no se apoya" (:268-269) | | +0,1 (−11,7 a +11,9); 115 personas en 61 segmentos; efecto mínimo detectable 16,8 puntos | **Se sostiene con matiz**: no es "no se apoya" sino "no se puede decidir" |
| Ocupaciones muy expuestas: −6,3 (−8,6 a −3,9), puesto 28 (:269-270) | | −6,3 (−8,6 a −3,9), puesto 28; media −4,8; baja −1,3 | **Se sostiene con matiz**: es el mismo déficit general de la pregunta de IA, proporcional al nivel esperado (razón obs./esp. 0,52; 0,66; 0,76) |
| "Qué coincide en las dos encuestas": seis por debajo en ambas y video por encima (:272-276) | 7 coincidencias de 16 | 12 de 33 departamentos tienen más; nulo cruzado p = 0,47; sin el estilo del departamento quedan 3 | **No se sostiene** |
| Se retira la pista de "vender en línea" (:276) | | ECV: vender por encima en 2023-2025 | **Se sostiene** |
| Prueba 9.4 (seis actividades en ECV previas) | | ninguna cumple la regla | **Ninguna se confirma** |

## Parte A1. Reimplementación de la ECV 2025 (`ecv_anual.py`, sin importar `src/replica_ecv.py`)

- **Uniones.** Persona = DIRECTORIO + SECUENCIA_P + ORDEN, única en composición, TIC, educación y trabajo; toda fila de
  esos módulos casa con una persona. Hogar (servicios) = DIRECTORIO + SECUENCIA_ENCUESTA (SECUENCIA_P vale siempre 1).
  El diseño es constante dentro de la vivienda y se une por DIRECTORIO. FEX_C de TIC y de composición coinciden
  exactamente. Sin faltantes en los predictores ni en el diseño.
- **P1083S21.** El diccionario lo define como selección múltiple: "si tiene información debe ser cuando P1084 < 5 y
  debe ser 1". Vacío = no marcada, así que "no" mezcla no uso y no respuesta. Ningún internauta deja la lista
  entera en blanco, así que no hay señal de pregunta saltada. P1083S11 es "Otro"; los ítems 11 a 20 del formulario
  van en S12 a S21. Los mismos códigos rigen de 2021 a 2025.
- **Educación.** P8587 solo se pregunta si P8586 = 2. Al 13,3 % que estudia se le asigna el nivel que cursa (P1088)
  como "sin título". Es correcto.
- **Diseño.** ESTRATO2020; UPM = municipio si el estrato tiene varios, segmento si tiene uno (capital de inclusión
  forzosa). El Atlántico tiene 11 estratos, 20 municipios, 273 segmentos y 191 UPM. Cinco estratos tienen un solo
  municipio que no es la capital (Soledad, Malambo, Sabanalarga, Santo Tomás, Campo de la Cruz). Si fueran estratos
  no forzosos con una sola UPM, el ee de la brecha de IA pasaría de 0,70 a 1,31 (`a1_sensibilidad_diseno.log`). Los
  márgenes que publica el DANE para totales del Atlántico quedan **por debajo** de los de la regla del repositorio
  (razón mediana 1,59) y muy lejos de los de la alternativa (3,25) (`a1_diseno_vs_dane.csv`). La regla es razonable.
  Aun con la más conservadora, el IC sería −5,3 a −0,2.
- **Aproximación de un paso** frente al ajuste exacto: diferencia máxima 0,06 puntos (Bogotá); un intercambio de
  puesto (Antioquia y Chocó, 13 y 14). Despreciable.
- **Validación.** 680 de 680 cifras del cuadro C.6 de 2025 coinciden; también 612 de 612 en 2023 y 510 de 510 en 2022.
  En 2021 y 2024 no hay anexo TIC, así que solo se validan los internautas por departamento (68 de 68, cifras
  redondeadas a miles). En 2021, DANE rotula "Total" la cabecera de Arauca (`b_validacion.csv`).

## Parte A2. Por qué discrepan

Detalle de redacción y formato en `a2_comparacion_preguntas.md`. Lo esencial:

1. **Formato.** ENTIC pregunta Sí/No en cada uno de 31 ítems, con "últimos 12 meses", y la IA tiene su propio bloque
   de seguimiento. La ECV usa una lista de 21 opciones en la que se marcan las que aplican, sin periodo. Responder
   ítem por ítem suele dar más "sí" que marcar en una lista. Eso explica la diferencia de nivel (17,6 frente a 8,5),
   no la de orden entre departamentos.
2. **Lo que no explica la discrepancia.** Las mismas predictoras y los mismos tramos de ingreso en ambas
   (`a2_armonizado.csv`) dan +5,6 y −2,8. En bruto, la razón Atlántico/país es 1,36 frente a 0,80 en 15-64 años,
   1,32 frente a 0,76 entre internautas y 1,35 frente a 0,69 entre quienes usan internet a diario. No es el acceso:
   el Atlántico usa internet más que el país en las dos. No es un estilo de "marcar poco": el Atlántico marca 5,68
   actividades en la ECV (país 5,64; puesto 8) y dice "sí" a 8,05 en ENTIC (país 8,28; puesto 10).
3. **Encuestador y segmento.** Ninguna encuesta trae encuestador ni fecha. En la ECV 2025 la correlación intraclase
   por segmento supera a la que daría la composición en 31 a 33 departamentos y en todos los ítems probados. El
   Atlántico está en la mitad o por debajo (puesto de exceso 15 a 28 de 33). Hay más segmentos sin ningún usuario
   de IA de lo esperado (168 frente a 132), pero la razón es típica (puesto 9 de 33). Dentro del hogar el
   agrupamiento es enorme en las dos encuestas ("obtener información": exceso 0,53 de mediana en la ECV y 0,35 en
   ENTIC), lo que apunta a respuestas por hogar o por informante. Es general, no del Atlántico
   (`a2_conglomerados_resumen.csv`). En ENTIC, por municipio, nada destaca.
4. **Un criterio externo.** Entre departamentos, el uso de IA en bruto de la ECV sigue al índice de uso de Claude
   (Anthropic) con Spearman 0,70 a 0,82 en los cuatro periodos; el de ENTIC, con 0,10 a 0,59. Con las brechas
   frente al índice ajustado por PIB: ECV 0,12 a 0,39; ENTIC −0,43 a 0,06 (`a2_aei_correlaciones.csv`).
5. **Misma época, otra encuesta.** Para las nueve actividades comparables, las brechas departamentales de ENTIC 2024
   y ECV 2024 (mismo año) correlacionan entre −0,07 y 0,34 (`a2_entic_vs_ecv2024.csv`). El desacuerdo no es por la
   distancia de un año.

**Qué encuesta creer.** Para ordenar departamentos, la ECV es la menos mala: concuerda con un uso real medido por
otra vía y su diseño es conocido. Pero no basta para fijar el puesto de un departamento: en la propia ECV, las
brechas de otras actividades cambian de un año a otro mucho más de lo que permite su error muestral (Parte B).

**Qué se puede decir del Atlántico.** Uso observado frente a esperado: 1,31 (ENTIC 2024) y 0,71 (ECV 2025). Claude:
0,80 a 0,91 del uso que le correspondería por población de 15 a 64 (puesto 5 a 7 entre 9 y 23 departamentos
publicados); frente al PIB por habitante, por encima, y frente a la educación, por debajo, con intervalos que
incluyen 1. *Inferencia:* las tres fuentes caben en "cerca de lo esperado". **No se puede afirmar ni rezago ni
ventaja.**

## Parte A3. La tabla de "coincide en ambas" (`a3_coincidencia.py`)

- **Azar.** El Atlántico tiene 7 coincidencias (6 abajo, 1 arriba) y 3 contradicciones en 16 pares. La media de los
  33 departamentos es 6,2 coincidencias y 1,7 contradicciones; 12 departamentos tienen más de 7. Si se cruza el
  perfil ENTIC del Atlántico con el perfil ECV de **otro** departamento, salen 5,9 coincidencias de media, y 7 o más
  en el 47 % de los casos. Coincidencias propias menos cruzadas: +1,1 en el Atlántico frente a +1,8 de media
  (puesto 19 de 33). La correlación del perfil de 15 actividades entre encuestas es 0,39 (mediana 0,43; puesto 19).
- **Estilo del departamento.** La brecha media de las 15 actividades es −3,1 en ENTIC y −1,1 en la ECV, y ese nivel
  general se repite entre encuestas (Spearman 0,46 en los 33). Al restarlo, solo quedan "obtener información" y
  "nube" por debajo en ambas, y video por encima. Correo, buscar trabajo, trámites y trabajar en línea desaparecen.
  27 de los 33 departamentos tienen al menos 3 coincidencias así.
- **Pares que no son la misma pregunta.** "Obtener información" (ENTIC: solo bienes y servicios; ECV: también salud
  y Estado) y "video" (ENTIC incluye música e imágenes) no son equivalentes. Buscar trabajo y trámites tienen
  filtro de 18 años en ENTIC.
- **Réplica fijada (Parte B).** Ninguna de las seis se confirma.

## Parte A4. H3 y ocupaciones expuestas (`a4_h3.csv`)

H3 se reproduce exacta: 66,5 % frente a 66,4 %, +0,1 (−11,7 a +11,9), 115 personas en 61 segmentos, puesto 15. Con
ese error, el efecto mínimo detectable al 80 % es de 16,8 puntos. Lo correcto es "no se puede decidir", no "no
se apoya". Ocupaciones expuestas: −6,3 (−8,6 a −3,9; n = 752; puesto 28). La exposición media da −4,8 (−9,3 a −0,3) y
la baja −1,3 (−2,9 a +0,2). En razón, 0,52, 0,66 y 0,76: el déficit crece con el nivel esperado de uso. Es el
mismo déficit de la pregunta de IA en la ECV, no un hallazgo de conversión, y hereda su duda.

## Parte B. Prueba 9.4: las seis actividades en las ECV 2021 a 2025 (`b_tabla_atlantico.csv`)

Brecha del Atlántico en puntos porcentuales (IC 95 %) y puesto entre 33. 2021 sin archivo de diseño: error por
hogar × razón diseño/hogar mediana de 2022-2024 (fijado de antemano). En 2021, "trabajar" era solo "Trabajar?".

| Actividad | 2021 | 2022 | 2023 | 2024 | 2025 (no cuenta) |
|---|---|---|---|---|---|
| Obtener información | +0,2 (−3,6; 3,9) 14 | +5,1 (1,6; 8,6) 5 | −14,6 (−18,4; −10,8) 31 | −19,1 (−24,6; −13,6) 33 | −20,4 (−24,1; −16,8) 33 |
| Correo | +1,5 (−1,2; 4,2) 5 | −5,6 (−8,5; −2,7) 18 | −3,5 (−6,4; −0,5) 13 | −4,1 (−6,7; −1,5) 16 | −4,8 (−8,5; −1,2) 16 |
| Nube | −3,5 (−4,8; −2,3) 27 | −6,1 (−7,1; −5,2) 33 | −2,8 (−4,7; −1,0) 19 | −1,5 (−3,8; 0,8) 12 | −4,8 (−6,5; −3,0) 28 |
| Buscar trabajo | −0,9 (−2,0; 0,2) 12 | −2,0 (−3,1; −0,9) 14 | −1,2 (−2,1; −0,3) 20 | +2,0 (0,3; 3,6) 4 | −1,8 (−2,9; −0,7) 20 |
| Trámites con el Estado | −0,8 (−2,0; 0,3) 16 | −2,1 (−3,8; −0,4) 20 | −4,4 (−6,0; −2,8) 32 | −0,0 (−1,6; 1,5) 14 | −2,1 (−3,5; −0,7) 20 |
| Trabajar en línea (requisito) | [−2,3 (−3,5; −1,0) 17] | −2,2 (−3,1; −1,4) 23 | +2,1 (0,4; 3,8) 3 | +3,9 (2,3; 5,5) 2 | −4,1 (−5,9; −2,3) 30 |
| *Video y entretenimiento* | −1,2 (−4,0; 1,7) 15 | −1,8 (−5,0; 1,5) 16 | −5,3 (−8,6; −2,0) 19 | +14,1 (11,3; 16,9) 3 | +13,1 (8,7; 17,4) 4 |
| *Vender* | −1,0 (−1,6; −0,4) 27 | −0,8 (−1,5; −0,2) 22 | +0,7 (−0,2; 1,7) 6 | +3,4 (2,0; 4,9) 1 | +2,2 (0,7; 3,6) 7 |
| *Banca* | −1,2 (−2,7; 0,3) 13 | −1,5 (−3,4; 0,5) 9 | −2,5 (−4,7; −0,3) 12 | +13,5 (11,1; 15,9) 1 | +7,3 (3,2; 11,3) 3 |

Observado, esperado y nacional, en `b_tabla_atlantico.csv`.

**Regla (negativa y con IC bajo cero en todos los años de prueba):** obtener información 2 de 4; correo 3 de 4;
nube 3 de 4; buscar trabajo 2 de 4; trámites 2 de 4; trabajar 1 de 3. **Ninguna se confirma** (`b_regla.csv`).
Lo más estable es el correo (por debajo de 2022 a 2025) y la nube (por debajo salvo en 2024).

**¿Sirve la ECV para ordenar departamentos?** Correlación de Spearman de las 33 brechas entre años seguidos
(`b_spearman_consecutivos.log`):

| | 21-22 | 22-23 | 23-24 | 24-25 | 21-25 |
|---|---|---|---|---|---|
| Obtener información | 0,60 | 0,58 | 0,54 | 0,54 | 0,39 |
| Correo | 0,49 | 0,73 | 0,57 | 0,50 | 0,73 |
| Nube | 0,47 | 0,44 | 0,37 | 0,22 | 0,04 |
| Buscar trabajo | 0,57 | 0,46 | 0,25 | 0,39 | 0,57 |
| Trámites | 0,52 | 0,43 | 0,20 | 0,36 | 0,23 |
| Trabajar en línea | 0,30 | 0,36 | 0,39 | 0,40 | 0,37 |
| Video | 0,59 | 0,59 | 0,37 | 0,57 | 0,45 |
| Vender | 0,60 | 0,35 | 0,40 | 0,58 | 0,28 |
| Banca | 0,18 | 0,51 | 0,26 | 0,44 | 0,12 |

Dentro de cada año, el error muestral explica muy poco de las diferencias entre departamentos (fiabilidad 0,89 a
0,96). Aun así, el orden se repite poco de un año a otro. Al separar varianzas (`b_descomposicion.csv`), el
componente propio de cada año y departamento, que no es muestral, tiene una desviación de 1,2 a 6,8 puntos según
la actividad. Es de 2 a 4 veces el error de diseño y explica del 38 al 78 % de la variación entre departamentos de
un año. Pasa en todos los departamentos: el estadístico de heterogeneidad entre años tiene mediana de 25 a 59 con
4 grados de libertad, donde el error muestral solo daría 4. El Atlántico no es atípico en conjunto (desviación entre
años de su brecha media: puesto 18 de 33). Sí lo es en "obtener información", que cae de +5 a −15 en 2023, el año en
que la lista pasó de 15 a 18 opciones (Q = 143, puesto 3), y en el salto de 2024 en video, banca, vender y trabajar.

## Hallazgos, por gravedad

**Alta**

1. *"Qué coincide en las dos encuestas" no es un hallazgo.* `docs/plan_investigacion.md:272-276`,
   `src/diagnostico_encuestas.py:73-76`. Siete coincidencias de 16 es lo que dan el azar y el estilo del
   departamento, y la réplica fijada no confirma ninguna. Hay que retirarlo, como se retiró la IA.
2. *El intervalo de una brecha departamental solo mide el error muestral y aquí no basta.* `src/replica_ecv.py:66-77`
   y `src/brecha.py:102` (factor calibrado con el margen muestral del DANE). En la ECV, el ruido no muestral de
   cada año es de 2 a 4 veces el muestral. Un "puesto 3 de 33" o un "puesto 24 de 33" de una sola ronda no dice
   dónde está el departamento. Vale para el +5,7 de ENTIC y para el −2,7 de la ECV. Con la IA en 2025, tau = 2,7 y ee
   medio = 0,7; si su ruido anual se parece al de las otras actividades, el error efectivo del Atlántico rondaría 2
   puntos y el IC incluiría cero (*inferencia*).

**Media**

3. *Pares no equivalentes y filtro de edad en ENTIC.* `src/diagnostico_encuestas.py:13-17, 26`; `src/robustez.py:18`.
   "Obtener información" y "video" no miden lo mismo en las dos encuestas. Comprar, vender, banca, buscar trabajo y
   trámites no se preguntan a menores de 18 en ENTIC, pero se codifican "no". Corregido, el Atlántico cambia entre
   0,1 y 0,3 puntos. Las tres actividades más bajas de `src/robustez.py` (vender, redes laborales, seguridad
   social) son todas de ese grupo; solo se comprobó vender.
4. *Error de ENTIC para todos los ítems y departamentos con el factor de la IA del Atlántico (1,45).*
   `src/diagnostico_encuestas.py:39`, `src/robustez.py:30, 66`. El agrupamiento en el hogar varía por ítem (ENTIC:
   correlación intraclase 0,41 en "obtener información" frente a 0,23 en IA), así que los z de otros ítems pueden
   estar inflados.
5. *La prueba de "responde por sí mismo" no mide el módulo TIC.* `docs/plan_investigacion.md:266`,
   `src/diagnostico_encuestas.py:48-49`. P6230 es el informante del capítulo de trabajo. El módulo TIC no tiene
   informante, y en ENTIC III2R1C1 es igual al orden de la persona en el 100 % de los registros.
6. *Regla de UPM.* `src/replica_ecv.py:61-62`. Cinco estratos del Atlántico tienen un solo municipio que no es la
   capital y se tratan como de inclusión forzosa. Si no lo fueran, el ee de la IA pasaría de 0,70 a 1,31. Los
   márgenes del DANE respaldan la regla, pero conviene decirlo.

**Baja**

7. H3 debe decir "no se puede decidir (efecto mínimo detectable ≈ 17 puntos)". `docs/plan_investigacion.md:268`.
8. El resultado de ocupaciones expuestas debe ir junto a media y baja, y en razón. `docs/plan_investigacion.md:269-270`.
9. En 2021 la opción era "Trabajar?". Toda serie con 2021 debe marcarlo.
10. La aproximación de un paso cambia 0,06 puntos como mucho.

## La afirmación central más fuerte que se puede defender

> Con las encuestas oficiales del DANE no se puede decir si el Atlántico usa la IA más o menos de lo que predicen su
> educación, edad, ingreso y empleo. ENTIC 2024 lo pone 5,7 puntos por encima (3.º de 33); la ECV 2025, 2,7 por
> debajo (24.º); el índice de Claude, cerca de lo esperado. La razón es de medición, y se puede cuantificar. En
> nueve actividades en internet preguntadas igual en cinco rondas de la ECV (2021-2025), la parte de la brecha
> departamental que cambia de un año a otro y no es error muestral es de 2 a 4 veces ese error. Además, el orden de
> los departamentos se correlaciona entre 0,18 y 0,73 de un año al siguiente (mediana 0,45). Un puesto departamental de uso
> digital o de IA sacado de una sola ronda no es fiable.

Es un resultado de método, útil para la Alcaldía y para quien compare departamentos. El "rezago económico" (vender,
trabajar en línea, nube, correo) no se puede afirmar: ninguna de las seis actividades pasó la prueba fijada.

## Archivos

- Código: `src/auditoria3/` (`zipcsv.py`, `ecv_anual.py`, `entic.py`, `b_validar.py`, `b_brechas.py`,
  `a2_conglomerados.py`, `a2_armonizado.py`, `a3_coincidencia.py`, `a4_h3.py`, `descargar_ecv_previas.sh`).
- Preregistro: `results/auditoria3/PREREGISTRO_9_4.md`.
- Resultados: `b_validacion.csv`, `b_brechas_todas_ee.csv` (33 × 9 actividades × 5 años), `b_tabla_atlantico.csv`,
  `b_regla.csv`, `b_fiabilidad.csv`, `b_descomposicion.csv`, `a1_ia_2025_33.csv`, `a1_diseno_vs_dane.csv`,
  `a2_comparacion_preguntas.md`, `a2_armonizado.csv`, `a2_conglomerados.csv`, `a2_conglomerados_resumen.csv`,
  `a2_aei_correlaciones.csv`, `a2_entic_vs_ecv2024.csv`, `a3_atlantico_pares.csv`, `a3_conteos_*.csv`, `a4_h3.csv`,
  y los `.log` de cada paso.
- Datos (no versionados): `data/raw/ecv_previas/<año>/` (ZIP del DANE), `docs/` (cuestionarios, manuales,
  diccionarios), `anexos/`, y `p<año>.pkl` / `entic.pkl` (intermedios, ~0,9 GB, se pueden borrar).

Ejecución: `python -I src/auditoria3/b_validar.py 2021 2022 2023 2024 2025`, luego `b_brechas.py <años>` y
`b_brechas.py resumen`; los `a*.py` leen los `.pkl`.
