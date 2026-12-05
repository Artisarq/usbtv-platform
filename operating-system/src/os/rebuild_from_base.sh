#!/bin/bash
# Compilacion derivada de USBTV OS: parte de una imagen USBTV OS ya publicada y verificada (la "base"),
# reemplaza el launcher, aplica la configuracion de sistema y los servicios del repositorio, agrega el
# contenido de laboratorio y vuelve a ensamblar la imagen de pendrive.
# Se usa porque compilar AOSP desde el codigo fuente no es posible en este laboratorio (ver operating-system/README.md).
# El kernel, el initramfs y los binarios Android se conservan de la base; el initramfs se compara con el del repositorio.
#
# Uso: rebuild_from_base.sh BASE.img BASE_SHA256 LAUNCHER.apk MEDIA_DIR OUT_DIR RELEASE CHANNEL
#   RELEASE: p. ej. 1.0.0-alpha.1 (la version del sistema es la parte antes del guion: 1.0.0)
#   USBTV_NAME (opcional): nombre publico; por defecto "USBTV X.Y <Canal> — Edición de laboratorio"
#   CHANNEL: alpha | beta | stable
# Requisitos (Ubuntu 24.04, root): e2fsprogs squashfs-tools mtools dosfstools syslinux syslinux-common fdisk zstd cpio python3
set -euo pipefail
BASE=$1; BASE_SHA=$2; APK=$3; MEDIA=$4; OUT=$5; REL=$6; CH=${7:-alpha}
HERE=$(cd "$(dirname "$0")" && pwd)
VER=${REL%%-*}
ARCH=x86_64
IMG=usbtv-os-$REL-$ARCH.img
W=$OUT/work; rm -rf "$W"; mkdir -p "$W" "$OUT"
log() { echo "== $*"; }

log "1. verificar la base"
GOT=$(sha256sum "$BASE" | cut -d' ' -f1)
[ "$GOT" = "$BASE_SHA" ] || { echo "SHA-256 de la base distinto: $GOT != $BASE_SHA"; exit 1; }
read P1S P1N P2S P2N < <(sfdisk --json "$BASE" | python3 -c 'import json,sys; p=json.load(sys.stdin)["partitiontable"]["partitions"]; print(p[0]["start"],p[0]["size"],p[1]["start"],p[1]["size"])')
dd if="$BASE" of="$W/fat.img" bs=512 skip=$P1S count=$P1N status=none
dd if="$BASE" of="$W/p2.img" bs=512 skip=$P2S count=$P2N status=none

log "2. kernel, initramfs y linea de arranque de la base"
mcopy -o -i "$W/fat.img" ::/vmlinuz "$W/vmlinuz"; mcopy -o -i "$W/fat.img" ::/initrd.img "$W/initrd.img"; mcopy -o -i "$W/fat.img" ::/syslinux.cfg "$W/syslinux.base.cfg"
CMD=$(awk '/^LABEL usbtv$/{f=1} f&&/APPEND/{sub(/^ *APPEND /,""); print; exit}' "$W/syslinux.base.cfg")
[ -n "$CMD" ] || { echo "no encuentro la linea APPEND de la base"; exit 1; }
mkdir -p "$W/ird"; (cd "$W/ird" && zcat ../initrd.img | cpio -idm 2>/dev/null)
if cmp -s "$W/ird/init" "$HERE/init.stage0"; then echo "initramfs: init igual a src/os/init.stage0"
else
  # El init del repositorio cambio (p. ej. aviso de arranque). No se reempaqueta el initramfs de la base (al extraerlo
  # sin root se pierden nodos de /dev): se le agrega un segundo archivo cpio solo con /init. Linux desempaqueta los
  # cpio concatenados en orden y el /init del segundo reemplaza al de la base. Kernel y modulos quedan intactos.
  echo "initramfs: init de la base distinto de src/os/init.stage0: se agrega una capa cpio con el init del repositorio"
  mkdir -p "$W/ird2"; install -m 0755 "$HERE/init.stage0" "$W/ird2/init"
  (cd "$W/ird2" && echo init | cpio -o -H newc -R 0:0 --quiet | gzip -9n) > "$W/init-capa.cpio.gz"
  cat "$W/init-capa.cpio.gz" >> "$W/initrd.img"
  # cpio -i se detiene en el primer TRAILER; el kernel sigue con los siguientes. Se verifica igual que el kernel:
  # recorriendo todos los cpio concatenados y quedandose con la ultima entrada "init".
  zcat "$W/initrd.img" | python3 "$HERE/initrd_ultimo.py" init > "$W/init-efectivo"
  cmp -s "$W/init-efectivo" "$HERE/init.stage0" || { echo "ERROR: la capa del init no reemplazo al de la base"; exit 1; }
  echo "initramfs: init reemplazado y verificado (sha256 $(sha256sum "$HERE/init.stage0" | cut -c1-16)…)"
