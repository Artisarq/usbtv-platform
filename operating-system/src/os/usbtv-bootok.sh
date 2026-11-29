#!/system/bin/sh
# Marca el arranque como correcto: pone en 0 el contador de intentos de la ranura activa.
S=$(getprop ro.boot.usbtv_slot)
[ -n "$S" ] && echo 0 > /usbtv/boot/tries_$S
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) arranque correcto ranura=$S version=$(getprop ro.usbtv.version)" >> /usbtv/boot/boot.log
sync
# En un TV no hay pantalla tactil ni barra de estado: los dialogos de error (ANR) no deben robar el foco
# del control remoto. La app afectada se reinicia sola si deja de responder.
settings put global hide_error_dialogs 1
