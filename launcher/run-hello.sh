#!/bin/sh
# Elige el binario de resmart-hello segun la CPU y lo ejecuta desde el pendrive.
# No escribe fuera del directorio del pendrive (salvo el framebuffer, que se restaura al terminar).
D=$(cd "$(dirname "$0")" && pwd)
M=$(uname -m)
case "$M" in
  aarch64|arm64) B=resmart-hello-aarch64 ;;
  armv7*|armv8l) B=resmart-hello-armv7-hardfloat ;;
  arm*) B=resmart-hello-armv6-softfloat ;;
  mips*) B=resmart-hello-mipsel-mips32r2 ;;
  *) echo "CPU no soportada: $M" >&2; exit 1 ;;
esac
# armv7 con ABI softfloat: si el hardfloat no arranca, se intenta el softfloat
"$D/bin/$B" --log "$D/resmart_hello.log" "$@" || { [ "$B" = resmart-hello-armv7-hardfloat ] && "$D/bin/resmart-hello-armv6-softfloat" --log "$D/resmart_hello.log" "$@"; }
