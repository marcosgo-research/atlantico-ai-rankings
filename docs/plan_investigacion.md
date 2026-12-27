# Plan de investigación (v0, 2026-12-15)

Escrito antes de descargar o abrir datos. Los cambios posteriores se anotan en la sección 8.

## 1. Las tres respuestas

**La idea, en una frase.** Medir si el Atlántico pone los modelos de lenguaje (LLM) a trabajar en su
economía tanto como predicen su ingreso, su educación, su conectividad y su tipo de empleo.

**Dónde está el borde.** Se conoce la *exposición* del empleo por ciudades (Asocapitales, 2026: qué
trabajos podrían cambiar) y que el *uso* es muy desigual dentro de los países de América Latina (Banco
Mundial, octubre de 2026: regiones sin nombre, solo ajustadas por población). En lo revisado hasta ahora
nadie ha comparado el uso observado del Atlántico con el que le correspondería.

**Qué resultado movería el borde.** Una brecha, con su intervalo, entre uso observado y esperado en el
Atlántico, situada frente a la de los demás departamentos, y separando uso general de uso para trabajar.

## 2. Hipótesis (se ponen a prueba, no se dan por ciertas)

- **H1, premisa del autor.** El Atlántico usa los LLM menos de lo que podría: brecha negativa.
- **H2, rival.** No hay rezago de uso. El DANE ya da un indicio a favor: en 2024 usó IA el 23,8 % de los
  internautas del Atlántico, cuarto departamento, frente al 18,0 % nacional y al 25,2 % de Bogotá.
- **H3, conversión.** La gente los usa, pero poco para trabajar: la brecha aparece en el uso laboral
  aunque no aparezca en el uso general.
- **H4, huella.** Desde noviembre de 2022 las ocupaciones más expuestas de Barranquilla A. M. cambiaron
  en empleo, horas o ingreso respecto a las menos expuestas, de forma distinta a otras ciudades.

**Lo que ya se había visto al fijar esto:** las cifras del DANE citadas en H2 y el texto de Asocapitales
sobre Barranquilla. No se habían visto los datos de Anthropic por región, los microdatos ni los contratos.

## 3. Datos

| Pieza | Fuente | Nivel | Papel |
|---|---|---|---|
| Uso de IA por personas | DANE, ENTIC Hogares 2024 (microdatos, catálogo 909) | persona, departamento | **principal** |
| Uso de Claude y porcentaje para trabajo | Anthropic Economic Index, entregas 2025-09 a 2026-06 | región ISO 3166-2 | confirmación y uso laboral |
| Empleo, horas e ingreso por ocupación | DANE, GEIH | persona, ciudad, mes | huella (H4) |
| Exposición por ocupación | Gmyrek et al. (OIT), CIUO-08 | ocupación | huella (H4) |
| PIB y población por departamento | DANE | departamento | uso esperado |
| Contratos públicos que mencionan IA | SECOP II (datos.gov.co `jbjy-vk9h`) | entidad, contrato | adopción del sector público |
| Programas y personas formadas | Alcaldía, Gobernación, Cámara de Comercio | programa | contexto |

Los comunicados oficiales cuentan participantes, no efecto, y a veces difieren entre sí. Sirven para
fechar y describir programas, nunca como medida de impacto.

## 4. Método

1. **Reproducir lo conocido.** Recuperar de los microdatos el 18,0 % nacional y el 23,8 % del Atlántico.
   Si no salen, se para y se corrige.
2. **Brecha de uso (resultado principal).** Modelo ponderado de "usó IA" en personas de 15 a 64 años,
   ajustado con los demás departamentos y aplicado al Atlántico. Predictores: edad, sexo, educación,
   zona, ocupación y acceso a internet. Brecha = observado − esperado.
   - Población total de 15 a 64, no solo internautas: condicionar por internet esconde parte del rezago.
   - Se informa con y sin acceso a internet entre los predictores.
   - El mismo cálculo para cada departamento da la distribución de referencia.
   - Incertidumbre con el diseño muestral, si el archivo trae estrato y conglomerado.
3. **Brecha de uso laboral (H3).** La misma medida con "tareas académicas, profesionales o laborales",
   solo en ocupados que no estudian, porque la encuesta junta estudio y trabajo. Se contrasta con el
   porcentaje de uso para trabajo que publica Anthropic.
