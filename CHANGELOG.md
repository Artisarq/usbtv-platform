# Changelog

## USBTV Instalador 1.4.1 (2026-12-06)
- El .exe lleva nombre de producto, versión y licencia MIT en sus propiedades (requisito de SignPath Foundation).
- El repositorio vuelve a la licencia MIT (decisión de Manuel, 06-dic) y el README publica la política de firma de código.

## USBTV Instalador 1.4.0 (2026-12-06), firma y distribución
- macOS: la app lleva firma ad hoc hecha con rcodesign (no es firma de Apple ni notarización) y el .dmg se arma con create-dmg (icono, flecha a Aplicaciones). Se prueba instalarla desde el .dmg, abrirla, consultar a Gatekeeper y desinstalarla.
- Windows: además del .exe x64 se compila y prueba un .exe para Windows ARM64.
- Cada versión trae SHA256SUMS.txt, firma minisign (cuando está el secreto), instalador.json con commit, corrida y herramientas, e informe-calidad.md. No se publica si falla una prueba.
- Jsign firma Authenticode solo si hay certificado en los secretos; sin él se ensaya sobre una copia que no se publica.
- Rollback del sitio a una versión anterior del instalador desde «Publicar usbtv.win» (instalador_version).

## USBTV Instalador 1.3.0 (2026-12-05), correcciones tras la primera prueba en un Mac real
- macOS: la grabación fallaba con "[Errno 1] Operation not permitted: '/dev/rdisk4'" (pendrive PHILIPS de 62 GB, prueba de Manuel). Ahora el disco se abre con authopen de Apple (la ventana de contraseña es la del sistema y el descriptor llega a la app), como hacen los grabadores de imágenes. Si macOS aún lo impide, la app explica cómo activar «Acceso total al disco» y abre esos Ajustes.
- Vista simple de lo que se instala: lista de pasos (descargar, comprobar, preparar, permiso, grabar, releer, terminar) con el paso actual, los completados y el que falló.
- Si algo falla, el registro detallado se guarda solo en Descargas (USBTV-registro-….txt) y hay un botón para mostrarlo.
- Se quita el recuadro «Edición de laboratorio» de la ventana (pedido de Manuel). El pendrive se muestra con el nombre de su volumen (p. ej. «PHILIPS UFD (Disk 2.0)»).

## USBTV Instalador 1.2.0 (2026-12-05)
- Al abrir la app se muestra la política de privacidad. «Siguiente» la acepta y autoriza el aviso anónimo de pendrive preparado; «No acepto» cierra la app sin tocar ningún disco. Se quita la casilla opcional de 1.1.0.

## USBTV Instalador 1.1.0 (2026-12-05), app de un clic
- macOS: USBTV-Instalador-1.1.0.dmg con una app. Windows: USBTV-Instalador-1.1.0.exe. Reemplazan a los ZIP con scripts como descarga principal (los ZIP siguen como versión avanzada; Linux sigue con ZIP).
- Detecta sola los pendrives USB (los discos internos y el del sistema nunca aparecen), pide confirmar el disco, descarga USBTV OS, comprueba firma Ed25519 y SHA-256, graba (tabla de particiones al final), relee todo y, en macOS, expulsa el pendrive.
- Construida y probada en GitHub Actions: autoprueba del ejecutable, ventana con discos simulados y grabación sobre un disco virtual. Sin prueba con un pendrive físico. Sin firma de Apple ni de Windows.

## USBTV 1.0 Alpha — Edición de laboratorio (1.0.0-alpha.1, 2026-12-04), primera version oficial de USBTV
- Primera version oficial del sistema Android personalizado de USBTV (enmienda del 4-12-2026). Las versiones 0.1.0 a 0.4.1 quedan como antecedentes experimentales y de investigacion; se conservan sus archivos, pruebas y evidencias.
- Canal Alpha, edicion de laboratorio. Compilacion derivada de la imagen experimental 0.4.1 publicada (mismo kernel, initramfs y Android 12), con launcher nuevo. Validada solo en emulacion (QEMU x86_64); ningun televisor ni PC fisico verificado.
- Launcher: menu de 10 secciones (TV en vivo, Multimedia, Aplicaciones, Listas, Configuracion, Almacenamiento, Informacion del dispositivo, Diagnostico, Actualizaciones, Acerca de); fecha en espanol, indicador de red y avisos en pantalla.
- TV en vivo: favoritos, historial (Recientes), filtros por lista, pais y categoria, buscador por nombre, reconexion automatica (2 reintentos) antes de marcar un canal como no disponible. Lee tambien latinoamerica.m3u y educacion.m3u.
- Multimedia: explorador de archivos (pendrive, almacenamiento interno, otras unidades); video MP4 y MKV, audio MP3/AAC/M4A, fotos JPEG/PNG; subtitulos SRT, pistas de audio, relacion de aspecto, pausa, avance/retroceso, volumen y listas de reproduccion. AVI no: la base no trae extractor.
- Aplicaciones: lanzador, instalacion de APK desde el explorador (instalador de Android) y desinstalacion.
- Configuracion: idioma (es-CL por defecto), fecha y zona (America/Santiago), volumen, red, pantalla, sonido, teclado, aspecto, restablecer preferencias. Almacenamiento con uso por unidad y limpieza. Informacion del dispositivo y diagnostico con prueba de conexion y registro de errores.
- Correccion de estabilidad: el congelador de apps de Android 12 queda desactivado desde el arranque (atributo FreezerState de task_profiles.json). Antes se encendia por defecto, las apps congeladas no se descongelaban y el kernel 6.8 respondia con BR_TRANSACTION_PENDING_FROZEN, que Android 12 no conoce: system_server se caia y Android se reiniciaba al abrir apps del sistema (instalador de paquetes, Archivos). Con la correccion, la instalacion de APK (T13) pasa y no hay excepciones fatales del sistema en la prueba.
- Menu de SYSLINUX visible 3 s (normal, recuperacion, depuracion). Contenido de laboratorio propio en /usbtv/media.
- Catalogo funcional unico product/FEATURES.json, canales Alpha/Beta/Stable (releases/channels.json), prueba funcional automatica en QEMU (operating-system/lab/test_release.py) y carpeta de distribucion releases/usbtv-os/1.0.0-alpha.1. Nombre publico en la imagen (ro.usbtv.name) y en la interfaz.

