#!/usr/bin/env bash
# Descarga los módulos de las ECV 2021 a 2024 (DANE, catálogos 734, 793, 827, 861) que usa la prueba 9.4.
# Reanudable. Cada año va a su carpeta: data/raw/ecv_previas/<año>/<módulo>.zip
set -u
B=data/raw/ecv_previas
while read -r y cat id n; do
  [ -z "$y" ] && continue
  mkdir -p "$B/$y"
  curl -sS -L -C - --retry 8 --retry-all-errors --speed-limit 1000 --speed-time 60 -A "Mozilla/5.0" \
    "https://microdatos.dane.gov.co/index.php/catalog/$cat/download/$id" -o "$B/$y/$n.zip"
  echo "$y $n $? $(stat -c %s "$B/$y/$n.zip")"
done <<'L'
2021 734 21121 composicion
2021 734 21949 vivienda
2021 734 21831 educacion
2021 734 21832 trabajo
2021 734 21950 servicios
2021 734 21835 tic
2021 734 23475 municipio
2022 793 22586 composicion
2022 793 22591 vivienda
2022 793 22592 educacion
2022 793 22593 trabajo
2022 793 22597 servicios
2022 793 22598 tic
2022 793 24900 diseno
2022 793 23476 municipio
2023 827 23435 composicion
2023 827 23439 vivienda
2023 827 23441 educacion
2023 827 23442 trabajo
2023 827 23444 servicios
2023 827 23445 tic
2023 827 23449 diseno
2024 861 23942 composicion
2024 861 23948 vivienda
2024 861 23949 educacion
2024 861 23950 trabajo
2024 861 23957 servicios
2024 861 23956 tic
2024 861 23955 diseno
L
# Anexos publicados con los que se valida cada ronda (src/auditoria3/b_validar.py)
mkdir -p "$B/anexos"
while read -r u; do
  f="$B/anexos/$(basename "$u")"
  [ -f "$f" ] || curl -sS -L --retry 8 --retry-all-errors -A "Mozilla/5.0" "https://www.dane.gov.co/files/$u" -o "$f"
  echo "$f $(stat -c %s "$f")"
done <<'L'
investigaciones/condiciones_vida/calidad_vida/2021/Anexos-ECV-2021.xlsx
operaciones/TICH/anex-TICH-2022.xlsx
operaciones/TICH/anex-TICH-2023.xlsx
operaciones/ECV/anex-ECV-2024.xlsx
L
