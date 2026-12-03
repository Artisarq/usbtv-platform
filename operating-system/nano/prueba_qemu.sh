#!/usr/bin/env bash
# Prueba automatica de USBTV OS Nano en QEMU: arranca el pendrive con la marca /usbtv/prueba, espera la interfaz,
# envia teclas (flecha abajo, OK, flecha abajo) por el teclado USB emulado y guarda consola y captura de pantalla.
# Uso: prueba_qemu.sh IMAGEN PERFIL SALIDA_DIR [args extra de qemu]
set -uo pipefail
IMG=$1; P=$2; OUT=$3; shift 3; mkdir -p "$OUT"
T=$OUT/prueba-$P${USBTV_BPS:+-$USBTV_BPS}.img; cp "$IMG" "$T"; echo 1 > "$OUT/.marca"; mcopy -o -i "$T@@1M" "$OUT/.marca" ::/usbtv/prueba
if [ "$P" = x86_64 ]; then mcopy -i "$T@@1M" ::/syslinux.cfg "$OUT/.sl"; sed -i 's/usbtv.perfil=x86_64/usbtv.perfil=x86_64 usbtv.prueba=1/' "$OUT/.sl"; mcopy -o -i "$T@@1M" "$OUT/.sl" ::/syslinux.cfg; rm "$OUT/.sl"; fi
MON=/tmp/usbtv-mon-$P.sock; LOG=$OUT/consola-$P${USBTV_BPS:+-$USBTV_BPS}.log; rm -f "$MON" "$LOG"
case $P in
  armv7)   Q="qemu-system-arm -M virt -cpu cortex-a7 -smp 2 -m 512 -bios /usr/lib/u-boot/qemu_arm/u-boot.bin" ;;
  aarch64) Q="qemu-system-aarch64 -M virt -cpu cortex-a53 -smp 2 -m 1024 -bios /usr/lib/u-boot/qemu_arm64/u-boot.bin" ;;
  x86_64)  Q="qemu-system-x86_64 -M q35 -m 512" ;;
esac
GPU="-device virtio-gpu-pci"; [ $P = x86_64 ] && GPU="-vga std"
INICIO=$(date +%s)
timeout 400 $Q -device qemu-xhci,id=xhci -drive if=none,id=s,file="$T",format=raw${USBTV_BPS:+,throttling.bps-read=$USBTV_BPS} -device usb-storage,bus=xhci.0,drive=s,bootindex=0 \
  -device usb-kbd,bus=xhci.0 $GPU -display none -monitor unix:$MON,server,nowait -serial file:$LOG -no-reboot "$@" >/dev/null 2>&1 &
QP=$!
for i in $(seq 1 300); do grep -aq "USBTV-NANO-UI pantalla" "$LOG" 2>/dev/null && break; sleep 1; done
echo "interfaz lista a los $(( $(date +%s) - INICIO )) s" | tee "$OUT/tiempos-$P.txt"
sleep 2; snd() { echo "sendkey $1" | nc -U -q1 $MON >/dev/null; sleep 2; }
echo "screendump $OUT/pantalla-$P-inicio.ppm" | nc -U -q1 $MON >/dev/null
snd down; snd ret; sleep 6; snd down
echo "screendump $OUT/pantalla-$P-menu.ppm" | nc -U -q1 $MON >/dev/null; sleep 1
wait $QP
for f in "$OUT"/pantalla-$P-*.ppm; do python3 -c "from PIL import Image; Image.open('$f').save('${f%.ppm}.png')" && rm "$f"; done
rm -f "$T" "$OUT/.marca"
grep -a "USBTV" "$LOG"