## 0.4.0 (2026-11-27), ciclo 3: USBTV OS y listas firmadas
- USBTV OS 0.4.0 x86_64: imagen de disco arrancable desde pendrive (MBR + SYSLINUX, kernel 6.8, initramfs propio, Android 12 AOSP de redroid en squashfs con overlay). Ranuras A/B con vuelta automática tras 3 arranques fallidos. Launcher de TV propio como HOME. Probado en QEMU (emulado): arranque, interfaz, teclado, red, listas y recuperación. Video no funciona en el emulador.
- Listas: solo `https://usbtv.win/listas/`. Índice formato 2 con serial, SHA-256 por lista y firma Ed25519; caché, última lista válida y rechazo de serial anterior. Implementado en Java (launcher), JS (app web, TweetNaCl) y en el sitio. m3u.cl eliminado.
- Actualizaciones firmadas (`updater/`): manifiesto, SHA-256, Ed25519, arquitectura, anti-reversión y escritura en ranura inactiva. 12 pruebas.
- Channel Guardian: workflow de GitHub Actions cada 6 h (no ejecutado aún) y generación de listas solo con autorización documentada.
- USB Creator: `usb-creator/usbtv_installer.py` graba imágenes reales con protección del disco del sistema, confirmación escrita y verificación por relectura. 14 pruebas.
- Investigación del TV piloto Samsung UN28F4000AG (`documentation/tv-piloto-UN28F4000AG.md`): sin vía de arranque USB; marcado no instalable.

## 0.3.0 (2026-11-27), ciclo 2 ampliado: televisores desde 2010, varias marcas
- Samsung Orsay (2010-2014): la app ReSmart TV ahora tiene adaptador Orsay (Common.API.Widget, teclas del control, plugin SAMSUNG-INFOLINK-PLAYER con sufijo HLS) y se empaqueta como carpeta para la raíz del pendrive (`releases/samsung-orsay/ReSmartTV`). Probado solo con APIs simuladas (11/11).
- Android TV / Google TV: app WebView (`platforms/android-tv`) y `build_apk.py`, que arma el APK sin el SDK de Google (herramientas de Maven Central verificadas por SHA-1, manifiesto binario propio, firma v1). Validado con jarsigner y androguard (12/12). No probado en un dispositivo.
- Compatibility Engine: Samsung separado por año (2010 C, 2011 D, 2012 E con evidencia oficial de USB, 2013-2014 F/H contradicho por la documentación oficial). Nuevas plataformas: Roku, Panasonic Firefox OS, Hisense VIDAA (marcada incompatible con las restricciones) y Philips NetTV. Nuevo mecanismo `navegador_web`.
- USB Creator: paquetes para Samsung 2012 y 2013-2014 y para Android TV. Bloqueo explícito, con motivo, de Roku, Panasonic Firefox OS, Philips NetTV e Hisense VIDAA.
- Pruebas: Orsay con mocks, estructura del APK, emparejamiento por año de Samsung. `scripts/build_releases.sh` nuevo.

## 0.2.0 (2026-11-26), ciclo 2: Smart TV Samsung y LG antiguo
- App ReSmart TV (platforms/web-tv/app): categorías, favoritos persistentes, selección por número, CH+/CH-, reconexión (2 reintentos con espera y luego fuente alternativa), detección de reproducción detenida, actualización de listas remotas con caché y pantalla de diagnóstico. Usa AVPlay en Tizen y HTML5 video en el resto (sin probar en TV).
- Empaquetado para Samsung Tizen y LG webOS (scripts/build_tv_apps.py), sin firmar.
- Investigación LG: NetCast 2012-2013 tiene un mecanismo oficial de prueba de apps desde USB (lgapps/installed). webOS solo instala por red (Developer Mode, límite de 1000 h).
- Compatibility Engine: plataforma lg-netcast y modelo lg-netcast-usb-test. Evidencia nueva para webOS.
- USB Creator: copia de árboles (paquete LG), bloqueo explícito de webOS por USB. Corregido: faltaba crear resmart/ si ningún archivo iba ahí.

## 0.1.0 (2026-11-26), ciclo 1
- Investigación inicial de mecanismos de ejecución por USB (documentation/investigacion-ciclo1.md).
- ReSmart Compatibility Engine: esquema SQLite, 14 registros con evidencia y estado derivado de la evidencia.
- Hello World nativo `resmart-hello` en C (framebuffer, PPM o texto), compilado estático para armv6, armv7hf, mipsel, aarch64 y x86_64.
- Hello World web para Samsung Tizen (código fuente, sin empaquetar ni firmar).
- ReSmart IPTV Engine: M3U/M3U8, HLS, XMLTV, deduplicación, clasificación, búsqueda, favoritos y caché.
- ReSmart Channel Guardian: verificación con decodificación real mediante ffmpeg, límites por host y lista funcional.
- ReSmart USB Creator (CLI): detección segura de USB, preparación, SHA-256 y verificación. No formatea.
- Laboratorio: compilación cruzada, pruebas QEMU, unitarias, de integración y en Chromium.
