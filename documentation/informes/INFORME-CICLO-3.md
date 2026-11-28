# Informe ciclo 3 (v0.4.0), 2026-11-27: USBTV OS, listas firmadas, actualizaciones y TV piloto

Leyenda: **[H]** hecho comprobado aquí · **[S]** hipótesis · **[P]** pendiente real, con su bloqueo.
Tipos de prueba: simulada (PC), **emulada (QEMU)**, hardware equivalente, TV real. En este ciclo no hubo pruebas en hardware equivalente ni en TV real.

## 1. Resultado en una frase
USBTV OS 0.4.0 existe como imagen Android arrancable (x86_64) y arranca en QEMU desde un pendrive USB emulado hasta un launcher de TV manejable con teclado. El video no se ve en el emulador. El TV piloto Samsung UN28F4000AG no tiene ninguna vía documentada para arrancar o ejecutar código desde USB.

## 2. Nivel de madurez (sin inflar)
| Nivel | Estado | Evidencia |
|---|---|---|
| 0 Conceptual | Cumplido | `usbtv-os/README.md` |
| 1 Compilado | **Cumplido** | `usbtv-os/build.sh`, imagen `usbtv-os-0.4.0-x86_64.img` (SHA-256 `20ffad64…24b4`) |
| 2 Emulado | **Parcial** | Sí: arranque USB, interfaz, teclado, red, listas, recuperación. **No: video** |
| 3 Hardware equivalente | No alcanzado | No hay PC físico ni placa en el laboratorio |
| 4 TV real | No alcanzado | Ningún TV con vía de arranque USB documentada; el piloto no la tiene |
| 5 Smart TV funcional | No alcanzado | — |
| 6 Producto distribuible | No alcanzado | Faltan los niveles anteriores y las claves productivas |

## 3. Hechos comprobados [H]
### USBTV OS (prueba emulada: QEMU 8.2.2 TCG, sin KVM, 4 vCPU, 4 GB, pendrive en xHCI)
- Cadena de arranque SeaBIOS → SYSLINUX → Linux 6.8 → initramfs USBTV → Android 12 (AOSP `SP1A.210812.016.C2`, binarios de redroid, Apache-2.0). `evid-01`, `boot-final-produccion.log`.
- `sys.boot_completed=1` en 135 s. Durante el arranque se leyeron 362 MB del pendrive y se escribieron 66 MB. La RAM usada fue de unos 0,9 GB.
- El launcher propio es la pantalla de inicio. Se maneja con flechas, Enter, Esc y CH±. `evid-03`, `evid-10`, `evid-11`.
- La red se configura por DHCP.
- Listas firmadas desde un servidor local equivalente a usbtv.win: se mostraron 2 canales y se quitó un duplicado. Un canal caído se marca "[no disponible]" (`evid-04`, `evid-05`, `lab-server.log`). En el modo producción `usbtv.win` no resuelve, así que el launcher muestra el respaldo de caché.
- Recuperación: se instaló una actualización firmada pero rota en la ranura b. Falló 3 veces (kernel panic) y el sistema volvió solo a la ranura a, donde Android arrancó. Evidencia: `prueba-rollback-qemu.txt` y `boot-rollback.log`.
- El instalador grabó la imagen final en un pendrive virtual, la verificó por relectura (SHA-256 igual) y esa copia arrancó. Evidencia: `informe-preparacion.json` y `evid-08`.
### Pruebas automáticas (simuladas)
- Actualizaciones firmadas: 12/12. Se rechazan un archivo alterado, una firma inválida, una versión anterior, una arquitectura distinta y un tamaño distinto.
- Instalador: 14/14. Se rechazan un disco del sistema, un disco no USB, una partición, un disco demasiado grande y una confirmación incorrecta.
- App web ReSmart TV con listas firmadas: 23/23 en Chromium. Se rechazan una lista alterada, una firma mala y un serial antiguo. Sin conexión se usa la última lista válida.
- Motor de compatibilidad: OK.
- Sitio: ver la sección 6.
### Listas
- Las apps y el launcher solo leen `https://usbtv.win/listas/`. m3u.cl se eliminó del código y de `guardian.json`.
- Las listas publicadas en el sitio están **vacías**, porque no hay ningún canal verificado con autorización documentada.

## 4. Hipótesis [S]
- El video falla con `C2SoftAvcDec: graphic view map failed 14`. La causa probable es que el gralloc de redroid usa ashmem y el kernel 6.8 no tiene ashmem. No está comprobado.
- En hardware real el espejo de pantalla sería más rápido que en emulación. No está medido.
- Las velocidades USB 1.1, 2.0 y 3.0 del README son estimaciones, no mediciones.

## 5. Pendientes reales y bloqueos [P]
| Pendiente | Bloqueo concreto | Acción mínima |
|---|---|---|
| Compilar AOSP desde el código fuente | `android.googlesource.com` está bloqueado (403) en el laboratorio | Un entorno con acceso a AOSP y más de 250 GB de disco [S] |
| Video en USBTV OS | El decodificador falla en la emulación | Próximo ciclo: módulo ashmem o gralloc gbm con virtio-gpu |
| Nivel 3 (hardware equivalente) | No hay hardware | Que Manuel arranque el `.img` en un PC x86_64 en modo Legacy/CSM, opcional |
| ARM | No se construyó | Próximo ciclo (redroid también tiene arm64) |
| Integración productiva de listas | usbtv.win no resuelve desde el laboratorio y el sitio no está publicado | **Autorización de Manuel** para publicar en Cloudflare |
| Claves productivas | Solo existen claves de laboratorio | **Autorización de Manuel** para generar la clave productiva y guardarla fuera del repositorio |
| Guardian automático | El workflow está escrito pero no hay repositorio en GitHub | **Manuel** crea el repositorio; luego se agrega el secreto `USBTV_LISTAS_CLAVE` |
| Canales publicados | No hay autorizaciones documentadas | Autorizaciones de los titulares en `data_src/autorizaciones.json` |
| TV piloto | No hay vía USB documentada | Ver `documentation/tv-piloto-UN28F4000AG.md` |

## 6. Entregables
- `releases/ReSmartUSB-0.4.0.zip` y su `.sha256` (código, pruebas, documentación y evidencias, sin la imagen de disco).
- Imagen comprimida `usbtv-os-0.4.0-x86_64.img.zst` (530 MB) con su `.sha256`, en `USBTV-entrega/usbtv-os-0.4.0/`. Se distribuye aparte porque pesa 2,26 GB sin comprimir.
- `usbtv-os/README.md`, `documentation/manual-instalacion-usbtv-os.md`, `documentation/manual-recuperacion.md`, `documentation/tv-piloto-UN28F4000AG.md`.
- Evidencias: `tests/results/usbtv-os/`. Las capturas evid-07 y evid-09 salieron en negro y se dejaron con ese nombre.
- Matriz: `compatibility/compat.json` y `USBTV-site/docs/MATRIZ-COMPATIBILIDAD.md`.
- Workflow: `.github/workflows/guardian.yml`.

## 7. Seguridad de claves
- La clave Ed25519 de laboratorio está en `ReSmartUSB-claves/lab/`, fuera del ZIP. La clave pública de laboratorio va en `config.json` y en la imagen, marcada como LABORATORIO.
- No se generó ninguna clave productiva. Ninguna clave privada está en el ZIP, el sitio ni los registros.
- No se publicó nada en Cloudflare ni se tocó el DNS.
