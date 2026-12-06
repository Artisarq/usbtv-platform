# Decisiones técnicas

| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-11-28 | Monorepo `usbtv-platform` en vez de 10 repositorios | Pedido explícito de Manuel; un solo CI y pruebas cruzadas del protocolo de listas/firma entre componentes |
| 2026-11-28 | Imagen grande en partes de 64 MB | La copia de 530 MB en un solo archivo no persistió en la carpeta compartida; GitHub Releases admite archivos de hasta 2 GiB, pero las partes también sirven allí |
| 2026-11-28 | Ed25519 para todas las firmas (listas, updates, manifiestos, artefactos) | Ya implementado en Java, JS y Python; una sola clave productiva con rotación documentada (`core/keys/ROTACION.md`) |
| 2026-11-28 | La clave de laboratorio deja de ser confiable en la app | Su privada está en la carpeta compartida; solo para pruebas |
| 2026-11-28 | `build_releases.sh` ya no crea un keystore nuevo si falta | Crear uno nuevo cambia la identidad del APK sin aviso |
| 2026-11-28 | Un archivo .sha256 no cuenta como artefacto | El Artifact Manager exige copia persistente verificada |

## 2026-11-28: los ZIP de ReSmart USB se versionan en git; los Releases se crean desde Actions
- Hecho: el proxy de esta sesión rechaza crear releases ("Creating, editing, or deleting releases is not permitted for this session type", HTTP 403).
- Hecho: website/build.py exige los ZIP en releases/ y en CI no estaban (estaban en .gitignore).
- Decisión: se versionan releases/ReSmartUSB-*.zip y sus .sha256 (4,2 MB en total, revisados sin claves privadas).
  La imagen de USBTV OS (530 MB comprimida) no se versiona: queda en /mnt/project-files/USBTV-entrega con SHA-256 por parte.
- .github/workflows/release.yml crea el Release al empujar la etiqueta vX.Y.Z, verifica el SHA-256 y no reemplaza un release existente.

## 2026-12-04: línea base LB-2026-12-04 (enmienda constitucional E01)
- Hecho: el USBTV_MASTER_DIRECTIVE.md de 100 secciones citado por la enmienda no existe en el Mac, en el repo ni en el proyecto (evidence/governance/busqueda-directiva-original.md).
- Decisión: USBTV_MASTER_DIRECTIVE.md se genera desde el texto literal de las 15 directivas del propietario (governance/fuentes/) con `governance/build_directive.py`. Las cláusulas que la enmienda cambia se anotan entre ⟦ ⟧ en lugar de borrarse, para conservar la trazabilidad (E01§3) sin dejar instrucciones contradictorias vigentes (R061).
- Decisión: R001-R050 quedan "Bloqueado con evidencia" hasta tener el original; no se reconstruyen de memoria.
- Decisión: en la copia pública se reemplaza la ruta local del propietario por un marcador; la copia del Mac conserva el texto completo.
- La auditoría `scripts/audit_governance.py` corre en CI (`.github/workflows/gobernanza.yml`). PENDIENTE y NO_VERIFICABLE no rompen el CI; FALLA sí.

## 2026-12-05: línea base LB-2026-12-05 (especificación integral O01)
- Hecho: el 05-dic el propietario subió `USBTV_Especificacion_Integral.docx` (SHA-256 61e31081…d2a4). Contiene S001–S100 con prueba T001–T100, R001–R062 con trazabilidad, entregables D01–D58, 12 Quality Gates (G0–G11), 12 líneas de desarrollo, 112 capturas previstas e historias HU01–HU14.
- Hecho: el propio documento dice que consolida lo "presente en la conversación" y que no es una certificación. Resume las 100 secciones; no es su texto literal original.
- Decisión: se incorpora como fuente O01 (texto literal en `governance/fuentes/O01.txt`, datos estructurados en `governance/especificacion.json`). Las secciones S001–S100 de O01 pasan a ser las canónicas; las cláusulas de las directivas textuales se renumeran C001…
- Decisión: R001–R050 pasan de "Bloqueado con evidencia" a "En auditoría": el documento los declara "no auditado" y ninguno se da por cumplido.
- Decisión: las comprobaciones de la auditoría se renombran A01–A17 para no confundirlas con las Quality Gates G0–G11. A14 verifica los conteos contra O01; A17 verifica que R001–R062 tracen a secciones existentes.
- 2026-12-05 (verificación R001–R050): se revisó cada requisito contra el repositorio, las pruebas, las corridas de Actions y la release. Resultado en `governance/REQUIREMENTS_TRACEABILITY_MATRIX.json` (generado por `governance/verificacion_r001_r050.py`): 9 Cumplido, 31 Parcial, 10 Pendiente, 0 en hardware real. El estado global sigue "En auditoría".

