# EMICRON: conversión digital de los micronegocios (plan, sección 9.3)

¿Venden por internet y usan herramientas digitales los micronegocios de Barranquilla A. M. menos de lo
que les correspondería, frente a las otras 23 ciudades de la Encuesta de Micronegocios (EMICRON) del DANE?

**EMICRON no pregunta por inteligencia artificial.** Mide digitalización (internet, web, redes sociales,
compra y venta en línea), no uso de IA. Nada de lo que sigue es una medida de adopción de IA.

## 1. Fuente y descarga

| Año | Catálogo | Archivos | Cobertura |
|---|---|---|---|
| 2025 | 914 | 24775-24785 (11 módulos) | solo 24 ciudades y áreas metropolitanas (cabeceras) |
| 2024 | 875 | 24185-24196 (11 módulos + factores departamentales) | nacional; las 24 ciudades llevan `AREA` |
| 2023 | 832 | 23526-23536, 24179 | nacional |
| 2022 | 796 | 22671-22681, 23114 | nacional |

URL: `https://microdatos.dane.gov.co/index.php/catalog/<catálogo>/download/<id>`. Descarga reproducible:

```
python -I src/emicron/descargar.py data/raw/emicron      # 47 zip, 196 MB; escribe manifiesto.csv (SHA-256)
```

Los zip se leen sin descomprimir (`src/emicron/leer.py`). Documentación bajada a mano a
`data/raw/emicron/docs/` (DDI de los cuatro catálogos, diccionario 2025 y 2024, formulario 2025,
metodología DSO-EMICRON-MET-001 v1, manual y ficha). Anexos publicados en `data/raw/emicron/publicado/`:
`anex-EMICRON-24Ciudades-2025.xlsx`, `anex-Ciudades-EMICRON-2024.xlsx`, `anex-EMICRON-24Ciudades-2023.xlsx`,
`Anexo_24_ciudades_2022-(actualizado-abr2023).xlsx` (y los nacionales y departamentales de esos años).
Todo con User-Agent genérico, el 2026-12-15.

## 2. Variables y patrones de salto (comprobados en el formulario 2025 y en los datos)

Un registro = un micronegocio (su propietario o propietaria), clave `DIRECTORIO`+`SECUENCIA_P`+`SECUENCIA_ENCUESTA`.
Los once módulos tienen exactamente los mismos registros cada año (cruce 1 a 1 comprobado).

| Variable | Pregunta (módulo G, TIC) | A quién se pregunta |
|---|---|---|
| `P2532` | G7. ¿Tiene página web o presencia en un sitio web? | a todos; nunca vacía |
| `P1559` | G8. ¿Tiene presencia en redes sociales? | a todos; nunca vacía |
| `P2524` | G9. ¿Tiene acceso o utiliza el servicio de internet? | a todos; nunca vacía |
| `P1006_6` | G14.6. Usa internet para comprar a proveedores mediante plataforma electrónica | solo si G9 = Sí |
| `P1006_7` | G14.7. Usa internet para vender a clientes mediante plataforma electrónica | solo si G9 = Sí |

En los cuatro años `P1006_*` está vacía **exactamente** cuando `P2524` = 2 (no tiene internet) y llena
siempre que `P2524` = 1. Por tanto, el negocio sin internet cuenta como "no" en venta y compra en línea.

Otras variables usadas: `AREA` (ciudad; 08 = Barranquilla A. M., que en EMICRON es Barranquilla y Soledad),
`GRUPOS12` (rama, 12 grupos CIIU), `GRUPOS4`, `P35` (sexo del propietario), `P241` (edad), `P3031` y
`P3032_1..3` (personas que ayudan: pagadas, socios, sin pago), `P3033` (patrón o cuenta propia), `P3053`
(sitio), `P639` (antigüedad del negocio), `VENTAS_MES_ANTERIOR` (ventas o ingresos del mes anterior),
`F_EXP` (factor de expansión), `SEGMENTO` (solo 2025).

