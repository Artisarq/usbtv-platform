#!/usr/bin/env bash
# [SIMULADA] Prueba la API (Pages Functions) con D1 local de wrangler: migraciones, sync desde el repo y endpoints.
set -euo pipefail
cd "$(dirname "$0")/.."
W="$PWD/infrastructure/node_modules/.bin/wrangler"; [ -x "$W" ] || (cd infrastructure && npm ci --silent)
T=$(mktemp -d); trap 'kill $SRV 2>/dev/null; rm -rf "$T"' EXIT
python3 infrastructure/d1/sync.py --out "$T/seed.sql"
cd website; mkdir -p usbtv; [ -f usbtv/index.html ] || echo '<!doctype html><title>USBTV</title>' > usbtv/index.html
P="$T/state"
"$W" d1 migrations apply usbtv --local --persist-to "$P" >/dev/null
"$W" d1 execute usbtv --local --persist-to "$P" --file "$T/seed.sql" >/dev/null
"$W" pages dev usbtv --port 8799 --persist-to "$P" > "$T/dev.log" 2>&1 & SRV=$!
for i in $(seq 1 60); do curl -s -o /dev/null http://127.0.0.1:8799/ && break; sleep 1; done
B=http://127.0.0.1:8799/api; fails=0
chk() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fails=$((fails+1)); fi; }
E=$(curl -s $B/estado)
chk "estado: modelos desde D1 = repo" '[ "$(echo "$E" | python3 -c "import json,sys;print(json.load(sys.stdin)[\"modelos\"])")" -gt 0 ]'
chk "modelos: filtro fabricante+anio" 'curl -s "$B/modelos?fabricante=Samsung&anio=2013" | grep -q samsung-un28f4000-piloto'
chk "modelos: nivel invalido -> 400" '[ "$(curl -s -o /dev/null -w %{http_code} "$B/modelos?nivel=x")" = 400 ]'
chk "reporte valido -> 201" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST -H "content-type: application/json" -d "{\"fabricante\":\"LG\",\"modelo\":\"42LN5400\",\"anio\":2013}" $B/reportes)" = 201 ]'
chk "reporte sin modelo -> 400" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST -H "content-type: application/json" -d "{\"fabricante\":\"LG\"}" $B/reportes)" = 400 ]'
chk "reporte con HTML -> 400" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST -H "content-type: application/json" -d "{\"fabricante\":\"<b>\",\"modelo\":\"x\"}" $B/reportes)" = 400 ]'
chk "reporte no JSON -> 415" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST -d "a=b" $B/reportes)" = 415 ]'
for i in 1 2 3 4; do curl -s -o /dev/null -X POST -H "content-type: application/json" -d '{"fabricante":"LG","modelo":"x"}' $B/reportes; done
chk "limite diario por origen -> 429" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST -H "content-type: application/json" -d "{\"fabricante\":\"LG\",\"modelo\":\"y\"}" $B/reportes)" = 429 ]'
chk "reportes no se vuelven compatibilidad" '[ "$(curl -s $B/estado | python3 -c "import json,sys;print(json.load(sys.stdin)[\"niveles\"].get(\"fisica_verificada\",0))")" = 0 ]'
chk "ruta desconocida -> 404" '[ "$(curl -s -o /dev/null -w %{http_code} $B/nada)" = 404 ]'
# --- avisos anonimos: pendrive preparado y arranque reportado
J='-H content-type:application/json'
ID=0123456789abcdef0123456789abcdef; TK=$(printf 'f%.0s' $(seq 1 64))
chk "aviso preparado sin consentimiento -> 400" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST $J -d "{\"id\":\"$ID\",\"token\":\"$TK\"}" $B/avisos/preparado)" = 400 ]'
chk "aviso preparado -> 201" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST $J -d "{\"id\":\"$ID\",\"token\":\"$TK\",\"consentimiento\":true,\"modelo\":\"samsung-un28f4000-piloto\",\"so\":\"macos\",\"origen\":\"installer_gui\"}" $B/avisos/preparado)" = 201 ]'
chk "aviso preparado repetido -> 200 (no duplica)" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST $J -d "{\"id\":\"$ID\",\"token\":\"$TK\",\"consentimiento\":true,\"modelo\":\"x\"}" $B/avisos/preparado)" = 200 ]'
chk "arranque con token falso -> 404" '[ "$(curl -s -o /dev/null -w %{http_code} -X POST $J -d "{\"id\":\"$ID\",\"token\":\"$(printf 'e%.0s' $(seq 1 64))\",\"arquitectura\":\"arm\"}" $B/avisos/arranque)" = 404 ]'
chk "arranque en QEMU -> se registra como emulacion" 'curl -s -X POST $J -d "{\"id\":\"$ID\",\"token\":\"$TK\",\"arquitectura\":\"x86_64\",\"senales\":{\"dmi_vendor\":\"QEMU\"}}" $B/avisos/arranque | grep -q "\"cuenta_como_tv\":false"'
C=$(curl -s $B/contadores)
chk "contadores: 1 USB preparado" '[ "$(echo "$C" | python3 -c "import json,sys;print(json.load(sys.stdin)[\"usb_preparados\"])")" = 1 ]'
chk "contadores: la emulacion no cuenta como TV" '[ "$(echo "$C" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d[\"tv_recuperados\"], d[\"arranques_descartados\"][\"emulacion\"])")" = "0 1" ]'
ID2=fedcba9876543210fedcba9876543210
curl -s -o /dev/null -X POST $J -d "{\"id\":\"$ID2\",\"token\":\"$TK\",\"consentimiento\":true,\"modelo\":\"samsung-un28f4000-piloto\",\"so\":\"windows\"}" $B/avisos/preparado
chk "arranque ARM sin emulacion -> cuenta como TV" 'curl -s -X POST $J -d "{\"id\":\"$ID2\",\"token\":\"$TK\",\"arquitectura\":\"armeabi-v7a\",\"senales\":{\"hardware\":\"mt5398\"}}" $B/avisos/arranque | grep -q "\"cuenta_como_tv\":true"'
chk "contadores: 1 TV recuperado" '[ "$(curl -s $B/contadores | python3 -c "import json,sys;print(json.load(sys.stdin)[\"tv_recuperados\"])")" = 1 ]'
chk "no se guarda la IP en claro" '! "$W" d1 execute usbtv --local --persist-to "$P" --json --command "SELECT * FROM usb_preparados, avisos_limite" 2>/dev/null | grep -q "127.0.0.1"'
echo "RESUMEN fallos=$fails"; exit $fails
