# Auditoría 2: huella en el empleo (H4) y contratos públicos de IA (paso 5)

2026-12-15. Auditoría adversarial, solo local. No se tocó ningún archivo existente. Código en
`src/auditoria2/`, cifras en `results/auditoria2/`. Lo marcado **exploratorio** no estaba fijado de antemano.

## Veredicto

| Afirmación | Veredicto |
|---|---|
| H4 empleo: −0,020 (IC −0,116 a 0,077; p 0,65) | **Se sostiene**: reproducida al quinto decimal |
| H4 horas: +0,003 (−0,024 a 0,030) | **Se sostiene** |
| Efecto mínimo detectable ~0,10 empleo y ~0,04 horas | **Se sostiene con matiz**: con el error obtenido, el de empleo es ~0,14 |
| Código fiel a la especificación de 4b087f0 | **Se sostiene** |
| 11 contratos (a) de entidades públicas del Atlántico, 2023–2026 | **Se sostiene con matiz**: es el extremo bajo; con lectura coherente, 11 a 17 |
| 0,76 por 10.000; puesto 13 de 33 (7–23) | **Se sostiene con matiz**: el cálculo se reproduce, pero la comparación corregida no es simétrica; con etiquetas coherentes, puesto 7 a 9 |
| Clasificador automático: 25, puesto 5 | **Se sostiene** en el conteo (25 confirmados); el puesto 5 no se recalculó |
| Distrito de Barranquilla: ninguno en 37.505 | **Se sostiene con matiz**: ninguno *nombra* IA; en 2023 se paga el soporte de la plataforma omnicanal de ALBA (COP 826 M) |
| Cámara de Comercio 2025–2026: 343 mencionan IA; 11 (a), COP 642 M; 321 (b), COP 7.393 M | **Se sostiene**: conteos y sumas exactos; con la regla de duda, (b) ≈ 300 |

## Parte 1. H4

**Reproducción** (`src/auditoria2/huella_rep.py`, sin importar ni copiar `src/huella.py`). Los 54 contrastes de empleo y horas
de `results/huella/efectos.csv` salen iguales al quinto decimal en efecto y en tau. El error estándar difiere en menos de
4e-5 (`huella_rep_efectos.csv`). El ingreso cuadra cuando el antes es 2022T2–T3 (`src/huella.py:102`), como dice la
especificación. Principal: −0,01963 / ee 0,04939 / tau 0,04231 / IC −0,1164 a 0,0772 / p 0,652. Horas: +0,00286 / 0,01367 /
0,01104 / −0,0239 a 0,0296 / 0,870. Spearman exploratorio: rho 0,19 (p 0,39) y −0,37 (p 0,085).

**Varianza** (`src/huella.py:44`). Se linealiza por vivienda. Los `DIRECTORIO` crudos no se repiten entre meses (8 meses de
Barranquilla, 0 coincidencias; `geih_directorio.py`). Falta el segmento, pero casi no pesa: tau² se estima como dispersión
observada menos la varianza muestral media (`:60`). Si esa varianza está subestimada, tau² crece en la misma medida. Al
duplicar la varianza de todas las ciudades, el ee sigue en ~0,049.

**Término entre ciudades** (`:60-61`). ee² = var_B + tau² + var(cambios otras)/22: es correcto para el contraste. Usa 1,96
con tau² estimado de 22 ciudades; con t de 21 g.l. el IC sería −0,122 a 0,083.

**Permutación** (`:62-69`). El estadístico está estudentizado (|efecto| / su propio ee). La especificación dice solo
"permutación entre las 23". Con el efecto bruto, p cambia en ±1/23 en 5 filas, y ninguna conclusión cambia.

**Efecto mínimo detectable** (`:81-85`, `docs/plan_investigacion.md:172`). Se calcula 2,8 × √(ee muestral escalado² +
tau²), con tau del placebo de un año (0,027). El tau obtenido en el periodo de cuatro años es 0,042, así que **el detectable
real es 2,8 × 0,049 ≈ 0,14 en empleo** y 2,8 × 0,0137 ≈ 0,038 en horas. El plan avisa de que la cifra es optimista, pero el
párrafo de resultados (`:182-187`) debería dar 0,14. El IC solo descarta efectos fuera de −0,12 / +0,08.

**Comparadores** (exploratorio; `huella_comparadores.csv`). Empleo: media ponderada por empleo +0,003 (p 1,00); 6 ciudades
del Caribe +0,014 (p 0,91); otras 12 áreas metropolitanas −0,020 (p 0,65); control sintético sobre trimestres previos
desmediados −0,030 (p 0,30, pesos Bucaramanga 0,59, Armenia 0,25, Tunja 0,11). Horas: entre +0,002 y +0,012. **Ninguna
conclusión cambia.**

**Ataques** (exploratorio; `huella_variantes.csv`, `huella_eventos.csv/.svg`, `huella_mensual.csv`, `huella_tendencia.csv`).

