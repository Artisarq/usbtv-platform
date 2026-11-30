#!/bin/bash
# Construye la imagen de pendrive de USBTV OS (x86_64) a partir de:
#   - binarios AOSP 12 del proyecto redroid (imagen OCI redroid/redroid:12.0.0_64only-latest, Apache-2.0)
#   - kernel Linux 6.8 de Ubuntu 24.04 (linux-image-6.8.0-151-generic) y sus modulos
#   - componentes USBTV: initramfs (init.stage0), launcher HOME, usbtv-fbmirror, servicios .rc
# Uso: build_image.sh ROOTFS_AOSP LAUNCHER_APK FBMIRROR OUT_DIR [VERSION]
set -euo pipefail
ROOTFS=$1; APK=$2; FBM=$3; OUT=$4; VER=${5:-0.4.0}
HERE=$(cd "$(dirname "$0")" && pwd)
KVER=6.8.0-151-generic
WORK=$OUT/work; rm -rf "$WORK"; mkdir -p "$WORK" "$OUT"
echo "== 1. copiar el sistema AOSP"
cp -a "$ROOTFS" "$WORK/system"
S=$WORK/system
echo "== 2. reducir: quitar apps que no sirven en un TV"
REMOVED=""
for p in system/product/app/Browser2 system/product/app/Calendar system/product/app/Camera2 system/product/app/DeskClock system/product/app/Gallery2 \
         system/product/app/Music system/product/app/PhotoTable system/product/app/QuickSearchBox system/product/priv-app/Contacts \
         system/app/BasicDreams system/app/EasterEgg system/app/LiveWallpapersPicker system/app/NfcNci \
         system/app/PrintRecommendationService system/app/BookmarkProvider system/app/CameraExtensionsProxy \
         system/priv-app/BuiltInPrintService system/priv-app/MusicFX system/priv-app/Traceur \
         system/priv-app/DynamicSystemInstallationService system/priv-app/ManagedProvisioning \
         system/system_ext/priv-app/Launcher3QuickStep system/system_ext/priv-app/WallpaperCropper; do
  if [ -e "$S/$p" ]; then REMOVED="$REMOVED $(basename $p)"; rm -rf "$S/$p"; fi
done
echo "quitadas:$REMOVED"
echo "== 3. agregar componentes USBTV"
mkdir -p "$S/system/app/USBTVLauncher"; cp "$APK" "$S/system/app/USBTVLauncher/USBTVLauncher.apk"
install -m 0755 "$FBM" "$S/system/bin/usbtv-fbmirror"
install -m 0755 "$HERE/usbtv-bootok.sh" "$S/system/bin/usbtv-bootok.sh"
install -m 0755 "$HERE/usbtv-devperm.sh" "$S/system/bin/usbtv-devperm.sh"
install -m 0644 "$HERE/usbtv.rc" "$S/system/etc/init/usbtv.rc"
mkdir -p "$S/ipc" "$S/usbtv"
# video: gralloc.redroid no tiene lock_ycbcr y no guarda el stride real de YV12; gralloc.usbtv lo envuelve
# (ver ../gralloc-shim/gralloc_usbtv.c y docs/diagnostico-video.md). El modulo original queda como gralloc.redroidreal.so.
G="$S/vendor/lib64/hw"
mv "$G/gralloc.redroid.so" "$G/gralloc.redroidreal.so"
EXTRA_CFLAGS='-DREAL_MODULE="/vendor/lib64/hw/gralloc.redroidreal.so"' bash "$HERE/../gralloc-shim/build.sh" "$S" "$G/gralloc.redroid.so"
chmod 0644 "$G/gralloc.redroid.so"
# redroid borra /dev/input (en contenedores no hay teclado real); en USBTV OS el control remoto/teclado es /dev/input
sed -i "/rm -rf \/dev\/input/d" "$S/vendor/etc/init/redroid.common.rc"; ! grep -q "rm -rf /dev/input" "$S/vendor/etc/init/redroid.common.rc"
# consola serie: root solo si el arranque lo pide (androidboot.usbtv_debug=1, entrada "depuracion" de syslinux)
cat >> "$S/system/etc/init/usbtv.rc" <<'RC'