fi

log "3. contenido de la particion USBTV de la base"
mkdir -p "$W/part"; debugfs -R "rdump / $W/part" "$W/p2.img" 2>/dev/null
rm -rf "$W/part/lost+found"
[ -f "$W/part/slots/a/system.img" ] || { echo "la base no tiene slots/a/system.img"; exit 1; }
unsquashfs -d "$W/sys" -q "$W/part/slots/a/system.img" >/dev/null
S=$W/sys/system

log "4. aplicar launcher, servicios y configuracion del repositorio"
install -m 0644 "$APK" "$S/app/USBTVLauncher/USBTVLauncher.apk"
install -m 0755 "$HERE/usbtv-bootok.sh" "$S/bin/usbtv-bootok.sh"
install -m 0755 "$HERE/usbtv-devperm.sh" "$S/bin/usbtv-devperm.sh"
# Congelador de apps de Android desactivado desde el arranque. Android 12 lo enciende por defecto antes de que
# usbtv-bootok.sh pueda apagarlo; al apagarlo despues, las apps ya congeladas no se descongelan, y el kernel 6.8
# responde a sus llamadas con BR_TRANSACTION_PENDING_FROZEN, que el libbinder de Android 12 no conoce
# ("BAD COMMAND 29204"): system_server se cae ("RuntimeException: Unknown error") y Android se reinicia.
# Si el atributo FreezerState apunta a un archivo inexistente, CachedAppOptimizer.isFreezerSupported() da false
# y el congelador (cgroup y binder) no se usa nunca. Los perfiles Frozen/Unfrozen siguen siendo validos.
python3 - "$S/etc/task_profiles.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p, encoding="utf-8"))
n = 0
for a in d["Attributes"]:
    if a["Name"] == "FreezerState":
        a["File"] = "cgroup.freeze.usbtv-desactivado"; n += 1
assert n == 1, "task_profiles.json sin atributo FreezerState"
json.dump(d, open(p, "w", encoding="utf-8"), indent=2); open(p, "a").write("\n")
PY
# usbtv.rc del repositorio + consola root de depuracion que build_image.sh agrega al compilar desde cero
cp "$HERE/usbtv.rc" "$S/etc/init/usbtv.rc"
cat >> "$S/etc/init/usbtv.rc" <<'RC'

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
chmod 0644 "$S/etc/init/usbtv.rc"
# permiso de lectura de almacenamiento para el explorador del launcher (app del sistema)
mkdir -p "$S/etc/default-permissions"
cat > "$S/etc/default-permissions/usbtv-launcher.xml" <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<exceptions>
    <exception package="win.usbtv.launcher">
        <permission name="android.permission.READ_EXTERNAL_STORAGE" fixed="false"/>
    </exception>
