# Matriz de trazabilidad — LB-2026-12-05c

Generada por `governance/build_directive.py`. Pruebas A01–A17: `scripts/audit_governance.py`; último resultado en `evidence/governance/auditoria-ultima.json`.

| Requisito | Secciones (directiva) | Criterios de aceptación | Pruebas | Evidencia | Responsable | Estado |
|---|---|---|---|---|---|---|
| R051 Plataforma funcional oficial app.usbtv.win. | E01§2 (C002), E01§3 (C003), E01§17 (C017), D13§2 (C176), D13§3 (C177), D14, S056, T056, E03 | 1. Ningún archivo del repositorio ni de la carpeta maestra usa smarTV.usbtv.win salvo en contexto histórico marcado.<br>2. El botón Instalar USBTV del portal usbtv.win enlaza exactamente https://app.usbtv.win.<br>3. app.usbtv.win tiene registro DNS, certificado activo y responde 200 en producción. | A01, A02, A03 | evidence/governance/auditoria-ultima.json, documentation/informes/portal/VERIFICACION-PRODUCCION-2026-12-04.md | hilo Crear portal de bienvenida usbtv.win (sitio) y hilo de gobernanza (texto) | En auditoría |
| R052 Versión inicial USBTV 1.0 Alpha. | E01§2 (C002), E01§4 (C004), E01§16 (C016), S053, T053, E04 | 1. La directiva maestra declara USBTV 1.0 Alpha (id técnico 1.0.0-alpha.1) como versión inicial oficial.<br>2. Existe una imagen 1.0.0-alpha.1 descargable con manifiesto, firma y SHA-256 verificables.<br>3. Si solo se validó en laboratorio, se publica como 'USBTV 1.0 Alpha — Edición de laboratorio'. | A04, A05 | evidence/governance/auditoria-ultima.json, releases/usbtv-os/1.0.0-alpha.1/manifest.json, tests/results/usbtv-os/1.0.0-alpha.1/resultados.json, product/FEATURES.json | hilo Entregar USBTV OS 0.4.1 Alpha como producto (imagen) y hilo de gobernanza (texto) | Publicado |
| R053 Inmutabilidad del alcance hasta completar el proyecto. | E01§6 (C006), E01§20 (C020), D03§24 (C084), S001, T001, E06 | 1. La directiva contiene el texto de reemplazo del punto 6 de la enmienda.<br>2. La frase 'Solo el propietario del proyecto podrá autorizar modificaciones de alcance...' no aparece como norma vigente.<br>3. Ningún archivo de gobernanza contiene un mecanismo para reducir el alcance. | A06, A07 | evidence/governance/auditoria-ultima.json | hilo de gobernanza | En auditoría |
| R054 Autonomía de ejecución ordinaria. | E01§7 (C007), E01§12 (C012), E01§18 (C018), D03§2 (C062), D05§1 (C091), S100, T100, E07 | 1. AGENTS.md y CLAUDE.md incluyen la autorización general y la lista de actividades del punto 7.<br>2. Toda cláusula anterior que pedía autorización para una actividad ordinaria queda anotada como enmendada. | A08, A09 | AGENTS.md, CLAUDE.md, evidence/governance/auditoria-ultima.json | hilo de gobernanza | En auditoría |
| R055 Prohibición de confirmaciones innecesarias. | E01§7 (C007), E01§20 (C020), S100, T100, E07 | 1. AGENTS.md enumera las 7 expresiones prohibidas del punto 7.<br>2. Las expresiones prohibidas solo aparecen dentro de esa lista y del texto literal de la enmienda. | A10 | AGENTS.md, evidence/governance/auditoria-ultima.json | hilo de gobernanza | En auditoría |
| R056 Resolución autónoma de decisiones técnicas. | E01§8 (C008), S082, T082, E08 | 1. AGENTS.md describe el protocolo investigar, comparar, decidir, implementar, probar y registrar.<br>2. Las decisiones técnicas relevantes quedan en DECISIONS.md con motivo. | A08 | AGENTS.md, DECISIONS.md | todos los hilos | En auditoría |
| R057 Prohibición de trasladar tareas ejecutables al propietario. | E01§9 (C009), D07§12 (C111), S098, T098, E09 | 1. AGENTS.md incluye la comprobación de 8 pasos del punto 9 antes de pedir intervención humana.<br>2. BLOCKERS.json solo registra impedimentos con herramienta, operación, mensaje y acción mínima. | A08, A11 | AGENTS.md, BLOCKERS.json | todos los hilos | En auditoría |
| R058 Continuidad entre tareas y sesiones. | E01§12 (C012), D02§15 (C052), D03§23 (C083), D05§7 (C097), S097, T097, E12 | 1. PROJECT_STATE.json, TASK_QUEUE.json y BLOCKERS.json existen y son JSON válidos.<br>2. AGENTS.md indica el procedimiento de reanudación. | A11, A12 | PROJECT_STATE.json, TASK_QUEUE.json, AGENTS.md | todos los hilos | En implementación |
| R059 Migración de dominio sin interrupciones injustificadas. | E01§3 (C003), D13§24 (C198), S056, T056, E03 | 1. usbtv.win sigue respondiendo 200 durante y después de la migración.<br>2. app.usbtv.win responde 200 con HTTPS válido antes de retirar rutas antiguas.<br>3. Si existe smarTV.usbtv.win, redirige con 301 a app.usbtv.win conservando ruta y parámetros. | A03 | evidence/governance/auditoria-ultima.json, documentation/informes/portal/VERIFICACION-PRODUCCION-2026-12-04.md | hilo Crear portal de bienvenida usbtv.win | En auditoría |
| R060 Conservación de versiones históricas. | E01§4 (C004), S046, T046, E04 | 1. releases/ conserva ReSmartUSB-0.1.0, 0.2.0, 0.3.0 y 0.4.0 con su .sha256 y el hash coincide.<br>2. releases/artifacts.json conserva el registro de USBTV OS 0.4.1. | A13 | releases/, evidence/governance/auditoria-ultima.json | todos los hilos | En auditoría |
| R061 Verificación de ausencia de instrucciones contradictorias. | E01§1 (C001), E01§14 (C014), S084, T084, E14 | 1. Toda cláusula de directivas anteriores que exige autorización para actividades ordinarias lleva anotación de enmienda o de compatibilidad con el punto 11.<br>2. La auditoría se ejecuta en CI en cada cambio de la directiva. | A09, A14 | evidence/governance/auditoria-ultima.json | hilo de gobernanza | Bloqueado con evidencia |
| R062 Prohibición de declarar terminado un proyecto incompleto. | E01§13 (C013), E01§19 (C019), D03§24 (C084), S099, T099, E19 | 1. Ningún requisito está en Aprobado, Publicado o Verificado en producción con pruebas en rojo.<br>2. PROJECT_STATE.json no declara alcanzado el objetivo principal sin evidencia de un TV no Smart físico. | A15, A16 | evidence/governance/auditoria-ultima.json | todos los hilos | En auditoría |

