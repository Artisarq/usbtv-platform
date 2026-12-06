# Borrador: solicitud a SignPath Foundation (firma Authenticode gratuita para Windows)

Estado: **no enviable hoy**. Requisito que falla: SignPath Foundation exige que todo el proyecto use una licencia
aprobada por la OSI y sin partes propietarias (https://signpath.org/terms). El `LICENSE` del repositorio dice
«Todos los derechos reservados» desde el 2026-12-05. Solo el propietario puede decidir cambiar la licencia.

El formulario de https://signpath.org/apply.html se carga con JavaScript y no se pudo leer desde la sesión de trabajo:
los datos de abajo salen de los requisitos publicados en sus términos, no de los campos exactos del formulario.

| Dato | Valor |
|---|---|
| Proyecto | USBTV Instalador (parte de USBTV) |
| Repositorio | https://github.com/Artisarq/usbtv-platform |
| Página de descarga con descripción | https://usbtv.win/descargas#preparar-usb |
| Licencia | **Pendiente**: debe ser OSI (por ejemplo MIT, como tuvo el repositorio hasta el 2026-12-05) |
| Qué se firmaría | `USBTV-Instalador-<versión>.exe` (x64) y `USBTV-Instalador-<versión>-arm64.exe` |
| Cómo se compila | GitHub Actions, `.github/workflows/instalador-app.yml` (PyInstaller desde el código fuente, versiones fijas) |
| Ya publicado | Sí: prereleases `usbtv-instalador-1.2.0` y siguientes en GitHub Releases |
| Política de firma | `documentation/firma-de-codigo.md`; hay que publicarla también en la página de inicio del proyecto con el título «Code signing policy» y la mención «Free code signing provided by SignPath.io, certificate by SignPath Foundation» |
| Roles | Autor, revisor y aprobador: Artisarq. Todos con autenticación de dos factores en GitHub y en SignPath |
| Metadatos | Nombre de producto y versión dentro del .exe (hoy PyInstaller no los fija: se agrega un archivo de versión cuando se apruebe) |

Si se aprueba: el certificado sale a nombre de «SignPath Foundation», cada publicación necesita una aprobación manual
en SignPath y SmartScreen puede seguir avisando hasta que el programa gane reputación.
Integración prevista: acción `signpath/github-action-submit-signing-request` en el job `firmar-y-validar`, con el
secreto `SIGNPATH_API_TOKEN` (lo crea el propietario).