4. **Huella (H4).** Ocupación expuesta × después de noviembre de 2022 × Barranquilla, frente a las demás
   ciudades, con estudio de eventos. **Antes de mirar el coeficiente se calcula el efecto mínimo
   detectable.** Si solo se detectarían efectos inverosímiles, se informa así y no se interpreta.
5. **Sector público.** Contratos que mencionan IA sobre el total contratado, por departamento y año. Se
   revisa a mano una muestra para descartar falsos positivos.

## 5. Reglas de decisión

- **Apoya H1:** brecha negativa, intervalo que excluye cero y Atlántico en el tercio inferior.
- **Contradice H1:** brecha cercana a cero o positiva. En ese caso se dice en la primera línea.
- **Apoya H3:** brecha laboral negativa y menor que la general, con la misma dirección en ambas fuentes.
- **Sin conclusión:** las dos fuentes se contradicen o el intervalo admite ambos signos.

## 6. Límites conocidos

- El uso no es impacto. Los pasos 2 y 3 miden adopción; solo el 4 busca efecto económico.
- Con un solo departamento no se puede estimar el efecto de los LLM sobre el PIB del Atlántico. No se
  dará esa cifra.
- ENTIC 2024 es una foto de hace dos años en un fenómeno que cambia deprisa.
- Anthropic mide una sola plataforma, no el mercado. ChatGPT, Gemini o Copilot pueden repartirse distinto.
- No se ha encontrado una encuesta representativa de *empresas* con dato departamental de IA. Las cifras
  de la Cámara de Comercio salen de sus propios afiliados y clientes.

## 7. Fases

1. Comprobar cobertura de cada fuente, sin mirar resultados. Hecho para ENTIC, Anthropic y SECOP; falta GEIH.
2. Pasos 1 a 3: brecha de uso. **Es el núcleo; si no se sostiene, no se sigue con el resto.**
3. Pasos 4 y 5.
4. Plan de escritura (`docs/plan_escritura.md`), artículo y revisión final.

## 8. Cambios al plan

**2026-12-15, tras comprobar la cobertura** (sin ver ningún valor nuevo del Atlántico):

- Paso 1 hecho: los microdatos de ENTIC reproducen las cinco cifras publicadas que se probaron (18,0
  nacional; 25,2 Bogotá; 25,0 Santander; 24,7 Quindío; 23,8 Atlántico). `src/reproduce_entic.py`.
- ENTIC tiene 5.500 personas del Atlántico; 4.061 respondieron a la pregunta de IA.
- ENTIC **no trae la ocupación concreta**, solo actividad principal y posición en el empleo. El "tipo de
  empleo" del modelo usa esas dos. Sí trae el ingreso del hogar, que se añade como predictor.
- ENTIC **no muestra estrato ni conglomerado** con ese nombre. Si se confirma en el diccionario, se
  remuestrean hogares y se avisa de que el intervalo puede quedar corto.
- Anthropic publica regiones de Colombia desde noviembre de 2025, no desde septiembre: cuatro periodos
  (nov. 2025, feb., abr. y may. 2026) y entre 18 y 23 departamentos. Los que faltan son los de poco uso,
  así que la comparación solo vale entre los publicados.
- SECOP II: 193.186 contratos del Atlántico, de 2016 a diciembre de 2026.

**2026-12-15, especificación exacta de los pasos 2 y 3** (fijada antes de calcular ninguna brecha):

- *Población:* 15 a 64 años. Quien no usa internet cuenta como "no usó IA".
- *Modelo:* logístico ponderado, ajustado sin el departamento evaluado y aplicado a él, para los 33.
  Predictores: sexo × tramo de edad de 5 años, nivel educativo, zona, actividad principal, posición en el
  empleo e ingreso del hogar. Variante B: lo mismo más "usó internet".
- *Uso laboral:* "usó IA para tareas académicas, profesionales o laborales", solo en personas cuya
  actividad principal fue trabajar. Mismos predictores.
- *Error muestral:* por hogares, multiplicado por la razón entre el margen que publica el DANE para el
  Atlántico y el que sale por hogares para la misma cifra. Corrige la falta del segmento en el archivo.
- *Referencia:* la brecha del Atlántico se sitúa entre las 33. "Tercio inferior" = puesto 23 o peor.
  "Cercana a cero" = menos de 2 puntos porcentuales.
