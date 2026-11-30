#!/bin/sh
# USBTV Installer con interfaz grafica (Linux). Uso: sh usbtv-installer.sh
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null 2>&1 || { echo "Hace falta python3"; exit 1; }
if [ "$(id -u)" -ne 0 ]; then
  echo "Grabar un pendrive requiere administrador: se pedira la contrasena."
  # el navegador se abre como el usuario normal; el servidor corre como root solo en 127.0.0.1
  exec sudo --preserve-env=DISPLAY,WAYLAND_DISPLAY,XDG_RUNTIME_DIR python3 installer_gui/servidor.py "$@"
fi
exec python3 installer_gui/servidor.py "$@"
