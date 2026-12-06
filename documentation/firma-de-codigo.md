# Política de firma de código (Code signing policy): USBTV Instalador

Estado al 2026-12-06. Este documento dice qué firma lleva cada archivo publicado y qué firma **no** lleva.

## Qué se firma hoy y con qué

| Archivo | Firma | Qué garantiza | Qué NO garantiza |
|---|---|---|---|
| `USBTV-Instalador-<v>.dmg` (macOS) | Firma **ad hoc** de la app con [rcodesign](https://github.com/indygreg/apple-platform-rs) (Apache-2.0/MIT) | Que la app no cambió después de compilarse; Apple Silicon exige al menos esta firma para ejecutar. | No es firma de Apple: no hay Developer ID ni notarización. macOS avisa la primera vez (Privacidad y seguridad › Abrir igualmente). |
| `USBTV-Instalador-<v>.exe` y `-arm64.exe` (Windows) | Ninguna firma Authenticode reconocida | — | SmartScreen avisa la primera vez («Más información» › «Ejecutar de todas formas»). Con Control inteligente de aplicaciones activo, Windows 11 lo bloquea. |
| Todos, más `SHA256SUMS.txt` | SHA-256 y, cuando existe el secreto `MINISIGN_SECRET_KEY`, firma [minisign](https://github.com/jedisct1/minisign) (`.minisig`) | Que el archivo es el que publicó este proyecto. | No reemplaza la confianza de Apple ni de Microsoft: el sistema sigue avisando. |

Clave pública minisign: `RWRtfIqLkWCzUujSNL1K7peVATDwy8M1QcFzMuNgEtRphWfmQyeUggph` (archivo `usb-creator/app/minisign-instalador.pub`).

Verificar una descarga:

```
minisign -Vm USBTV-Instalador-<v>.dmg -P RWRtfIqLkWCzUujSNL1K7peVATDwy8M1QcFzMuNgEtRphWfmQyeUggph
shasum -a 256 -c SHA256SUMS.txt      # macOS / Linux
certutil -hashfile USBTV-Instalador-<v>.exe SHA256   # Windows
```

## Cómo se produce cada versión

1. `.github/workflows/instalador-app.yml` compila desde el código de este repositorio en máquinas de GitHub Actions (costo USD 0, repositorio público). Cada herramienta tiene versión fija y, si se descarga, SHA-256 fijo.
2. Pruebas: validación del código, autoprueba del ejecutable, ventana, instalación y desinstalación (macOS), grabación real en un disco **virtual** y rechazo del disco del sistema, verificación de la firma ad hoc y del .dmg, pip-audit de las dependencias de compilación.
3. `usb-creator/app/distribucion.py reunir` no deja publicar si falta una compilación, si la versión no coincide o si una prueba no pasó. Escribe `SHA256SUMS.txt`, `instalador.json` (commit, corrida, herramientas, firma) e `informe-calidad.md`.
4. Solo en `main`, y solo si todo lo anterior pasó, se publica la prerelease `usbtv-instalador-<v>` y se actualiza usbtv.win.
5. Rollback: Run workflow «Publicar usbtv.win» (`deploy.yml`) con `instalador_version` = una versión anterior. Las versiones anteriores no se borran.

## Claves

- Ninguna clave privada está en el repositorio. La clave minisign está en la carpeta local `USBTV/secrets/` del propietario y en el secreto de Actions `MINISIGN_SECRET_KEY`.
- Si alguna vez hay un certificado Authenticode propio, irá solo en los secretos `WINDOWS_PFX_BASE64` y `WINDOWS_PFX_PASSWORD`. Sin ellos, el workflow ensaya Jsign con un certificado efímero sobre una copia que no se publica.
- No se instalan certificados raíz en equipos de usuarios. No se desactiva Gatekeeper, SIP, SmartScreen ni Defender.

## Roles

- Autor, revisor y aprobador de publicaciones: Artisarq (propietario del repositorio). Cada publicación pasa por la fusión a `main`, que aprueba el propietario.
- Los cambios hechos por agentes de IA se proponen como pull requests y no se fusionan sin esa aprobación.

## Privacidad

La app muestra la política de privacidad antes de empezar. Solo con «Siguiente» envía un aviso anónimo de «pendrive preparado» a usbtv.win (sin IP guardada ni datos del equipo). Detalle: https://usbtv.win/api/politica.

## Firma reconocida: opciones evaluadas (costo USD 0)

- **macOS**: no hay opción gratuita. Developer ID y notarización requieren el Apple Developer Program (USD 99 al año). Sin eso, la firma ad hoc es lo máximo posible.
- **Windows: SignPath Foundation** firma gratis proyectos de código abierto. Exige una licencia aprobada por la OSI en todo el proyecto, sin componentes propietarios. El archivo `LICENSE` del repositorio es hoy propietario («Todos los derechos reservados», cambio del 2026-12-05), así que el proyecto **no cumple** ese requisito. Borrador de la solicitud: `documentation/signpath-solicitud.md`.
- Un certificado autofirmado no evita el aviso de SmartScreen en otros equipos, así que no se publica firmado con él.