## R001–R050 (especificación integral O01)

Texto y trazabilidad de R001–R050 tomados de la especificación integral O01 entregada por el propietario el 2026-12-05. O01 declara su estado inicial como 'no auditado': cada requisito queda en auditoría hasta enlazar implementación, prueba y evidencia. Ninguno se declara cumplido. Verificación del 2026-12-05: el estado global sigue 'En auditoría' porque el criterio de cierre (R050) exige hardware real; el resultado por requisito está en la matriz.

| Requisito | Sección | Obligación (S) | Prueba | Aceptación (T) | Estado |
|---|---|---|---|---|---|
| R001 Pendrive convencional | S003 | Objetivo: Android desde pendrive pasivo directo en LCD/LED no Smart con hardware original; investigar USB 1.0+. | T003 | Demostración física reproducible por modelo. | En auditoría |
| R002 Conexión directa | S003 | Objetivo: Android desde pendrive pasivo directo en LCD/LED no Smart con hardware original; investigar USB 1.0+. | T003 | Demostración física reproducible por modelo. | En auditoría |
| R003 Android personalizado | S026 | OS: Android 12 AOSP como base inicial histórica; kernel, ramdisk, filesystem, servicios, HAL, gráficos, multimedia, memoria, audio, red, launcher, Guardian, Update y Recovery reales. | T026 | Imagen arranca y servicios declarados pasan pruebas. | En auditoría |
| R004 CPU original | S003 | Objetivo: Android desde pendrive pasivo directo en LCD/LED no Smart con hardware original; investigar USB 1.0+. | T003 | Demostración física reproducible por modelo. | En auditoría |
| R005 No Smart prioritario | S020 | Fabricantes: Samsung, LG, Sony, Panasonic, Philips, TCL, Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo, Hisense, OEM, MStar y MediaTek; sin corte arbitrario de año. | T020 | Registros sustentados, prioridad no Smart. | En auditoría |
| R006 USB 1.0+ | S022 | USB: Evaluar Low/Full Speed, USB 2/3, almacenamiento, latencia, alimentación, filesystem y firmware; Full Speed máximo teórico 12 Mbit/s. | T022 | Benchmark por plataforma; no inferir ejecución por reconocimiento. | En auditoría |
| R007 Configuración web | S035 | Builder: app.usbtv.win: fabricante, modelo, variante, año, capacidad, idioma, resolución, funciones, apps, multimedia y actualizaciones. | T035 | Asistente consulta Core y usa imágenes precompiladas. | En auditoría |
| R008 Entry Launcher | S023 | Entry Launcher: Identificar dispositivo, arquitectura, memoria, perfil, integridad, autenticidad, mecanismo, errores y recuperación. | T023 | Binario específico y prueba en entorno declarado; no APK universal. | En auditoría |
| R009 Sin HDMI externo | S004 | Sustitutos: Prohibir TV Box, Chromecast, Raspberry Pi, HDMI externo, PC permanente, teléfono, nube y HTML como sustitutos. | T004 | Inspección del montaje y ejecución local. | En auditoría |
| R010 Sin PC durante uso | S004 | Sustitutos: Prohibir TV Box, Chromecast, Raspberry Pi, HDMI externo, PC permanente, teléfono, nube y HTML como sustitutos. | T004 | Inspección del montaje y ejecución local. | En auditoría |
| R011 USD 0 | S006 | Costo: USD 0 adicional; sin tarjetas, suscripciones, APIs pagadas ni sobreconsumo facturable. | T006 | Auditoría de cuotas y facturación cero. | En auditoría |
| R012 Conservación | S007 | Conservación: Auditar, respaldar y probar antes de cambiar; no reiniciar ni eliminar componentes. | T007 | Diff, respaldo y regresión aprobada. | En auditoría |
| R013 Descargas reales | S053 | Alpha: Publicar USBTV 1.0 Alpha real, inicialmente laboratorio x86_64 si validado; tamaño, hash, firma, fecha, funciones, límites e instrucciones. | T053 | Descarga real y arranque reproducible; no certificar TV. | En auditoría |
| R014 Emulación separada | S091 | Niveles: 0 código, 1 unitarias, 2 emulación, 3 integración, 4 hardware, 5 Android TV, 6 Smart funcional, 7 integral. | T091 | Evidencia específica por nivel y modelo. | En auditoría |
| R015 Firmware protegido | S018 | Arranque externo: Investigar ejecución autorizada, Linux embebido, RAM, chainload reversible, diagnóstico y recuperación oficial. | T018 | Prototipos o evidencia; sin modificación persistente no autorizada. | En auditoría |
| R016 Recuperación | S040 | Recovery: Diagnóstico, restauración, procedimientos reversibles, logs e instrucciones por plataforma. | T040 | Recuperación reproducible; no garantizar extracción USB sin prueba. | En auditoría |
| R017 Dos dominios | S056 | Dominios: usbtv.win institucional; app.usbtv.win funcional; CTA Instalar apunta a app. | T056 | HTTPS, navegación y E2E en ambos. | En auditoría |
| R018 Catálogo verificable | S032 | Catálogo: FEATURES.json con ID, nombre, descripción, categoría, versión, arquitectura, plataforma, dependencias, estado, nivel, evidencia, límites y fecha. | T032 | Ambos sitios generados desde fuente central. | En auditoría |
| R019 Autenticidad | S050 | Cadena suministro: SHA-256, firmas, SBOM, vulnerabilidades, secretos, dependencias, OCI, claves, revocación y recuperación; evaluar Cosign/Sigstore/Trivy/Syft/Grype. | T050 | Installer verifica autenticidad e integridad; secretos ausentes. | En auditoría |
| R020 Sin cambios unilaterales | S010 | Protección: SHA-256, copia independiente, permisos y ramas protegidas cuando sean gratuitos; sin autoaprobación. | T010 | Cambio no autorizado rechazado en prueba controlada. | En auditoría |
| R021 Sostenibilidad | S005 | Misión: Reutilización, economía circular, inclusión, gratuidad e innovación abierta. | T005 | Portal comunica propósito y distingue impacto potencial de real. | En auditoría |
| R022 Economía circular | S005 | Misión: Reutilización, economía circular, inclusión, gratuidad e innovación abierta. | T005 | Portal comunica propósito y distingue impacto potencial de real. | En auditoría |
| R023 Inclusión | S065 | Inclusión: Adultos mayores, familias, escuelas, bibliotecas, comunidad, fundaciones, ruralidad y cultura. | T065 | Lenguaje sencillo y pruebas de comprensión. | En auditoría |
| R024 Portal educativo | S059 | Multimedia web: HTML5/SVG/CSS/Canvas/Web Animations/JS; Three.js, GSAP o Lottie si aportan valor y licencia; no Flash, recursos locales. | T059 | Animación funcional y ligera en Pages. | En auditoría |
| R025 Diseño accesible | S071 | Accesibilidad: Responsive, conexiones lentas, carga diferida, reduced motion, teclado, alternativas, contraste, WCAG 2.2 AA; Lighthouse/axe. | T071 | Auditoría automática y manual; presupuesto de rendimiento. | En auditoría |
| R026 UI UX Pro Max | S067 | Diseño herramientas: Integrar UI UX Pro Max y Avoid AI Design de repositorios oficiales; auditar código, licencias, permisos y hooks. | T067 | Ejecución real demostrada de ambos. | En auditoría |
| R027 Avoid AI Design | S070 | Hooks: Ejecutar Avoid tras cambios frontend o adaptación local verificable; detectar patrones genéricos, contraste, densidad y responsive. | T070 | Prueba controlada del hook. | En auditoría |
| R028 Infraestructura gratuita | S044 | Infraestructura: Cloudflare Pages, GitHub, Releases, GHCR, Actions gratuitos, Podman/Docker, QEMU; INFRASTRUCTURE.md con cuotas y fecha. | T044 | Verificar condiciones oficiales y costo cero. | En auditoría |
| R029 Evidencias | S094 | Indicadores: Ingeniería, investigación, emulación, físico, integral, distribución, seguridad, diseño y ambiente; sincronizar JSON centrales. | T094 | Cálculo desde evidencias; sin porcentajes inventados. | En auditoría |
| R030 Líneas complementarias | S033 | Apps complementarias: Conservar Orsay, Tizen, NetCast, webOS y Android TV sin sustituir objetivo. | T033 | Pruebas e indicadores separados. | En auditoría |
| R031 Privacidad | S051 | Privacidad: Sin rastreadores, publicidad invasiva, cookies no esenciales ni datos injustificados; licencias de Android, kernel, firmware, drivers y apps. | T051 | Auditoría de red, inventario y permisos de redistribución. | En auditoría |
| R032 Contenidos legales | S043 | Legal contenidos: Registrar fuente, URL, titular, licencia, restricciones, fecha, resultado y evidencia; usar medios propios/autorizados si no hay canales. | T043 | Cero canales sin autorización publicada. | En auditoría |
| R033 Persistencia | S095 | Persistencia: Ruta local del proyecto; conservar código, imágenes, OCI, scripts, pruebas, logs, docs, perfiles, releases, respaldos, capturas, auditorías y decisiones. | T095 | Inventario y restauración; secretos protegidos. | En auditoría |
| R034 Pruebas reproducibles | S092 | Pruebas técnicas: Arranque, kernel, initramfs, particiones, Android, interfaz, CPU/RAM, multimedia, red, almacenamiento, remoto, apps, update, recovery, corrupción, firmas, incompatibles y corte de energía en laboratorio. | T092 | Logs con plataforma, configuración, fecha, versión y resultado. | En auditoría |
| R035 Sin ficción | S088 | Manipulación: No eliminar pruebas fallidas, reducir umbrales, ocultar errores, sustituir pruebas reales por mocks ni fabricar evidencia. | T088 | Auditoría de diff y resultados inmutables. | En auditoría |
| R036 Benchmark | S072 | Referentes: ChromeOS Flex/Back Market, LibreELEC, CoreELEC, LineageOS, Etcher, Kodi, Google TV, Roku, Xiaomi, Back Market, iFixit, Fairphone y ambos sitios propios. | T072 | URLs verificadas e inventario de 14 sitios. | En auditoría |
| R037 Capturas reales | S074 | Capturas: Playwright Chromium, 1920×1080, 1440×900, 768×1024, 390×844; viewport y página completa; 112 previstas. | T074 | Archivos reales o bloqueo individual documentado; no eludir controles. | En auditoría |
| R038 Siluetas | S076 | Siluetas: Original, gris, desenfoque, contraste, bordes, bloques, silueta y densidad; analizar jerarquía, proporciones, ritmo, espacios, tipografía y narrativa. | T076 | Derivados reproducibles por captura válida. | En auditoría |
| R039 Simulador | S062 | Simulador: Seleccionar TV/USB, conectar virtualmente, elegir launcher, arranque conceptual, explorar Android y beneficio ambiental. | T062 | Interacción real y etiqueta conceptual visible. | En auditoría |
| R040 Calculadora | S063 | Calculadora: Cantidad, peso, años, precio, costos; residuos aplazados, años acumulados, ahorro bruto/neto y sustituciones potenciales. | T063 | Fórmulas verificadas y supuestos visibles. | En auditoría |
| R041 ADR | S082 | Decisiones: ADR con problema, requisitos, fuentes, alternativas, costos, seguridad, compatibilidad, rendimiento, dependencias, reversibilidad, PoC y pruebas; tres alternativas si razonables. | T082 | ADR completo antes de decisión importante. | En auditoría |
| R042 Regresión | S085 | Terminado: Implementación real, integrada, compilada, pruebas, regresión, seguridad, documentación, evidencia, reproducibilidad y persistencia. | T085 | Todas puertas aplicables aprobadas. | En auditoría |
| R043 Control de parciales | S086 | Parcial: Prohibir presentar mocks, archivos vacíos, botones inertes, APIs ficticias, instaladores incompletos y pruebas no ejecutadas como finales. | T086 | Inspección funcional y estado honesto. | En auditoría |
| R044 Auditoría independiente | S089 | Auditoría independiente: Separar implementador, investigador, auditor, seguridad, pruebas y diseño si entorno permite; si no, segunda revisión explícita. | T089 | Registrar independencia real o limitación. | En auditoría |
| R045 Trazabilidad | S084 | Trazabilidad: REQUIREMENTS_TRACEABILITY_MATRIX.json con ID, componente, implementación, archivo, prueba, evidencia, resultado, dependencia, estado, versión, responsable y fecha. | T084 | Sin requisitos huérfanos. | En auditoría |
| R046 Control de cambios | S010 | Protección: SHA-256, copia independiente, permisos y ramas protegidas cuando sean gratuitos; sin autoaprobación. | T010 | Cambio no autorizado rechazado en prueba controlada. | En auditoría |
| R047 Continuidad | S097 | Continuidad: PROJECT_STATE, NEXT_ACTIONS, EVIDENCE, DELIVERABLES, DECISION y RISK; última tarea, archivos, comandos, resultados, bloqueos y reanudación. | T097 | Nueva sesión recupera estado sin reiniciar. | En auditoría |
| R048 Bloqueos | S090 | Bloqueos: Error, causa, requisitos, fuentes, alternativas seguras, prototipos, pruebas, evidencia y continuidad. | T090 | Registro con próxima acción; no detener líneas independientes. | En auditoría |
| R049 Verificación producción | S093 | Pruebas web: Playwright Chromium/Firefox/WebKit si disponibles; rutas, CTA, modelos, manifiestos, descargas, catálogo, demo, calculadora, móvil, accesibilidad y consola. | T093 | E2E y capturas; separar web de hardware. | En auditoría |
| R050 Cierre objetivo | S099 | Entregables: 58 entregables de la directiva; Alpha real de laboratorio y producto físico integral son cierres distintos. | T099 | Inventario completo y aceptación física por modelo. | En auditoría |