**La educación del propietario no está en ningún año del archivo anonimizado.** La sección 9.3 la pedía
"si está en el archivo"; no está, así que el modelo no la lleva.

`GRUPOS12` trae un código 13 que el diccionario no documenta (5 a 20 registros por año); se une al 12.

## 3. Diseño y factores

- EMICRON es una submuestra de la GEIH: propietarios de negocios de hasta 9 personas, de 18 años o más,
  identificados en la GEIH. Diseño de la GEIH: estratificado, por conglomerados (segmentos de unas 10
  viviendas). La metodología estima la varianza por conglomerado último (segmento).
- **2025**: solo 24 ciudades (53.624 negocios, todos en cabecera, `DOMINIO` = 1). Un único factor `F_EXP`.
  Trae `SEGMENTO` (17.276; cada segmento pertenece a una sola ciudad; 261 a ~3.000 por ciudad).
- **2022 a 2024**: muestra nacional (78.501 a 84.753 negocios); las 24 ciudades son los registros con `AREA`
  no vacía (52.430 a 56.224). `F_EXP` es el factor de la muestra; el archivo aparte de factores
  departamentales (`FEX_C`, `FEX_MICRO_DPTO`) sirve para cifras por departamento y **no se usa** aquí. No traen
  `SEGMENTO`: el conglomerado disponible es la vivienda (`DIRECTORIO`).
- Que `F_EXP` reproduce las cifras por ciudad se comprueba en la validación (sección 6).

## 4. Cambios entre años

Mismos códigos de variable en los cuatro años en todo lo usado. El cambio relevante es de muestra: desde
2025 la encuesta es solo de 24 ciudades y trae el segmento. Las preguntas G7 a G14 y su salto no cambian.

## 5. Especificación (fijada el 2026-12-15 a las 11:34, antes de calcular o mirar ningún dato de Barranquilla)

Hasta aquí solo se han contado registros, vacíos y códigos, sin separar por ciudad salvo el número de
negocios por ciudad. Ni el anexo publicado ni los microdatos se han mirado aún para ningún indicador de
Barranquilla.

**Población.** Todos los micronegocios de las 24 ciudades (`AREA` no vacía), un año cada vez. Peso `F_EXP`.

**Resultados** (1 = "Sí"; 0 = "No" o vacío por el salto de G9):

- *Principal, uno solo:* vende por internet mediante plataforma (`P1006_7`), año 2025.
- *Secundarios:* internet (`P2524`), página web (`P2532`), redes sociales (`P1559`), compra en línea (`P1006_6`);
  y el principal en 2022, 2023 y 2024 para ver si es estable.

**Modelo.** Logístico ponderado (`F_EXP` normalizado), efectos principales, con constante y una cresta mínima
(1e-3, la misma de `src/brecha.py`) solo para estabilidad numérica. Predictores:

- rama: `GRUPOS12` (12 grupos);
- tamaño: personas ocupadas = 1 + `P3032_1` + `P3032_2` + `P3032_3` (vacío = 0), en 1, 2, 3, 4 a 9;
- sexo del propietario (`P35`);
- edad del propietario (`P241`) en 18-24, 25-34, 35-44, 45-54, 55-64, 65 y más.

Para cada una de las 24 ciudades: se ajusta el modelo con las otras 23 y se aplica a sus negocios.
Esperado = media ponderada de las probabilidades predichas; observado = media ponderada del resultado;
**brecha = observado − esperado**, en puntos porcentuales.

**Error.**

1. *Muestral* de cada brecha: error linealizado de la media ponderada del residuo (y − p̂) en la ciudad, con
   conglomerado = `SEGMENTO` en 2025. En 2022-2024 no hay segmento: conglomerado = vivienda, multiplicado por un
   factor de diseño del año = mediana, en las 24 ciudades, de (error publicado por el DANE / error propio por
   vivienda) para la misma cifra, si el anexo publica errores por ciudad; si no, se informa sin corregir y se
   avisa. En 2025 se compara igual el error por segmento con el publicado, solo como control. No incluye la
   incertidumbre de los coeficientes (ajustados con unos 50.000 negocios de otras ciudades).
