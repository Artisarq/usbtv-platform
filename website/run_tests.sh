#!/usr/bin/env bash
# Construye y prueba todo el sitio en local.  bash run_tests.sh [raiz del monorepo]
set -euo pipefail
cd "$(dirname "$0")"
RS="${1:-..}"
python3 build.py --resmart "$RS" --out usbtv
python3 tools/verify_site.py usbtv
python3 -m unittest tests/test_tools.py -v
python3 tools/matriz_md.py usbtv/data/compatibility.json > docs/MATRIZ-COMPATIBILIDAD.md
python3 tests/serve.py usbtv 8788 & SRV=$!
trap 'kill $SRV' EXIT
sleep 1
node tests/test_site.js http://127.0.0.1:8788
