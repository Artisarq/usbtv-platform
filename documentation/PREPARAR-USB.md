# Preparar USB desde el sitio (2026-11-28)

## Qué se pidió
Que el sitio permita preparar el pendrive "en un clic". Los navegadores no pueden formatear ni grabar discos, así que
la página detecta el sistema operativo y ofrece un asistente pequeño que hace el trabajo en el equipo.

## Rufus: ¿se puede automatizar? No del todo (evidencia)
Revisado en el código fuente de Rufus 4.16 (github.com/pbatard/rufus, 17-nov-2026, `src/rufus.c`):

- Opciones de línea de comandos (`getopt_long(..., "ghxf:i:l:w:z:", ...)` y `PrintUsage`): `-x` (listar discos USB
  grandes), `-g` (modo ventana), `-i RUTA` (preseleccionar imagen), `-l` (idioma), `-f` (sistema de archivos
  preferido), `-w` (esperar mutex), `-h`. **No hay opción para elegir el disco ni para empezar a grabar.**
- Rufus acepta `.zst` directamente (`src/vhd.c`, `BLED_COMPRESSION_ZSTD`), así que no hace falta descomprimir en Windows.
- Rufus quita de la lista el disco del sistema y el disco desde el que se ejecuta (`src/dev.c`, "Removing %c: from
  the list: This is the system disk"). No pasamos `-x`, así que tampoco lista discos USB grandes.
- Su manifiesto pide permisos de administrador (`src/rufus.manifest`, `requireAdministrator`).

Decisión de Manuel (2026-11-28): en Windows, Rufus con la imagen preseleccionada. La persona elige el pendrive en
Rufus y pulsa EMPEZAR; Rufus confirma antes de borrar.

## Qué hay
| Archivo | Qué hace |
|---|---|
| `usb-creator/preparar.json` | Versión, URL y SHA-256 de la imagen (comprimida y descomprimida) y de Rufus 4.16 |
| `usb-creator/windows/Preparar-USBTV.cmd` + `preparar-usbtv.ps1` | Descarga Rufus y la imagen, verifica SHA-256, lista pendrives aptos (Get-Disk: BusType USB, no IsSystem/IsBoot, tamaño), abre `rufus.exe -g -l es-ES -i imagen` |
| `usb-creator/preparar_usb.py` | Asistente macOS/Linux: descarga, verifica, descomprime (.zst/.xz), muestra solo pendrives aptos, elección por número, confirmación `BORRAR <disco>`, graba con `usbtv_installer.grabar`, relee y compara |
| `usb-creator/preparar-usbtv.command` / `preparar-usbtv.sh` | Lanzadores de doble clic (macOS) y terminal (Linux) |
| `usb-creator/usbtv_installer.py` | Nuevo: lectura de discos en macOS (`diskutil ... -plist`), exclusión del disco interno y del disco físico del sistema (incluido APFS), grabación en `/dev/rdiskN`. Solo con `--macos-experimental` |
| `usb-creator/empaquetar_preparar.py` | Arma los 3 ZIP reproducibles y `preparar-usb.vars.json` para el portal |
| `usb-creator/AVISO-RUFUS.txt`, `LEEME-PREPARAR.txt` | Aviso de licencia GPL-3.0 de Rufus (fuente, versión, hash) y guía corta |
| `website/src/partials/preparar-usb.html`, `assets/css/preparar-usb.css`, `assets/js/preparar-usb.js` | Bloque del portal, acotado a `.preparar-usb`; no toca el CSS global ni la maqueta pendiente |
| `tests/installer/test_preparar.py`, `tests/html/test_preparar_usb.js` | Pruebas |

## Reglas de seguridad
- Nunca se graba sin elegir el disco y escribir `BORRAR <disco>` (macOS/Linux) o sin la confirmación de Rufus (Windows).
- Excluidos siempre: discos no USB, internos, con `/`, `/boot`, `/home` o swap, el disco físico del sistema en macOS
  (APFSPhysicalStores), discos más chicos que la imagen y de más de 256 GB.
- Las descargas que no coinciden con el SHA-256 se borran y el asistente se detiene.

## Rufus y la GPL
USBTV no incluye ni modifica Rufus: se descarga del repositorio oficial y se verifica el SHA-256
`8351a56c…d46cfc` (calculado sobre la descarga del 28-nov; no se comparó con un hash publicado por el autor ni se
verificó su firma Authenticode). Si algún día se incluye `rufus.exe` en el ZIP, hay que acompañarlo del texto de la
GPL y del enlace a la fuente (ya está en AVISO-RUFUS.txt).

## Qué se probó (todo simulado) y qué no
Probado en el contenedor Linux: 15 pruebas nuevas (incluye diskutil simulado), 14 existentes del instalador,
67 comprobaciones en Chromium (4 sistemas simulados por user agent x 2 anchos + sin JavaScript), escáner
avoid-ai-design 0 hallazgos, imagen real 0.4.0 descomprimida y verificada, y grabación en un archivo (pendrive virtual).

**No probado:** el script de Windows (no hay Windows ni PowerShell aquí), Rufus ejecutándose, el asistente en un Mac
real, cualquier pendrive físico.

## Pendientes que bloquean la publicación
1. **Alojar la imagen.** `usbtv.win` no está publicado, y Cloudflare Pages no acepta archivos de más de 25 MiB; la
   imagen comprimida pesa 530 MB. Hace falta otro alojamiento (por ejemplo, R2 o un release de GitHub). Es decisión de Manuel.
2. Incluir el parcial en `descargas.html` cuando se apruebe el rediseño del portal, y que `website/build.py` copie
   los 3 ZIP a `downloads/` y lea `preparar-usb.vars.json`.
3. Probar en un Windows y en un Mac reales con un pendrive sin datos.
4. Opcional: publicar también `.img.xz`, que Python abre sin instalar nada (en macOS hoy hace falta `zstd`).
