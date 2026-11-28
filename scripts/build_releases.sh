#!/usr/bin/env bash
# Genera los paquetes listos para el pendrive en releases/ (sin canales empaquetados: la app descarga la lista
# configurada en config.json al iniciar):
#   releases/samsung-orsay/ReSmartTV/   carpeta Orsay (Samsung 2012-2014)
#   releases/android-tv/ReSmartTV.apk   APK firmado v1 (Android TV / Google TV)
# Firma del APK: usa RESMART_KEYSTORE (por defecto ${RESMART_KEYSTORE_DEFAULT:?defina RESMART_KEYSTORE}, FUERA del ZIP) y la
# clave de RESMART_STOREPASS o del archivo .pass junto al keystore. Si no existe, se crea uno nuevo.
set -euo pipefail
cd "$(dirname "$0")/.."
B=$(mktemp -d)
python3 scripts/build_tv_apps.py --target orsay --out "$B" >/dev/null
python3 scripts/build_tv_apps.py --target webos --out "$B" >/dev/null
rm -rf releases/samsung-orsay && mkdir -p releases/samsung-orsay && cp -r "$B/orsay/ReSmartTV" releases/samsung-orsay/
KS=${RESMART_KEYSTORE:?defina RESMART_KEYSTORE con la ruta del keystore (nunca dentro del repositorio)}
[ -f "$KS" ] || { echo "no existe el keystore $KS: no se crea uno nuevo para no cambiar la firma del APK" >&2; exit 2; }
if [ -z "${RESMART_STOREPASS:-}" ]; then
  [ -f "$KS.pass" ] || { echo "falta RESMART_STOREPASS o $KS.pass" >&2; exit 2; }
  RESMART_STOREPASS=$(cat "$KS.pass"); export RESMART_STOREPASS
fi
python3 platform-adapters/android-tv/build_apk.py --app "$B/webos/ReSmartTV" --tools "${RESMART_TOOLS:-build/apktools}" \
  --keystore "$KS" --out releases/android-tv/ReSmartTV.apk
( cd releases && find samsung-orsay android-tv -type f | sort | xargs sha256sum > SHA256SUMS-paquetes.txt )
rm -rf "$B"
echo "listo: releases/samsung-orsay/ReSmartTV, releases/android-tv/ReSmartTV.apk"
