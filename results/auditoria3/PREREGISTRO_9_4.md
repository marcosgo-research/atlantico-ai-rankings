# Prueba 9.4: especificación fijada antes de abrir los microdatos de 2021 a 2024

Escrita el 2026-12-15, después de leer solo los cuestionarios y diccionarios de las ECV 2021 a 2025 (catálogos
734, 793, 827, 861 y 905). No se ha descargado ningún archivo de microdatos de 2021 a 2024 ni se ha visto
ninguna cifra publicada del Atlántico de esos años.

## Años

- **Prueba:** ECV 2021 (734), 2022 (793), 2023 (827) y 2024 (861). Son los años que pide el encargo.
- **2025 (905):** se informa al lado, pero no cuenta para confirmar: las seis actividades se eligieron mirando 2025.
- **2020 (718):** no se analiza. Fuera del encargo, recogida en pandemia y sin archivo de diseño.

## Preguntas y códigos (I6 / P1083, selección múltiple; vacío = no marcado)

Comprobado en formularios y diccionarios. Los códigos de variable no cambian de 2021 a 2025.

| Actividad | Variable | Redacción | Años con la misma pregunta |
|---|---|---|---|
| Obtener información | P1083S1 | igual 2021-2025 | 2021-2024 |
| Correo | P1083S2 | igual | 2021-2024 |
| Nube | P1083S13 | igual | 2021-2024 |
| Buscar trabajo | P1083S12 | igual | 2021-2024 |
| Trámites con el Estado | P1083S7 | igual | 2021-2024 |
| Trabajar en línea por requisito | P1083S15 | 2021: "Trabajar?"; 2022-2025: "Trabajar como requisito dentro de su empleo o actividad económica de independiente" | **2022-2024**; 2021 se informa aparte |
| Video y entretenimiento (comparación) | P1083S10 | 2021-2022 "Televisión, videos..."; 2023+ "Ver televisión, videos..." | 2021-2024 |
| Vender (comparación) | P1083S14 | igual | 2021-2024 |
| Banca (comparación) | P1083S5 | igual | 2021-2024 |

La lista cambia de largo: 15 opciones en 2021 y 2022, 18 en 2023 y 2024, 21 en 2025. Es un cambio de contexto
común a todos los departamentos.

## Cálculo (el mismo de la sección 9.1 del plan, reescrito sin importar `src/replica_ecv.py`)

- Personas de 15 a 64 años. Quien no usa internet (P1084 = 5 o vacío) cuenta como "no".
- Logístico ponderado (FEX_C) con: sexo × tramo de 5 años de edad, nivel educativo (P8587; si estudia y no
  tiene P8587, P1088 llevado a la misma escala), zona (CLASE), actividad (P6240), posición (P6435, 0 si vacío) y
  decil nacional del ingreso del hogar (I_HOGAR) dentro de cada año.
- Esperado del Atlántico: modelo ajustado sin el Atlántico, exacto. Para las 33 brechas de cada año (correlación
  entre años) se usa la aproximación de un paso, comprobada contra el ajuste exacto.
- Error: diseño real (ESTRATO2020; conglomerado = municipio si el estrato tiene varios, segmento si tiene uno)
  en 2022, 2023 y 2024. En 2021 no hay archivo de diseño: error por hogar multiplicado por la mediana, por
  actividad, de la razón (error de diseño / error por hogar) del mismo departamento en 2022-2024.
- Validación antes de estimar: reproducir con los microdatos las cifras publicadas por el DANE para cada año
  (totales nacionales y del Atlántico de usuarios de internet y de cada actividad). Si no salen, se para.

## Regla (plan 9.4)

Una actividad **se confirma** si la brecha del Atlántico es negativa y su IC 95 % excluye cero **en todos los
años de prueba disponibles** (2021-2024; 2022-2024 para trabajar por requisito). Video, vender y banca solo se
describen.

## Fiabilidad de un puesto departamental

Para cada actividad: correlación de Spearman de las 33 brechas entre cada par de años, y fiabilidad
tau² / (tau² + error²medio), con tau² = varianza de las brechas − media de los errores al cuadrado.