## 2026-12-05: línea base LB-2026-12-05b (directiva oficial O02)
- Hecho: a las 14:41 UTC el propietario entregó `USBTV_MASTER_DIRECTIVE.md` y escribió "Considera este documento como el oficial de 100 secciones". El propio documento dice que es una reconstrucción normativa hecha desde el historial y la especificación O01.
- Hecho (comparación automática, `governance/directiva_oficial.py`): obligación, prueba T y aceptación de S001–S100, R001–R062 y D01–D58 son idénticos a O01. O02 agrega un "Procedimiento de ejecución" por sección, la Parte III (secciones 121–135), R063–R075 y D59–D65. No hay secciones numeradas 101–120.
- Decisión: O02 es la fuente oficial de S001–S100 (Parte 3c, con su procedimiento) y de 121–135 (Parte 3d). O01 se conserva como antecedente literal en la Parte 6. E01 se conserva y prevalece en lo que O02 resume de ella.
- Decisión: R063–R075 quedan "En auditoría". O02 no asigna una sección a cada uno; se registra literal su indicación ("S023–S025, S044–S52, S82–S94 y S99 según corresponda") en lugar de inventar un mapeo.
- Decisión: la verificación se rehízo contra los criterios de O02. Como la aceptación de R001–R050 no cambió, sus resultados se mantienen; se agregaron R063–R075. Nueva comprobación A18.

## 2026-12-05: USBTV Instalador como app de un clic (.dmg en macOS, .exe en Windows)
- Hecho: el propietario descargó el asistente de macOS y vio 15 archivos sueltos (.py, .command, .json, installer_gui/); un usuario común no sabe cuál abrir. Pidió un .dmg en Mac y un .exe en Windows que detecten el pendrive y lo dejen listo.
- Alternativas comparadas: (a) PyInstaller + Tk reutilizando usbtv_installer.py (filtros de disco ya probados), (b) Electron/Tauri (otra pila, más pesado o con Rust), (c) Platypus/AppleScript solo para Mac, (d) seguir con Rufus en Windows. Elegida (a): mismo código de seguridad en los dos sistemas, Python 3.14 trae zstd en la biblioteca estándar (sin dependencias nativas), Tk viene con Python y los runners de GitHub (macOS y Windows) son gratuitos.
- Windows deja de depender de Rufus: la app limpia el disco con diskpart y escribe en \\.\PhysicalDriveN. Para que Windows no monte particiones a medio grabar, se escribe todo menos el primer MiB, se comprueba el SHA-256 y al final se escribe la tabla de particiones. Si la comprobación falla, el pendrive queda sin tabla de particiones.
- macOS: la ventana corre sin privilegios; la grabación la hace el mismo ejecutable con `--escribir`, lanzado con `osascript ... with administrator privileges` (ventana de contraseña del sistema). Ese proceso vuelve a leer el manifiesto firmado y a revisar el disco antes de escribir.
- Sin firma de Apple (USD 99/año) ni certificado de Windows: Gatekeeper y SmartScreen avisan la primera vez. Se documenta cómo abrirla en la página de descarga. Con Smart App Control activo, Windows 11 bloquea apps sin firma sin ofrecer excepción: la página ofrece el ZIP como alternativa.
- Publicación: `.github/workflows/instalador-app.yml` construye, prueba (grabación real sobre disco virtual RAM/VHD) y en main publica la prerelease `usbtv-instalador-<versión>`; luego relanza `deploy.yml`, que copia el .dmg/.exe a usbtv.win/downloads si pesan menos de 25 MiB (límite de Cloudflare Pages). Si la app no está publicada, la página sigue ofreciendo los ZIP.
- Linux sigue con el ZIP (interfaz en el navegador).
## 2026-12-05: contadores de USB preparados y TV recuperados (avisos anónimos)
- Pedido de Manuel: saber cuántos pendrives se preparan y cuántos TV arrancan USBTV OS, con un indicador en app.usbtv.win.
- Decisión: dos avisos anónimos a Pages Functions + D1 (plan gratuito, USD 0): `POST /api/avisos/preparado` (USBTV Installer, al terminar la grabación verificada) y `POST /api/avisos/arranque` (launcher de USBTV OS, una vez por pendrive, cuando hay internet). Lectura pública en `GET /api/contadores`.
- Consentimiento: casilla marcada por defecto con texto explicativo en el paso Confirmar; sin ella no se envía ni se escribe nada. Se puede desactivar después borrando `usbtv/registro.json` de USBTV_BOOT.
- Enlace pendrive→TV: el instalador escribe `usbtv/registro.json` (id y token aleatorios) en la partición FAT32 USBTV_BOOT; `init.stage0` lo pasa a Android como `ro.boot.usbtv_aviso_*`. El sitio guarda solo el SHA-256 del token; un arranque sin id+token registrados se rechaza (404). Alternativa descartada: id generado en el TV (no permite vincular con el pendrive ni frenar avisos inventados).
- Emulación: el launcher reúne señales (bandera hypervisor, DMI, modelo de CPU, device tree, vendedores PCI virtio/QEMU/VMware/VirtualBox) y el servidor reclasifica con las mismas reglas (`website/lib/avisos.mjs`). QEMU/VM → "emulacion"; x86 físico → "pc_fisico"; placas tipo Raspberry Pi → "placa_desarrollo". Solo ARM/MIPS sin señales cuenta como TV, y se rotula "reporte automático, sin verificación física". `qemu=1` de la línea de init no se usa como señal porque `init.stage0` lo pasa siempre.
- Privacidad y spam: no se guarda la IP; límite diario por origen con SHA-256(IP|día|tipo|sal) que se borra al día siguiente (20 preparados y 10 arranques por día). Solo pendrives con imagen de USBTV OS, nunca simulaciones ni la copia de archivos.
- Pendiente: la imagen publicada 1.0.0-alpha.1 no trae el aviso de arranque; entra en la próxima compilación. La migración 0002 se aplica con deploy.yml.
- 2026-12-05 19:03 (Manuel): el consentimiento deja de ser una casilla opcional. USBTV Installer muestra la política de privacidad al empezar (`aviso_uso.TEXTO_POLITICA`, `/api/politica`); "Siguiente" la acepta y autoriza los avisos; "No acepto" detiene la instalación y `/api/preparar` responde 409 sin `acepto_privacidad: true`. La app .dmg/.exe (usb-creator/app) aplica el mismo paso. Se mantiene la salida de borrar `usbtv/registro.json` para que el TV no avise.

