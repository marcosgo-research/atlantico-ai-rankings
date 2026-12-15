# Prerregistro de las pruebas 10.1 (fiabilidad de las brechas departamentales)

Fijado el 2026-12-15, **antes de calcular** ninguna de las cifras de abajo. Código en `src/fiabilidad/`, resultados en
`results/fiabilidad/`. Sigue `docs/plan_investigacion.md`, sección 10.1; donde este documento concreta algo que el plan
dejaba abierto, se dice.

**Lo que ya se conocía al escribirlo.** Las brechas de las nueve actividades de la ECV 2021-2025 y su descomposición
de la auditoría 3 (`results/auditoria3/b_descomposicion.csv`: el componente anual no muestral es de 1,2 a 6,8 puntos,
de 2 a 4 veces el error de diseño); las correlaciones de Spearman ENTIC 2024 frente a ECV 2024 de nueve actividades
(−0,07 a 0,34, con pares no equivalentes y errores de ENTIC sin calibrar). **No se conocía:** ninguna cifra de los
controles negativos, la varianza en exceso entre ENTIC y ECV con errores de diseño, la comparación por grupos de
cuestionario, ni la correlación del componente anual entre actividades. También se habían leído ya los cuestionarios
y manuales para clasificar los pares (abajo); esa clasificación se fija aquí y no se cambia después.

## 0. Objeto común

- *Brecha* g(k,t,i): observado menos esperado del departamento k, ronda t, ítem i, en puntos porcentuales. Esperado:
  logístico ponderado ajustado sin el departamento (un paso de Newton desde el ajuste completo; exacto para el
  Atlántico), con el código ya validado de `src/auditoria3/ecv_anual.py` (`base`, `brechas_todas`). Personas de 15 a 64
  años; quien no usa internet cuenta como "no". Predictores: sexo × edad quinquenal, nivel educativo, zona, actividad
  principal, posición ocupacional, decil nacional de ingreso del hogar.
- *Error muestral* e(k,t,i): linealizado, estratos ESTRATO2020; UPM = municipio si el estrato tiene varios, segmento si
  tiene uno; estratos con una sola UPM agrupados (regla de la auditoría 3). 2021 no tiene archivo de diseño: error por
  hogar × mediana, para ese departamento e ítem, de la razón diseño/hogar de 2022-2024 (regla de la auditoría 3).
- *Comprobación previa:* las brechas de las nueve actividades deben coincidir con `b_brechas_todas_ee.csv`
  (diferencia máxima 0,01 puntos). Si no, se detiene y se informa.
- *Modelo de descomposición* (por ítem): g(k,t) = m(t) + s(k) + u(k,t) + e(k,t). m: nivel del año (se quita la media
  simple de los 33 de cada año); s: parte estable del departamento; u: parte propia de cada año, no muestral; e: error
  muestral con varianza conocida e². Estimadores de momentos:
  σu² = (K/(K−1))·media_k[ Σ_t (g̃−ḡ̃_k)²/(T−1) ] − media_{k,t}(e²); σs² = var_k(ḡ̃_k) − media_k[(σu² + media_t e²)/T].
  Cociente κ = σu / ee_medio, con ee_medio = raíz de la media de e². Intervalos: bootstrap de departamentos
  (B = 2.000, percentiles 2,5 y 97,5), remuestreando los 33 departamentos con todos sus años e ítems a la vez.
- *Heterogeneidad:* Q(k) = Σ_t (g̃(k,t) − ĝ(k))²/e²(k,t), ĝ(k) media ponderada por 1/e²; gl = T − 1. Se informa la
  mediana de Q entre los 33, Q/gl y la proporción de departamentos con Q por encima del percentil 95 de χ²(gl). Con
  solo error muestral, la mediana de Q sería ≈ gl − 0,6 (3,36 con gl = 4).

Ítems digitales principales: las nueve de la auditoría (obtener información, correo, nube, buscar trabajo, trámites,
trabajar en línea, video, vender, banca). Secundarios, mismo código y años: comprar, educación, redes sociales,
descargas, medios. Solo la lista principal cuenta para las conclusiones.

## 1. Mismo año, dos encuestas (ENTIC 2024 frente a ECV 2024)

- *Población común:* 18 a 64 años en las dos (neutraliza el filtro de 18 años de ENTIC). Mismo modelo y predictores
  en cada encuesta, ajustado en cada una por separado (así, un efecto de redacción que dependa de la composición
  **observada** —edad, sexo, educación, zona, empleo, ingreso— queda absorbido por los coeficientes propios de cada
  encuesta).
- *Ítems equivalentes o casi* (de `results/auditoria3/a2_comparacion_preguntas.md`), principales: correo (E3/C2),
  nube (E4/C13), comprar (E7/C4), vender (E8/C14), banca (E9/C5), educación (E11/C6), buscar trabajo (E12/C12),
  trámites (E14/C7), trabajar por requisito (E31/C15), opinar (E23/C17), subir contenido (E28/C18). **Señalados y
  fuera del resultado principal** (no equivalentes): obtener información (E1 frente a C1; se informa también la versión
  armonizada E1∪E13∪E26), video (E16∪E21 frente a C10), redes sociales (E5∪E2 frente a C3). IA no entra: en 2024
  solo la pregunta ENTIC.
