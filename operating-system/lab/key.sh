#!/bin/sh
# Envia teclas a la maquina QEMU por el teclado PS/2 emulado (equivale a las teclas del control remoto).
for k in "$@"; do echo "sendkey $k" | nc -U -q1 /tmp/qmon.sock >/dev/null; sleep 0.7; done