2. *Dispersión entre ciudades:* τ² = máx(0, varianza de las brechas de las otras 23 − media de sus errores
   muestrales al cuadrado).
3. *Intervalo principal* (incluye esa dispersión), como en H4 (`src/huella.py`): contraste
   Δ = brecha de Barranquilla − media simple de las brechas de las otras 23;
   ee(Δ) = √(ee² + τ² + var(otras)/23); IC 95 % = Δ ± 1,96 ee(Δ). Además, valor p por permutación entre las
   24 ciudades (cada ciudad frente a las demás en unidades de su propio error; mínimo 1/24 = 0,042).
4. *Intervalo solo muestral* de la brecha: brecha ± 1,96 ee.

**Puesto.** Brechas ordenadas de mayor a menor: puesto 1 = la más por encima de lo esperado, 24 = la más por
debajo. Tercio inferior = puesto 17 a 24. Rango plausible del puesto: 2.000 simulaciones (semilla 20251215)
que sacan la brecha de cada ciudad de N(brecha, ee²); percentiles 2,5 y 97,5 del puesto de Barranquilla.

**Regla (sección 9.3, tal cual).** La pista de ENTIC (rezago en lo económico) se *apoya* si la brecha principal
de 2025 es negativa **y** Barranquilla queda en el tercio inferior (puesto 17 o peor). En otro caso, *no se
apoya*. Se informa además, sin que forme parte de la regla, si el intervalo principal excluye cero. Solo el
resultado principal decide; los secundarios y los otros años describen.

**Robustez** (2025; principal y secundarios; describen, no deciden):

1. sin negocios en la vivienda, de puerta en puerta o ambulantes (`P3053` = 1, 3 o 4);
2. por sector (`GRUPOS4`): comercio, servicios, industria; el modelo se reajusta dentro de cada sector;
3. patrones o empleadores (`P3033` = 1) frente a cuenta propia (`P3033` = 2);
4. sin Bogotá: ajuste con 22 ciudades y puesto entre 23;
5. otra forma funcional: (a) modelo lineal de probabilidad ponderado con los mismos predictores; (b) logístico
   con interacciones sexo × edad y rama × (una persona / más de una).

**Exploratorio, no causal** (2025): log de `VENTAS_MES_ANTERIOR` (solo ventas > 0) sobre vender en línea
(`P1006_7`) y, aparte, sobre redes sociales (`P1559`), con rama, tamaño, sexo, tramo de edad, sitio (`P3053`) y
antigüedad (`P639`), mínimos cuadrados ponderados, en cada ciudad. Se compara el coeficiente de Barranquilla
con el de las otras 23 (media y τ como arriba). Los negocios que venden en línea pueden ser mejores por
razones que la encuesta no ve: la diferencia **no** es el efecto de vender en línea.

## 6. Validación (`src/emicron/validar.py`)

```
python -I src/emicron/validar.py data/raw/emicron results/emicron      # ~1 min
```

Once indicadores publicados por el DANE (número de micronegocios, patrón, propietaria mujer, comercio, en la
vivienda, una persona, página web, redes sociales, internet, venta en línea y compra en línea entre los que
usan internet), para las 24 ciudades juntas y cada una por separado, en los cuatro años: 1.100 cifras.
**1.099 salen idénticas** (diferencia < 0,001 puntos). La única que no: "una persona" del total de 24 ciudades
en 2022 (83,28 frente a 83,33 publicado), cuando las 24 ciudades de ese mismo cuadro sí coinciden; es una
incoherencia interna del anexo. Con eso quedan confirmados la población (registros con `AREA`), el factor
(`F_EXP`, no el departamental), los códigos y el salto de G14.

