#!/usr/bin/env bash
# Compila resmart-hello estatico para varias arquitecturas usando zig cc (musl).
# musl se eligio porque glibc moderno exige kernel >= 3.2 y muchos TV 2008-2015 usan kernels 2.6.x.
# Requisito: python3 -m pip install ziglang  (o un 'zig' en el PATH).
set -euo pipefail
cd "$(dirname "$0")"
ZIG="${ZIG:-}"
if [ -z "$ZIG" ]; then
  if command -v zig >/dev/null; then ZIG="zig"; else ZIG="python3 -m ziglang"; fi
fi
OUT=build
mkdir -p "$OUT"
SRC="src/hello.c src/render.c"
CFLAGS="-Os -static -Wall -Wextra -Werror -std=c99 -D_DEFAULT_SOURCE -fno-pie -no-pie"
#        nombre             target zig                 cpu
TARGETS=(
  "armv6-softfloat         arm-linux-musleabi        arm1176jzf_s"
  "armv7-hardfloat         arm-linux-musleabihf      cortex_a9"
  "mipsel-mips32r2         mipsel-linux-musleabi     mips32r2"
  "aarch64                 aarch64-linux-musl        generic"
  "x86_64                  x86_64-linux-musl         x86_64"
)
for t in "${TARGETS[@]}"; do
  set -- $t
  name=$1; target=$2; cpu=$3
  echo ">> $name ($target, cpu=$cpu)"
  $ZIG cc -target "$target" -mcpu="$cpu" $CFLAGS $SRC -o "$OUT/resmart-hello-$name"
  $ZIG objcopy --strip-all "$OUT/resmart-hello-$name" 2>/dev/null || true
done
( cd "$OUT" && sha256sum resmart-hello-* > SHA256SUMS )
ls -l "$OUT"
