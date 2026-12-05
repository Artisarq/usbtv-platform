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

## 2026-12-05: línea base LB-2026-12-05c (directiva oficial ampliada O03) y congelamiento
- Hecho: a las 14:59 UTC el propietario entregó `USBTV_MASTER_DIRECTIVE_AMPLIADO.md` y escribió "Considera esta nueva version como la oficial. De aqui en adelante, hasta que este todo en produccion, no mas cambios".
- Hecho (comparación automática): las Partes I a III son idénticas, línea por línea, a O02. O03 agrega la Parte IV (secciones 136–151): NotBrowser, R076–R085, D66–D72, 150 RF, 150 HU (HU015–HU164), 72 RNF, 24 KPI y 22 KRI.
- Decisión: O03 reemplaza a O02 como fuente oficial; O02 y O01 se conservan como antecedentes. E01 se conserva.
- Decisión: la directiva queda congelada en LB-2026-12-05c hasta que todo esté en producción (Parte 0, punto 8). Solo se registran estados, evidencias y resultados.
- Decisión (§151): los catálogos se importan literal a `governance/registros/` con estado inicial "no auditado"; la auditoría A19 valida IDs, referencias HU→RF, conteos y presencia en la directiva. `NOTBROWSER_ARCHITECTURE.md` y la implementación de NotBrowser quedan para la línea de trabajo del sistema operativo: no se escriben aquí sin prototipos medidos (§137).

## 2026-12-05: NotBrowser (componente 21, secciones 136-145, R076-R085)
- Hecho: la imagen USBTV OS 1.0.0-alpha.1 (SHA-256 9ccf23da…) trae el WebView de AOSP (`system/product/app/webview`), DocumentsUI, DownloadProvider y LatinIME, y **ningún navegador** (comprobado desempaquetando `system.img`).
- **D-NB-01 Arquitectura.** Escritorio web liviano local (HTML/CSS/JS en los assets del APK, servido en `https://appassets.androidplatform.net/notbrowser/`) dentro de la app Android `win.usbtv.notbrowser`, con gestor de ventanas propio. Se compararon tres prototipos medidos (`notbrowser/research/WASM_PROTOTIPOS.md`): escritorio 37 MiB y 0 % de CPU en reposo; v86 97 MiB y un núcleo completo al 100 %; híbrido 118 MiB. La emulación queda opcional y solo en el perfil de laboratorio. OS.js no se incorpora (servidor propio, sin D-pad, último paquete 2023); Win11 in React no se usa (reproduce marcas e iconos de Microsoft).
- **D-NB-02 Navegación sin iframes.** Cada ventana de navegador es un WebView nativo aislado (sin puente JS, sin archivos, TLS estricto, solo http/https) colocado sobre el rectángulo que reserva el escritorio. Alternativa descartada: iframes (CSP y X-Frame-Options los bloquean; la directiva lo prohíbe). Alternativa descartada: GeckoView/Chromium propio (decenas de MB y sin compilación posible sin el SDK; se reevaluará por perfil).
- **D-NB-03 OAuth.** Google bloquea la autorización en WebView incrustados y ya no admite esquemas propios ni bucle local para clientes Android. Sin navegador en la imagen, el modo API usa el flujo oficial para "TV y dispositivos de entrada limitada" (código en google.com/device desde el teléfono); si el perfil tiene navegador externo y el cliente es de escritorio, código + PKCE S256 + state con redirección a 127.0.0.1. Ámbitos mínimos `openid email drive.file` (el flujo TV no admite más de Drive). El cliente OAuth no va en el APK ni en GitHub: se importa en el equipo. Sin cliente: modo enlace oficial, sin simular API.
- **D-NB-04 Tokens.** AES-256-GCM con clave del Android Keystore; si el Keystore falla, solo en memoria con aviso. El escritorio nunca recibe tokens; los registros pasan por `Redact`.
- **D-NB-05 Wasm.** v86 0.5.494 (BSD-2) y SeaBIOS/SeaVGABIOS (LGPL-3.0) se descargan en la compilación con SHA-256 fijado (`notbrowser/wasm-guest/fetch_v86.py`), no se versionan. Invitado: programa propio de 512 bytes (MIT). No se usa ninguna imagen de Windows ni de terceros.
- **D-NB-06 Integración.** NotBrowser va en `system/app/NotBrowser` de la imagen (`NOTBROWSER_APK` en `rebuild_from_base.sh`, CI `usbtv-os-alpha.yml`); el launcher suma la entrada "NotBrowser" al final del menú (para no mover los índices de T01-T20) y la prueba T21. Se actualiza y recupera con la imagen (ranuras A/B).
