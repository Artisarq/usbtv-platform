# USBTV Platform

Objetivo: ejecutar software desde un **pendrive conectado directamente al USB de un televisor LCD**, con el hardware original del TV.
**Estado real (2026-11-28):** ningún televisor verificado físicamente. Lo que funciona está probado en simulación o emulación (QEMU) y se indica así en cada componente.

| Carpeta | Componente |
|---|---|
| `core/` | Firma Ed25519 (`sign/`), actualizaciones A/B (`updater/`), claves públicas y rotación (`keys/`), Artifact Manager (`artifacts/`) |
| `operating-system/` | USBTV OS 0.4.0 x86_64 (Android 12 reducido; **experimental**, no corre en TV) |
| `launcher/` | Hello World nativo estático (armv6, armv7hf, mipsel, aarch64, x86_64) |
| `platform-adapters/` | App ReSmart TV para Samsung Orsay/Tizen, LG NetCast/webOS, Android TV |
| `firmware-registry/` | Biblioteca de modelos, chipsets y firmware con fuentes verificables |
| `compatibility/` | Motor de compatibilidad (estado derivado de evidencia) |
| `usb-creator/` | Instalador seguro de imágenes y paquetes en pendrive |
| `iptv-engine/` | M3U/HLS/XMLTV |
| `channel-guardian/` | Verificación real de canales (decodifica con ffmpeg) |
| `website/` | Sitio usbtv.win (estático) + API (Cloudflare Pages Functions + D1) |
| `infrastructure/` | Esquema D1, sincronización repo → D1, pruebas de la API |
| `tests/` | Pruebas automáticas; `tests/results/` evidencias |
| `documentation/` | Manuales e informes por ciclo |
| `releases/` | `artifacts.json` (metadatos firmados de cada artefacto; los binarios van en GitHub Releases) |

Estado del trabajo: `PROJECT_STATE.json`, `TASK_QUEUE.json`, `BLOCKERS.json`, `EXECUTION_LOG.jsonl`, `DECISIONS.md`, `TEST_RESULTS.json`, `DEPLOYMENT_STATUS.json`.

## Probar
```
pip install cryptography
python3 -m unittest tests/core/test_core.py tests/iptv/test_iptv.py tests/compat/test_compat.py
python3 firmware-registry/tools/registry.py validar
(cd infrastructure && npm ci) && bash infrastructure/test_api_local.sh
```
Clave pública de firma: `core/keys/usbtv-prod-ed25519.pub.b64`. Las claves privadas nunca están en este repositorio.

## Licencia

MIT (archivo `LICENSE`). El 2026-12-05 el archivo pasó a «Todos los derechos reservados» y el 2026-12-06 el propietario decidió volver a MIT para poder postular a la firma gratuita de SignPath Foundation.

## Code signing policy (política de firma de código)

Detalle completo en [`documentation/firma-de-codigo.md`](documentation/firma-de-codigo.md).

- Hoy: el .dmg de macOS lleva firma **ad hoc** (rcodesign), no es firma de Apple ni está notarizado; los .exe de Windows no llevan firma Authenticode reconocida. Todos los archivos traen SHA-256 y firma minisign.
- Solicitado el 2026-12-07: firma Authenticode gratuita para proyectos de código abierto de SignPath Foundation. **Todavía no aprobada.** Si se aprueba: «Free code signing provided by [SignPath.io](https://signpath.io), certificate by [SignPath Foundation](https://signpath.org)».
- Roles: autor, revisor y aprobador de cada publicación: Artisarq (propietario del repositorio, con autenticación de dos factores).
- Se firma solo lo que compila `.github/workflows/instalador-app.yml` desde este repositorio.
- Privacidad: la app USBTV Instalador solo envía un aviso anónimo de «pendrive preparado» si se acepta la política de privacidad al iniciarla (https://usbtv.win/api/politica). No transfiere otra información.
