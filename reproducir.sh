#!/usr/bin/env bash
# Rehace las cifras del artículo en orden. Necesita uv, bash, curl y unzip. Uso: bash reproducir.sh [sin-descargas]
# Empleo (src/geih) y contratos (src/secop) tienen su propia guía en docs/datos_geih.md y docs/datos_secop.md.
set -euo pipefail
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
py() { echo "== $*"; uv run --locked python "$@"; }
if [ "${1:-}" != "sin-descargas" ]; then
  bash src/descargar_entic.sh; bash src/descargar_ecv.sh
  bash src/auditoria3/descargar_ecv_previas.sh; bash src/fiabilidad/descargar_bienes.sh
fi
py src/reproduce_entic.py "data/raw/entic/BASE DEFINITIVA ENTIC HOGARES 2024.csv"
py src/brecha.py                         # brecha en la ENTIC 2024 (tabla 1)
py src/replica_ecv.py validar            # 680 cifras publicadas
py src/replica_ecv.py estimar            # brecha en la ECV 2025 (tabla 1, figura 1)
A="2021 2022 2023 2024 2025"
py src/auditoria3/b_validar.py $A        # cinco rondas contra los anexos
py src/auditoria3/b_brechas.py $A        # brechas de las nueve actividades (figura 2)
py src/auditoria3/b_brechas.py resumen
py src/auditoria3/a2_armonizado.py       # mismos predictores en las dos encuestas
py src/fiabilidad/ecv_items.py $A
for s in entic_items analisis prueba1 internet resumen; do py src/fiabilidad/$s.py; done
py src/fiabilidad/cuarta_prueba.py       # ENTIC 2024 frente al desvío de la ECV 2024; intervalos de la IA (tabla 1)
py paper/figs/figuras.py
