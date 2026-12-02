# USBTV Installer con interfaz gráfica (2026-11-30)

Responde a la sección 15 de la directriz de Manuel (30-nov). Amplía el instalador existente; no reemplaza nada:
`usbtv_installer.py`, `resmart_creator.py` y los asistentes de `PREPARAR-USB.md` siguen funcionando por separado.

## Cómo se abre
| Sistema | Archivo | Qué pasa |
|---|---|---|
| macOS | `USBTV-Installer.command` (clic derecho > Abrir) | Pide la contraseña y abre el navegador. Grabación **experimental** (sin prueba en Mac real). |
| Linux | `sh usbtv-installer.sh` | Igual, con `sudo`. |
| Windows | `USBTV-Installer.cmd` | Con Python 3.8+: interfaz gráfica; la grabación la hace Rufus 4.16. Sin Python: asistente de Rufus. |

Arquitectura: `installer_gui/servidor.py` levanta un servidor solo en `127.0.0.1`, puerto al azar, con un código de
sesión aleatorio en la dirección (se borra del historial al cargar). Toda la API exige ese código en una cabecera y
rechaza cualquier `Host` que no sea el local (defensa contra DNS rebinding). CSP `default-src 'self'`. Sin
dependencias fuera de la biblioteca estándar de Python; la interfaz es HTML/CSS/JS sin bibliotecas.

## Lo que pide la sección 15, punto por punto
| Pedido | Dónde | Estado |
|---|---|---|
| Seleccionar fabricante y modelo | paso 1, datos de USBTV Core (`compat.json`, 21 registros) | Hecho |
| Identificar el perfil de hardware | paso 2: plataforma, SoC, CPU, arquitectura, RAM, flash, firmware, bootloader, USB, conectividad. Lo que no está verificado se lista como "Sin dato verificado" | Hecho |
| Consultar compatibilidad | paso 2: estado de USBTV Core + qué puede preparar el instalador (imagen, archivos o nada, con el motivo) | Hecho |
| Seleccionar la versión de USBTV OS | paso 3: versión del perfil (hoy solo existe 0.4.0 x86_64) | Hecho, una sola versión existente |
| Descargar archivos | descarga con verificación SHA-256; se reanuda desde caché `~/USBTV-descargas` | Hecho (la URL aún no está publicada) |
| Verificar firmas y hashes | Ed25519 de `preparar.json.sig` con las claves de `claves-publicas.json` (Python puro, `ed25519_puro.py` de USBTV Update); firma inválida bloquea todo | Hecho; el manifiesto real aún **no está firmado** |
| Detectar pendrives | Linux `lsblk`, macOS `diskutil -plist`, Windows `Get-Disk` | Hecho (Windows y macOS solo con datos simulados) |
| Proteger discos internos | no USB, internos, con `/` `/boot` `/home`, disco físico del sistema (APFS incluido), `IsBoot/IsSystem`, más chicos que la imagen o de más de 256 GB: ni se ofrecen | Hecho |
| Confirmación antes de formatear | casilla "es experimental" + escribir exactamente `BORRAR <disco>`; el servidor revalida disco y texto | Hecho |
| Preparar almacenamiento / copiar o escribir imágenes | modo imagen (grabación directa) y modo archivos (copia sin formatear a FAT32/exFAT, `resmart_creator`) | Hecho |
| Verificar el contenido | relee todo el pendrive y compara SHA-256 (imagen) o `SHA256SUMS` (archivos) | Hecho (en Windows verifica Rufus) |
| Instrucciones personalizadas | por modelo y perfil; se muestran y se guardan en `INSTRUCCIONES-<modelo>.txt` | Hecho |
| Diagnóstico | sistema, Python, modo de grabación, administrador, herramientas, firma, caché, USBTV Core, prueba de la URL de descarga | Hecho |
| Recuperación | pasos por tipo de paquete y cómo devolver el pendrive a uso normal en cada sistema | Hecho |
| No presentar imágenes experimentales como funcionales | el TV piloto aparece como "Nada que preparar todavía"; la imagen PC se marca Experimental y exige aceptarlo | Hecho |

## Pruebas (todas simuladas)
`evidence/installer-gui/resultados-*.txt` y capturas `installer-gui-*.png`:
- `tests/installer/test_installer_gui.py`: 19 pruebas (motor, firmas válida/inválida/ausente con clave efímera,
  discos, Get-Disk simulado, servidor: sin código 403, host ajeno 403, rutas fuera de `web/` 404, preparar mal confirmado 409).
- `tests/html/test_installer_gui.js`: 38 comprobaciones en Chromium a 390 y 1280 px, incluida la **grabación de la
  imagen real 0.4.0 (2,26 GB) en un archivo** que hace de pendrive, con relectura OK.
- Escáner avoid-ai-design v0.5.0: 0 hallazgos.

**No probado:** Windows (Get-Disk real, Rufus, `.cmd`), macOS real, ningún pendrive físico, ningún televisor.
No sé si `Get-Disk` necesita permisos de administrador en todas las versiones de Windows.

## Estado al 2026-12-01
- **Versión:** el instalador usa USBTV OS **0.4.1** (la más reciente; corrige la reproducción de video). Partes unidas
  y verificadas: comprimida `5fe5805e…849448` (528 913 154 bytes), descomprimida `6b60c40b…f75776` (2 261 778 432 bytes).
- **Firma:** `usb-creator/preparar.json.sig` es una firma Ed25519 con la clave de producción `usbtv-prod-2026`, hecha en
  local con autorización de Manuel (30-nov). La clave privada no está en el repositorio. La pública derivada coincide con
  `core/keys/usbtv-prod-ed25519.pub.b64`. La prueba `test_09b` falla si alguien edita `preparar.json` sin volver a firmarlo.
- **Alojamiento:** Manuel eligió GitHub Releases (etiqueta `usbtv-os-0.4.1`). Esta sesión no tiene permiso para crear
  releases ("Creating, editing, or deleting releases is not permitted for this session type", HTTP 403). Queda preparado
  `.github/workflows/publicar-imagen.yml` (Run workflow): une las partes de la rama temporal `artefactos/usbtv-os-0.4.1`,
  verifica la firma y cada SHA-256, publica la prerelease, la descarga para comprobarla y borra la rama.
- **Publicada (2026-12-02):** Manuel ejecutó el workflow (run 46935372131, verde). Prerelease
  https://github.com/Artisarq/usbtv-platform/releases/tag/usbtv-os-0.4.1. Comprobado después desde fuera: la descarga
  sin autenticación da el SHA-256 del manifiesto, `preparar.json` publicado es idéntico al firmado y
  `preparar_usb.descargar()` baja y verifica la imagen. La comprobación de la URL en Diagnóstico usaba HEAD, que los
  enlaces firmados de GitHub responden con 401; ahora pide solo el primer byte (GET con `Range`) y da 206.
- **Paquetes del modo archivos:** los ZIP no incluyen `releases/` ni `launcher/build/`, así que fuera de la carpeta del
  proyecto ese modo muestra "Falta para poder prepararlo". Dentro del proyecto funciona (probado con `lab-linux-fb`).
