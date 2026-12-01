#!/usr/bin/env bash
# Compila usbtv-nano-ui estatico (musl) para las arquitecturas de televisores investigadas. Uso: build.sh SALIDA_DIR
set -euo pipefail
OUT=${1:?salida}; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"
if command -v zig >/dev/null; then ZIG=zig; else ZIG="python3 -m ziglang"; fi
for t in arm-linux-musleabihf:armv7 aarch64-linux-musl:aarch64 mipsel-linux-musl:mipsel x86_64-linux-musl:x86_64; do
  tgt=${t%%:*}; arq=${t##*:}; extra=""
  [ "$arq" = armv7 ] && extra="-mcpu=cortex_a9"     # nucleo comun en SoC de TV 2011-2015 (MStar, MediaTek, Novatek)
  [ "$arq" = mipsel ] && extra="-mcpu=mips32r2 -msoft-float"
  $ZIG cc -target $tgt $extra -static -Os -Wall -Wno-unused-result -o "$OUT/usbtv-nano-ui-$arq" "$HERE/usbtv_nano_ui.c"
  file "$OUT/usbtv-nano-ui-$arq"
done
