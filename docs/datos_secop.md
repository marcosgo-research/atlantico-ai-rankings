# Contratación pública de IA en SECOP II (paso 5 del plan)

Escrito el 2026-12-15 **antes de contar ningún contrato de IA**. Lo único que se había mirado al
fijarlo: el número total de contratos por año, orden, estado, tipo, justificación de la modalidad y
departamento, y la lista de entidades del Atlántico con más contratos. Los cambios posteriores van en la
sección 9, con fecha y motivo.

## 1. Pregunta

¿Cuánto contratan IA las entidades públicas de cada departamento, y dónde queda el Atlántico frente a
los demás? Es una medida de **adopción del sector público**, no de uso por personas ni de impacto.

## 2. Fuente y columnas

- SECOP II, contratos electrónicos: `https://www.datos.gov.co/resource/jbjy-vk9h.json` (Socrata).
- Columnas pedidas, y ninguna otra: `nombre_entidad`, `nit_entidad`, `departamento`, `ciudad`, `orden`,
  `sector`, `proceso_de_compra`, `id_contrato`, `referencia_del_contrato`, `estado_contrato`,
  `codigo_de_categoria_principal`, `descripcion_del_proceso`, `objeto_del_contrato`, `tipo_de_contrato`,
  `modalidad_de_contratacion`, `justificacion_modalidad_de`, `tipodocproveedor`, `fecha_de_firma`,
  `valor_del_contrato`, `urlproceso`, `ultima_actualizacion`.
- `tipodocproveedor` es solo el *tipo* de documento del contratista (cédula, NIT…), no su número. Se pide
  para separar personas naturales de empresas (sección 7).
- **Nunca** se piden nombres de contratistas, representantes, supervisores u ordenadores del gasto, números
  de documento ni datos bancarios. `src/secop/socrata.py` rechaza cualquier consulta que los nombre.
- Los textos de objeto pueden contener por excepción un nombre o un número de cédula. En lo que se guarda
  en `results/secop/` se borran las cifras de 6 o más dígitos y no se copia texto con nombres de personas.
- El agregado por departamento se pide al servidor (`count`, `sum`); las filas solo se bajan para los
  contratos candidatos. Todo lo descargado queda en `data/raw/secop/` (fuera de git), página a página.
- **SECOP I / SECOP Integrado** (`rpmr-utcd`) solo se añade si SECOP II no cubre bien la ventana principal.
  Se decide mirando cuántos contratos aporta cada plataforma por año, sin mirar IA. Si se añade, se quitan
  de SECOP Integrado los registros con origen SECOP II para no contar dos veces.

## 3. Universo y denominador

- Contratos con `fecha_de_firma` entre el 2019-01-01 y el último dato publicado (diciembre de 2026).
- Se excluyen los estados `Borrador` y `Cancelado` (18 filas en total). Todo lo demás cuenta.
- Año = año de `fecha_de_firma`. Los contratos sin fecha de firma quedan fuera de numerador y denominador.
- Departamento = `departamento` de la entidad tal como viene. `No Definido` se informa aparte y no entra en
  el puesto. Las unidades comparadas son 33: 32 departamentos y Bogotá D. C.
- **Ventana principal: 2023 a 2026** (después de ChatGPT, noviembre de 2022). Se informa también 2019–2026
  y cada año por separado.

## 4. Búsqueda

Se busca en `objeto_del_contrato` y `descripcion_del_proceso`. Un contrato es candidato si cualquiera de
los dos campos casa con algún término.

**Normalización antes de buscar:** mayúsculas; tildes y diéresis quitadas (NFKD; Ñ queda como N);
signos de puntuación cambiados por espacio; espacios repetidos reducidos a uno. Así "Aprendizaje
automático", "APRENDIZAJE AUTOMATICO" y "aprendizaje-automático" son lo mismo. Los textos con caracteres
dañados (`AUTOM�TICO`) se cubren con comodines en la consulta al servidor y con `.?` en la expresión local.