- *Anthropic:* (parte del uso nacional) / (parte de la población de 15 a 64), por periodo. Lo esperado sale
  de una recta en logaritmos sobre el PIB por habitante de 2025, ajustada sin el Atlántico; segunda
  versión con la proporción de adultos con título superior (técnico profesional o más). El uso para
  trabajo se compara por puesto.

**2026-12-15, resultado de los pasos 2 y 3: contradice H1 y no apoya H3** (`results/brecha_entic.csv`).
Uso general: 23,9 % observado, 18,3 % esperado, brecha de +5,7 puntos (IC 95 %: 3,2 a 8,1), puesto 3 de
33. Uso en tareas, ocupados: +3,8 puntos (0,8 a 6,7), puesto 2 de 33. Pendiente de auditoría independiente.

**2026-12-15, ampliación posterior al resultado (exploratoria, no fijada de antemano).** Si la gente ya usa
IA más de lo esperado, la pregunta pasa a ser si ese uso llega a la economía. `src/robustez.py` aplica el
mismo modelo a las 31 actividades en internet de la encuesta. El Atlántico queda por debajo de lo esperado
en 23, con puesto mediano 20 de 33; la IA es de las pocas excepciones. Lo más bajo es lo económico: vender en
línea (puesto 31), redes profesionales (32), pagar seguridad social (33). Los intervalos usan la razón de
diseño de la pregunta de IA y no corrigen por comparar 31 actividades. Es una pista, no una prueba:
no dice si la IA ya usada se convierte en ventas, horas o ingreso.

Cautela: en Neiva (1,4 %) y Tunja (11,5 %) el uso es tan inferior al esperado (22,9 % y 31,7 %) que
puede haber diferencias de aplicación de la encuesta entre departamentos, y eso afectaría a cualquier puesto.

**2026-12-15, auditoría independiente** (`results/auditoria/INFORME_AUDITORIA.md`). Reescrita desde cero, la
brecha sale idéntica. Lo que cambia en la lectura:

- *Uso general, se sostiene con cautela.* +5,7 puntos, positiva con todos los modelos, grupos de
  referencia y controles probados. El intervalo solo cubre el error muestral. Puesto 3, con rango
  plausible de 2 a 6. Entre departamentos hay diferencias de este tamaño que pueden ser de medición; no
  hay datos de encuestador para comprobarlo.
- *Uso laboral, se retira la lectura.* La pregunta junta estudio y trabajo, y los +3,8 puntos son casi
  todos arrastre del uso general. Entre ocupados que usan IA, la emplean para esas tareas el 75,6 %, frente
  al 79,0 % esperado (−3,5 ± 3,7): sin diferencia clara. **H3 no se puede decidir con ENTIC.**
- *Claude frente al PIB, se retira.* Con 9 a 23 regiones, el intervalo de predicción incluye 1 en todos los
  periodos. Tampoco se puede decir que esté por debajo de lo que predice la educación.
- *Claude, índice menor que 1.* Se debe a Bogotá, que concentra entre el 39 y el 46 % del uso.
- *Quién explica la brecha* (exploratorio). Barranquilla +8,7 puntos, resto del departamento +3,1. De 15
  a 24 años +9,5; de 25 a 64, +4,3. Sin quienes se dedican a estudiar, +3,9. Los estudiantes pesan, pero
  no lo explican todo.
- *Desviación del plan no avisada:* "ocupados que no estudian" (paso 3) no era posible, porque ENTIC no
  pregunta asistencia escolar. Se usó la actividad principal.
- Corregido en `src/brecha.py`: denominador del puesto en uso para trabajo (15 de 20 y 19 de 19).

**2026-12-15, especificación de H4** (fijada con datos anteriores a noviembre de 2022; nadie ha tabulado
todavía ningún resultado posterior por grupo de exposición). Código: `src/huella.py`.

- *Datos:* GEIH, 23 ciudades (`docs/datos_geih.md`), ocupados. Antes: 2021T1 a 2022T3. Después: 2023T1 a
  2026T3. Se omite 2022T4, que mezcla ambos y estrena una pregunta de remuneración.
- *Grupos:* altas = gradientes 1 a 4 de la OIT; bajas = "no expuestas" (A). Versión estricta: gradientes
  3 y 4 (B).
