# Borrador: solicitud a SignPath Foundation (firma Authenticode gratuita para Windows)

Estado: **lista para enviar** (2026-12-06). El propietario decidió volver a la licencia MIT, que SignPath exige
(licencia aprobada por la OSI en todo el proyecto, https://signpath.org/terms). La envía el propietario: requiere su
cuenta y autenticación de dos factores. La aprobación queda a criterio de SignPath.

El formulario de https://signpath.org/apply.html se carga con JavaScript y no se pudo leer desde la sesión de trabajo:
los datos de abajo salen de los requisitos publicados en sus términos, no de los campos exactos del formulario.

| Dato | Valor |
|---|---|
| Proyecto | USBTV Instalador (parte de USBTV) |
| Repositorio | https://github.com/Artisarq/usbtv-platform |
| Página de descarga con descripción | https://usbtv.win/descargas#preparar-usb |
| Licencia | MIT (`LICENSE`) |
| Qué se firmaría | `USBTV-Instalador-<versión>.exe` (x64) y `USBTV-Instalador-<versión>-arm64.exe` |
| Cómo se compila | GitHub Actions, `.github/workflows/instalador-app.yml` (PyInstaller desde el código fuente, versiones fijas) |
| Ya publicado | Sí: prereleases `usbtv-instalador-1.2.0` y siguientes en GitHub Releases |
| Política de firma | Sección «Code signing policy» del README del repositorio y `documentation/firma-de-codigo.md` |
| Roles | Autor, revisor y aprobador: Artisarq. Todos con autenticación de dos factores en GitHub y en SignPath |
| Metadatos | ProductName «USBTV Instalador» y ProductVersion = versión publicada, fijados por `usb-creator/app/version_windows.py` y comprobados en CI |

Si se aprueba: el certificado sale a nombre de «SignPath Foundation», cada publicación necesita una aprobación manual
en SignPath y SmartScreen puede seguir avisando hasta que el programa gane reputación.
Integración prevista: acción `signpath/github-action-submit-signing-request` en el job `firmar-y-validar`, con el
secreto `SIGNPATH_API_TOKEN` (lo crea el propietario).
