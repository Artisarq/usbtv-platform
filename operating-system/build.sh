#!/usr/bin/env bash
# Construye USBTV OS x86_64 de punta a punta en Ubuntu 24.04 (root, sin KVM necesario).
#  1. paquetes: apt install qemu-system-x86 qemu-utils syslinux syslinux-common mtools dosfstools e2fsprogs
#               busybox-static linux-image-6.8.0-151-generic linux-modules-extra-6.8.0-151-generic musl-tools squashfs-tools fdisk openjdk
#  2. descarga y verifica (SHA-256 de cada capa) los binarios AOSP 12 de redroid desde Docker Hub
#  3. compila usbtv-fbmirror (musl estatico) y el launcher (APK sin SDK de Google)
#  4. arma la imagen de pendrive con build_image.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/.." && pwd)
WORK=${WORK:-$HERE/work}; OUT=${OUT:-$HERE/out}; VER=$(cat "$REPO/VERSION")
PUB=${USBTV_PUBKEY:?defina USBTV_PUBKEY (clave publica Ed25519 en base64 que valida index.json)}
mkdir -p "$WORK"
[ -f "$WORK/redroid/manifest.json" ] || python3 "$HERE/lab/regpull.py" redroid/redroid 12.0.0_64only-latest amd64 "$WORK/redroid"
if [ ! -d "$WORK/rootfs" ]; then mkdir -p "$WORK/rootfs"; for l in "$WORK"/redroid/blobs/*; do tar --numeric-owner --xattrs -xzf "$l" -C "$WORK/rootfs"; done; fi
mkdir -p /tmp/usbtv-kinc && cp -r /usr/include/linux /usr/include/asm-generic /usr/include/x86_64-linux-gnu/asm /tmp/usbtv-kinc/
musl-gcc -O2 -static -I/tmp/usbtv-kinc -o "$WORK/usbtv-fbmirror" "$HERE/src/fbmirror/fbmirror.c"
python3 "$HERE/src/launcher/build_launcher.py" --repo "$REPO" --tools "$REPO/build/apktools" \
  --keystore "${RESMART_KEYSTORE:-$WORK/launcher.jks}" --pubkey "$PUB" --out "$WORK/USBTVLauncher.apk"
bash "$HERE/src/os/build_image.sh" "$WORK/rootfs" "$WORK/USBTVLauncher.apk" "$WORK/usbtv-fbmirror" "$OUT" "$VER"