- *Tendencia previa:* pendiente de la brecha de Barranquilla en 2021T1–2022T3 de +0,004 por trimestre. Todos los
  trimestres previos caen dentro del rango 5–95 % de las otras 22.
- *2022T4, excluido:* es el trimestre más extremo de Barranquilla de toda la serie (−0,147, puesto 1 de 23). Por meses:
  octubre −0,158, noviembre −0,212 (puesto 2 de 23 en ambos), diciembre −0,075 y enero de 2023 −0,016. Coincide con la
  pregunta de remuneración de octubre de 2022, así que la exclusión está justificada. Con 2022T4 en el después: −0,028; en
  el antes: 0,000.
- *Remuneración:* sin familiares sin remuneración, −0,013. Su peso en el grupo alto de Barranquilla baja de 2,35 % a 1,80 %
  desde octubre de 2022.
- *Codificación:* solo cruce directo −0,025; "Minimal" contada como baja −0,025; sin 2021 −0,035.
- *Patrón compensado:* ninguno significativo. Oficinistas CIUO 4 expuestos −0,068 (−0,26 a 0,12; p 0,52); servicios y
  ventas −0,103 (−0,29 a 0,08); profesionales +0,032; técnicos +0,067; 15–24 años −0,010 (−0,22 a 0,20); 15–28 años
  +0,031; mujeres −0,040; sin cotización −0,050. Los IC de subgrupos miden ±0,19: no descartan efectos moderados.
- *Deriva:* por año, +0,011; 0,000; −0,022; −0,085. Es monótona, no "cambia de signo" sin más. Pendiente 2023–2026:
  −0,030 por año, puesto 5 de 23 (p 0,22); media de 2026: −0,085 (p 0,30). No es significativa. La regla "mismo signo los
  cuatro años" (`plan:176`) no puede captar un efecto que crece despacio.

**Fidelidad a la especificación.** `potencia.csv` (09:11:37) y la especificación (commit 09:11:59) son anteriores a
`efectos.csv` (09:25). Después del commit, `src/huella.py` solo cambia la etiqueta "hasta" por "solo" (las ventanas ya eran
de un año) y la implementación de Spearman, que es equivalente. No hay cambios a posteriori.

**Redacción más fuerte que admite la evidencia.** "Con el diseño fijado de antemano, Barranquilla A. M. no muestra un cambio
diferencial detectable en la razón de empleo alta/baja exposición (−0,020; IC 95 % −0,12 a +0,08) ni en horas (+0,003;
−0,024 a +0,030) frente a las otras 22 ciudades. El resultado resiste a la elección de comparadores, al control sintético, a
la agrupación y codificación de la exposición y al trimestre 2022T4. El diseño solo detecta diferencias de ~14 % en empleo y
~4 % en horas. No descarta efectos menores, cambios comunes a todas las ciudades ni una caída tardía (2026: −0,085, p 0,30)."

## Parte 2. Contratos públicos

**Relectura ciega** (`secop_ciego.py`, `secop_etiquetas_ciegas_raw.txt`, guardada antes de comparar). Son 75 aciertos de
entidades públicas del Atlántico (64 de SECOP II de 2021–2026 y 11 de SECOP I) y 80 de la Cámara, con semilla 4242.

| Conjunto | n | Acuerdo | Kappa | (a) auditoría / repositorio |
|---|---|---|---|---|
| Públicas del Atlántico | 75 | 0,92 | 0,89 | 25 / 21 (2019–2026); **15 / 11 (2023–2026)** |
| Cámara, muestra | 80 | 0,95 | 0,78 | 3 / 3 |

Desacuerdos en las públicas: cuatro contratos de 2025 de implantación técnica del prototipo de acuaponía con IA del SENA
(aid 17, 18, 44 y 45: auditoría a con duda c, repositorio c), dos b/c y dos más con duda a/c (43 y 46, investigador
experto). Con la regla de duda del protocolo, la cuenta baja a 11; resolviendo todas las dudas hacia (a), sube a 20. En la
Cámara, 4 de los (b) del repositorio son eventos de marca "Máster IA" cuyo tema no es la IA, o líneas mezcladas (c). Llevado a
los 343, saldrían ≈ 303 (b) y ≈ 28 (c). El valor casi no cambia.

**Hallazgos, por gravedad**

