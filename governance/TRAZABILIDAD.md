# Matriz de trazabilidad — LB-2026-12-04

Generada por `governance/build_directive.py`. Pruebas G01–G16: `scripts/audit_governance.py`; último resultado en `evidence/governance/auditoria-ultima.json`.

| Requisito | Secciones (directiva) | Criterios de aceptación | Pruebas | Evidencia | Responsable | Estado |
|---|---|---|---|---|---|---|
| R051 Plataforma funcional oficial app.usbtv.win. | E01§2 (S002), E01§3 (S003), E01§17 (S017), D13§2 (S176), D13§3 (S177), D14 | 1. Ningún archivo del repositorio ni de la carpeta maestra usa smarTV.usbtv.win salvo en contexto histórico marcado.<br>2. El botón Instalar USBTV del portal usbtv.win enlaza exactamente https://app.usbtv.win.<br>3. app.usbtv.win tiene registro DNS, certificado activo y responde 200 en producción. | G01, G02, G03 | evidence/governance/auditoria-ultima.json, documentation/informes/portal/VERIFICACION-PRODUCCION-2026-12-04.md | hilo Crear portal de bienvenida usbtv.win (sitio) y hilo de gobernanza (texto) | En integración |
| R052 Versión inicial USBTV 1.0 Alpha. | E01§2 (S002), E01§4 (S004), E01§16 (S016) | 1. La directiva maestra declara USBTV 1.0 Alpha (id técnico 1.0.0-alpha.1) como versión inicial oficial.<br>2. Existe una imagen 1.0.0-alpha.1 descargable con manifiesto, firma y SHA-256 verificables.<br>3. Si solo se validó en laboratorio, se publica como 'USBTV 1.0 Alpha — Edición de laboratorio'. | G04, G05 | evidence/governance/auditoria-ultima.json, releases/usbtv-os/1.0.0-alpha.1/manifest.json, tests/results/usbtv-os/1.0.0-alpha.1/resultados.json, product/FEATURES.json | hilo Entregar USBTV OS 0.4.1 Alpha como producto (imagen) y hilo de gobernanza (texto) | En implementación |
| R053 Inmutabilidad del alcance hasta completar el proyecto. | E01§6 (S006), E01§20 (S020), D03§24 (S084) | 1. La directiva contiene el texto de reemplazo del punto 6 de la enmienda.<br>2. La frase 'Solo el propietario del proyecto podrá autorizar modificaciones de alcance...' no aparece como norma vigente.<br>3. Ningún archivo de gobernanza contiene un mecanismo para reducir el alcance. | G06, G07 | evidence/governance/auditoria-ultima.json | hilo de gobernanza | En auditoría |
| R054 Autonomía de ejecución ordinaria. | E01§7 (S007), E01§12 (S012), E01§18 (S018), D03§2 (S062), D05§1 (S091) | 1. AGENTS.md y CLAUDE.md incluyen la autorización general y la lista de actividades del punto 7.<br>2. Toda cláusula anterior que pedía autorización para una actividad ordinaria queda anotada como enmendada. | G08, G09 | AGENTS.md, CLAUDE.md, evidence/governance/auditoria-ultima.json | hilo de gobernanza | En auditoría |
| R055 Prohibición de confirmaciones innecesarias. | E01§7 (S007), E01§20 (S020) | 1. AGENTS.md enumera las 7 expresiones prohibidas del punto 7.<br>2. Las expresiones prohibidas solo aparecen dentro de esa lista y del texto literal de la enmienda. | G10 | AGENTS.md, evidence/governance/auditoria-ultima.json | hilo de gobernanza | En auditoría |
| R056 Resolución autónoma de decisiones técnicas. | E01§8 (S008) | 1. AGENTS.md describe el protocolo investigar, comparar, decidir, implementar, probar y registrar.<br>2. Las decisiones técnicas relevantes quedan en DECISIONS.md con motivo. | G08 | AGENTS.md, DECISIONS.md | todos los hilos | En auditoría |
| R057 Prohibición de trasladar tareas ejecutables al propietario. | E01§9 (S009), D07§12 (S111) | 1. AGENTS.md incluye la comprobación de 8 pasos del punto 9 antes de pedir intervención humana.<br>2. BLOCKERS.json solo registra impedimentos con herramienta, operación, mensaje y acción mínima. | G08, G11 | AGENTS.md, BLOCKERS.json | todos los hilos | En auditoría |
| R058 Continuidad entre tareas y sesiones. | E01§12 (S012), D02§15 (S052), D03§23 (S083), D05§7 (S097) | 1. PROJECT_STATE.json, TASK_QUEUE.json y BLOCKERS.json existen y son JSON válidos.<br>2. AGENTS.md indica el procedimiento de reanudación. | G11, G12 | PROJECT_STATE.json, TASK_QUEUE.json, AGENTS.md | todos los hilos | En implementación |
| R059 Migración de dominio sin interrupciones injustificadas. | E01§3 (S003), D13§24 (S198) | 1. usbtv.win sigue respondiendo 200 durante y después de la migración.<br>2. app.usbtv.win responde 200 con HTTPS válido antes de retirar rutas antiguas.<br>3. Si existe smarTV.usbtv.win, redirige con 301 a app.usbtv.win conservando ruta y parámetros. | G03 | evidence/governance/auditoria-ultima.json, documentation/informes/portal/VERIFICACION-PRODUCCION-2026-12-04.md | hilo Crear portal de bienvenida usbtv.win | En integración |
| R060 Conservación de versiones históricas. | E01§4 (S004) | 1. releases/ conserva ReSmartUSB-0.1.0, 0.2.0, 0.3.0 y 0.4.0 con su .sha256 y el hash coincide.<br>2. releases/artifacts.json conserva el registro de USBTV OS 0.4.1. | G13 | releases/, evidence/governance/auditoria-ultima.json | todos los hilos | En auditoría |
| R061 Verificación de ausencia de instrucciones contradictorias. | E01§1 (S001), E01§14 (S014) | 1. Toda cláusula de directivas anteriores que exige autorización para actividades ordinarias lleva anotación de enmienda o de compatibilidad con el punto 11.<br>2. La auditoría se ejecuta en CI en cada cambio de la directiva. | G09, G14 | evidence/governance/auditoria-ultima.json | hilo de gobernanza | Bloqueado con evidencia |
| R062 Prohibición de declarar terminado un proyecto incompleto. | E01§13 (S013), E01§19 (S019), D03§24 (S084) | 1. Ningún requisito está en Aprobado, Publicado o Verificado en producción con pruebas en rojo.<br>2. PROJECT_STATE.json no declara alcanzado el objetivo principal sin evidencia de un TV no Smart físico. | G15, G16 | evidence/governance/auditoria-ultima.json | todos los hilos | En auditoría |

