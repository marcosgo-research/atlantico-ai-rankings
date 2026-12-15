# ENTIC Hogares 2024 frente a ECV 2025: cómo se pregunta

Fuentes: formulario ENTIC 2024 (catálogo 909, CNT-ENTIC_H-IDR-001) y su diccionario (DSO-ENTIC_H-DDT-001);
formulario, manual de recolección y diccionario de la ECV 2025 (catálogo 905, documentos 24644, 24650, 24668), y
los de 2021 a 2024 (catálogos 734, 793, 827, 861). Copias en `data/raw/ecv_previas/docs/` (no versionadas).

## La pregunta

| | ENTIC 2024 (IV.10) | ECV 2025 (I6, P1083) |
|---|---|---|
| Enunciado | "¿Durante los **últimos 12 meses**, para cuáles de los siguientes servicios o actividades utiliza ___ Internet?" | "¿Para cuáles de los siguientes servicios o actividades utiliza ... Internet?" (sin periodo; el filtro P1084 llega hasta "al menos una vez al año") |
| Formato | **Sí / No en cada uno de 31 ítems** (respuesta forzada) | **Lista de 21 opciones; se marcan las que aplican** (selección múltiple; vacío = no marcada) |
| Ítem de IA | 30.º de 31: "Usar herramientas de inteligencia artificial (Productividad, Video, Marketing, Chatbot, Design, Escritura)?" | 20.º de 21: "Usar herramientas de Inteligencia Artificial (chatbot, diseño, escritura, video)"; el manual añade una definición larga |
| Preguntas de seguimiento | IV.11A–C: para qué la usa, por qué, por qué no (la IA tiene su propio bloque) | ninguna |
| Filtros de edad | ítems 6, 7, 8, 9, 12, 14, 20 y 24 **solo a 18 años o más** | ninguno dentro de I6 (5 años o más) |
| Quién responde | entrevista directa a "informantes idóneos"; un adulto puede responder por otro. La variable de informante (III2R1C1) es igual al número de orden de la persona en el 100 % de los registros: no sirve para saber quién respondió | el manual pide que cada persona de 5 años o más responda directamente; el módulo TIC **no trae variable de informante** (P6230 es la del capítulo de trabajo) |
| Tarjetas | no se mencionan | no se mencionan para I6 |
| Modo | entrevista presencial con dispositivo móvil (DMC) | igual |
| Recolección | "generalmente entre agosto y octubre", unos 3 meses (2024) | "julio a octubre de 2025" |
| Fecha por registro | no hay | no hay |
| Encuestador o segmento | no hay encuestador ni segmento; solo municipio | no hay encuestador; sí SEGMENTO (unos 10 hogares) y ESTRATO2020 |

La lista de la ECV cambió de largo: 15 opciones en 2021 y 2022, 18 en 2023 y 2024, 21 en 2025 (entran consultas
educativas, gestiones médicas e IA). "Trabajar" era solo "Trabajar?" hasta 2021. El resto de enunciados no cambia.

## Los 16 pares del repositorio (`src/diagnostico_encuestas.py:13-17`)

| Par | ENTIC | ECV | Equivalencia |
|---|---|---|---|
| obtener información | 1 "obtener información **sobre bienes o servicios**" (salud y entidades públicas van aparte: 13 y 26) | 1 "obtener información" (el manual incluye bienes, servicios, salud y entidades del gobierno) | **no equivalente**: la ECV equivale a ENTIC 1 ∪ 13 ∪ 26 |
| correo | 3 correo | 2 correo | equivalente |
| nube | 4 "utilizar servicios en la nube" | 13 "servicios en la nube (guardar información, editar archivos, etc.)" | casi (la ECV da ejemplos) |
| redes sociales | 5 redes (mensajería va aparte en el 2) | 3 redes (el manual incluye WhatsApp y llamadas por IP) | **no equivalente** |
| comprar | 7 (solo 18+) | 4 | casi; filtro de edad |
| vender | 8 (solo 18+) | 14 | casi; filtro de edad |
| banca | 9 (solo 18+) | 5 | casi; filtro de edad |
| educación | 11 (wikis van aparte, 10) | 6 | casi |
| buscar trabajo | 12 "buscar empleo o presentar solicitud" (solo 18+) | 12 "buscar trabajo (inscribirse en plataforma...)" | casi; filtro de edad |
| trámites | 14 (solo 18+) | 7 | casi; filtro de edad |
| video y entretenimiento | 16 "descargar o ver en línea **imágenes, videos, películas o música**" (TV en línea va aparte, 21) | 10 "ver televisión, videos, películas u otro contenido audiovisual para entretenimiento" | **no equivalente** |
| opinar | 23 "acceder, publicar o intercambiar opiniones" | 17 "publicar o intercambiar opiniones" | casi |
| gestiones médicas | 27 "solicitar o cancelar citas médicas" | 20 "gestiones médicas (citas, atención, otros trámites)" | parcial |
| subir contenido | 28 | 18 | equivalente |
| IA | 30 | 21 | mismo concepto, distinto formato y ejemplos |
| trabajar por requisito | 31 | 15 | equivalente (mismo enunciado) |

El repositorio codifica como "no" a los de 15 a 17 años en los cinco ítems con filtro de edad
(`src/diagnostico_encuestas.py:26`, `src/robustez.py:18`). Corregido (solo 18 a 64), la brecha del Atlántico cambia
entre 0,1 y 0,3 puntos (`a3_coincidencia.log`): el error es real pero no cambia ninguna conclusión.
