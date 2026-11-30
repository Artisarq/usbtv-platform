#!/bin/sh
# USBTV - Preparar USB (Linux). Uso: sh preparar-usbtv.sh
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null 2>&1 || { echo "Hace falta python3 (sudo apt install python3)"; exit 1; }
command -v lsblk >/dev/null 2>&1 || { echo "Hace falta lsblk (paquete util-linux)"; exit 1; }
if [ "$(id -u)" -ne 0 ]; then exec sudo python3 preparar_usb.py "$@"; fi
exec python3 preparar_usb.py "$@"