- *Medida:* cambio en el logaritmo del cociente altas/bajas, Barranquilla A. M. menos la media simple de las
  otras 22 ciudades. Es un efecto **diferencial**: no detecta lo que la IA cambie por igual en todas.
- *Resultado principal, uno solo:* empleo, grupo A. *Secundario:* horas habituales, grupo A. Lo demás
  (grupo B, 15 a 28 años, por año, otras bases) es sensibilidad. El ingreso se informa pero **no se
  interpreta**: el DANE cambió su tratamiento en 2022 y solo quedan dos trimestres previos comparables.
- *Error:* muestral por vivienda más la dispersión real entre ciudades; valor p por permutación entre las 23
  (el mínimo posible es 0,043). El segmento no es público, así que el error muestral puede quedar corto.
- *Efecto mínimo detectable* (80 % de potencia, `results/huella/potencia.csv`): **unos 10 puntos
  logarítmicos en empleo y 4 en horas**. Es optimista: usa la dispersión de un año para un periodo de
  cuatro. Efectos de pocos puntos no se verían.
- *Placebo 2021 a 2022:* sin señal (empleo +0,022, p = 0,57; horas +0,013, p = 0,57).
- *Regla:* apoya H4 solo si en el resultado principal el intervalo excluye cero, p ≤ 0,05 y el signo es el
  mismo en 2023, 2024, 2025 y 2026. Si no, se informa "sin huella detectable con estos datos" y la cota,
  **nunca** "la IA no tuvo efecto".
- *Exploratorio:* entre las 23 capitales, correlación de Spearman entre la brecha de uso de IA
  (`results/capitales_ia.csv`) y el cambio en empleo y horas. Con 23 puntos solo se vería una relación fuerte.

**2026-12-15, resultado de H4: sin huella detectable con estos datos** (`results/huella/efectos.csv`;
auditoría pendiente). Empleo, resultado principal: −0,020 (IC 95 %: −0,116 a 0,077; p = 0,65). Por año el signo
cambia (+0,011; 0,000; −0,022; −0,085). Horas: +0,003 (−0,024 a 0,030; p = 0,87). Se descartan diferencias
grandes con las otras ciudades, no efectos de pocos puntos ni cambios comunes a todas. Exploratorio: las
capitales que más usan IA no muestran un cambio distinto en empleo (rho = 0,19; p = 0,41) ni en horas
(rho = −0,37; p = 0,08).

**2026-12-15, resultado del paso 5: sector público en la mitad de la tabla** (`results/secop/informe.md`;
auditoría pendiente). Entidades públicas del Atlántico, 2023 a 2026: 11 contratos que compran o construyen IA,
leídos uno a uno; 0,76 por 10.000 (IC 95 %: 0,38 a 1,36), puesto 13 de 33 (rango 7 a 23). El clasificador
automático daba el puesto 5, pero cuenta 25 donde la lectura halla 11. Sin contratos de prestación de
servicios personales ni entidades nacionales sube al puesto 2 (rango 1 a 10): el puesto depende del denominador.
La Cámara de Comercio va aparte: en 2025 y 2026, 321 contratos de formación y promoción (7.393 millones de
pesos) frente a 11 de compra o desarrollo (642 millones). La cifra de "77 contratos" no se confirma.

**2026-12-15, segunda auditoría: empleo y contratos** (`results/auditoria2/INFORME_AUDITORIA2.md`). Corrige lo
escrito arriba:

- *H4 se reproduce y se sostiene:* −0,020 (−0,12 a +0,08). Pero el efecto mínimo detectable real en empleo es
  de **unos 14 puntos logarítmicos, no 10**: la dispersión entre ciudades en cuatro años (0,042) fue mayor que
  la del año usado al planear (0,027). En horas sigue en unos 4.
- *Deriva tardía, sin demostrar:* el efecto por año baja de forma continua (+0,011; 0,000; −0,022; −0,085). Ni la
  pendiente (p = 0,22) ni 2026 (p = 0,30) se distinguen del ruido. Conviene repetirlo con más datos.
- *Contratos, el puesto 13 era la lectura más desfavorable:* el Atlántico y la muestra de las demás se
  etiquetaron con distinto rigor. Con criterio uniforme el puesto es **cerca del 9 de 33 (5 a 20)**, y los
  contratos, entre 11 y unos 17 según cómo se resuelvan las dudas. No se distingue con claridad de la mediana.