</exceptions>
XML
BUILD=$(date -u +%Y%m%dT%H%MZ)
python3 - "$S/build.prop" "$VER" "$BUILD" "$CH" "$REL" <<'PY'
import sys
p, ver, build, ch, rel = sys.argv[1:]
lines = [l for l in open(p, encoding="utf-8").read().split("\n") if not l.startswith(("ro.usbtv.", "ro.product.locale=", "persist.sys.timezone=", "persist.sys.locale=", "persist.device_config.activity_manager_native_boot.use_freezer=", "ro.hw_timeout_multiplier="))]
while lines and lines[-1] == "": lines.pop()
import os
mm = ".".join(ver.split(".")[:2])
name = os.environ.get("USBTV_NAME") or "USBTV %s %s — Edición de laboratorio" % (mm, ch.capitalize())
lines += ["ro.usbtv.name=" + name, "ro.usbtv.version=" + ver, "ro.usbtv.release=" + rel, "ro.usbtv.build=" + build, "ro.usbtv.channel=" + ch,
          "ro.usbtv.lists_base=https://usbtv.win/listas/",
          "# idioma y zona horaria por defecto (se cambian en Configuracion)",
          "ro.product.locale=es-CL", "persist.sys.timezone=America/Santiago",
          "# congelador de apps en cache desactivado: en las pruebas de 1.0 Alpha un Binder a una app en segundo plano",
          "# devolvio 'Unknown error' en setProcessState y reinicio system_server (T14/T15, run 5 del 3-12-2026)",
          "persist.device_config.activity_manager_native_boot.use_freezer=false",
          "# hardware lento (TV antiguos, emulacion sin aceleracion): plazos de ANR x5. Con los plazos normales SystemUI",
          "# no alcanzaba a iniciar su servicio en 20 s, Android lo cerraba y el launcher perdia el foco (ANR en cascada)",
          "ro.hw_timeout_multiplier=5", ""]
open(p, "w", encoding="utf-8").write("\n".join(lines))
PY
grep '^ro.usbtv\|^ro.product.locale\|^persist.sys.timezone' "$S/build.prop"

log "5. sistema comprimido (squashfs zstd, mismas opciones que build_image.sh)"
mksquashfs "$W/sys" "$W/part/slots/a/system.img" -comp zstd -Xcompression-level 15 -b 131072 -noappend -quiet -processors "$(nproc)"
echo "$VER" > "$W/part/slots/a/VERSION"
CODE=$(echo $VER | awk -F. '{print $1*10000+$2*100+$3}')
printf '{"arquitectura": "%s", "version": "%s", "release": "%s", "canal": "%s", "version_code": %s, "build": "%s"}\n' $ARCH $VER $REL $CH $CODE $BUILD > "$W/part/boot/device.json"
echo "$(date -u +%FT%TZ) instalada $REL ($BUILD) en ranura a" >> "$W/part/boot/update.log"
rm -f "$W/part/boot/tries_a" "$W/part/boot/tries_b" "$W/part/boot/boot.log"

log "6. contenido de laboratorio en el pendrive (/usbtv/media)"
rm -rf "$W/part/media"; cp -r "$MEDIA" "$W/part/media"; chmod -R a+rX "$W/part/media"

log "7. particion USBTV (ext4) e imagen de pendrive"
SZ=$(( $(du -sm "$W/part" | cut -f1) + 1600 ))
mke2fs -q -t ext4 -L USBTV -d "$W/part" -E root_owner=0:0 "$W/part.img" ${SZ}M
(cd "$W" && bash "$HERE/mkusb.sh" "$OUT/$IMG" part.img "$W/vmlinuz" "$W/initrd.img" "$CMD")
cp "$W/part/slots/a/system.img" "$OUT/system-$REL-$ARCH.sqfs"
cp "$APK" "$OUT/USBTVLauncher-$REL.apk"
rm -rf "$W"
log "8. compresion y SHA-256"
zstd -q -f -T0 -12 "$OUT/$IMG" -o "$OUT/$IMG.zst"
(cd "$OUT" && sha256sum "$IMG" "$IMG.zst" "system-$REL-$ARCH.sqfs" "USBTVLauncher-$REL.apk" > SHA256SUMS && cat SHA256SUMS)
echo "BUILD=$BUILD" > "$OUT/build.env"
echo "LISTO: $OUT/$IMG"