**Términos claros** (expresiones con límite de palabra sobre el texto normalizado):

| Grupo | Términos |
|---|---|
| IA explícita | INTELIGENCIA(S) ARTIFICIAL(ES); IA GENERATIVA; INTELIGENCIA ARTIFICIAL GENERATIVA |
| Productos | CHATGPT, CHAT GPT, GPT seguido de número (GPT 4…), OPENAI, COPILOT (no COPILOTO), GEMINI DE GOOGLE / GOOGLE GEMINI |
| Técnicas | APRENDIZAJE AUTOMATICO, APRENDIZAJE DE MAQUINA(S), MACHINE LEARNING, DEEP LEARNING, APRENDIZAJE PROFUNDO, RED(ES) NEURONAL(ES), VISION ARTIFICIAL, VISION POR COMPUTADOR(A) |
| Lenguaje | MODELO(S) DE LENGUAJE, LLM, LARGE LANGUAGE MODEL, PROCESAMIENTO DE(L) LENGUAJE NATURAL, NLP |
| Conversacionales | CHATBOT(S), CHAT BOT, BOT(S) CONVERSACIONAL(ES), AGENTE(S) CONVERSACIONAL(ES), ASISTENTE(S) VIRTUAL(ES) INTELIGENTE(S) |

**El token ambiguo "IA".** Puede ser sigla de otras cosas, un código o un trozo de palabra mal
codificada ("TECNOLOG IA"). Regla fijada:

1. Se busca "IA" solo como palabra suelta (o "I A" tras quitar los puntos de "I.A.").
2. Cuenta como término claro solo dentro de una de estas frases: "(IA)" o "IA" justo después de
   INTELIGENCIA ARTIFICIAL; DE / CON / EN / POR / SOBRE / LA / USO DE seguido de IA; IA seguido de
   GENERATIVA, CONVERSACIONAL, APLICADA, RESPONSABLE, ETICA; HERRAMIENTA(S) / SOLUCION(ES) / PLATAFORMA(S) /
   MODELO(S) / AGENTE(S) / ASISTENTE(S) / SISTEMA(S) / SERVICIO(S) seguido de "DE IA" o "CON IA" o "IA".
3. Un contrato cuyo único acierto es "IA" fuera de esas frases se guarda como candidato débil, se clasifica
   (d) salvo que la lectura diga otra cosa, y su precisión se informa aparte.

"ASISTENTE VIRTUAL" sin "inteligente" y "LENGUAJE NATURAL" sin "procesamiento" también entran solo como
candidatos débiles, con la misma regla.

## 5. Clasificación de cada acierto

| Clase | Qué es | Ejemplos |
|---|---|---|
| **(a) compra o construye IA** | El objeto principal es adquirir, licenciar, desarrollar, implantar u operar un sistema, herramienta o servicio de IA, o un bien cuyo componente especificado es IA | licencias de Copilot o ChatGPT; desarrollo de un chatbot; modelos de *machine learning* para la entidad; cámaras con analítica por IA cuando la IA está en la especificación; investigación que construye un modelo |
| **(b) formación, promoción o estudio sobre IA** | La IA es el tema, no la herramienta comprada | cursos, diplomados, talleres, eventos, ferias, *hackathons*; dotación de aulas para enseñar IA; estudios, política o lineamientos sobre IA |
| **(c) mención incidental o de relleno** | La IA aparece como uno de varios temas, como medio o como contexto, y el objeto es otra cosa | "apoyo a la gestión … transformación digital, inteligencia artificial y demás"; "uso de herramientas de IA para elaborar informes" |
| **(d) falso positivo** | El término casó pero no habla de IA | "IA" como otra sigla; "copiloto"; "asistente virtual" como persona; "lenguaje natural" en otro sentido |

**Casos dudosos, reglas fijadas antes de leer:**

- Contratos de prestación de servicios de una persona: (a) si el entregable es desarrollar, implantar,
  entrenar u operar IA para la entidad; (b) si enseña o promueve IA; (c) si la IA es un medio o un tema
  entre otros.
