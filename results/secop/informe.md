# Contratación pública de IA por departamento: el Atlántico frente al resto (SECOP, 2023–2026)

> **Corregido por auditoría (2026-12-15).** El puesto 13 compara etiquetas de distinto rigor; con criterio
> uniforme es cerca del 9 (5 a 20), con 11 a unos 17 contratos. El Distrito siguió pagando en 2023 la plataforma
> de ALBA. Ver `results/auditoria2/INFORME_AUDITORIA2.md`.

Protocolo y cambios: `docs/datos_secop.md`. Código: `src/secop/`. Cifras: `results/secop/`.

## Respuesta corta

Las entidades públicas del Atlántico compran o construyen IA a un ritmo parecido al de un departamento
medio, no por encima ni por debajo de forma clara. Con lectura manual de todos sus contratos, el Atlántico
tuvo **11 contratos que compran o construyen IA en 2023–2026: 0,76 por cada 10.000 contratos (IC 95 %
0,38–1,36), puesto 13 de 33 (intervalo 7–23)**. Con la etiqueta automática, que se aplica igual a todos los
departamentos, sale 1,73 por 10.000 y puesto 5 (2–9), pero la lectura manual muestra que esa etiqueta
infla al Atlántico (25 automáticos frente a 11 reales).

La Cámara de Comercio de Barranquilla, que no es entidad pública, sí destaca: en 2025 y 2026 registró en
SECOP I 342 contratos relacionados con IA, casi todos de formación, eventos y promoción de sus programas
Máster IA y BIZ IA. La cifra de 77 contratos de IA que circula no coincide con ningún conteo del registro.

## Datos

- SECOP II (`jbjy-vk9h`) y SECOP I (`f789-7hwg`), contratos firmados del 2023-01-01 a diciembre de 2026.
  SECOP I aporta cerca de una cuarta parte de los contratos de 2024, así que se suma (las plataformas no
  comparten contratos).
- 4.687.192 contratos en 33 unidades (32 departamentos y Bogotá), sin cámaras de comercio.
- Búsqueda en objeto y descripción con los términos de la sección 4 del protocolo; 5.503 aciertos
  (4.211 en SECOP II 2019–2026 y 1.292 en SECOP I 2023–2026), 2.769 con término claro según la regla revisada.
- Clases: (a) compra o construye IA; (b) formación, promoción o estudio sobre IA; (c) mención incidental;
  (d) falso positivo.

## Tabla principal (2023–2026, SECOP I + II, sin cámaras, etiqueta automática)

Diez primeros y el Atlántico. Tabla completa en `results/secop/tabla_principal.md`.

| Departamento | Contratos | (a) | (a) por 10.000 | IC 95 % | Puesto (IC) | % del valor (a) | Puesto valor (IC) | (a)+(b) por 10.000 | Puesto (a+b) |
|---|---|---|---|---|---|---|---|---|---|
| Bogotá D. C. | 1.051.447 | 568 | 5,40 | 4,97–5,87 | 1 (1–1) | 0,238 | 1 (1–2) | 6,45 | 1 (1–1) |
| Risaralda | 86.088 | 18 | 2,09 | 1,24–3,30 | 2 (2–8) | 0,023 | 4 (3–13) | 2,21 | 5 (2–12) |
| San Andrés | 34.958 | 7 | 2,00 | 0,81–4,13 | 3 (2–13) | 0,007 | 13 (7–18) | 2,00 | 6 (2–19) |
| Caldas | 84.747 | 15 | 1,77 | 0,99–2,92 | 4 (2–10) | 0,011 | 10 (4–17) | 2,36 | 3 (2–11) |
| **Atlántico** | **144.431** | **25** | **1,73** | **1,12–2,56** | **5 (2–9)** | **0,010** | **11 (5–15)** | **2,22** | **4 (2–10)** |
| Guainía | 13.767 | 2 | 1,45 | 0,18–5,25 | 6 (2–26) | 0,000 | 25 (19–26) | 1,45 | 11 (2–29) |
| Antioquia | 463.408 | 64 | 1,38 | 1,06–1,76 | 7 (4–9) | 0,013 | 8 (4–12) | 2,81 | 2 (2–5) |
| Cauca | 112.408 | 13 | 1,16 | 0,62–1,98 | 8 (4–14) | 0,004 | 17 (8–22) | 1,60 | 10 (4–16) |
| Quindío | 80.055 | 7 | 0,87 | 0,35–1,80 | 9 (5–21) | 0,012 | 9 (4–17) | 1,12 | 13 (7–23) |
| Valle del Cauca | 428.021 | 37 | 0,86 | 0,61–1,19 | 10 (7–15) | 0,061 | 2 (1–5) | 1,28 | 12 (8–16) |

