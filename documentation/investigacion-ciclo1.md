# Investigación del ciclo 1: mecanismos de ejecución desde USB

Fecha de consulta de todas las fuentes: 2026-11-26.
Convención: **[H]** hecho con fuente, **[S]** hipótesis o suposición, **[P]** pendiente.

## 1. Resumen

- **[H]** En televisores LCD *no smart* con SoC MStar, los únicos caminos de ejecución por USB que encontré son la actualización de firmware por USB (escritura permanente) y una vulnerabilidad de inyección de comandos en el actualizador USB de decodificadores MStar. El primero viola la sección 3 (no sobrescribir firmware) y el segundo no es un mecanismo autorizado. El bootloader MBoot tiene consola, pero por puerto serie (requiere abrir el equipo y un cable).
- **[H]** El mecanismo de prioridad 1 (cargador de aplicaciones desde USB) con más evidencia está en **Smart TV Samsung**: una fuente secundaria describe la instalación de widgets desde pendrive en series E/ES/F/H (Orsay) y J/K/M/N/Q/R/T (Tizen, carpeta `userwidget`). La documentación oficial actual de Samsung dice lo contrario para Tizen ("la instalación por USB ya no está soportada"). Hay que probarlo en un equipo real.
- **[H]** Android TV permite instalar APK desde USB habilitando orígenes desconocidos (guía de la comunidad de Sony y fuentes secundarias). Admite código nativo en C/C++ (NDK).
- **[H]** LG webOS y Samsung Tizen tienen modos desarrollador oficiales, pero funcionan **por red** desde un PC, no por USB.
- **[S]** Consecuencia: con las restricciones actuales, el objetivo "TV LCD convencional (no smart) + pendrive" no tiene hoy un mecanismo autorizado conocido. Además, muchos TV no smart no tienen Ethernet ni Wi-Fi, lo que impide IPTV aunque se lograra ejecutar código (sección 14).
- **[H]** Ninguna afirmación de este documento se ha comprobado en un televisor físico.

## 2. Hallazgos por plataforma (orden de la sección 4)

