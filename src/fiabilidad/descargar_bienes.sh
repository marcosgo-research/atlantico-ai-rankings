#!/usr/bin/env bash
# Descarga el módulo "Condiciones de vida del hogar y tenencia de bienes" de las ECV 2021 a 2025 (controles negativos).
# Reanudable. data/raw/ecv_previas/<año>/bienes.zip (2025 también ahí, para no tocar data/raw/ecv2025).
set -u
B=data/raw/ecv_previas
while read -r y cat id; do
  [ -z "$y" ] && continue
  mkdir -p "$B/$y"
  curl -sS -L -C - --retry 8 --retry-all-errors --speed-limit 1000 --speed-time 60 -A "Mozilla/5.0" \
    "https://microdatos.dane.gov.co/index.php/catalog/$cat/download/$id" -o "$B/$y/bienes.zip"
  echo "$y bienes $? $(stat -c %s "$B/$y/bienes.zip")"
done <<'L'
2021 734 21829
2022 793 22714
2023 827 23481
2024 861 24059
2025 905 24681
L