Total nacional: 840 contratos (a), 1,79 por 10.000; sin Bogotá, 0,75. Mediana de los otros 32: 0,41.

## El Atlántico en cada versión (2023–2026, clase a)

| Versión | Etiqueta automática: tasa, puesto (IC) | Atlántico leído a mano, demás corregidos: tasa (IC), puesto (IC) |
|---|---|---|
| Principal | 1,73; 5 (2–9) | 0,76 (0,38–1,36); 13 (7–23) |
| S1 sin servicios de personas | 4,78; 4 (1–9) | 3,18 (1,53–5,86); 6 (2–13) |
| S2 sin entidades nacionales | 1,23; 6 (3–11) | 0,88 (0,42–1,61); 10 (4–19) |
| S3 sin ambos | 5,71; 2 (1–6) | 4,08 (1,96–7,50); 2 (1–10) |
| Solo SECOP II | 1,91; 5 (2–9) | — |
| Regla de "IA" registrada | 2,15; 5 (3–9) | — |
| Con cámaras de comercio | 7,41; 1 (1–1) | 1,55 (0,98–2,33); 12 (6–20) |

(a)+(b), principal: automática 2,22, puesto 4 (2–10); manual 1,38, puesto 9 (5–15). Con cámaras, (a)+(b)
pone al Atlántico primero con cualquiera de las dos etiquetas, por la Cámara de Barranquilla.

Lectura: quitar los contratos de servicios de personas y las entidades nacionales sube al Atlántico, porque
sus contratos de IA son de entidades territoriales con empresas (Personería, Gobernación, Barranquilla
Verde, C.R.A.) y su denominador sin personas es pequeño. En la versión principal queda en la mitad de la tabla.

Serie anual, clase (a), etiqueta automática: 0 contratos en 2019–2021, 2 en 2022, 3 en 2023, 5 en 2024,
11 en 2025 y 6 en 2026; puesto entre 3 y 8 desde 2022 (`departamentos_anual.csv`). Antes de 2023 solo hay
SECOP II, así que esos años no son comparables entre departamentos.

## Entidades

| Entidad | Contratos 2023–2026 (SECOP II) | (a) | (b) | (c) | (d) | Tasa (a) por 10.000 (IC) | Observación |
|---|---|---|---|---|---|---|---|
| Distrito de Barranquilla (NIT 890102018) | 37.505 | 0 | 1 | 3 | 0 | 0 (0–0,98) | Sus dos compras de IA son anteriores: el asistente virtual ALBA, 2021 y 2022, COP 1.446 millones. En 2026, programa de capacitación en IA de COP 2.000 millones (b) |
| Gobernación del Atlántico (NIT 890102006) | 13.638 | 3 | 1 | 0 | 4 | 2,20 (0,45–6,43) | Asistente legal ARIEL (2025, 2026) y otra plataforma legal con IA (2024); puesto 8 de 90 entidades territoriales con 5.000 o más contratos. Las 4 (d) son "IA" por "LA" |
| Cámara de Comercio de Barranquilla (NIT 890102010) | 2.760 en SECOP I en 2025–2026 | 11 | 321 | 10 | 1 | — | Ver abajo |

