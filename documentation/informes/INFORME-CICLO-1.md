# Informe del ciclo 1, ReSmart USB (sección 28)

Fecha: 2026-11-26 · Versión generada: **0.1.0** · Paquete: `releases/ReSmartUSB-0.1.0.zip`

Leyenda: **[H]** hecho comprobado · **[S]** hipótesis técnica · **[P]** objetivo pendiente

## 1. Versión generada
0.1.0, experimental. Ningún modelo de televisor está verificado.

## 2. Funcionalidades implementadas
- Compatibility Engine (SQLite, 14 registros, 13 de ellos con evidencia o con la nota "no investigado"; el estado se deriva de la evidencia).
- `resmart-hello` nativo en C: framebuffer, PPM o texto, con log de evidencia. Restaura el framebuffer al terminar.
- Hello World web para Samsung Tizen (código fuente, con lectura del control remoto).
- IPTV Engine: M3U/M3U8, HLS (calidades, detección de DRM), XMLTV seguro, deduplicación, clasificación, búsqueda, favoritos, caché con respaldo, límites de memoria y de conexiones, y TLS verificado.
- Channel Guardian: DNS, HTTP, HLS y decodificación real con ffmpeg, reintentos con espera, límite por host, informe JSON y lista funcional protegida.
- USB Creator en CLI: detección segura de USB (Linux, macOS y Windows), consulta de compatibilidad, copia, SHA-256 y verificación. Confirma antes de sobrescribir y no formatea.
- Laboratorio: compilación cruzada (zig + musl), QEMU en modo usuario, pruebas unitarias e integración, y Chromium.

## 3. Funcionalidades verificadas (y con qué tipo de prueba)
| Componente | Prueba | Tipo | Resultado |
|---|---|---|---|
| resmart-hello (armv6, armv7hf, mipsel, aarch64) | arranque, render idéntico a x86_64 en 3 formatos de píxel, log | **emulada** (QEMU) | [H] 18/18 |
| IPTV Engine | parser, límites, deduplicación, clasificación, HLS, XMLTV, red local, caché, favoritos | **simulada** | [H] 14/14 |
| Channel Guardian | HLS H.264+AAC generado con ffmpeg y servido en 127.0.0.1: funcional, solo audio, 404, DRM, roto, host inexistente, conservación de la lista ante caída total | **simulada** (decodificación real en el PC) | [H] 7 casos correctos |
| Compatibility Engine | reglas de estado, coincidencias, que toda evidencia documental tenga URL | **simulada** | [H] 9/9 |
| USB Creator | filtro de discos internos (lsblk simulado), rechazo de NTFS, SHA-256, detección de manipulación, confirmación | **simulada** | [H] 5/5 |
| Hello World web | texto del hito, flechas, OK, números y ausencia de errores JS | **simulada** (Chromium de escritorio) | [H] 8/8 |
| Cualquier componente en un TV | — | **TV real** | [P] **0 pruebas** |

Registro completo: `tests/results/resultados-20261126T130104Z.txt`. Capturas: `tests/results/*.png`.

## 4. Plataformas investigadas
MStar (MBoot), Samsung (2010 Internet@TV, Orsay E–H, Tizen J–T), LG (webOS Developer Mode, bootSdk), Android TV. MediaTek: sin documentación verificable en este ciclo. Detalle y URL en `documentation/investigacion-ciclo1.md`.

## 5. Modelos compatibles comprobados
**Ninguno.** [H]

## 6. Modelos pendientes
- `compatibilidad_experimental`: Samsung Orsay E/ES/F/H (2012–2014), Samsung Tizen J–T (2015–2020, con fuente oficial que lo contradice), Samsung Internet@TV 2010 (por red, no USB), LG webOS (por red, no USB) y Android TV (APK).
- `incompatible_restricciones`: LG con lxboot/U-Boot (bootSdk), porque requiere ejecutar código en el bootloader.
- `pendiente_investigacion`: TV no smart MStar genérico, Sony, Panasonic, Philips, TCL (no Android), Hisense, Toshiba, Sharp, AOC, JVC, RCA, Haier y Sanyo.

**Propuesta de modelo para el Hello World [S]:** un Samsung Smart TV de las series J a T (2015–2020, Tizen) que sea tuyo. Es la familia con un mecanismo de prioridad 1 documentado (instalación de apps desde USB), aunque la fuente oficial lo contradice. Si la vía USB falla, existe la vía oficial por red como respaldo de diagnóstico. No puedo nombrar un modelo exacto como "el indicado", porque ninguno tiene evidencia directa. El modelo concreto debe ser uno al que tengas acceso.

