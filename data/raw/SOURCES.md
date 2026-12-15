# Fuentes

| Fuente | Dónde | Estado |
|---|---|---|
| ENTIC Hogares 2024 | https://microdatos.dane.gov.co/index.php/catalog/909/get-microdata (descarga 24705) | descargada 2026-12-15; reproduce el boletín |
| Anthropic Economic Index | https://huggingface.co/datasets/Anthropic/EconomicIndex (CC-BY) | descargadas 4 entregas 2026-12-15; regiones en 3 |
| SECOP II, contratos | https://www.datos.gov.co/resource/jbjy-vk9h | descargado 2026-12-15, con SECOP I; ver `docs/datos_secop.md` |
| GEIH, ene. 2021 a oct. 2026 | https://microdatos.dane.gov.co | descargada 2026-12-15 y borrada tras auditar, por espacio; se vuelve a bajar con `src/geih/descargar.py` (ver `docs/datos_geih.md`) |
| Exposición por ocupación | Gmyrek et al. 2025, OIT WP 140 (CC BY 4.0) | descargada 2026-12-15 |
| PIB por departamento | DANE, anex-PIBDep-TotalDep-2025pr.xlsx, en `dane/pib_dep.xlsx` | descargado 2026-12-15 |
| Anexo de ENTIC Hogares 2024 | DANE, en `dane/anex-ENTICHogares-2024.xlsx` | descargado 2026-12-15; cifras y márgenes publicados |
| ECV 2025 y anexo TIC | https://microdatos.dane.gov.co/index.php/catalog/905 ; anex-TICH-2025.xlsx | descargada 2026-12-15 con `src/descargar_ecv.sh` |

SECOP trae nombres, cédulas y cuentas bancarias: se piden solo las columnas necesarias y nunca esas.