**Cámara de Comercio de Barranquilla.** No figura en SECOP II como entidad. En SECOP I está como "ATLÁNTICO -
CÁMARA DE COMERCIO DE BARRANQUILLA", departamento Atlántico. Registró 1.410 contratos en 2025 y 1.350 en
2026. De ellos, 125 (2025) y 218 (2026) mencionan IA. Lectura manual de los 343: 11 compran o construyen
IA para la propia Cámara (chatbot GABI, Copilot Studio, bots, contact center con IA; COP 642 millones), 321
son formación, eventos, logística y publicidad de sus programas (COP 7.393 millones), 10 son menciones y 1
es falso positivo. **La cifra de 77 no se confirma**: no coincide con los contratos que mencionan IA (343),
con los que escriben "inteligencia artificial" (86), con los de término claro (176) ni con las compras de IA
(11). Como contratista de entidades públicas en SECOP II tiene 28 contratos, ninguno de IA.

## Diez mayores contratos que compran o construyen IA, entidades públicas del Atlántico (lectura manual)

| Año | Entidad | Valor (COP) | Objeto (resumen) | URL |
|---|---|---|---|---|
| 2022 | Distrito de Barranquilla | 826.299.996 | Soporte y nuevos desarrollos de la plataforma omnicanal con asistente virtual conversacional ALBA | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.3021648&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2021 | Distrito de Barranquilla | 619.773.345 | Implantar plataforma omnicanal con asistente virtual conversacional | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.2109788&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2026 | Barranquilla Verde | 186.250.000 | Mantenimiento y soporte del sistema de gestión documental con IA | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.9568855&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2026 | Gobernación del Atlántico | 126.000.000 | Software como servicio ARIEL, asistente legal con IA | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.9882434&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2025 | Gobernación del Atlántico | 126.000.000 | Software como servicio ARIEL, asistente legal con IA | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.8694515&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2025 | C.R.A. | 70.999.949 | Desarrollo e implantación de chatbot de atención con la API de ChatGPT | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.8034021&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2026 | Personería Distrital de Barranquilla | 61.166.000 | Licencia, soporte y entrenamiento de agentes de IA (MIABOT) | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.11248597&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2024 | Barranquilla Verde | 39.270.000 | Implantación de sistema de gestión documental con IA | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.6378616&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2022 | Institución Universitaria de Barranquilla | 35.214.880 | Plataforma de monitoreo de red operada por bots con IA | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.3152979&isFromPublicArea=True&isModal=true&asPopupView=true |
| 2024 | C.R.A. | 34.890.000 | Licencias de chat inteligente integrado con un modelo de lenguaje grande | https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.7173426&isFromPublicArea=True&isModal=true&asPopupView=true |

Son pequeños: el mayor de 2023–2026 vale COP 186 millones. Las entidades públicas del Atlántico tienen 21
contratos (a) en 2019–2026; 8 son contratos de personas dentro de tres proyectos de investigación del SENA.

## Precisión (lectura manual)

| Grupo | Medida | k / n | Proporción (IC 95 % Wilson) |
|---|---|---|---|
| Muestra de 250 fuera del Atlántico, regla revisada | términos claros que sí hablan de IA (a, b o c) | 120 / 121 | 0,99 (0,96–1,00) |
| Ídem | términos claros que son (a) | 64 / 121 | 0,53 (0,44–0,62) |
| Ídem | etiqueta automática igual a la manual, todos los aciertos | 208 / 250 | 0,83 (0,78–0,87) |
| Ídem | aciertos reales que la regla revisada conserva | 120 / 127 | 0,94 (0,89–0,97) |
| Muestra, regla registrada | términos claros que sí hablan de IA | 120 / 205 | 0,59 (0,52–0,65) |
| Atlántico, entidades públicas | términos claros que sí hablan de IA | 54 / 54 | 1,00 (0,93–1,00) |
| Ídem | términos claros que son (a) | 18 / 54 | 0,33 (0,22–0,47) |
| Ídem | etiqueta automática igual a la manual | 43 / 75 | 0,57 (0,46–0,68) |
| Cámara de Barranquilla | términos claros que son (a) | 10 / 180 | 0,06 (0,03–0,10) |

