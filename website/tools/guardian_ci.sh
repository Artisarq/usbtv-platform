#!/usr/bin/env bash
# Ejecucion automatica del Channel Guardian (GitHub Actions o cualquier PC con Linux).
#  1. candidatos = solo canales de data_src/autorizaciones.json (autorizacion documentada)
#  2. Guardian: DNS, HTTP, analisis HLS y decodificacion real con ffmpeg
#  3. listas publicables = funcional Y autorizado; index.json formato 2 con SHA-256 y firma Ed25519
# Variables: USBTV_LISTAS_CLAVE (clave privada Ed25519, PEM o base64). Sin ella las listas quedan sin firma
# y las apps conservan su ultima lista valida.
set -euo pipefail
SITE=$(cd "$(dirname "$0")/.." && pwd); REPO=${RESMART_REPO:-$SITE/..}
OUT=${GUARDIAN_OUT:-$SITE/guardian-out}; mkdir -p "$OUT"
python3 "$SITE/tools/autorizaciones_a_m3u.py" "$SITE/data_src/autorizaciones.json" "$OUT/candidatos.m3u"
INF=""
if grep -q '^http' "$OUT/candidatos.m3u"; then
  python3 "$REPO/channel-guardian/guardian.py" run --m3u "$OUT/candidatos.m3u" --out "$OUT" --decode-seconds 6 --workers 2
  INF=$(ls -t "$OUT"/informe-*.json | head -1)
else
  echo "No hay canales con autorizacion documentada: las listas quedan vacias (resultado real, no un error)."
fi
python3 "$SITE/tools/guardian_to_listas.py" --autorizaciones "$SITE/data_src/autorizaciones.json" ${INF:+--informe "$INF"} --out "$SITE/usbtv/listas"