service usbtv_rootconsole /system/bin/sh
    console
    disabled
    user root
    group root shell log readproc
    seclabel u:r:shell:s0

on property:ro.boot.usbtv_debug=1
    stop console
    start usbtv_rootconsole
RC
BUILD=$(date -u +%Y%m%dT%H%MZ)
cat >> "$S/system/build.prop" <<PROP

# USBTV OS
ro.usbtv.version=$VER
ro.usbtv.build=$BUILD
ro.usbtv.lists_base=https://usbtv.win/listas/
# sin barra de navegacion en pantalla (TV: se maneja con control remoto)
qemu.hw.mainkeys=1
PROP
echo "== 4. sistema comprimido (squashfs zstd)"
mksquashfs "$S" "$WORK/system.img" -comp zstd -Xcompression-level 15 -b 131072 -noappend -quiet -processors 4
ls -la "$WORK/system.img"
echo "== 5. initramfs"
I=$WORK/initramfs; mkdir -p $I/{bin,dev,proc,sys,etc,newroot,tmp}
cp /bin/busybox $I/bin/; for a in sh mount umount mkdir sleep cat echo insmod modprobe switch_root findfs ls ln grep head date sync udhcpc ip wc printf; do ln -sf busybox $I/bin/$a; done
install -m 0755 "$HERE/init.stage0" $I/init; install -m 0755 "$HERE/udhcpc.script" $I/bin/udhcpc.script
python3 "$HERE/stage_modules.py" $KVER "$HERE/modules.list" $I
grep -v '^#' "$HERE/modules.list" | tr ' ' '\n' | grep -v '^$' | grep -v binder_linux > $I/etc/usbtv-modules
(cd $I && find . | cpio -o -H newc 2>/dev/null | gzip -9) > "$OUT/initrd.img"
cp /boot/vmlinuz-$KVER "$OUT/vmlinuz"
echo "== 6. particion USBTV (ext4) con ranuras A/B"
P=$WORK/part; mkdir -p $P/boot $P/slots/a $P/slots/b $P/data
mv "$WORK/system.img" $P/slots/a/system.img
printf 'ACTIVE=a\nPREVIOUS=\n' > $P/boot/slot.env
echo "$(date -u +%FT%TZ) instalada $VER ($BUILD) en ranura a" > $P/boot/update.log
echo "$VER" > $P/slots/a/VERSION
CODE=$(echo $VER | awk -F. "{print \$1*10000+\$2*100+\$3}")
printf "{\"arquitectura\": \"x86_64\", \"perfil\": \"pc-x86_64-bios\", \"version\": \"%s\", \"version_code\": %s}\n" $VER $CODE > $P/boot/device.json
SZ=$(( $(du -sm $P | cut -f1) + 1600 ))
mke2fs -q -t ext4 -L USBTV -d $P -E root_owner=0:0 "$WORK/part.img" ${SZ}M
echo "== 7. imagen de pendrive"
CMD="console=tty0 console=ttyS0 loglevel=4 quiet panic=10 printk.devkmsg=on usbtv.label=USBTV androidboot.hardware=redroid androidboot.redroid_gpu_mode=guest androidboot.use_memfd=1 androidboot.use_redroid_c2=1 androidboot.use_dmabufheaps=1 androidboot.redroid_width=1280 androidboot.redroid_height=720 androidboot.redroid_dpi=160 video=1280x720"
(cd "$WORK" && bash "$HERE/mkusb.sh" "$OUT/usbtv-os-$VER-x86_64.img" part.img "$OUT/vmlinuz" "$OUT/initrd.img" "$CMD")
cp $P/slots/a/system.img "$OUT/system-$VER-x86_64.sqfs" 2>/dev/null || true
rm -rf "$WORK"
(cd "$OUT" && sha256sum usbtv-os-$VER-x86_64.img vmlinuz initrd.img system-$VER-x86_64.sqfs > SHA256SUMS)
echo "LISTO: $OUT/usbtv-os-$VER-x86_64.img"