- Licencias de ofimática o nube que nombran la IA solo como una función más del paquete: (c). Si se compran
  licencias de IA concretas (Copilot, ChatGPT Enterprise): (a).
- Bienes cuyo fin es enseñar (kits de robótica e IA para colegios): (b).
- Si hay varias funciones, manda el objeto principal; si sigue la duda, se elige la clase **más baja en la
  escala de adopción** (c antes que b, b antes que a) y se anota el motivo.

**Clasificador automático.** Las cuatro clases se asignan primero con reglas de palabras clave
(`src/secop/clasifica.py`), iguales para todos los departamentos. Después:

- Se leen a mano **todos** los aciertos del Atlántico (2019–2026).
- Se lee a mano una muestra aleatoria simple de **250** aciertos de los demás departamentos, semilla
  **20261215**, sacada del conjunto completo de candidatos fuera del Atlántico antes de ver sus etiquetas.
- La lectura es del texto del objeto y de la descripción, sin mirar la etiqueta automática primero cuando
  es posible; se registra la etiqueta manual y, si es dudosa, el motivo.
- La muestra se saca **antes** de ajustar las reglas automáticas. Las reglas se ajustan leyendo solo
  aciertos de fuera del Atlántico y fuera de la muestra, para que la precisión medida no salga inflada.

## 6. Medidas

Para cada departamento y año, y para las ventanas 2023–2026 y 2019–2026:

- **Tasa:** contratos de IA por cada 10.000 contratos firmados.
- **Peso en valor:** valor de los contratos de IA / valor de todos los contratos, en porcentaje.
- "Contrato de IA" en la medida principal = **clase (a)**. Se informan también (b), (a)+(b) y (c).
- **Valores irreales:** valor ≤ 0 o mayor que 1 billón de pesos (10¹²) se excluye del peso en valor, en
  numerador y denominador. Se cuenta cuántos hay.
- **Duplicados:** se cuenta una vez cada `id_contrato`. Se informa cuántos procesos (`proceso_de_compra`)
  tienen más de un contrato de IA (lotes o fraccionamiento).

**Intervalos y puesto.**

- Tasa: intervalo de Poisson exacto (Garwood) al 95 %, con el denominador fijo.
- Peso en valor: *bootstrap* de los contratos de IA del departamento (número ~ Poisson, valores remuestreados), 10.000 repeticiones.
- Puesto (1 = mayor tasa entre 33): 10.000 simulaciones en las que la tasa de cada departamento se saca de
  Gamma(k + ½, 1)/N (a priori de Jeffreys); se da la mediana y el intervalo del 95 % del puesto.
- Comparación principal: **etiquetas automáticas en todos los departamentos**, para que el Atlántico se
  mida igual que los demás. Variante: etiquetas manuales en el Atlántico frente a los demás corregidos por
  la precisión de la muestra manual, con su incertidumbre.
- **Precisión:** proporción de aciertos que no son (d), y proporción que son (a), con intervalo de Wilson al
  95 %, en el Atlántico y en la muestra. También el acuerdo entre etiqueta automática y manual.

## 7. Sesgos y versiones de sensibilidad

- **Bogotá** concentra entidades nacionales: se informa con y sin orden `Nacional`.
- **Contratos de prestación de servicios de personas** inflan el denominador (cerca del 73 % del registro) y
  pueden fraccionar una misma tarea. Definición: `justificacion_modalidad_de` = "Servicios profesionales y
  apoyo a la gestión" y contratista persona natural (`tipodocproveedor` distinto de NIT, Otro y No
  Definido).
- Versiones:
  - **S1:** sin contratos de servicios de personas (numerador y denominador).
  - **S2:** sin entidades de orden `Nacional`.
  - **S3:** S1 y S2 juntas.
  - **S4:** peso en valor con los diez contratos más grandes de cada departamento fuera, para ver si un solo
    contrato mueve el resultado.
