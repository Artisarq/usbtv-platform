#!/usr/bin/env bash
# Construye el pendrive multiperfil de USBTV OS Nano.
# Uso: build_nano.sh OUT_DIR VERSION perfil=KERNEL:MODROOT:BUSYBOX:UI [perfil=...]
#  - una particion FAT32 (la leen U-Boot, SYSLINUX y casi todos los firmwares de TV)
#  - /boot.scr (U-Boot), /perfiles/<perfil>/{kernel.img,initrd.img,perfil.json}, /usbtv/{perfiles.json,manifest.json}
set -euo pipefail
OUT=$1; VER=$2; shift 2; HERE=$(cd "$(dirname "$0")" && pwd); OS=$HERE/../src/os
W=$OUT/work; rm -rf "$W"; mkdir -p "$W/fat/perfiles" "$W/fat/usbtv" "$OUT"
LISTA=""
for spec in "$@"; do
  P=${spec%%=*}; IFS=: read -r KERN MODROOT BB UI <<< "${spec#*=}"
  KVER=$(ls "$MODROOT/lib/modules" | head -1)
  R=$W/rootfs-$P; mkdir -p $R/{bin,sbin,etc,proc,sys,dev,tmp,usbtv}
  cp "$BB" $R/bin/busybox; chmod 755 $R/bin/busybox
  for a in sh mount umount mkdir sleep cat echo sed seq ls wc cut cp sync modprobe insmod poweroff reboot setsid cttyhack uname dd; do ln -sf busybox $R/bin/$a; done
  install -m 0755 "$UI" $R/bin/usbtv-nano-ui
  install -m 0755 "$HERE/rootfs/init" $R/init
  MODROOT=$MODROOT python3 "$OS/stage_modules.py" "$KVER" "$HERE/perfiles/$P.modules" $R
  grep -v '^#' "$HERE/perfiles/$P.modules" | tr ' ' '\n' | grep -v '^$' > $R/etc/usbtv-modules
  mkdir -p "$W/fat/perfiles/$P"
  (cd $R && find . | sort | cpio -o -H newc --owner=0:0 2>/dev/null | gzip -9n) > "$W/fat/perfiles/$P/initrd.img"
  cp "$KERN" "$W/fat/perfiles/$P/kernel.img"
  cp "$HERE/perfiles/$P.json" "$W/fat/perfiles/$P/perfil.json"
  LISTA="$LISTA $P"
done
[ -d "$W/fat/perfiles/x86_64" ] && cp "$HERE/boot/syslinux.cfg" "$W/fat/syslinux.cfg"
mkimage -A arm -T script -C none -n "USBTV Boot $VER" -d "$HERE/boot/boot.cmd" "$W/fat/boot.scr" >/dev/null
python3 - "$W/fat" "$VER" $LISTA <<'PY'
import hashlib, json, os, sys, datetime
fat, ver, perfiles = sys.argv[1], sys.argv[2], sys.argv[3:]
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
arch = []
for d, _, fs in os.walk(fat):
    for f in sorted(fs):
        p = os.path.join(d, f); rel = os.path.relpath(p, fat)
        if rel.startswith("usbtv/"): continue
        arch.append({"ruta": rel, "bytes": os.path.getsize(p), "sha256": sha(p)})
json.dump({"formato": 1, "perfiles": [json.load(open(f"{fat}/perfiles/{p}/perfil.json")) for p in perfiles]},
          open(f"{fat}/usbtv/perfiles.json", "w"), ensure_ascii=False, indent=1)
json.dump({"producto": "USBTV OS Nano", "version": ver, "generado": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "archivos": sorted(arch, key=lambda a: a["ruta"])}, open(f"{fat}/usbtv/manifest.json", "w"), ensure_ascii=False, indent=1)
PY
# imagen: MBR + FAT32 desde 1 MiB, tamano justo + 32 MiB libres para registros
SZ=$(( $(du -sm "$W/fat" | cut -f1) + 40 ))
IMG=$OUT/usbtv-os-nano-$VER.img; rm -f "$IMG"; truncate -s ${SZ}M "$IMG"
echo 'label: dos
start=2048, type=c, bootable' | sfdisk -q "$IMG"
mformat -i "$IMG@@1M" -F -v USBTV ::
mcopy -s -i "$IMG@@1M" "$W/fat/"* ::
if [ -f "$W/fat/syslinux.cfg" ]; then   # arranque BIOS: codigo MBR + SYSLINUX en la misma particion FAT
  syslinux --install --offset 1048576 "$IMG"; dd if=/usr/lib/syslinux/mbr/mbr.bin of="$IMG" bs=440 count=1 conv=notrunc status=none
fi
(cd "$W/fat" && find . -type f | sort | xargs sha256sum) > "$OUT/contenido.sha256"
cp "$W/fat/usbtv/manifest.json" "$OUT/manifest.json"
(cd "$OUT" && sha256sum "$(basename "$IMG")" > "$(basename "$IMG").sha256")
echo "LISTO: $IMG ($(du -h "$IMG" | cut -f1)) perfiles:$LISTA"
