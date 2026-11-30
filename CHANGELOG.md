# Changelog

## Sin versión (2026-11-30): Guardian, Update y apps
- Guardian: decodificación con medición de imagen negra, imagen congelada y audio en silencio (ffmpeg: blackdetect, freezedetect, volumedetect, silencedetect), codecs y resolución con ffprobe, calidad SD/HD/FHD/UHD, duplicados por URL normalizada y por huella de imagen (dHash). Estado nuevo `sin_contenido`. Las listas descartan duplicados y llevan `usbtv-calidad`, `usbtv-resolucion`, `usbtv-verificado` y `usbtv-avisos`. 7 pruebas nuevas (simuladas). Canales publicados: 0 (no hay autorizaciones).
- Update: catálogo firmado de componentes (`core/update/catalogo.py`, `usbtv.win/update/catalogo.json`) con SHA-256 de archivos reales, anti-reproducción por serial, versiones revocadas, plataformas bloqueadas y versión mínima. El actualizador de USBTV OS acepta `--catalogo`: bloquea versiones revocadas, perfiles no soportados y la vuelta atrás a una versión revocada. `deploy.yml` firma y verifica el catálogo con la clave productiva.
- Apps (Tizen, Orsay, webOS, Android TV) 0.5.0: identifican su plataforma con los ids de USBTV Core, verifican el catálogo de USBTV Update y lo muestran en Diagnóstico, y muestran la calidad verificada de cada canal. Siguen sin probarse en un televisor.
- Detalle: `documentation/guardian-update-apps.md`.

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
