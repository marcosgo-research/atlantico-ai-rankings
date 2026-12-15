#!/usr/bin/env bash
# Descarga los módulos de la ECV 2025 (DANE, catálogo 905) que usa src/replica_ecv.py. Reanudable.
mkdir -p data/raw/ecv2025
while read -r id n; do
  curl -sS -L -C - --retry 8 --retry-all-errors --speed-limit 1000 --speed-time 60 -A "Mozilla/5.0" \
    "https://microdatos.dane.gov.co/index.php/catalog/905/download/$id" -o "data/raw/ecv2025/$n.zip"
  echo "$n $? $(stat -c %s "data/raw/ecv2025/$n.zip")"
done <<'L'
24630 diseno
24629 educacion
24628 vivienda
24625 servicios
24631 composicion
24623 tic
24627 trabajo
L
