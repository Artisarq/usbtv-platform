#!/usr/bin/env bash
# Ejecuta todas las pruebas disponibles y guarda la salida en tests/results/.
# Tipos: [SIMULADA] unitarias/integracion en el PC, [EMULADA] QEMU modo usuario.
# Ninguna de estas pruebas es una prueba sobre un televisor real.
set -uo pipefail
cd "$(dirname "$0")/.."
R=tests/results; mkdir -p "$R"
LOG="$R/resultados-$(date -u +%Y%m%dT%H%M%SZ).txt"
fails=0
step() { echo; echo "===== $1 ====="; }
{
  echo "ReSmart USB $(cat VERSION) - pruebas $(date -u +%FT%TZ)"
  echo "host: $(uname -srm)  python: $(python3 --version 2>&1)  ffmpeg: $(ffmpeg -version 2>/dev/null | head -1 || echo no)"
  step "[COMPILACION] launcher (zig cc + musl, estatico)"; bash launcher/build.sh || fails=$((fails+1))
  step "[EMULADA] launcher en QEMU (armv6, armv7, mipsel, aarch64)"; bash tests/launcher/test_launcher_qemu.sh launcher/build "$(mktemp -d)" || fails=$((fails+1))
  step "[SIMULADA] motor IPTV"; python3 -m unittest -v tests/iptv/test_iptv.py 2>&1 || fails=$((fails+1))
  step "[SIMULADA] Channel Guardian con HLS real servido en 127.0.0.1"; python3 -m unittest -v tests/guardian/test_guardian.py 2>&1 || fails=$((fails+1))
  step "[SIMULADA] motor de compatibilidad"; python3 -m unittest -v tests/compat/test_compat.py 2>&1 || fails=$((fails+1))
  step "[SIMULADA] USB Creator"; python3 -m unittest -v tests/creator/test_creator.py 2>&1 || fails=$((fails+1))
  step "[SIMULADA] actualizaciones firmadas (Ed25519, anti-reversion)"; (cd tests/updater && python3 -m unittest -v test_updater.py) 2>&1 || fails=$((fails+1))
  step "[SIMULADA] instalador USBTV OS (proteccion de disco, confirmacion, verificacion)"; (cd tests/installer && python3 -m unittest -v test_installer.py) 2>&1 || fails=$((fails+1))
  step "[SIMULADA] asistente Preparar USB (macOS diskutil simulado, descompresion, eleccion y confirmacion)"; (cd tests/installer && python3 -m unittest -v test_preparar.py) 2>&1 || fails=$((fails+1))
  step "[SIMULADA] USBTV Installer con interfaz grafica (motor, firmas Ed25519, servidor local)"; (cd tests/installer && python3 -m unittest -v test_installer_gui.py) 2>&1 || fails=$((fails+1))
  step "[SIMULADA] aviso anonimo de pendrive preparado (sitio y pendrive simulados)"; (cd tests/installer && python3 -m unittest -v test_aviso_uso.py) 2>&1 || fails=$((fails+1))
  step "[SIMULADA] Hello World web en Chromium de escritorio"
  if command -v node >/dev/null; then (cd /tmp && NODE_PATH="$(npm root -g)" node "$OLDPWD/tests/html/test_tizen_hello.js") || fails=$((fails+1)); else echo "OMITIDA: falta node+playwright"; fi
  step "[SIMULADA] app ReSmart TV (Tizen y webOS) en Chromium de escritorio, reproductor HTML5"
  if command -v node >/dev/null && command -v ffmpeg >/dev/null; then
    T=$(mktemp -d); mkdir -p "$T/media"
    ffmpeg -hide_banner -loglevel error -f lavfi -i testsrc2=size=640x360:rate=25 -f lavfi -i sine=frequency=440 -t 30 -c:v libvpx -b:v 500k -c:a libopus "$T/media/ok.webm"
    printf '#EXTM3U\n#EXTINF:-1 group-title="Radios",Radio Remota\nhttp://127.0.0.1:1/radio.mp3\n' > "$T/media/lista_remota.m3u"
    python3 scripts/build_tv_apps.py --m3u tests/fixtures/ejemplo_cl.m3u --out "$T/apps"
    for t in tizen webos; do echo "-- $t"; (cd /tmp && NODE_PATH="$(npm root -g)" node "$OLDPWD/tests/html/test_resmart_tv.js" "$T/apps/$t/ReSmartTV" "$T/media" "$OLDPWD/tests/results/resmart-tv-$t") || fails=$((fails+1)); done
    step "[SIMULADA CON MOCKS] app ReSmart TV para Samsung Orsay (APIs del TV imitadas, no es el firmware real)"
    (cd /tmp && NODE_PATH="$(npm root -g)" node "$OLDPWD/tests/html/test_orsay_mock.js" "$T/apps/orsay/ReSmartTV") || fails=$((fails+1))
  else echo "OMITIDA: falta node o ffmpeg"; fi
  step "[COMPILACION] paquetes de release: carpeta Orsay y APK Android TV"; bash scripts/build_releases.sh || fails=$((fails+1))
  step "[ESTRUCTURAL] APK Android TV (no se ejecuta: sin emulador ni dispositivo)"; (cd /tmp && python3 "$OLDPWD/tests/android/test_apk.py" "$OLDPWD/releases/android-tv/ReSmartTV.apk") || fails=$((fails+1))
  step "RESUMEN"; echo "bloques con fallos: $fails"
} 2>&1 | tee "$LOG"
echo "registro: $LOG"
