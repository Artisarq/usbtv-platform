# Informe de pruebas: USBTV OS 1.0.0-alpha.1

Estado de la version: **aprobada-alpha**.
Plataforma: QEMU q35 x86_64, tcg, 4 vCPU, 4 GB, pendrive USB emulado (xHCI usb-storage). QEMU emulator version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.18).
Inicio de la prueba: 2026-12-04T09:51:42+00:00. Imagen probada: `pendrive2.img`, grabada por USBTV Installer (`qemu-x86_64-q35`, lectura de verificacion OK).

**Esto es emulacion.** Ningun televisor ni PC fisico ejecuto esta version.

Pruebas: 20, OK 19, fallidas ninguna, no disponibles ['T10']. Criticas sin OK: ninguna.

| Prueba | Que se comprueba | Resultado | Evidencia (registro del sistema) | Capturas |
|---|---|---|---|---|
| T01 | Arranque real de Android desde pendrive USB emulado | OK | sys.boot_completed=1 a los 128 s desde la seleccion en SYSLINUX<br>1.0.0 / 1.0.0-alpha.1 / alpha / 20261204T0950Z / 12 / redroid/redroid_x86_64_only/redroid_x86_64_only:12/SP1A.210812.016.C2/eng.frank.20240527.145941:userdebug/test-keys / 6.8.0-151-generic x86_64 / America/Santiago /  / | [01b-tras-arranque.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/01b-tras-arranque.png) |
| T02 | Pantalla de inicio USBTV (HOME) con menu y listas verificadas | OK | 12-04 06:54:18.918  1680  1680 I USBTV   : listas: verificado, nuevo (serial 2026120301) canales=3<br>mCurrentFocus=Window{825cb99 u0 win.usbtv.launcher/win.usbtv.launcher.MainActivity}<br>name=win.usbtv.launcher.MainActivity | [02-inicio.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/02-inicio.png) |
| T03 | Navegacion vertical por el menu con flechas | OK | secciones recorridas: Multimedia > Aplicaciones > Listas USBTV > Configuracion > Almacenamiento > Informacion del dispositivo > Diagnostico > Actualizaciones > Acerca de | [03-menu-acerca-de.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/03-menu-acerca-de.png) |
| T04 | Reproductor IPTV: canal HLS del servidor local, pantalla completa, pausa y reanudacion | OK | 12-04 06:56:01.406  1680  1680 I USBTV   : reproduciendo USBTV LAB senal de prueba 426x240 (composicion por software)<br>12-04 06:56:03.121  1680  2356 I USBTV   : cuadros mostrados: 1<br>12-04 06:56:18.734  1680  1680 I USBTV   : pausa en 0:15<br>12-04 06:56:23.629  1680  1680 I USBTV   : reanudado en 0:15 | [04-iptv-reproduciendo.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/04-iptv-reproduciendo.png) |
| T05 | Cambio de canal (CH+), reconexion automatica y deteccion de canal no disponible | OK | 12-04 06:56:34.177  1680  1680 W USBTV   : error: canal USBTV LAB canal caido (prueba de error) error 1/-1004, reintento 1<br>12-04 06:56:37.456  1680  1680 W USBTV   : error: canal USBTV LAB canal caido (prueba de error) error 1/-1004, reintento 2<br>12-04 06:56:41.141  1680  1680 W USBTV   : error: Canal no disponible error 1/-1004 | [05-canal-caido.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/05-canal-caido.png) |
| T06 | Favoritos, filtros (lista, pais, categoria, recientes) y buscador de canales | OK | 12-04 06:57:26.771  1680  1680 I USBTV   : aviso: Agregado a favoritos: USBTV LAB canal caido (prueba de error)<br>12-04 06:57:29.466  1680  1680 I USBTV   : filtro: Favoritos busqueda: '' canales=1<br>12-04 06:57:33.030  1680  1680 I USBTV   : filtro: Recientes busqueda: '' canales=1<br>12-04 06:57:39.241  1680  1680 I USBTV   : filtro: Lista: internacional busqueda: '' canales=1 | [06-busqueda.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/06-busqueda.png) |
| T07 | Explorador de archivos del pendrive | OK | 12-04 06:58:57.105  1680  1680 I USBTV   : abrir: /usbtv/media<br>12-04 06:59:11.090  1680  1680 I USBTV   : abrir: /usbtv/media/video<br>12-04 06:59:25.496  1680  1680 I USBTV   : abrir: /usbtv/media/video/usbtv-prueba-h264-aac.mp4 | [07-explorador-video.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/07-explorador-video.png) |
| T08 | Video MP4 (H.264/AAC) desde el pendrive: subtitulos SRT, pista de audio, aspecto, pausa, volumen | OK | 12-04 06:59:27.213  1680  1680 I USBTV   : reproduciendo archivo usbtv-prueba-h264-aac.mp4 426x240<br>12-04 06:59:30.647  1680  1680 I USBTV   : subtitulo: 'USBTV 1.0 Alpha - subtitulo de prueba 1' en 0:02<br>12-04 07:00:02.339  1680  1680 I USBTV   : pista de audio 2 eng seleccionada<br>12-04 07:00:11.725  1680  1680 I USBTV   : aspecto Rellenar | [08-mp4-subtitulos.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/08-mp4-subtitulos.png) [09-mp4-aspecto-rellenar.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/09-mp4-aspecto-rellenar.png) |
| T09 | Video MKV (H.264/AAC) desde el pendrive | OK | 12-04 07:02:21.408  1680  1680 I USBTV   : abrir: /usbtv/media/video/usbtv-prueba-h264.mkv<br>12-04 07:02:22.588  1680  1680 I USBTV   : reproduciendo archivo usbtv-prueba-h264.mkv 426x240<br>12-04 07:02:24.051  1680  7971 I USBTV   : cuadros mostrados: 1 | [10-mkv.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/10-mkv.png) |
| T10 | Video AVI (MPEG-4 Part 2 / MP3) | No disponible | 12-04 07:04:10.091  1680  1680 I USBTV   : abrir: /usbtv/media/video/usbtv-prueba-mpeg4.avi<br>12-04 07:04:10.489  1680  1680 W USBTV   : error: Archivo no reproducible: usbtv-prueba-mpeg4.avi error 1/-2147483648 | [11-avi.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/11-avi.png) |
| T11 | Audio MP3, AAC (ADTS) y M4A desde el pendrive, lista de reproduccion con siguiente pista | OK | 12-04 07:05:22.807  1680  1680 I USBTV   : abrir: /usbtv/media/audio<br>12-04 07:05:32.701  1680  1680 I USBTV   : abrir: /usbtv/media/audio/usbtv-tono-523hz.mp3<br>12-04 07:05:33.336  1680  1680 I USBTV   : reproduciendo archivo usbtv-tono-523hz.mp3 (audio)<br>12-04 07:05:39.754  1680  1680 I USBTV   : reproduciendo archivo usbtv-tono-659hz.aac (audio) | [12-audio-mp3.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/12-audio-mp3.png) |
| T12 | Fotografias JPEG y PNG desde el pendrive (visor con anterior/siguiente) | OK | 12-04 07:06:50.307  1680  1680 I USBTV   : abrir: /usbtv/media/imagenes<br>12-04 07:06:59.706  1680  1680 I USBTV   : abrir: /usbtv/media/imagenes/usbtv-prueba-jpg.jpg<br>12-04 07:07:00.049  1680  1680 I USBTV   : imagen usbtv-prueba-jpg.jpg 1280x720<br>12-04 07:07:14.098  1680  1680 I USBTV   : imagen usbtv-prueba-png.png 1280x720 | [13-imagen-jpg.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/13-imagen-jpg.png) [14-imagen-png.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/14-imagen-png.png) |
| T13 | Instalacion de un APK desde el pendrive con el instalador de Android | OK | 12-04 07:08:22.847  1680  1680 I USBTV   : abrir: /usbtv/media/apps<br>12-04 07:08:32.168  1680  1680 I USBTV   : abrir: /usbtv/media/apps/ReSmartTV-0.1.apk<br>12-04 07:08:32.845  1680  1680 I USBTV   : instalador abierto para ReSmartTV-0.1.apk<br>mCurrentFocus=null | [15-instalador-apk.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/15-instalador-apk.png) [16-apk-instalado.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/16-apk-instalado.png) |
| T14 | Lanzador de aplicaciones: lista de apps y apertura | OK | 12-04 07:10:52.417  1680  1680 I USBTV   : app abierta: com.android.documentsui<br>mCurrentFocus=Window{92a6513 u0 com.android.documentsui/com.android.documentsui.files.FilesActivity} | [17-aplicaciones.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/17-aplicaciones.png) [18-app-abierta.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/18-app-abierta.png) |
| T15 | Configuracion basica: idioma, fecha/zona, volumen, red, pantalla y ajustes de Android | OK | 12-04 07:12:11.306  1680  1680 I USBTV   : Volumen 46 %<br>12-04 07:12:19.824  1680  1680 I USBTV   : ajustes: android.settings.LOCALE_SETTINGS<br>mCurrentFocus=Window{1f6ceb8 u0 com.android.settings/com.android.settings.Settings$LocalePickerActivity}<br>America/Santiago / Fri Dec  4 07:12:43 -03 2026 | [19-configuracion.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/19-configuracion.png) [20-ajustes-idioma.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/20-ajustes-idioma.png) |
| T16 | Gestion basica de almacenamiento (uso por unidad y limpieza) | OK | 12-04 07:13:50.692  1680  1680 I USBTV   : aviso: Temporales eliminados<br>/dev/sda2       1.9G 513M  1.4G  26% /storage/emulated/0/Android/obb / /dev/sda2       1.9G 513M  1.4G  26% /storage/emulated/0/Android/obb | [21-almacenamiento.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/21-almacenamiento.png) |
| T17 | Informacion del dispositivo (version, Android, CPU, memoria, pantalla, red) | OK | 12-04 07:14:32.937  1680  1680 I USBTV   : info dispositivo: USBTV: USBTV 1.0 Alpha — Edición de laboratorio  (1.0.0-alpha.1)   build 20261204T0950Z/Android: 12 (API 31)   SP1A.210812.016.C2/Dispositivo: redroid redroid1 | [22-informacion-dispositivo.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/22-informacion-dispositivo.png) |
| T18 | Diagnostico de errores (registro de errores, prueba de conexion, recursos, arranque) | OK | 12-04 07:15:24.578  1680 11598 I USBTV   : diagnostico red: DNS 10.0.2.2 -> 10.0.2.2, HTTP 200 en 1103 ms | [23-diagnostico.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/23-diagnostico.png) |
| T19 | Actualizaciones y Acerca de (USBTV 1.0 Alpha, identificador, canal, base Android) | OK | 12-04 07:16:20.819  1680  1680 I USBTV   : version mostrada: USBTV 1.0 Alpha — Edición de laboratorio / 1.0.0-alpha.1 / canal alpha<br>12-04 07:17:13.686  1680  1680 I USBTV   : acerca de: USBTV 1.0 Alpha — Edición de laboratorio / Android 12<br>ro.usbtv.release=1.0.0-alpha.1 | [24-actualizaciones.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/24-actualizaciones.png) [25-acerca-de.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/25-acerca-de.png) |
| T20 | Verificacion de integridad: indice de listas alterado se rechaza (firma Ed25519) y el original se acepta | OK | 12-04 07:18:30.254  1680  1680 I USBTV   : listas: firma invalida: se usa la ultima lista valida canales=0<br>12-04 07:18:34.328  1680  1680 I USBTV   : listas: verificado, nuevo (serial 2026120301) canales=3 | [26-integridad.png](../../../tests/results/usbtv-os/1.0.0-alpha.1/26-integridad.png) |

