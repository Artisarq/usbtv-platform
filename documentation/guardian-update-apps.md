# USBTV Guardian, USBTV Update y USBTV Apps (2026-11-30)

Este documento cubre las secciones 14, 17 y 18 de la directriz del 30-nov: verificación real de canales,
sistema de actualizaciones y apps complementarias. Cada afirmación indica su nivel de validación:
**simulada** (prueba automática en el contenedor o en CI, con señales y servidores locales), **emulada**
(QEMU) o **TV real**. Nada de lo que sigue se probó en un televisor.

## 1. USBTV Guardian: verificación real de la señal

### Qué hace ahora

| Paso | Herramienta | Resultado en el informe |
|---|---|---|
| DNS, HTTP/HTTPS, análisis HLS, DRM | `channel-guardian/guardian.py` (ya existía) | `http`, `hls`, `status=protegido_drm` |
| Decodificación de video y audio durante N s | ffmpeg, una sola pasada | `video_frames`, `audio_muestras`, `segundos_decodificados` |
| Imagen negra | filtro `blackdetect` (píxel < 10 % de luminancia, tramos ≥ 0,5 s) | `negro_s`, aviso `imagen_negra` |
| Imagen congelada | filtro `freezedetect` (−60 dB, ≥ 2 s) | `congelado_s`, aviso `imagen_congelada` |
| Audio en silencio | `volumedetect` + `silencedetect` (−50 dBFS, ≥ 1 s) | `volumen_medio_db`, `silencio_s`, aviso `audio_en_silencio` |
| Codecs, resolución, fps, canales de audio | ffprobe | `medios.video`, `medios.audio`, `calidad` (SD/HD/FHD/UHD) |
| Duplicados por URL | `channel-guardian/duplicados.py` | `duplicado_de`, `duplicado_por=url` |
| Duplicados por contenido | dHash de 64 bits de un fotograma (9×8 en gris) | `duplicado_de`, `duplicado_por=contenido` |
| Clasificación | `iptv-engine/resmart_iptv/classify.py` si la fuente no trae categoría | `category` |

Estados finales: `funcional` y `solo_audio` se pueden publicar. `sin_contenido` (todo negro o congelado y sin
sonido), `solo_video` (declara audio y no se decodifica nada), `no_reproduce`, `protegido_drm`, `caido` y
`error` no se publican. Los avisos parciales (por ejemplo, 3 s de negro en 6 s) no impiden publicar, pero
quedan en el informe y en la lista (`usbtv-avisos`).

Duplicados: en cada grupo queda un canal canónico (mejor estado, menos avisos, mayor resolución, latencia
agrupada en tramos de 1 s y, si empatan, el orden de la fuente). Las imágenes planas (negras o de un solo
color) no cuentan para comparar contenido, porque darían la misma huella sin ser el mismo canal.

### Listas de usbtv.win

`website/tools/guardian_to_listas.py` publica solo canales que cumplen las dos condiciones de siempre
(Guardian funcional **y** autorización documentada en `website/data_src/autorizaciones.json`) y ahora además
descarta duplicados. Cada entrada lleva `usbtv-calidad`, `usbtv-resolucion`, `usbtv-verificado` y, si hay,
`usbtv-avisos`. Las apps muestran la calidad junto al canal.

### Estado real

- Pruebas: `tests/guardian/test_guardian_calidad.py` (7, **simulada**) con señales generadas por ffmpeg y
  servidas en 127.0.0.1: funcional HD, negro y mudo, congelado con sonido, imagen con audio en silencio,
  espejo del mismo contenido, misma URL con `utm_`, y dos canales negros distintos (no se marcan duplicados).
  La prueba anterior (`test_guardian.py`) sigue pasando.
- **Canales publicados: 0.** `autorizaciones.json` no tiene ningún canal autorizado. Las señales de las
  pruebas no son canales y no se publican. Para publicar el primero, una persona debe registrar la
  autorización (tipo, evidencia, revisor, fecha); el Guardian hace el resto cada 6 horas.
- No probado contra transmisiones en vivo reales. Línea de investigación: en señales en vivo servidas por
  CDN distintas el retraso entre espejos puede cambiar el fotograma comparado; el umbral de Hamming (4) y el
  fotograma elegido (n.º 25) se deben ajustar con datos reales cuando existan canales autorizados.

## 2. USBTV Update: catálogo firmado de componentes

### Formato

`https://usbtv.win/update/catalogo.json` y `catalogo.json.sig` (Ed25519 sobre los bytes exactos).
Lo genera `core/update/catalogo.py generar` a partir de `core/update/componentes.json`; versión, SHA-256 y
tamaño salen de archivos reales:

| Componente | Origen de los datos | Plataformas (ids de USBTV Core) |
|---|---|---|
| `usbtv-os` | `releases/artifacts.json` (última `usbtv-os-*-x86_64.img.zst`, hoy 0.4.1) | `pc-x86_64-bios` |
| `usbtv-app-web` | árbol `platform-adapters/web-tv/app` + `app_version` de su `config.json` (0.5.0) | `samsung-tizen`, `samsung-orsay`, `lg-webos`, `android-tv` |
| `resmart-usb-paquete` | último `releases/ReSmartUSB-*.zip` (se comprueba contra su `.sha256`) | cualquiera |

Cada componente tiene `min_version_code`, `versiones_revocadas` y `plataformas_bloqueadas` (con motivo).

### Reglas (iguales en Python y en JavaScript)

1. Firma válida con una clave de confianza y serial no menor al último aceptado (anti-reproducción).
2. Plataforma no soportada o bloqueada → `incompatible`. Arquitectura distinta → `incompatible`.
3. Versión instalada revocada → `revocada`. Por debajo del mínimo → `requiere_intermedia`.
4. Catálogo más nuevo → `actualizar`; igual → `al_dia`; más antiguo → `mas_nueva_que_catalogo`.

`core/update/vectores.json` tiene 13 casos que se evalúan en Python y en Node con el mismo resultado.

### Integración con el actualizador de USBTV OS

`core/updater/usbtv_update.py` acepta `--catalogo`:
- rechaza instalar una versión revocada;
- rechaza instalar si el perfil del pendrive (`boot/device.json` → `perfil`) no está soportado o está bloqueado;
- **niega la vuelta atrás** (`volver`) a una versión revocada;
- si el manifiesto trae `perfiles`, el perfil del pendrive debe estar en la lista.

`operating-system/src/os/build_image.sh` escribe ahora `"perfil": "pc-x86_64-bios"` en `device.json`
(aplica a la próxima imagen; las imágenes 0.4.0 y 0.4.1 no lo tienen y por eso esa regla no se les aplica).

### Firma y claves

- Producción: `deploy.yml` genera el catálogo, lo firma con el secreto `USBTV_SIGNING_KEY`, lo verifica con
  `core/keys/usbtv-prod-ed25519.pub.b64` y vuelve a verificar la copia pública después de publicar.
  La clave privada nunca está en el repositorio.
- Pruebas: claves Ed25519 efímeras creadas en cada prueba. No se usa la clave de laboratorio ni la de producción.
- Pruebas: `tests/update/test_catalogo.py` (6) y `tests/updater/test_updater.py` (17, 5 nuevas), **simuladas**.

## 3. USBTV Apps (Tizen, Orsay, webOS, Android TV)

Son apps complementarias para televisores que ya son Smart TV. **No son evidencia de transformar un televisor
no Smart en Smart TV.**

- Listas: solo de `https://usbtv.win/listas/`, índice firmado y SHA-256 por lista (ya existía). No queda
  ninguna referencia a m3u.cl en el código de las apps.
- USBTV Core: `js/usbtv-update.js` identifica la plataforma con los ids de `compatibility/compat.json`
  (`samsung-tizen`, `samsung-orsay`, `lg-webos`, `android-tv`, o `navegador`). Se ve en Diagnóstico.
- USBTV Update: la app descarga el catálogo, lo verifica con las claves de `config.json` y muestra en
  Diagnóstico si hay versión nueva, si la instalada fue retirada o si su plataforma está bloqueada. Si no hay
  red o la firma falla, usa el último catálogo válido y lo dice. **No se reinstala sola.**
- Guardian: la tarjeta de cada canal muestra la calidad verificada (`HD`, `FHD`...).
- Pruebas (**simuladas**, Chromium de escritorio, no el navegador de un TV): `tests/html/test_resmart_tv.js`
  25/25 en los paquetes Tizen y webOS (2 comprobaciones nuevas), `test_orsay_mock.js` 11/11, estructura del APK 5/5
  (APK de prueba firmado con un almacén de claves desechable, no con el de publicación).

## 4. Pendiente y no verificado

- Ningún canal autorizado: las listas públicas siguen vacías.
- Ninguna app probada en un televisor ni en un dispositivo Android.
- La detección de Orsay por `Common.API` y la de Android por el puente `ReSmartAndroid` no se han observado
  en equipos reales.
- `usbtv-os` en el catálogo no tiene URL pública: la imagen supera el límite de 25 MiB por archivo de
  Cloudflare Pages.