## 7. Resultados de compilación
[H] `launcher/build.sh` con zig 0.17.1 y musl, estático, `-Werror`: armv6-softfloat 44 KB, armv7-hardfloat 42 KB, mipsel-mips32r2 86 KB, aarch64 50 KB, x86_64 43 KB. Los SHA-256 están en `launcher/build/SHA256SUMS`. ARMv5 falla (ver errores).

## 8. Resultados de pruebas
Ver la tabla del punto 3. Total: 0 fallos en 6 bloques.

## 9. Errores encontrados
1. Render distinto entre arquitecturas en la prueba QEMU (la línea de `uname` cambia).
2. El enlace para ARMv5 con zig falla por los atómicos `__sync_*`.
3. El USB Creator lanzaba una excepción con una lista M3U inexistente.
4. La carpeta compartida no permite ejecutar scripts directamente (noexec).
5. m3u.cl devolvió 403 desde el proxy del laboratorio.

## 10. Correcciones realizadas
1. Opción `--info` para un render determinista.
2. Objetivo ARMv6 (`arm1176jzf_s`) en lugar de ARMv5.
3. Validación previa de las listas en el Creator.
4. Invocación con `bash`.
5. Sin corrección posible desde aquí. Se documenta y se deja el comando para correrlo en otra red.

## 11. Limitaciones físicas
Sin televisor. Sin framebuffer real (QEMU en modo usuario). Sin red hacia m3u.cl. Sin Tizen Studio ni Android SDK. Detalle en `documentation/limitaciones-y-errores.md`.

## 12. Decisiones tomadas sin instrucciones explícitas
1. **Licencia MIT** para el código propio.
2. **musl + zig** en lugar de glibc, para compatibilidad con kernels antiguos [S].
3. **Python solo con biblioteca estándar** para IPTV, Guardian, Creator y Compatibility, para no tener que instalar dependencias en Windows, macOS ni Linux.
4. **USB Creator sin función de formateo** en esta versión, porque ningún mecanismo soportado lo necesita (sección 9: "no formatees si solo hay que copiar").
5. **No generar el widget Orsay**: su formato no está verificado con una fuente primaria, así que el Creator lo bloquea en lugar de adivinar.
6. **m3u.cl no se trata como fuente "autorizada" por sí sola** (por su aviso legal y por el spam en la portada). Cada canal debe validarse.
7. **No se usó ninguna vulnerabilidad** (SamyGO root, inyección en auto_upgrade.bin) por la sección 3.
8. Estructura del repositorio: no se crearon `boot/`, `kernel/`, `drivers/`, `interface/`, `networking/`, `research-agent/`, `recovery/` ni `emulation/` porque no hay contenido real para ellos todavía (sección 23).

## 13. Dependencias pendientes
- **Decisión del propietario** sobre el alcance (ver el mensaje del hilo).
- Acceso a un televisor propio (marca y modelo exacto).
- Tizen Studio y un certificado Samsung (gratuitos) para firmar el `.wgt`.
- Android SDK/NDK si se elige Android TV.
- Una red sin bloqueo hacia m3u.cl para correr el Guardian (por ejemplo, tu computador).

## 14. Próximas acciones concretas
1. Con tu modelo de TV: correr `compatibility/engine.py match` y, si es Samsung J–T, firmar el `.wgt` y seguir `hello-world-validacion.md`.
2. En tu computador: `python3 channel-guardian/guardian.py run --config channel-guardian/guardian.json --out guardian-out` y compartir el informe JSON para clasificar los canales chilenos reales.
3. Ciclo 2: investigar MediaTek, Android TV (APK con NDK) y las marcas pendientes. Escribir el reproductor web (HLS nativo del TV) sobre el Hello World para el hito 2.
4. Probar la detección del Creator en macOS y Windows.

## 15. Ubicación de los archivos
- Repositorio: `/mnt/project-files/ReSmartUSB/`
- ZIP: `/mnt/project-files/ReSmartUSB/releases/ReSmartUSB-0.1.0.zip` (+ `.sha256`)
- Este informe: `/mnt/project-files/ReSmartUSB/INFORME-CICLO-1.md`