Cifras de 2025 (porcentajes; error estándar = semiamplitud publicada / 1,96):

| Indicador | Dominio | Publicado | Microdatos | ee publicado | ee propio |
|---|---|---|---|---|---|
| Micronegocios | 24 ciudades | 2.434.942 | 2.434.942 | 21.567 | |
| Micronegocios | Barranquilla A. M. | 254.144 | 254.144 | 6.428 | |
| Patrón o empleador | 24 ciudades | 7,99 | 7,99 | 0,245 | 0,245 |
| Patrón o empleador | Barranquilla A. M. | 8,86 | 8,86 | 0,563 | 0,563 |
| Propietaria mujer | 24 ciudades | 37,54 | 37,54 | 0,365 | 0,376 |
| Propietaria mujer | Barranquilla A. M. | 40,65 | 40,65 | 0,848 | 0,879 |
| Comercio | Barranquilla A. M. | 28,43 | 28,43 | 0,975 | 0,985 |
| En la vivienda | Barranquilla A. M. | 33,22 | 33,22 | 0,975 | 0,996 |
| Una persona | Barranquilla A. M. | 82,49 | 82,49 | 0,782 | 0,780 |
| Internet | 24 ciudades | 75,84 | 75,84 | 0,380 | 0,381 |
| Internet | Barranquilla A. M. | 80,14 | 80,14 | 0,956 | 0,959 |
| Página web | 24 ciudades | 2,51 | 2,51 | 0,145 | 0,145 |
| Página web | Barranquilla A. M. | 0,27 | 0,27 | 0,080 | 0,080 |
| Redes sociales | 24 ciudades | 19,82 | 19,82 | 0,376 | 0,378 |
| Redes sociales | Barranquilla A. M. | 15,40 | 15,40 | 0,770 | 0,773 |
| Vende en línea, entre los que usan internet | 24 ciudades | 4,21 | 4,21 | 0,207 | 0,207 |
| Vende en línea, entre los que usan internet | Barranquilla A. M. | 0,38 | 0,38 | 0,164 | 0,164 |
| Compra en línea, entre los que usan internet | Barranquilla A. M. | 0,23 | 0,23 | 0,106 | 0,106 |

Todas las cifras, ciudades y años: `results/emicron/validacion_completa.csv`.

**Errores.** En 2025 el error por segmento reproduce el publicado: la razón publicado/propio tiene mediana 1,000
(0,93 a 1,01) en 240 cifras. En 2022-2024, por vivienda, queda algo corto; el factor de diseño (mediana de la
razón) es 1,057, 1,051 y 1,037, y se aplica como estaba previsto (`results/emicron/factor_diseno.csv`).

Ojo con el denominador: el DANE publica la venta en línea **entre los que usan internet**. El resultado principal
usa **todos** los micronegocios (sin internet = no vende), como fija la sección 5.

## 7. Resultados (`src/emicron/brecha.py`, `results/emicron/resumen_barranquilla.csv`)

```
python -I src/emicron/brecha.py data/raw/emicron results/emicron            # ~10 min; 65 combinaciones
python -I src/emicron/ventas_exploratorio.py data/raw/emicron results/emicron
python -I src/emicron/diagnostico_g14.py data/raw/emicron results/emicron
```

Puntos porcentuales. Brecha = observado − esperado. Δ = brecha de Barranquilla − media de las otras 23, con la
dispersión entre ciudades en el intervalo. Puesto 1 = la más por encima de lo esperado; 24 = la más por debajo.

**Resultado principal: vende por internet mediante plataforma, 2025.** Observado 0,31 % (9 de 3.397 negocios de
la muestra), esperado 3,45 %, **brecha −3,1 puntos** (solo muestral: −3,4 a −2,9). **Puesto 24 de 24** (rango
plausible 23 a 24). Con la dispersión entre ciudades (τ = 3,0): Δ = −3,6 (**IC 95 %: −9,7 a +2,4**; p por
permutación = 0,125, es decir, 3 de 24 ciudades igual o más extremas).