- Contratos modificados: el registro trae el valor vigente, no el original; las adiciones no se suman aparte.
- El campo `orden` tiene errores (alcaldías marcadas como nacionales). Se usa tal como viene y se avisa.

## 8. Entidades concretas

- **Distrito de Barranquilla:** `nit_entidad` 890102018 ("DISTRITO ESPECIAL INDUSTRIAL Y PORTUARIO DE BARRANQUILLA").
- **Gobernación del Atlántico:** `nit_entidad` 890102006 ("DEPARTAMENTO DEL ATLANTICO**").
- **Cámara de Comercio de Barranquilla:** se busca por nombre (con y sin tilde, "CCB", "CAMARA DE COMERCIO")
  y por NIT, en SECOP II y en SECOP Integrado. Las cámaras son entidades privadas con funciones públicas y
  no están obligadas a publicar en SECOP salvo cuando ejecutan recursos públicos, así que su ausencia no
  prueba que no contraten IA. Una fuente secundaria afirma 77 contratos de IA en 2025 y 2026; se dice si el
  registro lo confirma, lo refuta o no puede decir nada.

Para cada una: contratos totales, contratos de IA por clase, tasa, valor y la lista de contratos. El
Distrito y la Gobernación se sitúan además entre las entidades territoriales con 5.000 o más contratos
en 2023–2026 (grupo de compradores grandes), por tasa de clase (a).

Los "diez contratos de IA más grandes del Atlántico" son los diez de mayor valor con etiqueta **manual**
(a). Si hay menos de diez, se dice cuántos hay y no se rellena con otras clases.

## 9. Cambios a este protocolo

**2026-12-15, cobertura (antes de contar IA).** SECOP I sigue recibiendo contratos: 288.934 filas firmadas
en 2024 frente a 881.937 en SECOP II, y 965.667 frente a 560.441 en 2021. SECOP II solo no cubre bien la
ventana, así que, según la sección 2, se añade SECOP I. Se usa el conjunto `f789-7hwg` (SECOP I, procesos)
y no SECOP Integrado, porque las consultas agregadas a SECOP Integrado no respondieron en 5 minutos. Las dos
plataformas no comparten contratos, así que sumar no duplica. En SECOP I el campo de texto es
`detalle_del_objeto_a_contratar` y `objeto_del_contrato_a_la`; el valor, `cuantia_contrato`; "persona
natural con servicios" = tipo "Prestación de Servicios", modalidad de contratación directa y contratista con
cédula u otro documento de persona. Una fila de SECOP I es un contrato de un proceso; hay un 6 % más de filas
que constancias de proceso en 2024.

**2026-12-15, regla de "IA" (después de leer la muestra, antes de calcular tasas).** La lectura de los 250
contratos de la muestra mostró que la regla registrada de "IA" en frase recoge sobre todo erratas: "Ia" o
"ia" escritos por "la" ("apoyo a Ia gestión", "derivados de Ia inspección"), y "IA" por "LA" en textos en
mayúsculas. De 205 aciertos claros de la muestra, 85 eran falsos positivos (d), casi todos por esto. Cambio:

1. "IA" solo cuenta escrito en mayúsculas en el texto original; "Ia" e "ia" no cuentan nunca.
2. En un texto con minúsculas valen las frases de la sección 4.
3. En un texto todo en mayúsculas solo valen frases propias de IA: "(IA)", IA GENERATIVA, HERRAMIENTAS /
   SOLUCIONES / PLATAFORMAS / MODELOS / SISTEMAS … DE IA, BASADO EN IA, MEDIANTE IA y parecidas
   (`src/secop/terminos.py`, `aciertos_estrictos`).

El conjunto de aciertos (claros más débiles) no cambia, así que la muestra es la misma: lo que pasa de claro
a débil se queda en el marco. Se informan las dos reglas; la revisada es la principal porque la registrada
mide sobre todo erratas.

