#!/bin/sh
# Captura la pantalla de la maquina QEMU (salida de video real, no screencap de Android) en PNG.
echo "screendump /tmp/_s.ppm" | nc -U -q1 /tmp/qmon.sock >/dev/null; sleep 1
python3 -c "from PIL import Image; Image.open('/tmp/_s.ppm').save('$1')"
