# Limitaciones y errores conocidos (v0.4.0)

## Limitaciones físicas y externas
1. No hubo acceso a ningún televisor. Ningún hito que requiera hardware está completo.
2. No se encontró un mecanismo autorizado de ejecución por USB para TV LCD **no smart** (MStar). Ver investigacion-ciclo1.md.
3. Muchos TV no smart no tienen red. Sin red integrada no hay IPTV (sección 14).
4. El proxy del laboratorio bloquea m3u.cl. CL.m3u no se verificó y ningún canal chileno está verificado. Desde la 0.4.0 m3u.cl se eliminó: las apps solo leen https://usbtv.win/listas/.
5. Samsung Tizen: el `.wgt` debe firmarse con Tizen Studio y un certificado (gratuito, requiere cuenta Samsung). No está disponible en el laboratorio.
6. Las apps instaladas (Samsung, Android) permanecen tras retirar el pendrive hasta que se desinstalan. Esto choca en parte con el punto 9 de la sección 2.

## Ciclo 2
- La app ReSmart TV no se probó en ningún TV. El reproductor AVPlay de Samsung no se ejecutó nunca (solo existe en el TV). En Chromium se probó con WebM, porque el Chromium de laboratorio no trae H.264/AAC ni HLS nativo. **No se probó HLS dentro de la app.**
- LG NetCast: depende de que el servicio App Test de LG siga funcionando (desconocido). El video en NetCast no está verificado.
- LG webOS y Samsung (vía oficial actual) instalan por red, no por USB.
- XMLTV todavía no está integrado en la app (sí en la biblioteca Python).
- Error corregido: el USB Creator fallaba al escribir resmart/config.json cuando ningún archivo del paquete iba a resmart/ (caso LG NetCast).

## Ciclo 2 ampliado (v0.3.0)
- **No hubo acceso a ningún TV.** El propietario no tiene acceso al TV de prueba. Nada de este ciclo se probó en hardware real.
- Samsung Orsay: la prueba usa dobles (mocks) de `Common.API` y del plugin de video, escritos según código público. Si el firmware real se comporta distinto, la prueba no lo detecta. Tampoco se sabe si el TV exige el archivo `.sig` ligado al DUID que menciona la FAQ legacy de Samsung. Si lo exige, no hay forma autorizada de obtenerlo sin una cuenta Seller Office (que puede ya no existir).
- Samsung 2010-2011 (Gecko): la app no se probó con un motor Gecko antiguo. La instalación en esos años es por red (App Sync), no por USB.
- Android TV: el APK no tiene `resources.arsc`, así que no tiene icono ni banner. El lanzador de Android TV podría no mostrarlo (hipótesis); se abre desde Ajustes > Aplicaciones. La firma es v1. Las actualizaciones deben firmarse con la misma clave (`../ReSmartUSB-claves/`, fuera del ZIP). En Android 9+ los TV podrían bloquear HTTP sin cifrar; el manifiesto declara `usesCleartextTraffic` (no probado).
- Fire TV no se investigó con fuentes.
- Roku: no existe app (requiere BrightScript). Panasonic Firefox OS y Philips NetTV necesitan un servidor web (usbtv.win no está publicado). Hisense VIDAA: el único método encontrado usa servidores de terceros, así que queda fuera de las restricciones.
- Los patrones de modelo Samsung (letra del año tras la pulgada) siguen una convención de nombres. No se verificaron contra una lista oficial de modelos.

## Limitaciones de software
- La ruta de framebuffer real de `resmart-hello` no se pudo ejecutar: QEMU en modo usuario no expone `/dev/fb0`. Solo se probó el renderizado (modo PPM).
- ARMv5 no compila con zig 0.17.1 (atómicos).
- USB Creator: solo CLI, sin interfaz gráfica. La detección en macOS y Windows está escrita pero **no probada** (solo hay un entorno Linux).
- Faltan la interfaz Smart TV (hito 3), el reproductor en el TV (hito 2), el Research Agent y la radio por internet.
- No se probó memoria limitada ni rendimiento en hardware objetivo.
- La clasificación de canales usa una lista inicial de nombres y puede fallar con nombres no previstos.

## Errores encontrados y corregidos en el ciclo
1. Prueba QEMU: las imágenes diferían entre arquitecturas porque la línea de CPU depende de `uname`. Se agregó `--info` para pruebas reproducibles. Ahora pasan 12/12 comparaciones.
2. Zig + ARMv5 (`arm926ej_s`): error de enlace `__sync_val_compare_and_swap_*`. Se cambió el objetivo a ARMv6 (`arm1176jzf_s`).
3. USB Creator: una lista M3U inexistente provocaba una excepción sin controlar. Ahora se valida existencia y contenido antes de copiar.
5. (v0.3.0) `javac -bootclasspath android-all.jar` fallaba ("Unable to find package java.lang"): ese jar no trae java.lang. Se compila con `--release 8` y el framework en el classpath.
6. (v0.3.0) La prueba Orsay tenía una comprobación siempre verdadera (`|| true`); se eliminó.
4. Los scripts no se pueden ejecutar directamente desde la carpeta compartida (montaje noexec). Se invocan con `bash`.

## Ciclo 3 (0.4.0): USBTV OS
- USBTV OS se probó solo en QEMU (emulado, sin KVM). No hubo PC físico, placa ni TV: niveles 3 a 6 no alcanzados.
- Video: el decodificador Codec2 falla en el emulador (`C2SoftAvcDec: graphic view map failed 14`). Causa probable [hipótesis]: gralloc con ashmem en un kernel sin ashmem.
- Espejo de pantalla lento (~0,3 cuadros/s en emulación) y con cuadros negros ocasionales.
- Solo BIOS/CSM y solo x86_64. ARM no construido.
- Base AOSP 12 binaria de redroid (Apache-2.0): AOSP desde el código fuente no se pudo descargar (android.googlesource.com bloqueado).
- usbtv.win no resuelve desde el laboratorio: la integración productiva de listas no está verificada; solo con servidor local.
- Claves: solo de LABORATORIO. Las listas del sitio y las apps confían hoy en la clave de laboratorio; antes de publicar hay que generar la clave productiva (con autorización) y reemplazarla.
- Channel Guardian en GitHub Actions: workflow escrito (`.github/workflows/guardian.yml`), no ejecutado en GitHub (no hay repositorio).
- TV piloto UN28F4000AG: sin vía documentada de arranque o ejecución por USB. Ver tv-piloto-UN28F4000AG.md.
