# ReSmart USB, versión 0.3.0 (ciclo 2 ampliado: 2010 en adelante, varias marcas; experimental)

Objetivo: convertir un televisor LCD en Smart TV con un pendrive convencional, usando solo el hardware del televisor, sin modificar el firmware y con TV gratuita autorizada.

**Estado real:** todavía no hay ningún televisor verificado. USBTV OS 0.4.0 (Android x86_64) arranca en QEMU desde un pendrive emulado (nivel 1 cumplido, nivel 2 parcial: sin video). Todo lo demás se probó en simulación o emulación. Ver `INFORME-CICLO-3.md` (y los informes anteriores).

## Contenido
| Directorio | Qué es | Estado |
|---|---|---|
| `compatibility/` | ReSmart Compatibility Engine (SQLite + evidencia) | Funciona y tiene pruebas |
| `launcher/` | Hello World nativo en C para Linux con framebuffer | Compila para 4 arquitecturas y pasa las pruebas en QEMU. Sin TV |
| `platforms/web-tv/app/` | App ReSmart TV (IPTV con control remoto) para Samsung Tizen y LG | 18/18 en Chromium de escritorio. Sin firmar y sin TV |
| `platforms/samsung-tizen/`, `platforms/lg-webos/`, `platforms/samsung-orsay/` | Manifiestos por plataforma y Hello World de Tizen | Sin TV. Orsay: 11/11 con APIs simuladas |
| `platforms/android-tv/` | App Android TV (WebView) y `build_apk.py`, que genera el APK sin el SDK de Google | APK válido estructuralmente (12/12). No probado en un dispositivo |
| `releases/samsung-orsay/`, `releases/android-tv/` | Paquetes listos para el pendrive (`bash scripts/build_releases.sh`) | Sin TV |
| `iptv/` | ReSmart IPTV Engine (biblioteca Python) | Funciona y tiene pruebas |
| `channel-guardian/` | Agente de verificación de canales | Funciona contra HLS local. Sin acceso a m3u.cl desde el laboratorio |
| `usb-creator/` | Preparación del pendrive (CLI) | Funciona y tiene pruebas. Sin interfaz gráfica |
| `tests/`, `scripts/` | Laboratorio y pruebas | `bash scripts/run_all_tests.sh` |
| `documentation/` | Investigación, validación física, manuales y limitaciones | |

## Inicio rápido (desarrollo)
```
python3 -m pip install ziglang          # compilador cruzado
bash launcher/build.sh
python3 compatibility/engine.py init && python3 compatibility/engine.py export compatibility/compat.json
python3 channel-guardian/guardian.py run --config channel-guardian/guardian.json --out guardian-out
python3 usb-creator/resmart_creator.py dispositivos
python3 scripts/build_tv_apps.py --m3u guardian-out/ultima_lista_funcional.m3u
bash scripts/build_releases.sh          # carpeta Orsay + APK (necesita JDK; descarga 2 jar de Maven Central)
bash scripts/run_all_tests.sh
```
Requisitos: Python 3.8+, JDK 11+ (para el APK), ffmpeg (para el Guardian) y, para el laboratorio, qemu-user-static y node con Playwright.
