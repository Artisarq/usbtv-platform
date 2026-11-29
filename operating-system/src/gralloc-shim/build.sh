#!/usr/bin/env bash
# Compila gralloc.usbtv.so (x86_64, bionic) sin NDK: zig cc + libdl.so del propio sistema Android.
# Uso: build.sh <rootfs-android> <salida.so>
set -euo pipefail
RF=${1:?rootfs}; OUT=${2:?salida}
if command -v zig >/dev/null; then ZIG=zig; else ZIG="python3 -m ziglang"; fi
$ZIG cc ${EXTRA_CFLAGS:-} -target x86_64-linux-gnu -shared -fPIC -O2 -nostdlib -fno-builtin -fno-stack-protector -fvisibility=hidden \
  -Wl,-soname,gralloc.usbtv.so -Wl,-z,now -Wl,--hash-style=gnu \
  "$(dirname "$0")/gralloc_usbtv.c" "$RF/system/lib64/bootstrap/libdl.so" -o "$OUT"