- *Error de ENTIC:* ENTIC no trae estrato ni segmento. Error por hogar × factor de diseño del departamento, calculado
  con el anexo oficial (cuadro Mod. 4-7): para cada departamento y cada actividad equivalente se divide el error
  publicado por el DANE (IC±/1,96 de la proporción entre internautas de 5 años y más) entre el que da el cálculo por
  hogar de la misma cifra con los microdatos; el factor del departamento es la mediana entre actividades. Se comprueba
  que las proporciones reproducidas coinciden con las publicadas (diferencia ≤ 0,1 puntos). Sensibilidad: el
  multiplicador del error de ENTIC que haría cero el exceso.
- *Estadísticos por ítem:* d(k) = gE(k) − gC(k) menos su media simple (quita la diferencia de nivel).
  (a) varianza en exceso = var(d) − media(eE² + eC²), en puntos² y como múltiplo de media(eE² + eC²), con IC
  bootstrap; (b) Spearman de las 33 brechas y su techo por ruido muestral: se simulan dos encuestas con las mismas
  brechas verdaderas (las de la ECV 2024 encogidas por su fiabilidad, reescaladas a la dispersión verdadera de cada
  encuesta) más error N(0, e²) de cada una; techo = mediana de 2.000 simulaciones (y su percentil 2,5);
  (c) correlación corregida por atenuación, cov(gE, gC)/√(τE² τC²), τ² = var(g) − media(e²), que no depende de
  la escala; (d) las mismas cifras para ECV 2023-2024 y ECV 2024-2025 con los mismos ítems y la misma población.
- *Composición no modelada:* regresión de d(k) sobre región Caribe, región de los antiguos territorios nacionales
  (Amazonas, Guainía, Guaviare, Vaupés, Vichada, Arauca, Casanare, Putumayo), uso de internet 18-64 (ECV 2024) y
  proporción urbana; R² frente a 2.000 permutaciones de departamentos.
- *Fechas de campo* (catálogo DANE): ENTIC 2024, 19-07-2024 a 24-12-2024; ECV 2024, inicio 05-08-2024 (el catálogo da
  como fin 30-11-2025, casi seguro una errata por 2024). Ninguna base trae fecha por registro.

## 2. Mismo cuestionario, años seguidos (ECV)

Clasificación fijada de antemano, citando formularios (`u_formulario<año>.txt`) y manuales (`u_manual<año>.txt`); la
tabla completa con citas va en `cuestionario_pares.csv`.

- En los cinco años la pregunta es "¿Para cuáles de los siguientes servicios o actividades utiliza... internet?",
  selección múltiple, y las 14 primeras opciones ocupan la misma posición. Cambia: (i) la lista tiene 15 opciones en
  2021-2022, 18 en 2023-2024 (entran llamadas, opinar y subir contenido, antes de "Otro") y 21 en 2025 (entran
  consulta educativa, gestiones médicas e IA); (ii) "Trabajar?" (2021) pasa a "Trabajar como requisito dentro de su
  empleo o actividad económica de independiente" (2022); (iii) "Televisión, videos..." pasa a "Ver televisión,
  videos..." (2023); (iv) en 2021 la pregunta 2 del capítulo era una batería de habilidades en computador que
  desaparece en 2022. El texto del manual para las nueve opciones no cambia entre años (salvo la etiqueta de
  "Trabajar"; `manual_I6_comparacion.csv`).
- *Definición principal (la del plan: enunciado, lista y orden):* **par idéntico** = misma lista de opciones, mismo
  enunciado de la opción, misma posición e instrucciones iguales: 2021-2022 (ocho ítems; no "trabajar") y 2023-2024
  (los nueve). **Par cambiado:** 2021-2022 "trabajar", 2022-2023 (los nueve) y 2024-2025 (los nueve).
  *Definición amplia (sensibilidad):* además, el capítulo TIC igual antes de la pregunta: solo 2023-2024 es idéntico.
- *Estadístico:* para cada ítem y par (t, t+1), D(k) = g̃(k,t+1) − g̃(k,t); varianza no muestral del cambio
  V = var_k(D) − media_k(e²_t + e²_{t+1}), y su cociente con media_k(e²_t + e²_{t+1}). Media de V/muestral en pares
  idénticos y en pares cambiados; razón y diferencia entre grupos con bootstrap de departamentos.
- *Lectura:* si la razón cambiados/idénticos tiene IC que incluye 1, "el cuestionario no explica la variación"; si los
  pares idénticos tienen por sí solos un exceso con IC por encima de 0, la afirmación central se sostiene con pares
  idénticos.
- *Cambio real frente a ruido del año:* varianza no muestral de las diferencias a 1, 2, 3 y 4 años (variograma). Un
  cambio real que se acumula (tendencias distintas por departamento) la hace crecer con la distancia; un ruido propio
  de cada ronda la deja plana. Se informa la pendiente con IC bootstrap.