R001–R050: Bloqueado con evidencia. La enmienda menciona 50 requisitos protegidos previos (R001-R050) de un USBTV_MASTER_DIRECTIVE.md de 100 secciones. Ese documento no existe en la carpeta USBTV del Mac, en ninguna rama de Artisarq/usbtv-platform ni en los archivos del proyecto, y ninguna directiva del chat del proyecto enumera R001-R050. No se reconstruyen de memoria para no inventar su texto. Se incorporan literalmente cuando el propietario entregue el archivo original.

## Mapa de secciones

| Sección | Referencia | Título |
|---|---|---|
| S001 | E01§1 | Aplicación transversal |
| S002 | E01§2 | Identificación oficial del proyecto |
| S003 | E01§3 | Cambio obligatorio de plataforma funcional |
| S004 | E01§4 | Nueva versión inicial oficial |
| S005 | E01§5 | Nueva hoja de ruta oficial |
| S006 | E01§6 | Inmutabilidad absoluta del alcance durante el desarrollo |
| S007 | E01§7 | Autorización general de ejecución autónoma |
| S008 | E01§8 | Autonomía para decisiones técnicas |
| S009 | E01§9 | Prohibición de trasladar responsabilidades al propietario |
| S010 | E01§10 | Gestión autónoma de bloqueos |
| S011 | E01§11 | Límites de la autorización general |
| S012 | E01§12 | Protocolo de ejecución continua |
| S013 | E01§13 | Control de trabajos incompletos |
| S014 | E01§14 | Verificación de integridad de las 100 secciones |
| S015 | E01§15 | Requerimientos protegidos adicionales |
| S016 | E01§16 | Definición de USBTV 1.0 Alpha |
| S017 | E01§17 | Actualización obligatoria de ambos portales |
| S018 | E01§18 | Orden inmediata de ejecución |
| S019 | E01§19 | Condición definitiva de finalización |
| S020 | E01§20 | Mandato constitucional definitivo |
| S021 | D01§1 | Perfil profesional |
| S022 | D01§2 | Objetivo del proyecto |
| S023 | D01§3 | Identidad comercial |
| S024 | D01§4 | Diseño visual |
| S025 | D01§5 | Estructura del sitio |
| S026 | D01§6 | Arquitectura tecnológica objetivo |
| S027 | D01§7 | USBTV Guardian |
| S028 | D01§8 | Sistema de actualizaciones |
| S029 | D01§9 | Arquitectura del sitio web |
| S030 | D01§10 | Posicionamiento SEO |
| S031 | D01§11 | Diferenciación competitiva |
| S032 | D01§12 | Indicadores de transparencia |
| S033 | D01§13 | Seguridad |
| S034 | D01§14 | Despliegue |
| S035 | D01§15 | Criterios de aceptación |
| S036 | D01§16 | Entregables obligatorios |
| S037 | D01§17 | Instrucción final de ejecución |
| S038 | D02§1 | Instrucción principal |
| S039 | D02§2 | Objetivo tecnológico inalterable |
| S040 | D02§3 | Estado actual que debes resolver |
| S041 | D02§4 | Protocolo obligatorio de ejecución |
| S042 | D02§5 | Prioridad crítica: construir USBTV OS |
| S043 | D02§6 | Investigación profunda del televisor piloto |
| S044 | D02§7 | Motor de compatibilidad universal |
| S045 | D02§8 | Compatibilidad desde USB 1.0 |
| S046 | D02§9 | USB Creator completamente funcional |
| S047 | D02§10 | Channel Guardian autónomo |
| S048 | D02§11 | Eliminar dependencia directa de m3u.cl |
| S049 | D02§12 | Sistema de firma y actualizaciones |
| S050 | D02§13 | Sitio promocional USBTV.win |
| S051 | D02§14 | Agente autónomo de investigación y desarrollo |
| S052 | D02§15 | Gestión de tareas interrumpidas |
| S053 | D02§16 | Política de autonomía |
| S054 | D02§17 | Prohibición de pendientes artificiales |
| S055 | D02§18 | Validación por niveles |
| S056 | D02§19 | Criterios obligatorios de aceptación |
| S057 | D02§20 | Entregables finales |
| S058 | D02§21 | Restricción económica absoluta |
| S059 | D02§22 | Orden inmediato de ejecución |
| S060 | D02§23 | Mandato final |
| S061 | D03§1 | Naturaleza de esta instrucción |
| S062 | D03§2 | Autorización operativa expresa |
| S063 | D03§3 | Prohibición de detención injustificada |
| S064 | D03§4 | Corrección del objetivo tecnológico |
| S065 | D03§5 | Corrección de la estrategia de investigación |
| S066 | D03§6 | Investigación del Samsung piloto |
| S067 | D03§7 | Creación de infraestructura GitHub |
| S068 | D03§8 | Desarrollo de USBTV Firmware Registry |
| S069 | D03§9 | Estructura de la biblioteca de firmware |
| S070 | D03§10 | Desarrollo de USBTV Firmware Manager |
| S071 | D03§11 | Agente autónomo de investigación |
| S072 | D03§12 | Desarrollo de adaptadores por plataforma |
| S073 | D03§13 | Corrección del problema de video |
| S074 | D03§14 | Publicación obligatoria del sitio web |
| S075 | D03§15 | Funcionalidades del portal público |
| S076 | D03§16 | Base de datos productiva |
| S077 | D03§17 | Administración de archivos |
| S078 | D03§18 | Configuración de GitHub Actions |
| S079 | D03§19 | Automatización de Channel Guardian |
| S080 | D03§20 | Firma criptográfica productiva |
| S081 | D03§21 | Dashboard de control del proyecto |
| S082 | D03§22 | Control de costos |
| S083 | D03§23 | Continuidad de ejecución |
| S084 | D03§24 | Prohibición de decisiones unilaterales de alcance |
| S085 | D03§25 | Cuándo puedes solicitar intervención humana |
| S086 | D03§26 | Niveles de validación |
| S087 | D03§27 | Criterios de aceptación de infraestructura |
| S088 | D03§28 | Auditoría final obligatoria |
| S089 | D03§29 | Formato de informe |
| S090 | D03§30 | Orden inmediata de ejecución |
| S091 | D05§1 | Autorización administrativa permanente |
| S092 | D05§2 | Solicitud de accesos bajo demanda |
| S093 | D05§3 | Prohibición de inventar bloqueos |
| S094 | D05§4 | Gestión de permisos del entorno |
| S095 | D05§5 | Prohibición de detención global |
| S096 | D05§6 | Prohibición de respuestas sin ejecución |
| S097 | D05§7 | Persistencia y recuperación del trabajo |
| S098 | D05§8 | Ejecución inmediata |
| S099 | D05§9 | Regla fundamental de operación |
| S100 | D07§1 | Reconciliación inmediata de versiones |
| S101 | D07§2 | Publicación inmediata de USBTV.win |
| S102 | D07§3 | Generación de claves criptográficas |
| S103 | D07§4 | GitHub como repositorio central del proyecto |
| S104 | D07§5 | Biblioteca centralizada de firmware |
| S105 | D07§6 | Corrección de las listas M3U vacías |
| S106 | D07§7 | Implementación del registro de televisores |
| S107 | D07§8 | Agentes autónomos productivos |
| S108 | D07§9 | Corrección del problema de reproducción de video |
| S109 | D07§10 | Mantener el objetivo principal |
| S110 | D07§11 | Control de accesos |
| S111 | D07§12 | Prohibición de trasladar trabajo al propietario |
| S112 | D07§13 | Control de costos |
| S113 | D07§14 | Criterio de finalización |
| S114 | D07§15 | Orden inmediata |
| S115 | D08§1 | Recuperación de USBTV OS 0.4.0 |
| S116 | D08§2 | Implementación de USBTV Artifact Manager |
| S117 | D08§3 | Persistencia obligatoria |
| S118 | D08§4 | GitHub como fuente central de verdad |
| S119 | D08§5 | Publicación inmediata de Cloudflare |
| S120 | D08§6 | Compilación reproducible |
| S121 | D08§7 | Auditor automático de artefactos |
| S122 | D08§8 | Ejecución paralela |
| S123 | D08§9 | Conservación del objetivo principal |
| S124 | D08§10 | Evidencia obligatoria |
| S125 | D08§11 | Orden inmediata |
| S126 | D11§1 | Objetivo fundamental e inalterable |
| S127 | D11§2 | Continuidad de todos los desarrollos existentes |
| S128 | D11§3 | Principio de innovación tecnológica |
| S129 | D11§4 | Arquitectura integral del producto |
| S130 | D11§5 | Desarrollo real de USBTV OS |
| S131 | D11§6 | Desarrollo del mecanismo de arranque |
| S132 | D11§7 | Pendrive inteligente y adaptable |
| S133 | D11§8 | Compatibilidad con USB 1.0 y superiores |
| S134 | D11§9 | Investigación de fabricantes y arquitecturas |
| S135 | D11§10 | Fortalecimiento de USBTV Core |
| S136 | D11§11 | Auditoría de las pruebas existentes |
| S137 | D11§12 | Prototipos progresivos |
| S138 | D11§13 | Televisor piloto y ampliación de pruebas |
| S139 | D11§14 | Fortalecimiento de USBTV Guardian |
| S140 | D11§15 | Fortalecimiento de USBTV Installer |
| S141 | D11§16 | Continuidad y fortalecimiento del sitio USBTV.win |
| S142 | D11§17 | Continuidad de Tizen, webOS y otras aplicaciones |
| S143 | D11§18 | Sistema de actualizaciones |
| S144 | D11§19 | Artefactos físicos obligatorios |
| S145 | D11§20 | Persistencia del proyecto |
| S146 | D11§21 | Desarrollo autónomo y paralelo |
| S147 | D11§22 | Gestión de tareas pendientes |
| S148 | D11§23 | Indicadores de avance |
| S149 | D11§24 | Restricción económica absoluta |
| S150 | D11§25 | Criterio de éxito del producto |
| S151 | D11§26 | Mandato final |
| S152 | D12§1 | Cambio obligatorio de enfoque |
| S153 | D12§2 | Objetivo principal del producto |
| S154 | D12§3 | Continuidad integral del proyecto |
| S155 | D12§4 | Liberación obligatoria de USBTV OS 0.4.1 Alpha |
| S156 | D12§5 | Catálogo funcional obligatorio |
| S157 | D12§6 | Funcionalidades mínimas exigidas para la versión 0.4.1 |
| S158 | D12§7 | Construcción de imágenes USBTV OS |
| S159 | D12§8 | Investigación del arranque directo desde USB |
| S160 | D12§9 | Compatibilidad con USB 1.0 |
| S161 | D12§10 | Instalador funcional |
| S162 | D12§11 | Actualización obligatoria del sitio USBTV.win |
| S163 | D12§12 | Nueva página de funcionalidades |
| S164 | D12§13 | Canal de distribución de versiones |
| S165 | D12§14 | Sistema automático de liberación |
| S166 | D12§15 | Evolución permanente de versiones |
| S167 | D12§16 | Dashboard de avance funcional |
| S168 | D12§17 | USBTV Guardian |
| S169 | D12§18 | Persistencia obligatoria |
| S170 | D12§19 | Política de resolución autónoma |
| S171 | D12§20 | Prohibición de costos |
| S172 | D12§21 | Definición de producto terminado para la versión 0.4.1 |
| S173 | D12§22 | Informe final obligatorio |
| S174 | D12§23 | Orden final de ejecución |
| S175 | D13§1 | Mandato principal |
| S176 | D13§2 | Arquitectura de dominios |
| S177 | D13§3 | Botón principal de instalación |
| S178 | D13§4 | Integración obligatoria de una oficina profesional de diseño digital |
| S179 | D13§5 | Jerarquía de responsabilidades |
| S180 | D13§6 | Protocolo obligatorio de diseño |
| S181 | D13§7 | Sistema de diseño independiente |
| S182 | D13§8 | Eliminación de diseños genéricos de inteligencia artificial |
| S183 | D13§9 | Hooks y automatización de auditorías |
| S184 | D13§10 | Concepto creativo del portal USBTV |
| S185 | D13§11 | Desarrollo de tres propuestas visuales |
| S186 | D13§12 | Estructura del portal de bienvenida |
| S187 | D13§13 | Experiencia visual y animaciones |
| S188 | D13§14 | Catálogo funcional sincronizado |
| S189 | D13§15 | Continuidad de USBTV OS 0.4.1 |
| S190 | D13§16 | Continuidad de todos los componentes |
| S191 | D13§17 | Integración técnica entre dominios |
| S192 | D13§18 | Pruebas obligatorias mediante Playwright |
| S193 | D13§19 | Auditoría profesional de calidad |
| S194 | D13§20 | Seguridad y privacidad |
| S195 | D13§21 | Posicionamiento SEO |
| S196 | D13§22 | Estructura de almacenamiento |
| S197 | D13§23 | Restricción económica absoluta |
| S198 | D13§24 | Despliegue y protección del servicio existente |
| S199 | D13§25 | Entregables obligatorios |
| S200 | D13§26 | Definición de producto terminado |
| S201 | D13§27 | Mandato final de ejecución |