## Mapa de cláusulas de las directivas textuales

| Cláusula | Referencia | Título |
|---|---|---|
| C001 | E01§1 | Aplicación transversal |
| C002 | E01§2 | Identificación oficial del proyecto |
| C003 | E01§3 | Cambio obligatorio de plataforma funcional |
| C004 | E01§4 | Nueva versión inicial oficial |
| C005 | E01§5 | Nueva hoja de ruta oficial |
| C006 | E01§6 | Inmutabilidad absoluta del alcance durante el desarrollo |
| C007 | E01§7 | Autorización general de ejecución autónoma |
| C008 | E01§8 | Autonomía para decisiones técnicas |
| C009 | E01§9 | Prohibición de trasladar responsabilidades al propietario |
| C010 | E01§10 | Gestión autónoma de bloqueos |
| C011 | E01§11 | Límites de la autorización general |
| C012 | E01§12 | Protocolo de ejecución continua |
| C013 | E01§13 | Control de trabajos incompletos |
| C014 | E01§14 | Verificación de integridad de las 100 secciones |
| C015 | E01§15 | Requerimientos protegidos adicionales |
| C016 | E01§16 | Definición de USBTV 1.0 Alpha |
| C017 | E01§17 | Actualización obligatoria de ambos portales |
| C018 | E01§18 | Orden inmediata de ejecución |
| C019 | E01§19 | Condición definitiva de finalización |
| C020 | E01§20 | Mandato constitucional definitivo |
| C021 | D01§1 | Perfil profesional |
| C022 | D01§2 | Objetivo del proyecto |
| C023 | D01§3 | Identidad comercial |
| C024 | D01§4 | Diseño visual |
| C025 | D01§5 | Estructura del sitio |
| C026 | D01§6 | Arquitectura tecnológica objetivo |
| C027 | D01§7 | USBTV Guardian |
| C028 | D01§8 | Sistema de actualizaciones |
| C029 | D01§9 | Arquitectura del sitio web |
| C030 | D01§10 | Posicionamiento SEO |
| C031 | D01§11 | Diferenciación competitiva |
| C032 | D01§12 | Indicadores de transparencia |
| C033 | D01§13 | Seguridad |
| C034 | D01§14 | Despliegue |
| C035 | D01§15 | Criterios de aceptación |
| C036 | D01§16 | Entregables obligatorios |
| C037 | D01§17 | Instrucción final de ejecución |
| C038 | D02§1 | Instrucción principal |
| C039 | D02§2 | Objetivo tecnológico inalterable |
| C040 | D02§3 | Estado actual que debes resolver |
| C041 | D02§4 | Protocolo obligatorio de ejecución |
| C042 | D02§5 | Prioridad crítica: construir USBTV OS |
| C043 | D02§6 | Investigación profunda del televisor piloto |
| C044 | D02§7 | Motor de compatibilidad universal |
| C045 | D02§8 | Compatibilidad desde USB 1.0 |
| C046 | D02§9 | USB Creator completamente funcional |
| C047 | D02§10 | Channel Guardian autónomo |
| C048 | D02§11 | Eliminar dependencia directa de m3u.cl |
| C049 | D02§12 | Sistema de firma y actualizaciones |
| C050 | D02§13 | Sitio promocional USBTV.win |
| C051 | D02§14 | Agente autónomo de investigación y desarrollo |
| C052 | D02§15 | Gestión de tareas interrumpidas |
| C053 | D02§16 | Política de autonomía |
| C054 | D02§17 | Prohibición de pendientes artificiales |
| C055 | D02§18 | Validación por niveles |
| C056 | D02§19 | Criterios obligatorios de aceptación |
| C057 | D02§20 | Entregables finales |
| C058 | D02§21 | Restricción económica absoluta |
| C059 | D02§22 | Orden inmediato de ejecución |
| C060 | D02§23 | Mandato final |
| C061 | D03§1 | Naturaleza de esta instrucción |
| C062 | D03§2 | Autorización operativa expresa |
| C063 | D03§3 | Prohibición de detención injustificada |
| C064 | D03§4 | Corrección del objetivo tecnológico |
| C065 | D03§5 | Corrección de la estrategia de investigación |
| C066 | D03§6 | Investigación del Samsung piloto |
| C067 | D03§7 | Creación de infraestructura GitHub |
| C068 | D03§8 | Desarrollo de USBTV Firmware Registry |
| C069 | D03§9 | Estructura de la biblioteca de firmware |
| C070 | D03§10 | Desarrollo de USBTV Firmware Manager |
| C071 | D03§11 | Agente autónomo de investigación |
| C072 | D03§12 | Desarrollo de adaptadores por plataforma |
| C073 | D03§13 | Corrección del problema de video |
| C074 | D03§14 | Publicación obligatoria del sitio web |
| C075 | D03§15 | Funcionalidades del portal público |
| C076 | D03§16 | Base de datos productiva |
| C077 | D03§17 | Administración de archivos |
| C078 | D03§18 | Configuración de GitHub Actions |
| C079 | D03§19 | Automatización de Channel Guardian |
| C080 | D03§20 | Firma criptográfica productiva |
| C081 | D03§21 | Dashboard de control del proyecto |
| C082 | D03§22 | Control de costos |
| C083 | D03§23 | Continuidad de ejecución |
| C084 | D03§24 | Prohibición de decisiones unilaterales de alcance |
| C085 | D03§25 | Cuándo puedes solicitar intervención humana |
| C086 | D03§26 | Niveles de validación |
| C087 | D03§27 | Criterios de aceptación de infraestructura |
| C088 | D03§28 | Auditoría final obligatoria |
| C089 | D03§29 | Formato de informe |
| C090 | D03§30 | Orden inmediata de ejecución |
| C091 | D05§1 | Autorización administrativa permanente |
| C092 | D05§2 | Solicitud de accesos bajo demanda |
| C093 | D05§3 | Prohibición de inventar bloqueos |
| C094 | D05§4 | Gestión de permisos del entorno |
| C095 | D05§5 | Prohibición de detención global |
| C096 | D05§6 | Prohibición de respuestas sin ejecución |
| C097 | D05§7 | Persistencia y recuperación del trabajo |
| C098 | D05§8 | Ejecución inmediata |
| C099 | D05§9 | Regla fundamental de operación |
| C100 | D07§1 | Reconciliación inmediata de versiones |
| C101 | D07§2 | Publicación inmediata de USBTV.win |
| C102 | D07§3 | Generación de claves criptográficas |
| C103 | D07§4 | GitHub como repositorio central del proyecto |
| C104 | D07§5 | Biblioteca centralizada de firmware |
| C105 | D07§6 | Corrección de las listas M3U vacías |
| C106 | D07§7 | Implementación del registro de televisores |
| C107 | D07§8 | Agentes autónomos productivos |
| C108 | D07§9 | Corrección del problema de reproducción de video |
| C109 | D07§10 | Mantener el objetivo principal |
| C110 | D07§11 | Control de accesos |
| C111 | D07§12 | Prohibición de trasladar trabajo al propietario |
| C112 | D07§13 | Control de costos |
| C113 | D07§14 | Criterio de finalización |
| C114 | D07§15 | Orden inmediata |
| C115 | D08§1 | Recuperación de USBTV OS 0.4.0 |
| C116 | D08§2 | Implementación de USBTV Artifact Manager |
| C117 | D08§3 | Persistencia obligatoria |
| C118 | D08§4 | GitHub como fuente central de verdad |
| C119 | D08§5 | Publicación inmediata de Cloudflare |
| C120 | D08§6 | Compilación reproducible |
| C121 | D08§7 | Auditor automático de artefactos |
| C122 | D08§8 | Ejecución paralela |
| C123 | D08§9 | Conservación del objetivo principal |
| C124 | D08§10 | Evidencia obligatoria |
| C125 | D08§11 | Orden inmediata |
| C126 | D11§1 | Objetivo fundamental e inalterable |
| C127 | D11§2 | Continuidad de todos los desarrollos existentes |
| C128 | D11§3 | Principio de innovación tecnológica |
| C129 | D11§4 | Arquitectura integral del producto |
| C130 | D11§5 | Desarrollo real de USBTV OS |
| C131 | D11§6 | Desarrollo del mecanismo de arranque |
| C132 | D11§7 | Pendrive inteligente y adaptable |
| C133 | D11§8 | Compatibilidad con USB 1.0 y superiores |
| C134 | D11§9 | Investigación de fabricantes y arquitecturas |
| C135 | D11§10 | Fortalecimiento de USBTV Core |
| C136 | D11§11 | Auditoría de las pruebas existentes |
| C137 | D11§12 | Prototipos progresivos |
| C138 | D11§13 | Televisor piloto y ampliación de pruebas |
| C139 | D11§14 | Fortalecimiento de USBTV Guardian |
| C140 | D11§15 | Fortalecimiento de USBTV Installer |
| C141 | D11§16 | Continuidad y fortalecimiento del sitio USBTV.win |
| C142 | D11§17 | Continuidad de Tizen, webOS y otras aplicaciones |
| C143 | D11§18 | Sistema de actualizaciones |
| C144 | D11§19 | Artefactos físicos obligatorios |
| C145 | D11§20 | Persistencia del proyecto |
| C146 | D11§21 | Desarrollo autónomo y paralelo |
| C147 | D11§22 | Gestión de tareas pendientes |
| C148 | D11§23 | Indicadores de avance |
| C149 | D11§24 | Restricción económica absoluta |
| C150 | D11§25 | Criterio de éxito del producto |
| C151 | D11§26 | Mandato final |
| C152 | D12§1 | Cambio obligatorio de enfoque |
| C153 | D12§2 | Objetivo principal del producto |
| C154 | D12§3 | Continuidad integral del proyecto |
| C155 | D12§4 | Liberación obligatoria de USBTV OS 0.4.1 Alpha |
| C156 | D12§5 | Catálogo funcional obligatorio |
| C157 | D12§6 | Funcionalidades mínimas exigidas para la versión 0.4.1 |
| C158 | D12§7 | Construcción de imágenes USBTV OS |
| C159 | D12§8 | Investigación del arranque directo desde USB |
| C160 | D12§9 | Compatibilidad con USB 1.0 |
| C161 | D12§10 | Instalador funcional |
| C162 | D12§11 | Actualización obligatoria del sitio USBTV.win |
| C163 | D12§12 | Nueva página de funcionalidades |
| C164 | D12§13 | Canal de distribución de versiones |
| C165 | D12§14 | Sistema automático de liberación |
| C166 | D12§15 | Evolución permanente de versiones |
| C167 | D12§16 | Dashboard de avance funcional |
| C168 | D12§17 | USBTV Guardian |
| C169 | D12§18 | Persistencia obligatoria |
| C170 | D12§19 | Política de resolución autónoma |
| C171 | D12§20 | Prohibición de costos |
| C172 | D12§21 | Definición de producto terminado para la versión 0.4.1 |
| C173 | D12§22 | Informe final obligatorio |
| C174 | D12§23 | Orden final de ejecución |
| C175 | D13§1 | Mandato principal |
| C176 | D13§2 | Arquitectura de dominios |
| C177 | D13§3 | Botón principal de instalación |
| C178 | D13§4 | Integración obligatoria de una oficina profesional de diseño digital |
| C179 | D13§5 | Jerarquía de responsabilidades |
| C180 | D13§6 | Protocolo obligatorio de diseño |
| C181 | D13§7 | Sistema de diseño independiente |
| C182 | D13§8 | Eliminación de diseños genéricos de inteligencia artificial |
| C183 | D13§9 | Hooks y automatización de auditorías |
| C184 | D13§10 | Concepto creativo del portal USBTV |
| C185 | D13§11 | Desarrollo de tres propuestas visuales |
| C186 | D13§12 | Estructura del portal de bienvenida |
| C187 | D13§13 | Experiencia visual y animaciones |
| C188 | D13§14 | Catálogo funcional sincronizado |
| C189 | D13§15 | Continuidad de USBTV OS 0.4.1 |
| C190 | D13§16 | Continuidad de todos los componentes |
| C191 | D13§17 | Integración técnica entre dominios |
| C192 | D13§18 | Pruebas obligatorias mediante Playwright |
| C193 | D13§19 | Auditoría profesional de calidad |
| C194 | D13§20 | Seguridad y privacidad |
| C195 | D13§21 | Posicionamiento SEO |
| C196 | D13§22 | Estructura de almacenamiento |
| C197 | D13§23 | Restricción económica absoluta |
| C198 | D13§24 | Despliegue y protección del servicio existente |
| C199 | D13§25 | Entregables obligatorios |
| C200 | D13§26 | Definición de producto terminado |
| C201 | D13§27 | Mandato final de ejecución |
| C202 | O01§1 | Alcance y reglas de gobierno |
| C203 | O01§2 | Catálogo normativo y trazabilidad (100 secciones + 20 enmiendas) |
| C204 | O01§3 | Historias de usuario y aceptación |
| C205 | O01§4 | Arquitectura y diagramas |
| C206 | O01§5 | Modelo de datos conceptual, lógico y físico |
| C207 | O01§6 | Indicadores, pruebas y puertas de calidad |
| C208 | O01§7 | Entregables, versiones y cierre |
