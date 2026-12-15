#!/usr/bin/env bash
# Descarga la ENTIC Hogares 2024 (DANE, catálogo 909), los anexos del DANE y el Anthropic Economic Index. Reanudable.
set -u
baja() { mkdir -p "$(dirname "$2")"; curl -sS -L -C - --retry 8 --retry-all-errors -A "Mozilla/5.0" "$1" -o "$2"; echo "$2 $? $(stat -c %s "$2")"; }
D=https://www.dane.gov.co/files/operaciones
if [ ! -f "data/raw/entic/BASE DEFINITIVA ENTIC HOGARES 2024.csv" ]; then
  baja https://microdatos.dane.gov.co/index.php/catalog/909/download/24705 data/raw/entic/entic2024.zip
  unzip -j -o data/raw/entic/entic2024.zip '*.csv' -d data/raw/entic && rm data/raw/entic/entic2024.zip
fi
[ -f data/raw/dane/anex-ENTICHogares-2024.xlsx ] || baja $D/ENTIC/anex-ENTICHogares-2024.xlsx data/raw/dane/anex-ENTICHogares-2024.xlsx
[ -f data/raw/dane/pib_dep.xlsx ] || baja $D/PIB/anex-PIBDep-TotalDep-2025pr.xlsx data/raw/dane/pib_dep.xlsx
[ -f data/raw/ecv2025/anex-TICH-2025.xlsx ] || baja $D/TICH/anex-TICH-2025.xlsx data/raw/ecv2025/anex-TICH-2025.xlsx
H=https://huggingface.co/datasets/Anthropic/EconomicIndex/resolve/main
for p in release_2025_09_15/data/intermediate/aei_raw_claude_ai_2025-08-04_to_2025-08-11.csv \
         release_2026_01_15/data/intermediate/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv \
         release_2026_03_24/data/aei_raw_claude_ai_2026-02-05_to_2026-02-12.csv \
         release_2026_06_26/data/aei_claude_ai_2026-06-26.csv; do
  f=data/raw/aei/$(basename "$p"); [ -f "$f" ] || baja "$H/$p" "$f"
done