**Regla de la sección 9.3: se cumple** (brecha negativa y tercio inferior). El intervalo que incluye la
dispersión entre ciudades **no excluye cero**: Barranquilla es la más baja, pero dentro de lo que varían las
ciudades entre sí.

| Año | Resultado | Observado | Esperado | Brecha (IC muestral) | Δ con dispersión (IC 95 %) | Puesto (rango) |
|---|---|---|---|---|---|---|
| 2025 | **vende en línea** | 0,31 | 3,45 | **−3,1 (−3,4 a −2,9)** | −3,6 (−9,7 a 2,4) | **24 (23-24)** |
| 2025 | internet | 80,1 | 75,1 | +5,1 (3,3 a 6,8) | +13,7 (−24,9 a 52,4) | 6 (4-8) |
| 2025 | página web | 0,27 | 2,46 | −2,2 (−2,4 a −2,0) | −2,2 (−5,3 a 0,8) | 23 (23-24) |
| 2025 | redes sociales | 15,4 | 19,9 | −4,5 (−5,9 a −3,1) | −2,2 (−15,3 a 10,9) | 14 (11-18) |
| 2025 | compra en línea | 0,18 | 3,80 | −3,6 (−3,8 a −3,4) | −5,4 (−14,2 a 3,4) | 24 (23-24) |
| 2024 | vende en línea | 0,20 | 2,50 | −2,3 (−2,5 a −2,1) | −3,2 (−7,1 a 0,8) | 24 (22-24) |
| 2023 | vende en línea | 0,46 | 3,60 | −3,1 (−3,4 a −2,8) | −3,1 (−8,0 a 1,8) | 24 (24-24) |
| 2022 | vende en línea | 0,70 | 2,78 | −2,1 (−2,4 a −1,8) | −2,2 (−5,8 a 1,4) | 22 (21-24) |
| 2024 | internet / web / redes / compra | | | +4,7 / −2,4 / +1,0 / −2,9 | | 7 / 24 / 7 / 23 |
| 2023 | internet / web / redes / compra | | | +6,6 / −2,3 / −2,7 / −3,9 | | 7 / 24 / 12 / 24 |
| 2022 | internet / web / redes / compra | | | +8,2 / −2,2 / +0,7 / −2,3 | | 6 / 24 / 8 / 22 |

Lectura: más internet de lo esperado (puesto 6 o 7 los cuatro años), pero casi nada de venta, compra o página
web en línea (puesto 22 a 24 los cuatro años). Las redes sociales quedan en la mitad de la tabla.

**Robustez del principal (2025)**: la brecha es negativa y el puesto está entre 20 y 24 en todas.

| Variante | Observado | Esperado | Brecha | Puesto | Δ (IC 95 %) |
|---|---|---|---|---|---|
| Sin vivienda, puerta a puerta ni ambulantes (n = 949) | 0,00 | 2,45 | −2,4 | 23 | −2,6 (−7,3 a 2,2) |
| Industria (n = 358) | 0,00 | 3,52 | −3,5 | 24 | −4,1 (−11,7 a 3,4) |
| Comercio (n = 977) | 0,37 | 6,88 | −6,5 | 24 | −7,3 (−16,5 a 2,0) |
| Servicios (n = 2.045) | 0,33 | 1,87 | −1,5 | 20 | −2,0 (−6,9 a 3,0) |
| Patrones (n = 310) | 0,00 | 5,98 | −6,0 | 24 | −6,3 (−13,9 a 1,3) |
| Cuenta propia (n = 3.087) | 0,34 | 3,17 | −2,8 | 24 | −3,3 (−9,5 a 2,8) |
| Sin Bogotá (23 ciudades) | 0,31 | 3,88 | −3,6 | 23 de 23 | −3,9 (−10,2 a 2,4) |
| Lineal de probabilidad | 0,31 | 3,42 | −3,1 | 24 | −3,6 (−9,7 a 2,6) |
| Logístico con interacciones | 0,31 | 3,45 | −3,1 | 24 | −3,6 (−9,7 a 2,5) |

