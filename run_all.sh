#!/usr/bin/env bash
# Regenera todos los agregados de la web, valida los resultados y ejecuta las pruebas.
#
# Uso:
#   ./run_all.sh              (usa python3 del entorno)
#   PYTHON=/opt/anaconda3/bin/python3 ./run_all.sh
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"

echo "1/3 · Agregados (microdatos ESdE + renta ECV → data/processed y web/data)"
"$PY" src/build_data.py

echo "2/3 · Validación de cifras, coherencia y archivos publicados"
"$PY" src/validate.py

echo "3/3 · Pruebas"
"$PY" -m pytest -q

echo
echo "OK · Para ver la pieza en local:"
echo "  $PY -m http.server 8000 --directory web"
echo "  http://localhost:8000/   (también funciona abriendo web/index.html con file://)"
