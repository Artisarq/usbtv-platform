#!/usr/bin/env bash
# Construye y prueba todo el sitio en local.  bash run_tests.sh [raiz del monorepo]
set -euo pipefail
cd "$(dirname "$0")"
RS="${1:-..}"
python3 build.py --resmart "$RS" --out usbtv ${USBTV_FEATURES:+--features "$USBTV_FEATURES"} ${USBTV_CANALES:+--canales "$USBTV_CANALES"}
python3 tools/verify_site.py usbtv
python3 -m unittest tests/test_tools.py -v
python3 tools/matriz_md.py usbtv/data/compatibility.json > docs/MATRIZ-COMPATIBILIDAD.md
python3 tests/serve.py usbtv 8788 app.usbtv.win & SRV=$!
python3 tests/serve.py usbtv 8789 & SRV2=$!
trap 'kill $SRV $SRV2' EXIT
sleep 1
node tests/test_site.js http://127.0.0.1:8788
( cd tests/portal && [ -d node_modules ] || npm ci --silent --no-audit --no-fund ) && node tests/portal/test_portal.js --base http://127.0.0.1:8789 --motores "${USBTV_MOTORES:-chromium}"
