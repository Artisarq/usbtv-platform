# D69 · Prototipos comparativos: escritorio web, emulación Wasm e híbrido (R084)

Fecha: 2026-12-05. Secciones 137 y 142 de la directiva LB-2026-12-05c.

Leyenda: **[H]** hecho medido o comprobado aquí · **[E]** estimación · **[S]** hipótesis sin verificar.

## 1. Qué se comparó

| Prototipo | Qué es | Archivos |
|---|---|---|
| A. Escritorio web | NotBrowser tal como va en el APK: HTML/CSS/JS local con gestor de ventanas, sin emulación | `notbrowser/desktop/` (88 096 bytes sin el laboratorio Wasm) |
| B. Emulación Wasm | v86 0.5.494 (CPU x86 compilada a WebAssembly) arrancando el invitado propio «USBTV demo de arranque» | `notbrowser/desktop/wasm/` (2 525 867 bytes con v86 y SeaBIOS) |
| C. Híbrido | A + B: el escritorio abre el laboratorio Wasm en una ventana | ambos |

Sistema invitado de B y C: un programa propio de 512 bytes en modo real x86 (`notbrowser/wasm-guest/usbtv-demo.asm`, MIT). Muestra texto, cuenta segundos y repite teclas. **No es un sistema operativo de uso general ni Windows.** No se usó ninguna imagen de terceros sin licencia.

## 2. Mediciones de laboratorio [H]

Fuente: `evidence/notbrowser/prototipos/mediciones.json`, script `notbrowser/research/measure_prototypes.js`.
Plataforma: Chromium 158.0.8127.88 headless en un contenedor x86_64 de 4 vCPU. **No es Android, no es un TV.** 5 repeticiones en frío por prototipo (navegador nuevo cada vez). RSS = memoria residente de todo el árbol de procesos de Chromium menos una línea base con `about:blank`. CPU = uso medio en 10 s después de cargar (100 % = un núcleo completo).

| Prototipo | Listo (p50 / p95) | Memoria extra (p50) | CPU en reposo (p50) |
|---|---|---|---|
| A. Escritorio web | 62 / 67 ms | 37,4 MiB | 0,0 % |
| B. v86 + invitado (32 MiB de RAM invitada) | 296 / 305 ms hasta ver el texto del invitado | 97,1 MiB | 100,4 % |
| C. Híbrido | 61 / 63 ms el escritorio; 337-380 ms más hasta ver el invitado | 118,1 MiB | 100,5 % |
| C tras «Detener emulación» | — | 95,8 MiB | — |

Hallazgos:
1. [H] La emulación ocupa **un núcleo completo de forma continua** aunque el invitado no haga nada útil (v86 ejecuta la CPU emulada sin pausa). En un TV con 1-2 núcleos lentos eso dejaría a Android sin CPU para el resto.
2. [H] La emulación multiplica la memoria por ~2,6 respecto del escritorio solo (97 frente a 37 MiB) con apenas 32 MiB de RAM invitada.
3. [H] Detener la emulación (quitar el marco) libera solo ~22 MiB en el momento: el proceso de render conserva el resto hasta que el recolector y el sistema lo reclaman. Para liberar de verdad en Android hay que cerrar el proceso de render o la superficie completa. Queda como tarea de NotBrowser (TF134 en Android).
4. [H] El tamaño del APK pasa de ~70 KB a ~630 KB con v86 comprimido (632 393 bytes medidos).

## 3. Referencias evaluadas (sección 137)

| Referencia | Licencia | Mantenimiento | Uso en USBTV | Motivo |
|---|---|---|---|---|
| OS.js (`@osjs/client` 3.10.0, `@osjs/server` 3.4.3) | BSD-2-Clause [H, npm] | Última publicación en npm: mayo 2023 (cliente) y enero 2024 (servidor) [H] | No se incorpora código | Necesita su propio servidor Node para la mayoría de las funciones; 1,37 MB solo el cliente; su gestor de ventanas no está pensado para D-pad. Se tomó como referencia de conceptos (escritorio, paquetes, ventanas). |
| Win11 in React (blueedgetechno/win11React) | CC0 1.0 el código [H, LICENSE] | Activo [S] | **No se usa** | Reproduce la apariencia, nombres e iconos de Windows 11 (marcas de Microsoft) y depende de Font Awesome, Sentry y Tauri. La directiva prohíbe copiar marcas o iconos propietarios. |
| v86 (copy/v86) | BSD-2-Clause [H]; incluye SoftFloat y zstd (BSD) | Activo: v0.5.494 en npm [H] | Sí, solo en el Laboratorio Wasm y solo en el perfil de laboratorio | Bien documentado, sin servidor, BIOS libres. Hashes fijados en `notbrowser/wasm-guest/fetch_v86.py`. |
| SeaBIOS / SeaVGABIOS (del repositorio de v86, commit 3d290f2) | LGPL-3.0 [S: según el proyecto SeaBIOS] | — | Sí, sin modificar | Necesarios para que v86 arranque. Se distribuyen sin cambios y con indicación de su fuente. |
| emupedia.net | No verificado | No verificado | No se usa | El proxy del laboratorio rechaza la conexión (HTTP 403, 05-dic-2026). No sé qué licencias tienen los programas que aloja; no se toma nada de allí. |

## 4. Decisión (registrada en DECISIONS.md, D-NB-01)

- **Arquitectura elegida: escritorio web liviano (A) como base obligatoria en todos los perfiles**, con navegación real en superficies WebView nativas.
- **La emulación Wasm es opcional por perfil**: solo en `laboratorio-x86_64` (estado `evaluacion`); deshabilitada en `tv-estandar`, `tv-ligero` y `tv-nano` hasta medirla en hardware de esos perfiles. Se detiene sola si la memoria llega a crítica.
- El híbrido (C) no se usa como modo por defecto: suma el costo de B sin aportar a las funciones obligatorias (navegar, MI PC, descargas).
- Esta comparación **no acredita** el comportamiento en Android ni en televisores. La medición en Android (QEMU) está en `evidence/notbrowser/qemu/` y la de hardware real no existe.