## 3. Control negativo (mismo código, mismo error)

Lista fijada ahora, de los cuestionarios 2021-2025 (`diccionario_items.txt`), sin haber calculado nada con ella:

| Control | Variable | Población y modelo | Cuestionario |
|---|---|---|---|
| Educación superior terminada | P8587 ∈ {7, 9, 11, 12, 13} (técnico, tecnológico o universitario con título; posgrado con o sin título); a quien estudia, el nivel que cursa (P1088) como en `ecv_anual.py` | 35 a 64; predictores sin educación | igual 2021-2025 |
| Mujer (solo comprobación de calibración) | P6020 = 2 | 35 a 64; predictores: edad quinquenal y zona | "Sexo" (2021) → "Sexo al nacer" (2023) |
| Nevera | P1077S2 = 1 | personas de 15 a 64 en hogares con el bien; mismo modelo que lo digital | opción 2, igual 2021-2025 |
| Lavadora | P1077S1 = 1 | ídem | opción 1, igual |
| Estufa eléctrica o de gas | P1077S3 = 1 | ídem | opción 3, igual |
| Aire acondicionado | P1077S11 = 1 | ídem | opción 12 → 10 en 2023 (la lista se reordena) |
| Carro particular | P1077S15 = 1 | ídem | opción 16 → 13 en 2023 |
| Acueducto | P8520S5 = 1 | ídem (vivienda) | igual |
| Alcantarillado | P8520S3 = 1 | ídem (vivienda) | igual |
| Piso de tierra, arena o barro | P4015 = 7 | ídem (vivienda) | igual |
| Apartamento | P1070 = 2 | ídem (vivienda) | igual |

- La ECV calibra los factores a proyecciones de población por sexo y edad; si lo hace por departamento, la proporción
  de mujeres queda fijada por el peso y su variación entre años no informa del error no muestral. **Se informa pero no
  cuenta.** El veredicto usa los otros diez.
- Bienes y vivienda los contesta el jefe de hogar o su cónyuge (o los registra quien encuesta), no cada persona: el
  control mide sobre todo si el error de diseño está bien calculado, y solo en parte el efecto de quien encuesta.
- *Regla:* κc = mediana de σu/ee_medio entre los diez controles. **Limpio** si κc ≤ 1 y la mediana de Q/gl de los
  controles ≤ 2. **Falla** si κc ≥ 2 (del orden de lo digital). En medio: el error muestral está subestimado en un
  factor √(1 + κc²) para todo, y lo digital se juzga por su exceso **sobre** el de los controles (σu,dig² − κc²·ee²).

## 4. Incertidumbre, intervalo realista, rondas necesarias, firma de campo

- IC bootstrap de σs, σu, ee_medio y κ por ítem, y del conjunto (mediana de κ entre los nueve).
- *Intervalo realista de una brecha de una ronda:* g ± 1,96 √(e² + σu²), por ítem; agrupado, con σu = κ̄·ee_medio
  del ítem. Atlántico, IA: ECV 2025 (−2,7; e = 0,70) con σu,IA = κ̄ × ee_medio de la IA en 2025; ENTIC 2024 (+5,7) con
  su error de diseño y σu de la prueba 1. **Supuesto explícito:** la IA se comporta como las otras actividades.
  Sensibilidad: σu,IA = √(parte anual mediana) × τ_IA.
- *Rondas para el tercio correcto:* simulación con 33 departamentos, s ~ N(0, σs²), errores por departamento iguales a
  los observados (e medio por departamento) y u independiente entre rondas; se promedian R rondas, se ordenan, y se
  mide la probabilidad de que cada departamento caiga en el tercio de su s. Se informa la media entre departamentos y
  la proporción de departamentos con probabilidad ≥ 0,8, para R = 1 a 15; por ítem y con los parámetros medianos.
  Se comprueba antes la autocorrelación de u entre años seguidos; si es positiva, R real sería mayor.
- *Firma del equipo de campo:* covarianza entre ítems, a través de los 165 departamento-año, de los residuos
  g̃(k,t) − ḡ̃(k), menos la covarianza muestral entre ítems (calculada con el mismo diseño, a partir de los valores
  linealizados de cada persona), dividida por σu,i σu,j. Media de las 36 parejas con IC bootstrap. Comparación con lo
  mismo entre ítems digitales y controles, y con el uso de internet.
- *Puesto del Atlántico por ítem y año:* puesto observado; intervalo de puesto con solo error muestral y con el error
  realista (puesto de la parte estable s dada una sola ronda, por simulación bayesiana empírica). Tabla en
  `atlantico_puestos.csv`.

## 5. Lectura (del plan, 10.1)

Si (1) es mucho mayor que el error conjunto y (3) sale limpio, domina la medición. Si (3) también falla, el error
muestral está subestimado y hay que corregir la afirmación central. Si (1) es pequeño, parte del cambio es real.
"Mucho mayor" se fija como: exceso de (1) ≥ 1 vez el error conjunto con IC que excluye 0 en la mediana de los ítems.
"Pequeño": exceso < 0,5 veces el error conjunto.