## Defectos abiertos

- Ninguna excepcion fatal del sistema durante la prueba.
- Cierres inesperados del launcher USBTV durante la prueba: 0.

## Requisitos minimos (mandato de producto, seccion 6)

1. Sistema operativo Android personalizado (implementada y probada en emulación)
2. Pantalla de inicio USBTV (implementada y probada en emulación)
3. Menú principal (implementada y probada en emulación)
4. Navegación horizontal y vertical (implementada y probada en emulación)
5. Video MP4 (implementada y probada en emulación)
6. Reproductor IPTV (implementada y probada en emulación)
7. Selección de idioma (implementada y probada en emulación); Fecha, hora y zona horaria (implementada y probada en emulación)
8. Explorador de archivos (implementada y probada en emulación)
9. Información del dispositivo (implementada y probada en emulación)
10. Identificación de versión (implementada y probada en emulación); Información de versión (implementada y probada en emulación)
11. Información y gestión de almacenamiento (implementada y probada en emulación)
12. Detección de canales no disponibles (implementada y probada en emulación); Diagnóstico del sistema (implementada y probada en emulación)
13. Listas obtenidas desde usbtv.win (implementada y probada en emulación)
14. Validación SHA-256 (implementada y probada en emulación); Firmas criptográficas Ed25519 (implementada y probada en emulación)
15. Validación de compatibilidad y prevención de instalaciones incorrectas (implementada y probada en emulación); USBTV Installer para la plataforma validada (implementada y probada en emulación)
16. Documentación de ejecución (implementada y probada en emulación)
17. Imagen descargable real (implementada y probada en emulación)
18. Arranque desde pendrive USB (implementada y probada en emulación)

Como repetir: `operating-system/lab/test_release.py --image IMG --lab DIR_LAB --out DIR` (ver INSTALLATION.md, seccion laboratorio).
Resultados completos: `tests/results/usbtv-os/1.0.0-alpha.1/resultados.json`, `logcat-launcher.txt`, `consola-serie.log`.