**2026-12-15, reglas automáticas a/b/c.** Se corrigieron fallos en las señales ("FORMACION" casaba dentro de
"INFORMACION", "CURSOS" dentro de "RECURSOS", "RETO" dentro de "DECRETO", "EVENTOS" dentro de "eventos de
seguridad") y se añadieron reglas para listas de temas, nombres de proyecto y verbos de compra al inicio. El
ajuste se hizo leyendo solo aciertos de fuera del Atlántico y fuera de la muestra (140 en dos tandas). Las
reglas quedaron fijas antes de comparar con la muestra y con el Atlántico.

**2026-12-15, intervalo del puesto (al ver la primera tabla).** Con el a priori de Jeffreys, Gamma(k + ½)/N,
un departamento con muy pocos contratos y ningún acierto recibe tasas simuladas altas (½/N), y el puesto
observado del Atlántico quedaba fuera de su propio intervalo en algunas versiones. Se cambia a bootstrap
paramétrico, k* ~ Poisson(k), que no inventa aciertos donde se observó cero. El intervalo con Jeffreys se
guarda en `departamentos.csv` (columnas `puesto_tasa_jeffreys_*`) como sensibilidad. La variante con
etiquetas manuales usa también Poisson.

**2026-12-15, cámaras de comercio (después de ver los aciertos de SECOP I del Atlántico).** SECOP I trae como
entidades a unas 60 cámaras de comercio, con 180.301 contratos de 2019 a 2026. La Cámara de Comercio de
Barranquilla aparece así: "ATLÁNTICO - CÁMARA DE COMERCIO DE BARRANQUILLA", NIT 890102010, departamento
Atlántico, solo en SECOP I; en SECOP II no figura como entidad. Las cámaras son personas jurídicas privadas
con funciones públicas, y la pregunta es sobre entidades públicas. **La medida principal las deja fuera en
todos los departamentos**: se quitan sus aciertos y se restan sus contratos del denominador de SECOP I
(`s1_camaras.json`). Se informa también la versión con cámaras. Esta decisión se tomó después de ver que la
Cámara de Barranquilla tenía 343 aciertos en 2025 y 2026, así que las dos versiones se dan juntas y la
Cámara se analiza aparte (sección 8). Los diez contratos más grandes del Atlántico se toman de entidades
públicas; los de la Cámara van en su propia tabla.

**2026-12-15, lectura manual en SECOP I.** Se leyeron todos los aciertos del Atlántico en SECOP I (358 en
2023–2026, 347 de ellos de la Cámara). Fuera del Atlántico, los aciertos de SECOP I llevan la etiqueta
automática; la variante corregida les aplica la matriz de confusión de la muestra de SECOP II. Es un
supuesto: en la Cámara de Barranquilla la etiqueta automática (a) acertó mucho menos que en la muestra
(eventos y logística que las reglas leen como compras), así que en la versión con cámaras la corrección
favorece a los departamentos cuyas cámaras no se leyeron.

**2026-12-15, SECOP I antes de 2023.** Las consultas de candidatos de SECOP I para 2019–2022 no respondieron
en 400 segundos por año (son años con cerca de un millón de filas). La ventana principal, 2023–2026, tiene
las dos plataformas completas. La ventana 2019–2026 queda **solo con SECOP II** y se informa como secundaria:
en 2019–2021 SECOP I tenía más contratos que SECOP II y los departamentos migraron en fechas distintas, así
que esa ventana mezcla adopción de IA con adopción de la plataforma.

**2026-12-15, Atlántico con términos débiles.** Tres contratos del Atlántico con solo "asistente virtual" o
"IA" suelta resultaron ser compras de IA al leerlos (la plataforma ALBA del Distrito y el asistente legal
ARIEL de la Gobernación). Por la regla de la sección 4 cuentan como (d) en la medida automática y como (a)
en la manual. No se buscaron casos así fuera del Atlántico salvo en la muestra; esta asimetría se corrige
en la variante con etiquetas manuales, que usa la matriz de confusión de la muestra, débiles incluidos.
