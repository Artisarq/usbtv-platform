# Informe del ciclo 2, ReSmart USB (sección 28)

Fecha: 2026-11-26 · Versión generada: **0.2.0** · Paquete: `releases/ReSmartUSB-0.2.0.zip`
Alcance decidido por Manuel: Smart TV Samsung antiguo, más LG antiguo (agregado en este ciclo).

Leyenda: **[H]** hecho comprobado · **[S]** hipótesis técnica · **[P]** objetivo pendiente

## 1. Funcionalidades implementadas
- **App ReSmart TV** (`platforms/web-tv/app`, ES5, sin dependencias). Incluye categorías (nacionales, regionales, educativos, institucionales, noticias, internacionales, radio), favoritos persistentes, selección por número, CH+/CH-, reconexión (2 reintentos y luego fuente alternativa del mismo canal), detección de video detenido, mensaje de canal no disponible, actualización de listas remotas con caché, rechazo de URL que no sean http/https y pantalla de diagnóstico.
- Reproductor: AVPlay de Samsung en Tizen y `<video>` HTML5 en el resto.
- Empaquetado para Samsung Tizen (`config.xml`) y LG webOS (`appinfo.json`, iconos) con `scripts/build_tv_apps.py`. Sin firmar.
- Compatibility Engine: LG NetCast 2012-2013 (mecanismo USB oficial) y evidencia nueva de webOS.
- USB Creator: copia del paquete LG (`lgapps/`) y bloqueo explícito de webOS por USB.

## 2. Funcionalidades verificadas
| Componente | Tipo de prueba | Resultado |
|---|---|---|
| App ReSmart TV, versión Tizen | **simulada** (Chromium de escritorio, video WebM local) | [H] 18/18 |
| App ReSmart TV, versión webOS | **simulada** (ídem) | [H] 18/18 |
| Pruebas del ciclo 1 (launcher QEMU, IPTV, Guardian, Hello World) | emulada / simulada | [H] sin fallos |
| Compatibility Engine | simulada | [H] 10/10 |
| USB Creator | simulada | [H] 8/8 |
| **Cualquier componente en un TV** | **TV real** | [P] **0 pruebas** |

Las 18 comprobaciones de la app cubren: rechazo de file://, agrupación de fuentes alternativas, incorporación de la lista remota, clasificación, filtro por categoría, foco, reproducción real (el video avanza), favorito desde el reproductor, canal roto que pasa a la fuente alternativa, Volver, canal caído con mensaje, selección por número, persistencia de favoritos tras recargar, categoría Favoritos, diagnóstico y ausencia de errores JS.
Registro: `tests/results/resultados-20261126T211728Z.txt`. Capturas: `tests/results/resmart-tv-*.png`.

## 3. Plataformas investigadas en este ciclo
- **LG NetCast 2012-2013** [H]: la documentación oficial describe la prueba de apps desde USB (`lgapps/installed`). Según Dolby, la app corre desde el pendrive sin instalarse. **Es el mecanismo que mejor calza con "al retirar el pendrive el TV vuelve a su estado original".** Requiere cuenta LG Developer y que LG genere el paquete en "App Test". [P] No sé si ese servicio sigue activo.
- **LG webOS** [H]: solo por red (Developer Mode, límite de 1000 h). Tengo la tabla de motores web por versión.
- Samsung: sin novedades respecto del ciclo 1.

## 4. Modelos compatibles comprobados
**Ninguno.** [H]

## 5. Modelos pendientes (experimentales, por orden de interés)
1. LG NetCast 2012-2013 con más de un USB (USB oficial y temporal; depende de App Test).
2. Samsung Tizen J–T (USB por fuente secundaria, contradicha por la documentación oficial).
3. Samsung Orsay E–H (formato del widget sin verificar).
4. LG webOS y Samsung por modo desarrollador (por red; sirven para diagnosticar la app, no cumplen "desde USB").

## 6. Errores encontrados y correcciones
1. El diagnóstico no mostraba las fuentes después de recargar (la caché vigente saltaba la descarga). Ahora se guardan y se muestran desde la caché.
2. USB Creator: `FileNotFoundError` al escribir `resmart/config.json` si ningún archivo iba a `resmart/`. Corregido y cubierto por una prueba.

## 7. Decisiones tomadas sin instrucciones explícitas
1. Una sola app web compartida para Samsung y LG, en lugar de dos.
2. Teclas de volumen sin registrar: el volumen lo maneja el TV.
3. Favorito con OK sobre el botón del overlay, más la tecla roja como atajo (opcional, no figura en la sección 15).
4. En el laboratorio se probó con WebM: el Chromium de pruebas no reproduce H.264/AAC ni HLS. Por eso la reproducción HLS dentro de la app **no está probada**.
5. `disableBackHistoryAPI: true` en appinfo.json para que la app reciba la tecla Volver (461). [S] No verificado en un TV.

## 8. Dependencias pendientes
- **El modelo exacto de tu televisor** (Samsung o LG).
- Cuenta LG Developer y servicio App Test activo (NetCast), o Tizen Studio con certificado (Samsung), o webOS CLI (LG webOS). Todo es gratuito.
- Que corras el Guardian en tu computador para tener canales chilenos reales verificados.

## 9. Próximas acciones concretas
1. Con tu modelo: `python3 compatibility/engine.py match <Marca> <Modelo>` y seguir la ruta correspondiente de `documentation/hello-world-validacion.md` (A Samsung, C LG NetCast, D LG webOS).
2. Integrar la guía XMLTV en la app (ya existe en la biblioteca Python).
3. Investigar la reproducción de video en el navegador NetCast.

## 10. Ubicación
- Repositorio: `/mnt/project-files/ReSmartUSB/`
- ZIP: `/mnt/project-files/ReSmartUSB/releases/ReSmartUSB-0.2.0.zip` (+ `.sha256`)