- *Distrito:* ningún contrato de 2023 a 2026 nombra la IA como objeto, pero en 2023 siguió pagando la
  plataforma que aloja a ALBA (826 millones de pesos, CO1.PCCNTR.4900622). No se puede decir "no compró IA".
- *Cámara de Comercio:* se confirma, con 300 a 321 contratos de formación según el criterio.

## 9. Segunda ronda: réplica y conversión (fijada el 2026-12-15, antes de abrir los datos)

Pregunta: ¿es real la ventaja del Atlántico en uso de IA, y ese uso llega al trabajo y a los negocios?
Del archivo de 2025 solo se ha leído el diccionario; no se ha descargado aún el módulo con la pregunta de IA.

**9.1 Réplica en la ECV 2025** (DANE, catálogo 905; pregunta P1083S21, "usar herramientas de IA"). Otra
encuesta, otro año y otro diseño.

- *Principal, uno solo:* misma brecha de la sección 8: 15 a 64 años, quien no usa internet cuenta como
  "no", logístico ponderado ajustado sin el departamento. Predictores: sexo × 5 años de edad, nivel educativo
  (P8587), zona, actividad (P6240), posición (P6435) e ingreso del hogar en deciles nacionales.
- *Error:* ahora con el diseño real: estratos (ESTRATO2020) y conglomerados (municipio si el estrato tiene
  varios; segmento si tiene uno). Los estratos con un solo conglomerado se centran en la media general.
- *Se replica* si la brecha supera 2 puntos, el intervalo excluye cero y el puesto es 11 o mejor. *No se
  replica* si es menor de 2 puntos. En otro caso, réplica parcial. Se informa salga lo que salga.
- *Estabilidad de la medición:* correlación de Spearman entre las 33 brechas de 2024 y 2025. Cercana a cero
  indicaría que buena parte es ruido de aplicación. Se mira aparte Huila, sospechosa en 2024.
- *Control:* añadir asistencia escolar (P8586), que ENTIC no tenía, y repetir solo con quienes no estudian.

**9.2 Conversión en las personas (H3), ECV 2025.** Ocupados de 15 a 64 años que **no estudian**.

- *Principal:* entre los que usan IA, proporción que además vende por internet (P1083S14) o trabaja en línea
  como requisito de su empleo o actividad (P1083S15), observada menos esperada. **H3 se apoya** si es
  negativa y su intervalo excluye cero. Es coincidencia en la misma persona, no prueba de que use la IA
  para eso.
- *Secundarios:* uso de IA entre estos ocupados; lo mismo en ocupaciones expuestas y no expuestas (grupos A de
  la OIT, por P6370S2); y cada actividad económica por separado en todos los ocupados.

**9.3 Conversión en los negocios, EMICRON** (micronegocios de hasta 9 personas, 24 ciudades, 2025).

- *Principal:* vende por internet mediante plataforma (P1006_7), Barranquilla A. M. frente a lo esperado por rama
  (12 grupos), tamaño y sexo, edad y educación del propietario, si están en el archivo. Ajuste sin Barranquilla.
- *Secundarios:* internet (P2524), página web (P2532), redes sociales (P1559), compra en línea (P1006_6); y los años
  2022 a 2024 para ver si es estable.
- *Apoya* la pista de ENTIC si es negativa y Barranquilla queda en el tercio inferior de las 24 ciudades.
  La encuesta **no pregunta por IA**: mide digitalización, no uso de IA.

Con varias pruebas, solo las tres "principales" deciden; el resto describe.

**Decisión del autor, 2026-12-15:** publicación abierta, en español, útil para la Alcaldía y para cualquiera. Sin
encuesta propia a empresas: no hay acceso y tratarían el dato como reservado. La evidencia sobre negocios
saldrá solo de fuentes públicas.

**Antes de estimar 9.1 y 9.2, tras validar** (680 de 680 cifras publicadas coinciden; `results/ecv/validacion.csv`).
La ECV pregunta el nivel alcanzado solo a quien no estudia; a quien estudia, el nivel que cursa, que se lleva a la
misma escala como "sin título". El error propio queda igual o por encima del que publica el DANE para totales.

