#!/bin/bash
# USBTV - Preparar USB (macOS). Doble clic: abre Terminal y ejecuta el asistente.
# Pide la contrasena del Mac porque grabar un pendrive completo requiere permisos de administrador.
cd "$(dirname "$0")" || exit 1
echo "USBTV - Preparar USB"
echo "AVISO: la grabacion en macOS es EXPERIMENTAL: no se ha probado en un Mac real."
echo "Solo se muestran pendrives USB externos; los discos internos y el del sistema quedan excluidos."
echo
if ! /usr/bin/python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
  echo "Hace falta Python 3.8 o superior. macOS ofrece instalarlo con: xcode-select --install"
  read -r -p "Pulse Enter para cerrar." _; exit 1
fi
sudo /usr/bin/python3 preparar_usb.py "$@"
st=$?
read -r -p "Pulse Enter para cerrar." _
exit $st
