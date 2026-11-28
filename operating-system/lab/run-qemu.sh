#!/bin/sh
# Arranca la imagen USBTV OS en QEMU como pendrive USB (xHCI + usb-storage).
# Uso: run-qemu.sh <imagen> <log> [extra args...]
IMG=$1; LOG=$2; shift 2
exec qemu-system-x86_64 -machine q35 -accel tcg,thread=multi -cpu max -smp 4 -m 4096 \
 -device qemu-xhci,id=xhci -drive if=none,id=usbstick,format=raw,file=$IMG -device usb-storage,bus=xhci.0,drive=usbstick,bootindex=0 \
 -netdev user,id=n0,hostfwd=tcp:127.0.0.1:5555-:5555 -device virtio-net-pci,netdev=n0 \
 -vga std -display none -monitor unix:/tmp/qmon.sock,server,nowait \
 -chardev socket,id=ser0,path=/tmp/qser.sock,server=on,wait=off,logfile=$LOG -serial chardev:ser0 "$@"