1. **Alta. La comparación corregida no trata igual al Atlántico y a la muestra** (`src/secop/analiza.py:239-281`). La misma
   clase de contrato se etiqueta distinto. En la muestra de 250, el SENA de Bogotá con "apoyo a la gestión del proyecto
   [modelo predictivo con IA]" es (a) (`results/secop/etiquetas_manuales.csv:202-203`), y también los contratos de personas
   donde la IA es una tarea entre varias (`:128-129`, `:238`). En el Atlántico, el soporte técnico de 2025 del prototipo del
   SENA es (c) (`:286-290`). Dentro del propio Atlántico, los programadores del SENA de 2021–2023 son (a). Releída a ciegas,
   la muestra da 47 de 65 automáticos (a) que son (a), frente a 51 del repositorio; con la regla de duda estricta, 32. Así,
   la corrección aplica a los demás departamentos una precisión indulgente y al Atlántico una lectura estricta. Con la
   reimplementación (`secop_rango.py`, que reproduce exacto el 13 (7–23)), el puesto queda así:

   | Precisión aplicada a los demás | Atlántico 11 | 13 | 15 | 17 |
   |---|---|---|---|---|
   | repositorio (51/65) | 13 (7–23) | 12 (6–20) | 9 (5–18) | 7 (4–15) |
   | auditoría (47/65) | 12 (7–22) | 11 (6–20) | 9 (5–17) | 7 (4–15) |
   | duda estricta (32/65) | 9 (5–20) | 8 (4–17) | 7 (3–14) | 6 (2–12) |

   Con lectura coherente (estricta en ambos lados, o la de la auditoría en ambos), el puesto es **9 (5–17 o 5–20)**, no 13.

2. **Media. El Distrito de Barranquilla "sin compras de IA" depende de la redacción del contrato**
   (`results/secop/informe.md:75`; `secop_omitidos.csv`). La búsqueda con términos no cubiertos (asistente, analítica,
   omnicanal, ALBA, bot, SaaS, OCR, RPA, Copilot, Gemini, Watson, Azure…) en SECOP II y SECOP I encontró
   `CO1.PCCNTR.4900622` (30-05-2023, COP 826.000.000): soporte, mantenimiento y actualización de "la plataforma omnicanal
   de la Alcaldía". Los contratos de 2021 y 2022, de cuantía casi igual (COP 826.299.996), describen esa misma plataforma
   como el asistente conversacional ALBA. El texto de 2023 no nombra IA. También aparece en 2025-07 un contrato de COP 10.500 M
   para los canales virtuales de atención; no consta que incluya IA. En la Gobernación no apareció nada nuevo: ARIEL ya
   estaba. En SECOP I, Distrito y Gobernación tienen 4 y 5 contratos con NIT "No Definido" y ningún acierto.

3. **Media. El intervalo del puesto corregido es demasiado estrecho.** Solo cubre Poisson e incertidumbre beta de la
   precisión media. Deja fuera la incertidumbre de la propia lectura del Atlántico (11 a 20) y la heterogeneidad de la
   precisión entre departamentos: los (a) automáticos aciertan el 40 % en el Atlántico (10 de 25) y el 78 % en la muestra (51 de 65).
   Sumando decisiones razonables, el puesto va de 6 a 13, con extremos de 2 a 23.

4. **Baja.** `informe.md:15` dice 342 contratos de la Cámara; en `:81` y en `camara_barranquilla_por_anio.csv` son 343.

5. **Baja.** Tres pares del SENA de 2025 tienen objeto y valor idénticos, unos 10 días de diferencia y estados "terminado" y
   "en ejecución" (aid 17/45, 18/44 y 43/46). Pueden ser personas distintas o contratos reemplazados, y no se puede saber sin
   datos personales. No afecta a los 11 del repositorio; en la lectura de la auditoría, 15 pasaría a 13.

**Comprobado sin hallazgos.**

- Denominador del Atlántico: 144.431 = 131.171 (SECOP II) + 17.224 (SECOP I) − 3.964 (Cámara). En SECOP II, `n` = `n_id`.
- Distrito: 37.505. Gobernación: 13.638.
- Duplicados entre SECOP I y II: no hay coincidencias de objeto entre aciertos de una y otra plataforma.
- Cámara: (a) 11 = COP 642.279.264; (b) 321 = COP 7.393.290.136.
- Intervalo de Garwood 0,38–1,36.

**Redacción más fuerte que admite la evidencia.** "En 2023–2026, las entidades públicas del Atlántico firmaron entre 11 y
unos 17 contratos que compran o construyen IA, según cómo se lean los contratos de apoyo a proyectos: 11 con la regla de
duda del protocolo, de 0,8 a 1,2 por 10.000. Corregidos los errores del clasificador y con lectura coherente, el Atlántico
queda hacia el puesto 9 de 33, en un intervalo amplio (de 3–5 a 17–23): mitad o mitad alta de la tabla, sin diferencia clara
con la mediana. Ningún contrato del Distrito de Barranquilla en esos años nombra la IA como lo comprado, aunque en 2023 siguió
pagando la plataforma omnicanal de ALBA (COP 826 M). La actividad de IA de la Cámara de Comercio en 2025–2026 es sobre todo
formación y promoción (300 a 321 contratos, unos COP 7.400 M), frente a 11 compras (COP 642 M)."
