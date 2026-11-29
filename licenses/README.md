# Licencias de terceros

| Componente | Uso | Licencia | ¿Se distribuye? |
|---|---|---|---|
| musl libc | enlazado estáticamente en `launcher/build/*` (vía zig cc) | MIT | Sí, dentro de los binarios. El aviso de copyright de musl debe acompañar a los binarios: https://git.musl-libc.org/cgit/musl/tree/COPYRIGHT |
| DejaVu Sans Mono | glifos rasterizados en `launcher/src/font16x32.h` | Bitstream Vera License + DejaVu changes (permisiva) | Sí, como mapa de bits. Aviso: https://dejavu-fonts.github.io/License.html |
| Python 3 (biblioteca estándar) | IPTV, Guardian, Creator, Compatibility | PSF | No (lo instala el usuario) |
| FFmpeg | verificación de reproducción en el Guardian y generación de HLS de prueba | LGPL/GPL según compilación | No (herramienta externa opcional) |
| Zig (ziglang en PyPI) | compilador cruzado, solo para compilar | MIT | No |
| QEMU user-static | pruebas emuladas | GPL-2.0 | No |
| Playwright + Chromium | prueba simulada de la app web | Apache-2.0 / BSD | No |

No hay dependencias de pago. No hay servicios de IA de pago.
El texto literal de COPYRIGHT de musl está en `musl-COPYRIGHT.txt` (copiado de la distribución de zig usada para compilar).
El texto de la licencia de DejaVu está en `dejavu-copyright.txt` (copiado del paquete Debian/Ubuntu fonts-dejavu-core).