En la muestra, la etiqueta automática da casi el mismo número de (a) que la lectura manual (65 frente a
66). En el Atlántico da más del doble (25 frente a 11 en 2023–2026), sobre todo por contratos de apoyo
dentro de proyectos con IA en el título. Por eso la comparación con el Atlántico leído a mano corrige a los
demás con la matriz de confusión de la muestra.

**Casos dudosos.** Se resolvieron con reglas fijadas antes de leer: manda el objeto principal; un contrato
de persona es (a) solo si el entregable es construir u operar IA; la IA en el nombre de un proyecto, una
lista de temas o como medio es (c); los bienes para enseñar son (b); con duda se elige la clase más baja
(c antes que b, b antes que a). Las dudas quedan anotadas en `etiquetas_manuales.csv`.

## Sesgos y límites

- **"IA" por "la".** La regla registrada contaba erratas ("Ia gestión", "IA SECRETARIA"); el 41 % de sus
  aciertos claros en la muestra eran falsos. La regla revisada sube la precisión al 99 % y conserva el 94 %
  de los aciertos reales. Las dos se informan.
- **Bogotá** concentra entidades nacionales: sin ellas su tasa baja de 5,40 a 2,68, pero sigue primera.
- **Servicios de personas** son casi tres cuartas partes del registro e inflan el denominador; además
  fraccionan un mismo proyecto en varios contratos de IA (SENA en el Atlántico).
- **Etiqueta automática asimétrica.** Acierta distinto según el tipo de entidad; el Atlántico se leyó
  entero y los demás no.
- **Cámaras de comercio** son privadas y contratan mucho en SECOP I; la medida principal las excluye.
- **SECOP I 2019–2022** no se pudo descargar (las consultas no respondieron); la ventana larga es solo
  SECOP II y mezcla adopción de IA con migración de plataforma.
- **Contratos modificados**: el valor es el vigente. **Duplicados**: un id por contrato; 10 procesos tienen
  más de un contrato (a). **Valores irreales** (≤ 0 o > 10¹² pesos): 39 aciertos y 60.941 contratos del
  denominador, fuera del peso en valor.
- El campo `orden` tiene errores (alcaldías marcadas como nacionales).
- Se miden contratos que nombran la IA. Una compra de software con IA que no la nombra no se ve, y una
  mención no prueba uso.
- Colombia Compra Eficiente publicó en julio de 2026 un diagnóstico sobre contratación pública de soluciones
  con IA; no se revisó aquí y conviene contrastarlo.

## Archivos

- `docs/datos_secop.md`: protocolo escrito antes de contar y sus cambios con fecha.
- `src/secop/`: `socrata.py` (cliente y bloqueo de columnas personales), `descarga.py`, `secop1.py`,
  `terminos.py`, `clasifica.py`, `clasifica_s1.py`, `analiza.py`, `camara.py`.
- `results/secop/tabla_principal.md` y `.csv`: tabla principal.
- `results/secop/departamentos.csv`: todas las ventanas, versiones, clases y variantes.
- `results/secop/departamentos_anual.csv`, `atlantico_corregido.csv`, `precision.csv`,
  `confusion_muestra.csv`, `confusion_atlantico.csv`, `etiquetas_manuales.csv`.
- `results/secop/atlantico_contratos.csv`, `atlantico_top10_a.csv`, `entidades_atlantico.csv`,
  `entidades_grandes_2023_2026.csv`, `camara_barranquilla_por_anio.csv`, `camara_comercio.json`,
  `resumen.json`.
- `data/raw/secop/` (fuera de git): descargas por página, aciertos con texto y archivos de revisión.
