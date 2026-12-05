# NOTBROWSER_ARCHITECTURE.md · NotBrowser 1.0.0-alpha.1

Componente 21 de USBTV OS 1.0 Alpha (secciones 136-145 y 151 de la directiva LB-2026-12-05c; R076-R085; D66-D72).
Fecha: 2026-12-05. Estado general: **En pruebas** (desarrollo + emulación). Nada verificado en hardware real.

## 1. Qué es y qué no es

- Es una app Android (`win.usbtv.notbrowser`) que muestra un **escritorio web liviano local**: fondo, iconos, ventanas, barra de tareas y reloj. Abre sitios reales con el motor WebView de Android y accede a Google Drive desde el icono **MI PC** con OAuth oficial.
- No es un sistema operativo invitado ni una imagen de Windows. No sustituye a Android, al Entry Launcher ni al Boot Manager. MI PC no es un disco local: los archivos del equipo están en el icono separado **Archivos locales**.
- No promete compatibilidad universal con sitios web.

## 2. Arquitectura

```
USBTV Launcher ──intent local win.usbtv.notbrowser.OPEN (extra "url")──▶ NotBrowserActivity (Android)
                                                                          │
   ┌──────────────────────────────────────────────────────────────────────┴─────────────────────────────┐
   │ WebView "escritorio"  https://appassets.androidplatform.net/notbrowser/index.html (assets del APK)  │
   │   desktop.js · wm.js (ventanas) · focus.js (D-pad) · keyboard.js (teclado virtual) · store.js       │
   │   url.js (validación) · host.js (adaptador) ── puente NotBrowserNative (solo esta página) ──┐       │
   └────────────────────────────────────────────────────────────────────────────────────────────┼───────┘
        capa nativa encima del escritorio: un WebView AISLADO por ventana de navegador ◀────────┤ surfaceOpen/Bounds/Visible/Close
        (sin puente, sin archivos, TLS estricto, solo http/https)                               │
        DriveController ─ GoogleOAuth (flujo TV / código+PKCE) ─ DriveApi v3 ─ TokenVault ◀─────┤ driveStatus/Connect/List/Open
        Descargas: consentimiento → ACTION_CREATE_DOCUMENT (selector Android) ◀─────────────────┤ downloadAccept/Cancel
        Archivos locales: ACTION_OPEN_DOCUMENT ◀────────────────────────────────────────────────┤ pickLocalFile/openLocal
        Diagnóstico: Log "NotBrowser" pasado por Redact ◀───────────────────────────────────────┘ log
```

Decisión de arquitectura (D-NB-01, ver `research/WASM_PROTOTIPOS.md`): escritorio web local como base en todos los perfiles; emulación Wasm (v86) opcional solo en el perfil de laboratorio.

Navegación (sección 138): no se usan iframes para sitios externos. Cada ventana de navegador reserva un rectángulo en el escritorio y la app coloca encima un WebView nativo del mismo tamaño. Minimizar o tapar la ventana oculta y pausa ese WebView; cerrarla lo destruye y libera su memoria. En la vista previa fuera de Android (sin puente) los sitios se abren en otra pestaña y se dice en pantalla.

## 3. Contratos (sección 143)

| Contrato | Implementación |
|---|---|
| Launcher → NotBrowser | Intent explícito `win.usbtv.notbrowser.OPEN` con `setPackage`, extra `url` opcional (solo http/https). Entrada "NotBrowser" en el menú del launcher. También aparece en Aplicaciones (LAUNCHER/LEANBACK_LAUNCHER). |
| Escritorio → motor web aislado | `surfaceOpen(id, url, rect, privada)`, `surfaceBounds`, `surfaceVisible`, `surfaceClose`, `surfaceBack/Forward/Reload`, `surfaceFocus`. Eventos `nav`, `error`, `download-request`. |
| MI PC → adaptador OAuth/Drive | `driveStatus/Connect/Cancel/Disconnect/List/Open`, `importOAuthConfig`. Eventos `drive` con estado, cuenta (etiqueta) y metadatos. Nunca tokens. |
| Descargas → selector Android | `download-request` → diálogo de consentimiento → `downloadAccept(id, límite)` → `ACTION_CREATE_DOCUMENT` → progreso/cancelación → borrado del parcial. |
| Diagnóstico → registro redactado | `log()` → `Redact.apply` → logcat etiqueta `NotBrowser`. |

Esquema de datos: `data/schema.sql` (desktop_preference, bookmark, window_state, download, oauth_connection, browser_test). Tokens fuera de toda base exportable.

## 4. Perfiles y presupuesto de recursos (R083, sección 142)

Fijados antes de las pruebas en `desktop/profiles.json`:

| Perfil | RAM total | Ventanas | Páginas activas | Presupuesto app | Descarga máx. | Wasm |
|---|---|---|---|---|---|---|
| laboratorio-x86_64 | ≥ 3 GiB (QEMU) | 6 | 3 | 600 MiB | 512 MiB | evaluación |
| tv-estandar | ≥ 1,5 GiB | 4 | 2 | 350 MiB | 256 MiB | no |
| tv-ligero | ≥ 768 MiB | 2 | 1 | 220 MiB | 128 MiB | no; modo liviano forzado |
| tv-nano | < 768 MiB | 1 | 1 | 160 MiB | 64 MiB | no; modo liviano forzado |

Las páginas que exceden el límite o quedan en segundo plano con memoria alta se suspenden (se cierra su WebView y se conserva solo la dirección) y se ofrecen para reanudar. Con memoria crítica (`onTrimMemory`) se suspenden todas y se detiene la emulación. Los perfiles tv-* son presupuestos de diseño: ningún TV físico ejecutó NotBrowser.

Limitación de medición [H]: `getProcessMemoryInfo` mide el proceso de la app; el proceso de render del WebView corre aparte y se mide en el laboratorio con `dumpsys meminfo` (prueba N05).

## 5. Control remoto y entradas (R082)

Flechas: navegación espacial con un solo foco. OK: abrir. Atrás: cierra teclado o diálogo, vuelve a los iconos, retrocede dentro de una página. Menú o botón azul: cambia de ventana o saca el control de una página. «Entrar a la página» pasa el D-pad al sitio. Teclado virtual propio para direcciones y búsquedas. Teclado físico: Ctrl+L, Ctrl+T, Ctrl+W, Ctrl+D, Ctrl+H, Ctrl+M, Ctrl+Tab, Alt+←/→, F5. Mouse compatible, nunca obligatorio. Texto ≥ 22 px a 1280×720 y escala 100/125/150 %.

## 6. Construcción e integración

- APK: `python3 notbrowser/android/build_notbrowser.py --tools DIR --keystore KS --out NotBrowser.apk` (sin SDK de Google; misma cadena verificada que el launcher). Antes: `python3 notbrowser/wasm-guest/fetch_v86.py` (v86 y BIOS con SHA-256 fijado).
- Imagen: `NOTBROWSER_APK=... operating-system/src/os/rebuild_from_base.sh ...` instala `system/app/NotBrowser/NotBrowser.apk`. Sin la variable el script avisa que la imagen no cumple R076.
- CI: `.github/workflows/usbtv-os-alpha.yml` compila NotBrowser con claves efímeras y lo incluye en la imagen; `.github/workflows/notbrowser.yml` ejecuta las pruebas de escritorio y JVM.
- Actualización y recuperación: NotBrowser viaja dentro de `system.img`, así que se actualiza con la imagen firmada (ranura A/B) y vuelve a la versión anterior si la nueva no arranca 3 veces. «Restablecer escritorio» recupera preferencias sin tocar Drive.

## 7. Configurar MI PC con Google (lo hace el propietario, costo USD 0)

1. En https://console.cloud.google.com crear un proyecto, habilitar "Google Drive API" y configurar la pantalla de consentimiento en modo **Prueba** con su cuenta como usuario de prueba.
2. Crear credenciales → ID de cliente OAuth → tipo **TV y dispositivos de entrada limitada**. Descargar el JSON.
3. Guardar ese JSON como `notbrowser-oauth.json` en la carpeta USBTV del Mac (nunca en GitHub) y copiarlo al pendrive en `/usbtv/config/` o importarlo desde MI PC → «Importar configuración OAuth…».
4. Ámbitos que la app pedirá: `openid`, `email`, `drive.file`.

## 8. Estado por requisito (05-dic-2026)

| Req. | Estado | Evidencia | Falta |
|---|---|---|---|
| R076 obligatorio | En pruebas | APK en la imagen; T21/N00-N01 en QEMU | Hardware real |
| R077 escritorio | En pruebas | 40/40 pruebas Chromium; capturas QEMU | Hardware real |
| R078 MI PC | En pruebas | modal + modo enlace en QEMU (N08); modo API en JVM | Prueba con Google real |
| R079 OAuth oficial | Bloqueado con evidencia (parcial) | 20/20 JVM: PKCE, state, flujo TV | Cliente OAuth del propietario y cuenta de prueba |
| R080 navegación real | En pruebas | N02-N04 en QEMU con WebView de la imagen | HTTPS a Internet desde el TV; hardware real |
| R081 aislamiento y privacidad | En pruebas | OAUTH_SEGURIDAD.md; N10; TF101/TF102 | Auditoría externa; hardware real |
| R082 control remoto | En pruebas | pruebas D-pad en Chromium; teclas en QEMU | Control remoto IR real de un TV |
| R083 recursos por perfil | En pruebas | profiles.json fijado; N05/N06 | Medición en perfiles físicos |
| R084 investigación Wasm | Parcial (medido en Chromium de laboratorio) | research/WASM_PROTOTIPOS.md + mediciones | Medición en Android/TV |
| R085 trazabilidad | En pruebas | registros RF097-RF136 con evidencia | Casos TF/TNF completos para todo el catálogo |
