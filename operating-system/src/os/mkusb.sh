#!/bin/bash
# Ensambla la imagen de pendrive USBTV OS (MBR: p1 FAT32 arranque syslinux, p2 ext4 "USBTV" con ranuras A/B y datos)
set -e
OUT=$1; PART=$2; KERNEL=$3; INITRD=$4; CMDLINE=$5
FATMB=64; FATSECT=$((FATMB*2048)); START=2048
P2SECT=$(( $(stat -c %s $PART) / 512 ))
rm -f fat.img; mkfs.vfat -n USBTV_BOOT -C fat.img $((FATMB*1024)) >/dev/null
cat > syslinux.cfg <<CFG
DEFAULT usbtv
PROMPT 1
TIMEOUT 30
SAY USBTV OS - arrancando desde USB en 3 s. Opciones: usbtv (normal), recuperacion, depuracion (laboratorio)
LABEL usbtv
  KERNEL /vmlinuz
  INITRD /initrd.img
  APPEND $CMDLINE
LABEL depuracion
  KERNEL /vmlinuz
  INITRD /initrd.img
  APPEND $CMDLINE androidboot.usbtv_debug=1
LABEL recuperacion
  KERNEL /vmlinuz
  INITRD /initrd.img
  APPEND $CMDLINE usbtv.shell=1
CFG
mcopy -i fat.img $KERNEL ::/vmlinuz; mcopy -i fat.img $INITRD ::/initrd.img; mcopy -i fat.img syslinux.cfg ::/syslinux.cfg
syslinux --install fat.img
TOTAL=$((START+FATSECT+P2SECT))
rm -f $OUT; truncate -s $((TOTAL*512)) $OUT
printf "label: dos\n%d,%d,c,*\n%d,%d,83\n" $START $FATSECT $((START+FATSECT)) $P2SECT | sfdisk -q $OUT
dd if=/usr/lib/syslinux/mbr/mbr.bin of=$OUT conv=notrunc bs=440 count=1 status=none
dd if=fat.img of=$OUT bs=512 seek=$START conv=notrunc,sparse status=none
dd if=$PART of=$OUT bs=4M seek=$(( (START+FATSECT)*512 )) oflag=seek_bytes conv=notrunc,sparse status=none
sfdisk -l $OUT