**Exploratorio, no causal** (`src/emicron/ventas_exploratorio.py`; también 2024, que no estaba previsto). Entre
negocios parecidos (rama, tamaño, sexo, edad, sitio, antigüedad), los de Barranquilla con redes sociales
declaran ventas 0,36 log más altas (ee 0,06; unas 1,4 veces), frente a 0,22 de media en las otras 23 (τ = 0,12;
Δ = +0,14, IC −0,14 a 0,41; puesto 5). En 2024: 0,24 frente a 0,21. La asociación es tan fuerte o más que en otras
ciudades. Vender en línea no se puede evaluar en Barranquilla: hay 8 vendedores con ventas positivas en la
muestra (−0,02, ee 0,43). Nada de esto dice que estar en redes **cause** más ventas: los mejores negocios
pueden ser los que se anuncian.

## 8. Cosas añadidas o distintas de lo previsto

- *Educación del propietario:* no está en el archivo en ningún año; el modelo va sin ella (la sección 9.3 lo
  admitía, "si está en el archivo").
- *Código 13 de `GRUPOS12`:* sin documentar; unido al 12. En el anexo aparece una fila "No informa" en rama.
- *Añadido tras ver el principal, no previsto:* (a) diagnóstico de G14 por uso (`src/emicron/diagnostico_g14.py`);
  (b) sensibilidad de τ: sin la ciudad más alta (Florencia, +11,1) Δ = −3,2 (−7,2 a 0,9); con mediana y MAD,
  −2,9 (−7,4 a 1,7). En 2022, 2023 y 2024 el intervalo tampoco excluye cero con ninguna de las dos versiones.
  Ninguna cambia la regla ni la conclusión.
- *Ventas:* se corrió también 2024.

## 9. Límites

- **No mide IA.** Solo digitalización del negocio.
- **Medición de G14 muy desigual entre ciudades.** En 2025, "servicio al cliente por internet" va de 0,9 %
  (Barranquilla) a 98,9 % (Santa Marta) entre negocios con internet; "buscar bienes y servicios", de 1,7 %
  (Armenia) a 74,5 % (Pasto). Diferencias así, en la misma región y con WhatsApp casi universal (99 %), parecen
  más de cómo se lee y anota la pregunta en cada ciudad que de los negocios. Barranquilla no está abajo en todo:
  es de las más altas en banca electrónica (puesto 4), aplicaciones (4) y búsqueda de bienes (5), y la más baja
  en servicio al cliente, compra, venta, correo, llamadas y capacitación (`results/emicron/diagnostico_g14.csv`).
  Por eso no se puede separar con EMICRON cuánto del "casi nadie vende en línea" es real y cuánto es medición.
- *Estabilidad:* el orden de las demás ciudades cambia mucho de un año a otro (Spearman de las brechas de 2022
  y 2025: −0,07; entre años seguidos, 0,47 a 0,63). Barranquilla es la excepción: 22, 24, 24, 24. Eso dice que es
  persistente, no si es real; una práctica de campo estable también sería persistente.
- *Pocos casos:* 9 negocios de la muestra de Barranquilla venden en línea en 2025. El error muestral es pequeño
  porque la proporción es casi cero, no porque haya mucha información.
- *Error de 2022-2024:* por vivienda corregido por un factor medio; puede quedar corto en ciudades concretas.
- *Esperado:* lo predicen las otras ciudades, ponderadas por su número de negocios; Bogotá, Medellín y Cali pesan
  mucho. Sin Bogotá el resultado no cambia.
- *Sin educación del propietario* entre los predictores.
