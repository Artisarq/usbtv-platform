#!/bin/bash
# USBTV Installer con interfaz grafica (macOS). Doble clic (la primera vez: clic derecho > Abrir).
cd "$(dirname "$0")" || exit 1
echo "USBTV Installer: se abrira en el navegador. Grabar un pendrive requiere la contrasena del Mac."
echo "AVISO: la grabacion en macOS es EXPERIMENTAL: no se ha probado en un Mac real."
if ! /usr/bin/python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
  echo "Hace falta Python 3.8 o superior. macOS ofrece instalarlo con: xcode-select --install"
  read -r -p "Pulse Enter para cerrar." _; exit 1
fi
sudo /usr/bin/python3 installer_gui/servidor.py "$@"
