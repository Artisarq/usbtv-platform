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
echo "RESUMEN fallos=$fails"; exit $fails