**2026-12-15, resultado de 9.1: la ventaja en uso de IA NO se replica; cambia de signo.** ECV 2025: 6,8 %
observado, 9,5 % esperado, brecha de −2,7 puntos (IC 95 %: −4,1 a −1,4), puesto 24 de 33 (`results/ecv/`). Con
asistencia escolar, sin estudiantes o solo con internautas, igual. **Queda retirada la afirmación "el Atlántico
usa IA más de lo esperado"**: depende de la encuesta. Tampoco se puede afirmar lo contrario con firmeza.

- Las encuestas no miden lo mismo: entre 15 y 64 años, el país pasa de 17,6 % (2024) a 8,5 % (2025).
- Las brechas de los 33 departamentos apenas se parecen (Spearman 0,36; 0,17 sin Amazonia, Orinoquia e islas).
- No se debe a que otra persona responda: el 95 % contestó por sí mismo y el signo es el mismo.

**Resultado de 9.2: H3 no se apoya.** Entre ocupados que usan IA, 66,5 % vende o trabaja en línea, frente a 66,4 %
esperado (+0,1; −11,7 a +11,9; n = 115). El intervalo es demasiado ancho para decidir. En ocupaciones muy
expuestas el uso de IA es menor de lo esperado (−6,3; −8,6 a −3,9; puesto 28), pero sufre la misma duda que 9.1.

**Hallazgo exploratorio: qué coincide en las dos encuestas** (`results/ecv/coincidencia_encuestas.csv`, 16
actividades comparables). Por debajo de lo esperado en ambas: nube (−11,7 y −4,8), correo (−4,0 y −4,8), trabajar en
línea por requisito (−2,4 y −4,1), buscar trabajo (−5,4 y −1,8), trámites con el Estado (−2,5 y −2,1) y
obtener información (−7,7 y −20,4). Por encima en ambas: video y entretenimiento (+6,1 y +13,1). Se contradicen IA,
vender y banca: **se retira también la pista de "vender en línea"**.

**9.4 Prueba que sigue, fijada ahora:** las seis actividades de arriba, en la ECV de años anteriores con las mismas
preguntas, sin haberlos abierto. Una se confirma si la brecha es negativa y su intervalo excluye cero en
todos los años disponibles. La afirmación central solo usará las que se confirmen.

**2026-12-15, resultado de 9.3** (`docs/datos_emicron.md`, `results/emicron/`; 1.099 de 1.100 cifras publicadas
reproducidas). En 2025 vende por internet mediante plataforma el 0,31 % de los micronegocios de Barranquilla A. M.,
frente al 3,45 % esperado: −3,1 puntos, puesto 24 de 24, y 22 o 24 en 2022 a 2024. Se cumple la regla de 9.3, **pero la
evidencia es débil**: contando la dispersión normal entre ciudades el intervalo incluye cero (−9,7 a +2,4), y la pregunta
parece aplicarse de forma muy distinta según la ciudad ("atención al cliente por internet": 0,9 % en Barranquilla y
98,9 % en Santa Marta). La encuesta no pregunta por IA. Además, la ECV 2025 da lo contrario para "vender" en personas.
Desviación: la educación del propietario no está en el archivo y no entra en el modelo.

**2026-12-15, tercera auditoría y resultado de 9.4: ninguna de las seis actividades se confirma**
(`results/auditoria3/INFORME_AUDITORIA3.md`). **Se retira "lo que coincide en ambas encuestas"**: 12 de los 33
departamentos tienen más coincidencias que el Atlántico, y emparejarlo con otros departamentos al azar da lo mismo
(p = 0,47). Otras correcciones a lo escrito arriba:

- El 95 % que "contestó por sí mismo" corresponde al capítulo de trabajo. El de TIC no registra quién informa,
  así que esa explicación **no queda descartada con datos**.
- H3 es **indecidible**, no "no apoyada": con n = 115 solo se vería una diferencia de unos 17 puntos.
- El −6,3 en ocupaciones expuestas es el mismo déficit general de la ECV, no un hallazgo sobre conversión.
- Uso de IA en el Atlántico: +5,7 (ENTIC), −2,7 (ECV) y Claude 0,80 a 0,91 de su peso, compatible con 1. No se
  puede afirmar ventaja ni rezago.

## 10. Reformulación (2026-12-15): las tres respuestas

**La idea.** Una sola ronda de encuesta no permite saber si un departamento usa la IA, u otra herramienta digital,
más o menos de lo que le corresponde. El Atlántico es el caso: 3.º de 33 en una encuesta y 24.º en otra.