### MStar (prioridad del documento maestro)
| Dato | Valor | Tipo | Fuente |
|---|---|---|---|
| Bootloader | MBoot = pm.bin + sboot.bin + uboot.bin | [H] | [Introduction to MBoot (PDF)](https://cdn.hackaday.io/files/1929198253846496/Introduction-to-MBoot.pdf) |
| Base | "MStar UBoot is based on u-boot version 1.1.6" (también un árbol u-boot-2011.06) | [H] | mismo PDF |
| Arquitecturas | MIPS y ARM según generación; 8051 para gestión de energía | [H] | mismo PDF |
| Acceso a consola | Consola serie (prompt `<< MStar >>#`, tecla Enter en el arranque) | [H] | mismo PDF |
| Actualización | "software upgrade (oad/net/usb)": escribe firmware | [H] | mismo PDF |
| Vulnerabilidad USB | Inyección de comandos en `auto_upgrade.bin` de decodificadores MStar | [H] | [Ivan-Markovic/Command-injections-via-USB-upgrade-in-MSTAR-Set-Top-box](https://www.github.com/Ivan-Markovic/Command-injections-via-USB-upgrade-in-MSTAR-Set-Top-box) (GPL-3.0) |
| Cargador de apps por USB autorizado | No encontrado | [P] | — |
| Frecuencia, RAM, flash, decodificadores | Dependen del chip; no investigado | [P] | — |

Evaluación respecto de la sección 4:
- Prioridad 1 (cargador de apps por USB): no encontrado.
- Prioridad 2 (arranque USB nativo): no encontrado.
- Prioridad 3 (arranque de recuperación): el modo USB de MBoot es una actualización permanente, no una ejecución temporal. Queda descartado por la sección 3.
- Prioridad 4 (chainloading): exigiría ejecutar código en MBoot, al que solo se llega por consola serie. Requiere intervención física y no consta como mecanismo autorizado.

### MediaTek
- **[P]** No obtuve documentación técnica verificable en este ciclo. Hay que investigarlo en el ciclo 2.

### Samsung (SoC propios y de terceros según el año)
- **[H]** Las series E, ES, F, H, J4 y J52 instalan widgets "Orsay" desde un pendrive. Las series J, K, M, N, Q, R y T instalan widgets Tizen con la carpeta `userwidget`, usando FAT16/FAT32. Fuente secundaria: [Xataka, 2020-08-10](https://www.xataka.com/basics/como-instalar-app-usb-smart-tv-samsung-tizen).
- **[H]** En el foro SamyGO, usuarios dicen haber instalado un widget desde USB sin cuenta "develop" en UE40F7000, UE55ES7000S, UE40ES7000 y UE40C6710. Ese widget es una herramienta de root, que ReSmart no usará. Solo sirve como evidencia del mecanismo de instalación. Un usuario reporta que la instalación "revirtió el firmware" en un PS51E6500. Fuente: [forum.samygo.tv p=42647](https://forum.samygo.tv/viewtopic.php?p=42647).
- **[H]** La documentación oficial de Samsung dice que instalar aplicaciones o widgets por USB "ya no está soportado por razones de seguridad". El camino oficial es el modo desarrollador por red (PIN 12345 en Apps, IP del PC y Tizen Studio). Fuente: [developer.samsung.com, TV Device](https://developer.samsung.com/tv/develop/getting-started/using-sdk/tv-device). Nota: este texto proviene de un resumen automático de la página, no de una cita literal completa.
- **[H]** En 2010 (Internet@TV), la guía oficial describe apps de usuario instaladas desde un servidor web local con la cuenta "develop" y `<type>user</type>` en config.xml. No menciona USB. Fuente: [Samsung 2010 User Application Guide](https://pages.samsung.com/appscheduler/guides/%5b2010%5dUser%20Application%20Guide%5bVer%202.00%5d.pdf).
- **[S]** La app queda instalada en la memoria interna de aplicaciones. No es una escritura de firmware y se puede desinstalar, pero al retirar el pendrive no desaparece sola. Esto choca en parte con el punto 9 de la sección 2. Lo tiene que decidir el propietario.

### LG
- **[H]** La Developer Mode app oficial instala web apps desde un PC con webOS CLI, con cuenta LG Developer y por tiempo limitado ("Developer Mode enables for a limited time"). Fuente: [webostv.developer.lge.com](https://webostv.developer.lge.com/develop/getting-started/developer-mode-app). No es USB.
- **[H]** openlgtv/bootSdk es una prueba de concepto para ejecutar binarios propios en lxboot o U-Boot (tiene una carpeta uboot-mstar). No indica modelos ni licencia. Fuente: [github.com/openlgtv/bootSdk](https://github.com/openlgtv/bootSdk). **[S]** Implica tocar el arranque, así que queda fuera de la sección 3.

### Android TV (SoC MediaTek, MStar, Realtek o Amlogic según el modelo)
- **[H]** Se pueden instalar APK desde almacenamiento externo con orígenes desconocidos. Fuentes: [comunidad Sony](https://community.sony.es/t5/android-tv/faq-how-to-sideload-apps-on-android-tvs/td-p/2347365) y [How-To Geek](https://www.howtogeek.com/280763/how-to-sideload-apps-on-android-tv/).
- **[P]** No hay Android SDK/NDK en el entorno de este ciclo, así que no se generó un APK.

### Otras marcas y plataformas de las secciones 5 y 6
Sony (no Android), Panasonic, Philips (no Android), TCL (no Android), Hisense/VIDAA, Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo, Realtek, Novatek, Broadcom, Amlogic, Sigma, HiSilicon, Rockchip, Sunplus y STMicroelectronics: **[P] no investigados en el ciclo 1.** Quedan registrados como `pendiente_investigacion` en la base de compatibilidad.

## 3. Proyectos de referencia mencionados en la sección 7
- SamyGO: el foro está activo, pero su método de root usa vulnerabilidades. No es un mecanismo autorizado. Solo es una referencia.
- OpenLGTV: ver bootSdk.
- U-Boot, Buildroot, BusyBox, FFmpeg, GStreamer, Kodi, LibreELEC, DirectFB, LVGL y SDL: **[P]** no evaluados en este ciclo. El ciclo usó solo FFmpeg, como herramienta de laboratorio.

## 4. Fuente IPTV m3u.cl
- **[H]** Desde este entorno, `https://m3u.cl/lista/CL.m3u` no se pudo descargar: el proxy de salida devolvió 403 a curl, y el lector web recibió un cuerpo de 13 bytes ilegible. **No verifiqué ningún canal de la lista.**
- **[H]** El aviso legal de m3u.cl dice que es una "plataforma colaborativa gratuita", que "Los canales disponibles en la plataforma no son propiedad de M3U.cl" y que cada usuario es responsable del contenido que sube. Fuente: [m3u.cl/aviso-legal.php](https://m3u.cl/aviso-legal.php).
- **[H]** La portada de m3u.cl contiene texto y enlaces ajenos (spam de vapeadores y réplicas de relojes). Es una señal de alerta sobre la integridad del sitio.
- **[S]** Por eso, m3u.cl no puede considerarse por sí solo una fuente "autorizada" según la sección 12. Cada canal debe validarse contra la fuente oficial del canal (su sitio web o sus condiciones) antes de marcarlo como autorizado.

## 5. Ciclo 2: LG (consultado el 2026-11-26)
- **[H]** **NetCast (2011-2013)** tiene un mecanismo **oficial** para probar apps desde USB. Se crean las carpetas `lgapps` y `installed` en la raíz del pendrive y se inicia sesión en el TV con la cuenta de LG. Fuente: [NetCast FAQ](https://webostv.developer.lge.com/more/netcast/netcast-faq), cita: "Make "lgapps" directory at the root of USB".
- **[H]** El paquete no lo arma el desarrollador. Se sube un zip a la página "App Test" del portal de LG, que devuelve un paquete con DRM para copiar en `lgapps\installed`. En 2012 y 2013 se abre desde el icono USB de MyApps. Los modelos con un solo USB anteriores a 2012 no sirven. Un paquete funciona en un máximo de 5 TV con la misma cuenta. Fuente: [PDF de LG, copia no oficial](https://dazzling-tv-main-91dc64.netlify.app/assets/netcast/NetCast-Deploying_and_Testing_App_on_Real_TV.pdf).
- **[H]** Según Dolby (2018), esa app de prueba **no se instala** en el TV: el USB debe permanecer conectado mientras se usa. Esto calza con el punto 9 de la sección 2 (al retirar el pendrive el TV queda como antes). Fuente: [Dolby OnDel Kit](https://ott.dolby.com/OnDelKits/DDP/Dolby_Digital_Plus_Online_Delivery_Kit_v1.4.1/Documentation/Playback/Interactive_test_procedure_help/help_files/topics/t_access_lg_tv_app.html).
- **[H]** La FAQ de NetCast menciona HLS v3 en su tabla de streaming (con Verimatrix) para la plataforma LH57.
- **[P]** No sé si la página App Test de LG sigue funcionando en 2026. Es la dependencia principal de esta ruta. Tampoco verifiqué cómo se reproduce video en el navegador NetCast. La app no tiene un camino específico para NetCast y usa `<video>` HTML5, que podría no funcionar ahí.
- **[H]** En **webOS**, la instalación oficial es por red (Developer Mode). Según webOS Homebrew, tiene un límite de 1000 horas y al expirar se borran las apps instaladas: [webosbrew.org/devmode](https://www.webosbrew.org/devmode/). Motor web por versión: 1.x (2014) WebKit 537.41; 2.x (2015) WebKit 538.2; 3.x (2016-2017) Chromium 38; 4.x (2018-2019) Chromium 53; 5.x (2020) Chromium 68. Fuente: [Web API and Web Engine](https://webostv.developer.lge.com/develop/specifications/web-api-and-web-engine).
- **[S]** La app ReSmart TV está escrita en ES5 para que corra en esos motores antiguos. No lo probé en ninguno de ellos.