## 2026-12-06: firma y distribución del instalador (especificación de Manuel del 06-dic)
- Hecho: macsign (github.com/thefinder808/macsign, Apache-2.0, 3 estrellas) es una app .NET 10 con interfaz gráfica para firmar archivos de Windows desde un Mac; para Mac solo envuelve codesign/notarytool de Apple. No se incorpora: duplica Jsign/osslsigncode y no agrega una firma gratuita reconocida.
- Decisión: macOS firma ad hoc con rcodesign 0.29.0 (SHA-256 fijo); .dmg con create-dmg. La firma ad hoc no evita el aviso de Gatekeeper: se dice así en el sitio, las notas y el informe.
- Decisión: Windows sin certificado reconocido. Jsign 7.6 firma solo si existen los secretos WINDOWS_PFX_*; si no, se ensaya con un certificado efímero sobre una copia no publicada (un autofirmado no da confianza en otros equipos y no se instalan certificados raíz).
- Decisión: SignPath Foundation queda bloqueado por la licencia: LICENSE es propietario desde el 2026-12-05 y SignPath exige licencia OSI en todo el proyecto. Cambiar la licencia lo decide el propietario. Borrador en documentation/signpath-solicitud.md.
- Decisión: minisign con clave propia del instalador (pública en usb-creator/app/minisign-instalador.pub; privada en USBTV/secrets y en el secreto MINISIGN_SECRET_KEY, que crea el propietario porque la sesión recibe 403 al crear secretos).
- Decisión: no se genera MSI. La app es portable y de un solo uso; un MSI agrega un paso de instalación que contradice "un clic". Desinstalación y actualización se registran como "no aplica" en Windows y se prueban instalación/desinstalación en macOS.
- Decisión: Windows ARM64 en el runner gratuito windows-11-arm. macOS ya es universal2 (Intel y Apple Silicon).
- Decisión: pip-audit sobre las dependencias fijas de compilación (usb-creator/app/requisitos-compilacion.txt); una vulnerabilidad conocida detiene la publicación.
- 2026-12-06 02:13 (Manuel, tarjeta): "Volver a MIT y postular". LICENSE vuelve al texto MIT original (commit a90ccaa). README publica la "Code signing policy". El .exe fija ProductName/ProductVersion (version_windows.py). La solicitud la envía Manuel desde https://signpath.org/apply.html (requiere su cuenta y 2FA); aprobación a criterio de SignPath.
