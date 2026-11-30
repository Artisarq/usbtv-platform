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

## Impedimentos reales que quedan
1. **Firmar `preparar.json`.** El código verifica firmas, pero firmar requiere una clave privada que está en
   `secrets/`, y tengo instrucción de no tocar esa carpeta. Acción mínima: `python3 website/tools/sign_updates.py sign --privada <clave> --archivo usb-creator/preparar.json`
   (deja `preparar.json.sig`, mismo formato que verifica el instalador). Si se usa la clave de laboratorio, agregar su
   clave pública a `installer_gui/claves-publicas.json`.
2. **Alojar la imagen** (530 MB; Cloudflare Pages acepta hasta 25 MiB por archivo). Sin eso la descarga
   automática da 404 y la interfaz lo dice; con la imagen ya descargada funciona.
3. **Paquetes del modo archivos**: los ZIP no incluyen `releases/` ni `launcher/build/`, así que fuera de la carpeta
   del proyecto ese modo muestra "Falta para poder prepararlo". Dentro del proyecto funciona (probado con `lab-linux-fb`).