**El borde.** Las cifras departamentales se publican y se citan con su margen muestral. Falta comprobar en la
literatura quién ha medido el error no muestral de estas encuestas. **No se ha hecho aún: no afirmar novedad.**

**El resultado que lo mueve.** En nueve actividades preguntadas en cinco rondas de la ECV (2021 a 2025), la parte de la
brecha departamental que cambia de un año a otro sin ser muestral es de 2 a 4 veces el error muestral, y el orden de
los departamentos se parece poco entre años seguidos (Spearman de 0,18 a 0,73; mediana 0,45). Límite: parte de ese
cambio puede ser real o venir de cambios del cuestionario, y hay que separarlo antes de publicar.

**10.1 ¿Cambio real, cambio de cuestionario o ruido de aplicación?** (fijado el 2026-12-15, antes de calcularlo). El autor
aprobó la reformulación. Tres pruebas sobre las brechas departamentales:

1. *Mismo año, dos encuestas.* En 2024 hay ENTIC y ECV. Entre ellas no cabe cambio real apreciable. Se compara la
   discrepancia entre ambas con el error muestral conjunto y con el cambio de la ECV entre años seguidos.
2. *Mismo cuestionario, años seguidos.* Se separan los pares de años según si la pregunta, la lista de opciones y su orden
   son idénticos. Si la variación anual no muestral es similar en ambos grupos, el cuestionario no la explica.
3. *Control negativo.* El mismo cálculo con características que casi no cambian de un año a otro: educación superior
   terminada y sexo en personas de 35 a 64 años, y bienes duraderos del hogar. Si ahí la variación no muestral es cercana
   a cero, el error de diseño está bien calculado y el exceso es propio de las preguntas digitales.

*Lectura:* si (1) es mucho mayor que el error conjunto y (3) sale limpio, domina la medición. Si (3) también falla, el error
muestral está subestimado y hay que corregir la afirmación central. Si (1) es pequeño, parte del cambio es real.

**2026-12-15, resultado de 10.1: domina la medición** (`results/fiabilidad/INFORME_FIABILIDAD.md`; cifras clave recalculadas aparte).
Mismo año, dos encuestas: varianza no muestral de 19,8 veces la muestral y correlación corregida de 0,13. Mismo cuestionario: 9,5 frente
a 7,7 veces cuando cambió. Control negativo: kappa mediano de 0,96 frente a 3,29. Error realista de una ronda: 3,4 veces el muestral.
No identificado: quién causa el error, si el orden de la ENTIC se repetiría en otra ronda y qué parte menor es cambio real.

**2026-12-15, revisión final** (`results/revision_final/INFORME_REVISION_FINAL.md`). Las cifras se reproducen. Se corrige el argumento:

- Se añade una **cuarta prueba, no prevista**: la brecha de la ENTIC 2024 no se asocia con lo que distingue a la ronda 2024 de la ECV
  (−0,14; −0,33 a 0,07) y sí con la media de las otras rondas (0,43; 0,31 a 0,54). Rehecha aparte en `src/fiabilidad/cuarta_prueba.py`.
- El intervalo realista de la IA usa ahora la discrepancia de la propia IA entre encuestas: −2,1 a 13,4 (ENTIC) y −8,2 a 2,7 (ECV).
- El puesto en contratos va de 2 a 23 según el criterio, no de 5 a 20.
- El detalle de las pruebas de 10.1 (`results/fiabilidad/prerregistro.md`) entró en git junto con los resultados. Su orden solo consta en
  las fechas de los archivos: 13:15 la regla y 13:28 la primera salida.

**2026-12-27, versión 1.1.** Tres cifras de la simulación de rondas pasan a ser las de `results/fiabilidad/rondas.csv` (47 a 63 %; unas 26;
entre 7 y 34). Las de la v1.0 (47 a 62 %; unas 25; entre 6 y 35) venían de la simulación de la revisión final
(`src/revision_final/rondas.py`); la diferencia es ruido de simulación. Los contratos pasan de «entre 11 y unos 17» a «entre 11 y 20», el
rango completo de la relectura (`results/auditoria2/secop_rango.csv`). La correlación de rangos sigue en 0,36 con el ajuste exacto
(`results/ecv/estabilidad_2024_2025.csv`); el 0,35 de `resumen_apoyo.csv` sale de la aproximación de un paso, que intercambia los puestos
13 y 14 de Antioquia y Chocó.
