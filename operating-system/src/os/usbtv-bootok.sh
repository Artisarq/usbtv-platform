#!/system/bin/sh
# Marca el arranque como correcto: pone en 0 el contador de intentos de la ranura activa.
S=$(getprop ro.boot.usbtv_slot)
[ -n "$S" ] && echo 0 > /usbtv/boot/tries_$S
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) arranque correcto ranura=$S version=$(getprop ro.usbtv.version)" >> /usbtv/boot/boot.log
sync
# En un TV no hay pantalla tactil ni barra de estado: los dialogos de error (ANR) no deben robar el foco
# del control remoto. La app afectada se reinicia sola si deja de responder.
settings put global hide_error_dialogs 1
# sin congelador de apps en cache (ver rebuild_from_base.sh): refuerzo por ajuste global, vale desde el siguiente arranque
settings put global cached_apps_freezer disabled
# El launcher es el gestor de archivos y de apps del TV: puede abrir el instalador de paquetes para un APK
# elegido por el usuario (Android pide confirmacion igual) y leer el almacenamiento para el explorador.
appops set win.usbtv.launcher REQUEST_INSTALL_PACKAGES allow 2>/dev/null
# Conceder un permiso de almacenamiento reinicia el proceso de la app (Android recalcula sus grupos): solo se hace si
# todavia no lo tiene, asi el launcher se reinicia una sola vez, en el primer arranque, y no en cada encendido.
if ! dumpsys package win.usbtv.launcher | grep -q "READ_EXTERNAL_STORAGE: granted=true"; then
    pm grant win.usbtv.launcher android.permission.READ_EXTERNAL_STORAGE 2>/dev/null
fi
setprop usbtv.bootok 1
