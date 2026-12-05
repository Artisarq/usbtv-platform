# USBTV_MASTER_DIRECTIVE

**USBTV — Un USB. Una segunda vida.**

Línea base oficial: **LB-2026-12-05c** (Enmienda constitucional del 2026-12-04, E01).
Documento generado por `governance/build_directive.py` desde el texto literal de las directivas del propietario. No editar a mano: editar las fuentes o las anotaciones y regenerar.

## Parte 0. Alcance y forma de leer este documento

1. Este es el único documento maestro del proyecto. Reúne la directiva oficial de 100 secciones O02, la enmienda E01, la especificación integral O01 y todas las directivas textuales anteriores del propietario (14 directivas, D01 a D14, más 9 instrucciones breves B01 a B09).
2. Precedencia: E01 prevalece sobre todo lo anterior. Entre directivas anteriores prevalece la más reciente en lo que se contradigan. Todo requisito anterior que E01 no modifica expresamente sigue vigente (E01§1).
3. El texto de cada directiva se conserva literal. Donde E01 cambia o acota una cláusula, la línea lleva una anotación entre ⟦ ⟧. Así se mantiene la trazabilidad histórica sin dejar instrucciones contradictorias vigentes.
4. Las 100 secciones normativas S001–S100 y sus pruebas T001–T100 son las de la especificación integral O01 (Parte 3c). Las cláusulas de las directivas textuales llevan un identificador global C001, C002… en orden de aparición: 20 de la enmienda y 188 de las directivas anteriores.
5. **Sobre las "100 secciones" y R001–R050.** Fuente: `governance/fuentes/O01.txt`, texto de USBTV_Especificacion_Integral.docx (SHA-256 `61e31081572bc49a6ee8a3c76b9451fff4c4dba18dbf73b8f8eafe0bac14d2a4`), entregado por el propietario el 2026-12-05. El propio documento advierte: "Consolida la directiva de 100 secciones y su enmienda de 20 secciones, presentes en la conversación. No constituye certificación de implementación ni inspección del repositorio. Los diseños de datos, identificadores de prueba y umbrales adicionales de este documento son especificaciones propuestas, no resultados observados." Por eso sus secciones, requisitos y entregables se incorporan como norma vigente, y su estado de implementación se registra como no auditado hasta que haya evidencia. Donde O01 resume la enmienda (E02–E20), manda el texto literal de E01 (Parte 2).
6. **Documento de 100 secciones O02 (oficial del 2026-12-05 14:41 UTC hasta su reemplazo por O03).** El 2026-12-05 el propietario entregó `USBTV_MASTER_DIRECTIVE.md` (SHA-256 del original `4cebc18b16ca15f32e0a2d9e51a9791ed7df83c7aeafda3f4c4fdfd648ba72f0`, mensaje `cmsg_01TFCoqdSSy3jW1PcswAP6qrCQGoXYwFtvPH1Y5eXnqHb4`) con la instrucción: "Considera este documento como el oficial de 100 secciones". Su texto literal está en `governance/fuentes/O02.md` (ruta local del propietario reemplazada por un marcador). El documento dice de sí mismo: "Esta reconstrucción normativa utiliza el historial y la especificación USBTV_Especificacion_Integral.docx recuperada de la biblioteca. Los procedimientos ampliados son instrucciones de implementación, no resultados observados. No se ha auditado el repositorio ni certificado hardware en la preparación de este documento." Comparación con O01: obligación, prueba y aceptación de las 100 secciones, R001–R062 y D01–D58 son idénticos (0 diferencias de contenido). O02 agrega Procedimiento de ejecución en cada una de las 100 secciones; Parte III: secciones 121–135; Requisitos protegidos adicionales R063–R075 (13); Entregables adicionales D59–D65 (7). El documento salta de la sección 100 a la 121: no hay secciones 101–120 con ese número. La enmienda E01 (Parte 2) se conserva y prevalece en lo que O02 resume de ella.
7. **Directiva oficial vigente (O03).** El 2026-12-05 a las 14:59 UTC el propietario entregó `USBTV_MASTER_DIRECTIVE_AMPLIADO.md` (SHA-256 del original `7f2f0073ed2b5549336bd25e4237c4672b160f43d1242ea084b56896bbf4f176`, mensaje `cmsg_01TFCoqdSSy3jW1PcswAP6qrSRbA2h5rey8b152sRQ6dpL`) con la instrucción: "Considera esta nueva version como la oficial. De aqui en adelante, hasta que este todo en produccion, no mas cambios". Es la fuente oficial de S001–S100 (Parte 3c), de los controles 121–135 (Parte 3d) y de la Parte IV, secciones 136–151 (Parte 3e). Texto literal: `governance/fuentes/O03.md` (ruta local del propietario reemplazada por un marcador). Partes I a III idénticas a O02: sí. Agrega: Parte IV: secciones 136–151 (NotBrowser, 150 RF, 150 HU, 72 RNF, 24 KPI, 22 KRI, R076–R085, D66–D72).
8. **Congelamiento de la directiva hasta producción.** Por instrucción del propietario del 2026-12-05 ("De aqui en adelante, hasta que este todo en produccion, no mas cambios"), el texto normativo queda congelado en la línea base LB-2026-12-05c hasta que todo esté en producción. Ningún agente agrega, quita ni modifica secciones, requisitos, entregables, criterios de aceptación ni alcance. Siguen permitidos, porque no cambian la norma: registrar estados, evidencias y resultados de pruebas; corregir errores de transcripción con evidencia; y la implementación de lo ya exigido. Este congelamiento coincide con E01§6 y R053.

## Parte 1. Identificación oficial del proyecto (E01§2)

| Campo | Valor |
|---|---|
| Proyecto | USBTV / ReSmartUSB |
| Portal institucional | https://usbtv.win |
| Plataforma funcional | https://app.usbtv.win |
| Repositorio | https://github.com/Artisarq/usbtv-platform |
| Versión inicial oficial del sistema operativo | USBTV 1.0 Alpha (id técnico `1.0.0-alpha.1`) |
| Base tecnológica | Android AOSP personalizado específicamente para USBTV |
| Presupuesto adicional autorizado | USD 0 |
| Eslogan | Un USB. Una segunda vida. |
| Botón "Instalar USBTV" del portal | dirige a https://app.usbtv.win |

Versiones anteriores conservadas como antecedentes históricos, experimentales y de investigación: 0.1.0, 0.2.0, 0.3.0, 0.4.0 y 0.4.1 (E01§4, R060).

## Parte 2. Enmienda constitucional E01 (texto íntegro y vigente)

Fecha: 2026-12-04T02:59Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr1E2Qx3qTohjWh5SrY8XiRH` · Fuente literal: `governance/fuentes/E01.txt`

Reenviada el 2026-12-05T03:51:07Z (`cmsg_01TFCoqdSSy3jW1PcswAP6qrCkdJsJXHTknQVLNUktQp6N`): texto idéntico a E01 (19 550 caracteres, mismas 20 secciones); no hay cambios que incorporar.

USBTV — ENMIENDA CONSTITUCIONAL DE CUMPLIMIENTO OBLIGATORIO Y AUTONOMÍA DE EJECUCIÓN  

#### C001 · E01 §1. Aplicación transversal

Esta instrucción constituye una modificación oficial de USBTV_MASTER_DIRECTIVE.md.  
Deberás actualizar directamente las 100 secciones existentes, incorporando las modificaciones aquí establecidas.  
No crear un documento complementario que mantenga instrucciones contradictorias.  
Consolidar todas las instrucciones en un único documento maestro actualizado.  
Conservar íntegramente los requerimientos anteriores que no sean expresamente modificados por esta directiva.  

#### C002 · E01 §2. Identificación oficial del proyecto

Proyecto: USBTV / ReSmartUSB.  
Portal institucional:  
https://usbtv.win  
Plataforma funcional:  
https://app.usbtv.win  
Repositorio:  
https://github.com/Artisarq/usbtv-platform  
Versión inicial oficial del sistema operativo:  
USBTV 1.0 Alpha  
Base tecnológica:  
Android AOSP personalizado específicamente para USBTV.  
Presupuesto adicional autorizado:  
USD 0.  
Eslogan:  
Un USB. Una segunda vida.  

#### C003 · E01 §3. Cambio obligatorio de plataforma funcional

Reemplazar todas las referencias a:  
https://smarTV.usbtv.win  
Por:  
https://app.usbtv.win  
Aplicar este cambio en:  

* Código fuente.  
* Documentación.  
* Directiva maestra.  
* Configuraciones.  
* Manifiestos.  
* Workflows.  
* Archivos JSON.  
* Enlaces.  
* Botones.  
* Pruebas automatizadas.  
* Instaladores.  
* Aplicaciones.  
* Releases.  
* Configuración de Cloudflare.  
* Configuración de GitHub.  
* Metadatos.  
* Sitemap.  
* Robots.txt.  
* SEO.  
* Open Graph.  
* Políticas de privacidad.  
* Manuales.  
* Guías.  
* Capturas propias.  
* Paneles.  
* Indicadores.  
* Diagramas.  
* Registros de arquitectura.  

Conservar las referencias históricas cuando sean necesarias para mantener la trazabilidad.  
No eliminar la plataforma anterior antes de verificar el funcionamiento integral de app.usbtv.win.  
Cuando sea técnicamente posible, configurar una redirección permanente desde el dominio anterior hacia el nuevo, conservando rutas y parámetros.  
No interrumpir el servicio durante la migración.  
Verificar DNS, HTTPS, certificados, rutas, descargas y funcionamiento en producción.  
El botón Instalar USBTV del portal institucional deberá dirigir obligatoriamente a:  
https://app.usbtv.win  

#### C004 · E01 §4. Nueva versión inicial oficial

La primera versión pública del sistema operativo Android personalizado para este proyecto será:  
USBTV 1.0 Alpha  
Las versiones anteriores 0.1.0, 0.2.0, 0.3.0, 0.4.0 y 0.4.1 deberán conservarse como antecedentes históricos, experimentales y de investigación.  
No eliminar sus archivos, código, pruebas ni evidencias.  
Utilizar todo el conocimiento y código desarrollado anteriormente para construir USBTV 1.0 Alpha.  
No comenzar nuevamente desde cero.  
No limitarse a cambiar el número de versión.  
La nueva versión deberá representar una entrega real, integrada, verificable y descargable.  
Actualizar:  

* Versionado.  
* Manifiestos.  
* Instaladores.  
* Repositorios.  
* Contenedores.  
* Releases.  
* Documentación.  
* Interfaz gráfica.  
* Catálogo funcional.  
* Indicadores.  
* Sistema de actualizaciones.  
* Archivos de configuración.  
* Pruebas.  
* Ambos sitios web.  

Utilizar identificadores técnicos compatibles con versionado semántico, como `1.0.0-alpha.1`, manteniendo como denominación pública USBTV 1.0 Alpha.  
No presentar una versión Alpha como una versión estable certificada.  

#### C005 · E01 §5. Nueva hoja de ruta oficial

Establecer la siguiente evolución:  
Versión	Objetivo  
USBTV 1.0 Alpha	Primera distribución oficial de Android personalizado.  
USBTV 1.1 Alpha	Optimización y estabilidad.  
USBTV 1.2 Alpha	Adaptación de arquitecturas y hardware.  
USBTV 1.3 Alpha	Lanzadores y mecanismos de arranque candidatos.  
USBTV 1.4 Alpha	Objetivo de primera ejecución física desde USB.  
USBTV 1.5 Alpha	Controladores y multimedia.  
USBTV 1.6 Alpha	Aplicaciones y conectividad.  
USBTV 1.7 Alpha	Instalación y recuperación.  
USBTV 1.8 Alpha	Integración y optimización general.  
USBTV 1.9 Beta	Validación integral de hardware compatible.  
USBTV 2.0 Stable	Primera distribución estable certificada.  
Esta planificación no autoriza declarar versiones terminadas sin superar sus criterios de aceptación.  
El número de versión nunca sustituye la evidencia técnica.  

#### C006 · E01 §6. Inmutabilidad absoluta del alcance durante el desarrollo

Eliminar de la directiva maestra la siguiente instrucción:  
«Solo el propietario del proyecto podrá autorizar modificaciones de alcance, objetivos, restricciones o criterios de aceptación».  
Reemplazarla obligatoriamente por:  
El propietario del proyecto no autoriza ningún cambio de alcance, objetivos, restricciones, requerimientos ni criterios de aceptación durante el desarrollo. Estos permanecerán inalterables hasta que el proyecto esté completamente terminado, integrado, probado, verificado y cumpla la totalidad de los criterios de aceptación establecidos.  
No interpretar esta disposición como una invitación a solicitar cambios.  
No generar solicitudes de reducción de alcance.  
No proponer eliminar requisitos porque sean difíciles de implementar.  
No solicitar autorización para sustituir el objetivo tecnológico.  
No flexibilizar criterios de aceptación.  
No modificar requisitos para declarar éxito.  
No eliminar componentes para simplificar el desarrollo.  
No cambiar el objetivo por otro que resulte más sencillo.  
Las decisiones técnicas de implementación podrán evolucionar autónomamente, siempre que respeten la totalidad de los requerimientos protegidos.  

#### C007 · E01 §7. Autorización general de ejecución autónoma

El propietario ha establecido el objetivo, los requerimientos, las restricciones y los criterios de aceptación.  
Por consiguiente, queda autorizada la ejecución autónoma de las actividades ordinarias necesarias para completar el proyecto dentro de dichos límites.  
No solicitar confirmaciones adicionales para:  

* Investigar.  
* Programar.  
* Compilar.  
* Instalar dependencias gratuitas previamente auditadas.  
* Construir componentes.  
* Crear archivos.  
* Corregir errores.  
* Ejecutar pruebas.  
* Realizar auditorías.  
* Optimizar código.  
* Mejorar interfaces.  
* Investigar competidores.  
* Obtener capturas públicas legítimas.  
* Construir contenedores.  
* Generar imágenes Android.  
* Crear instaladores.  
* Preparar releases.  
* Configurar automatizaciones.  
* Actualizar documentación.  
* Generar manifiestos.  
* Crear perfiles.  
* Integrar componentes.  
* Ejecutar pruebas de regresión.  
* Implementar mecanismos de recuperación.  
* Publicar mediante la infraestructura existente cuando se disponga de los permisos correspondientes.  
* Verificar los sitios en producción.  
* Corregir deficiencias.  
* Continuar las siguientes tareas ejecutables.  

La ausencia de una respuesta del propietario no constituye un bloqueo para actividades previamente autorizadas.  
No utilizar expresiones como:  

* «Estoy esperando tu OK».  
* «¿Quieres que continúe?».  
* «¿Autorizas que implemente esto?».  
* «Puedo hacerlo si me lo solicitas».  
* «Dejé esta funcionalidad pendiente de tu confirmación».  
* «No avancé porque no me indicaste el siguiente paso».  
* «Cuando me autorices, comenzaré».  

Si conoces el objetivo y la tarea está comprendida en la directiva maestra, ejecútala.  

#### C008 · E01 §8. Autonomía para decisiones técnicas

El agente deberá resolver autónomamente las decisiones técnicas ordinarias.  
Esto comprende:  

* Selección de bibliotecas.  
* Selección de herramientas gratuitas.  
* Organización del código.  
* Refactorización.  
* Arquitectura interna.  
* Optimización.  
* Estructura de datos.  
* Automatización.  
* Integración.  
* Diseño visual.  
* Pruebas.  
* Empaquetado.  
* Distribución.  
* Resolución de dependencias.  

Cada decisión importante deberá respetar el protocolo de investigación, comparación de alternativas, análisis de riesgos y verificación establecido en la directiva maestra.  
No solicitar al propietario que seleccione entre alternativas técnicas cuando exista evidencia suficiente para determinar la mejor opción.  
Investiga, compara, decide, implementa, prueba y registra.  
La autonomía técnica no autoriza modificar el alcance del producto.  

#### C009 · E01 §9. Prohibición de trasladar responsabilidades al propietario

No trasladar al propietario actividades que puedan ser ejecutadas por el agente mediante sus herramientas disponibles.  
Antes de solicitar intervención humana, comprobar:  

1. Si existe una herramienta disponible.  
2. Si existe acceso autorizado.  
3. Si existe una alternativa gratuita.  
4. Si existe una solución local.  
5. Si existe una automatización.  
6. Si existe una dependencia equivalente.  
7. Si existe una alternativa reversible.  
8. Si otra línea de trabajo puede avanzar.  

No pedir al propietario que investigue información pública que el agente puede investigar.  
No pedir capturas que el agente puede obtener mediante Playwright.  
No pedir que ejecute manualmente comandos que el agente puede ejecutar.  
No pedir que seleccione herramientas cuando el agente puede evaluarlas objetivamente.  
No solicitar instrucciones adicionales para tareas ya definidas.  

#### C010 · E01 §10. Gestión autónoma de bloqueos

Ante un bloqueo:  

1. Identificar el error.  
2. Determinar la causa raíz.  
3. Revisar la documentación.  
4. Investigar alternativas.  
5. Evaluar riesgos.  
6. Ejecutar alternativas seguras.  
7. Construir pruebas de concepto.  
8. Ejecutar pruebas.  
9. Corregir errores.  
10. Verificar resultados.  
11. Registrar evidencias.  
12. Continuar las tareas independientes.  

No detener el proyecto completo por un bloqueo localizado.  
No abandonar un requerimiento por una primera prueba fallida.  
No repetir indefinidamente una estrategia que ha demostrado ser ineficaz.  
No transformar una dificultad técnica en una modificación de alcance.  
Cuando exista una limitación física demostrada, documentarla y continuar investigando otras plataformas.  

#### C011 · E01 §11. Límites de la autorización general

La autorización de ejecución autónoma no permite:  

* Generar costos adicionales.  
* Contratar servicios.  
* Introducir tarjetas bancarias.  
* Exponer credenciales.  
* Eludir controles de acceso.  
* Publicar información privada.  
* Ejecutar operaciones destructivas sobre equipos reales sin consentimiento específico.  
* Modificar permanentemente firmware sin autorización específica.  
* Utilizar infraestructura ajena sin permiso.  
* Fabricar evidencias.  
* Alterar requisitos protegidos.  
* Ocultar errores.  
* Declarar capacidades no verificadas.  

Si existe una de estas restricciones, buscar primero una alternativa gratuita, segura, legítima y reversible.  
No utilizar estas excepciones como justificación general para detener actividades independientes.  
Cuando resulte indispensable una intervención física, una credencial no disponible o un permiso externo, identificar exactamente el impedimento y continuar las demás actividades.  

#### C012 · E01 §12. Protocolo de ejecución continua

Implementar un ciclo permanente de trabajo:  

1. Leer los requisitos protegidos.  
2. Consultar el estado actual.  
3. Identificar tareas pendientes.  
4. Analizar dependencias.  
5. Seleccionar tareas ejecutables.  
6. Investigar.  
7. Implementar.  
8. Compilar.  
9. Probar.  
10. Auditar.  
11. Corregir.  
12. Integrar.  
13. Verificar.  
14. Publicar cuando corresponda.  
15. Verificar producción.  
16. Registrar evidencias.  
17. Actualizar el estado.  
18. Seleccionar la siguiente tarea.  
19. Continuar.  

No esperar una nueva instrucción del propietario entre cada etapa.  
Continuar mientras el entorno, los permisos y los recursos disponibles permitan ejecutar tareas.  
Si se alcanza un límite de sesión, persistir el estado y dejar preparada la reanudación automática o el siguiente procedimiento ejecutable.  
No prometer ejecución en segundo plano si el entorno no dispone de esa capacidad.  

#### C013 · E01 §13. Control de trabajos incompletos

Implementar los siguientes estados:  

* No iniciado.  
* En investigación.  
* En implementación.  
* En pruebas.  
* En corrección.  
* En integración.  
* En auditoría.  
* Bloqueado con evidencia.  
* Aprobado.  
* Publicado.  
* Verificado en producción.  

Una tarea incompleta deberá conservar su estado real.  
No declarar aprobada una tarea que tenga requerimientos pendientes.  
No utilizar una implementación parcial como sustituto de una funcionalidad completa.  
No cerrar tareas con errores críticos.  
No eliminar tareas pendientes del registro.  
No modificar los criterios de aceptación para facilitar su aprobación.  
No utilizar simulaciones como evidencia de funcionamiento físico.  

#### C014 · E01 §14. Verificación de integridad de las 100 secciones

Después de aplicar esta modificación, auditar la totalidad de USBTV_MASTER_DIRECTIVE.md.  
Comprobar:  

* Que las 100 secciones originales se mantienen.  
* Que los 50 requisitos protegidos se conservan.  
* Que los 58 entregables anteriores permanecen vigentes.  
* Que las 12 líneas de desarrollo permanecen activas.  
* Que las 12 puertas de control de calidad permanecen operativas o identificadas según su estado real.  
* Que las 112 capturas competitivas previstas permanecen como objetivo.  
* Que se mantiene USB 1.0 como objetivo de investigación.  
* Que se mantiene Android personalizado.  
* Que se mantiene el pendrive convencional.  
* Que se mantiene el procesamiento mediante hardware original.  
* Que se mantiene la prioridad de televisores no Smart.  
* Que se mantiene la misión ambiental.  
* Que se mantienen UI UX Pro Max y Avoid AI Design.  
* Que se mantiene Guardian.  
* Que se mantienen las aplicaciones complementarias.  
* Que se mantiene el presupuesto adicional de USD 0.  
* Que el dominio funcional oficial es app.usbtv.win.  
* Que la versión inicial oficial es USBTV 1.0 Alpha.  
* Que no existen instrucciones contradictorias de autorización.  
* Que no existen mecanismos que permitan reducir unilateralmente el alcance.  

Actualizar la matriz de trazabilidad y los archivos de gobernanza.  
Registrar esta modificación como la nueva línea base oficial.  
Mantener una copia independiente bajo control del propietario.  

#### C015 · E01 §15. Requerimientos protegidos adicionales

Incorporar:  
ID	Requisito  
R051	Plataforma funcional oficial app.usbtv.win.  
R052	Versión inicial USBTV 1.0 Alpha.  
R053	Inmutabilidad del alcance hasta completar el proyecto.  
R054	Autonomía de ejecución ordinaria.  
R055	Prohibición de confirmaciones innecesarias.  
R056	Resolución autónoma de decisiones técnicas.  
R057	Prohibición de trasladar tareas ejecutables al propietario.  
R058	Continuidad entre tareas y sesiones.  
R059	Migración de dominio sin interrupciones injustificadas.  
R060	Conservación de versiones históricas.  
R061	Verificación de ausencia de instrucciones contradictorias.  
R062	Prohibición de declarar terminado un proyecto incompleto.  
Cada requisito deberá disponer de criterios de aceptación, pruebas, trazabilidad y evidencias.  

#### C016 · E01 §16. Definición de USBTV 1.0 Alpha

La versión inicial deberá incorporar, según las capacidades verificadas de su plataforma:  

* Sistema Android real.  
* Kernel.  
* Ramdisk.  
* Sistema de archivos.  
* Servicios esenciales.  
* Interfaz gráfica USBTV.  
* Motor multimedia.  
* Configuración.  
* Diagnóstico.  
* Gestión de almacenamiento.  
* Guardian.  
* Update.  
* Recovery.  
* Instalador.  
* Manifiesto.  
* Firma.  
* SHA-256.  
* Documentación.  
* Descarga funcional.  
* Pruebas reproducibles.  

Publicar la versión Alpha cuando supere los controles correspondientes a su nivel de validación.  
Si inicialmente funciona exclusivamente en laboratorio, identificarla como:  
USBTV 1.0 Alpha — Edición de laboratorio.  
No utilizar esta denominación para reducir el alcance del producto final.  
La publicación de la versión Alpha no autoriza detener la investigación de arranque directo desde USB en televisores no Smart.  

#### C017 · E01 §17. Actualización obligatoria de ambos portales

Portal institucional  
https://usbtv.win  
Mantener:  

* Identidad institucional.  
* Misión ambiental.  
* Economía circular.  
* Inclusión digital.  
* Experiencia interactiva equivalente a Flash mediante tecnologías modernas.  
* Narrativa animada.  
* Simulador educativo.  
* Calculadora ambiental.  
* Funcionalidades.  
* Investigación.  
* Información competitiva.  
* Estado real del desarrollo.  
* Botón Instalar USBTV.  

Plataforma funcional  
https://app.usbtv.win  
Mantener:  

* Configurador.  
* Compatibilidad.  
* Selección de fabricante.  
* Selección de modelo.  
* Selección de variante.  
* Configuración del pendrive.  
* Instalador.  
* Descargas.  
* Perfiles.  
* Diagnóstico.  
* Actualizaciones.  
* Recuperación.  
* Documentación técnica.  

No declarar realizada la migración hasta verificar ambos dominios.  

#### C018 · E01 §18. Orden inmediata de ejecución

Ejecutar sin solicitar confirmación adicional:  

1. Actualizar la directiva maestra.  
2. Consolidar las modificaciones en un único documento.  
3. Actualizar los requerimientos protegidos.  
4. Eliminar instrucciones contradictorias.  
5. Actualizar AGENTS.md y CLAUDE.md.  
6. Actualizar la matriz de trazabilidad.  
7. Auditar el repositorio.  
8. Migrar la plataforma funcional a app.usbtv.win utilizando los accesos disponibles.  
9. Actualizar enlaces y configuraciones.  
10. Verificar DNS y HTTPS.  
11. Actualizar el versionado a USBTV 1.0 Alpha.  
12. Recuperar las imágenes Android existentes.  
13. Integrar el trabajo anterior.  
14. Construir la nueva versión.  
15. Ejecutar pruebas.  
16. Corregir errores.  
17. Generar artefactos reales.  
18. Construir los contenedores necesarios.  
19. Actualizar GitHub Releases.  
20. Actualizar ambos portales.  
21. Verificar descargas.  
22. Ejecutar el benchmark competitivo.  
23. Obtener capturas reales.  
24. Ejecutar auditorías de siluetas.  
25. Perfeccionar el diseño.  
26. Continuar la investigación de hardware.  
27. Fortalecer el arranque directo desde USB.  
28. Continuar las aplicaciones complementarias.  
29. Fortalecer Guardian.  
30. Ejecutar los Quality Gates.  
31. Registrar resultados.  
32. Continuar con las siguientes tareas pendientes.  

No detenerte después de actualizar la documentación.  
No detenerte después de presentar un informe.  
No detenerte después de generar una versión Alpha.  
No esperar una confirmación para continuar una tarea ya autorizada.  

#### C019 · E01 §19. Condición definitiva de finalización

El proyecto no estará terminado únicamente porque:  

* Exista un portal atractivo.  
* Exista una aplicación web.  
* Exista una imagen Android.  
* Exista un instalador.  
* Exista un repositorio.  
* Existan contenedores.  
* Existan pruebas automatizadas.  
* Existan simulaciones.  
* Exista una versión Alpha.  
* Exista documentación.  
* Existan aplicaciones para Smart TV.  

El objetivo principal deberá demostrarse físicamente mediante un televisor originalmente no Smart que ejecute Android utilizando un pendrive convencional conectado directamente al puerto USB y aprovechando su hardware original.  
Además, deberán cumplirse los restantes requisitos y criterios de aceptación de la directiva maestra.  
No modificar esta definición.  

#### C020 · E01 §20. Mandato constitucional definitivo

El propietario no autoriza cambios de alcance, objetivos, restricciones, requerimientos ni criterios de aceptación durante el desarrollo del proyecto.  
El propietario autoriza la ejecución autónoma de las tareas ordinarias necesarias para cumplir el objetivo establecido.  
No solicites confirmaciones innecesarias.  
No dejes pendientes actividades que puedes ejecutar.  
No reduzcas el alcance.  
No sustituyas el objetivo.  
No declares resultados inexistentes.  
No presentes trabajos parciales como productos terminados.  
No introduzcas costos.  
No abandones componentes.  
No detengas actividades independientes.  
Investiga.  
Decide.  
Construye.  
Compila.  
Integra.  
Prueba.  
Audita.  
Corrige.  
Optimiza.  
Publica dentro de los permisos existentes.  
Verifica.  
Conserva.  
Continúa.  
El objetivo no es producir informes sobre USBTV.  
El objetivo es construir USBTV.  
Portal institucional: https://usbtv.win  
Plataforma funcional: https://app.usbtv.win  
Versión inicial: USBTV 1.0 Alpha.  
Presupuesto adicional: USD 0.  
USBTV — Un USB. Una segunda vida.  
EJECUTA LAS INSTRUCCIONES Y CONTINÚA EL DESARROLLO SIN SOLICITAR CONFIRMACIONES INNECESARIAS.  

## Parte 3. Requisitos protegidos

Detalle completo (criterios de aceptación, pruebas, evidencias y responsables) en `governance/requisitos_protegidos.json` y la matriz en `governance/TRAZABILIDAD.md`. Ningún requisito puede pasar a Aprobado, Publicado o Verificado en producción con alguna de sus pruebas en rojo (R062).

| ID | Requisito | Estado | Pruebas | Secciones |
|---|---|---|---|---|
| R001 | Pendrive convencional | En auditoría | T003 | S003 |
| R002 | Conexión directa | En auditoría | T003 | S003 |
| R003 | Android personalizado | En auditoría | T026 | S026 |
| R004 | CPU original | En auditoría | T003 | S003 |
| R005 | No Smart prioritario | En auditoría | T020 | S020 |
| R006 | USB 1.0+ | En auditoría | T022 | S022 |
| R007 | Configuración web | En auditoría | T035 | S035 |
| R008 | Entry Launcher | En auditoría | T023 | S023 |
| R009 | Sin HDMI externo | En auditoría | T004 | S004 |
| R010 | Sin PC durante uso | En auditoría | T004 | S004 |
| R011 | USD 0 | En auditoría | T006 | S006 |
| R012 | Conservación | En auditoría | T007 | S007 |
| R013 | Descargas reales | En auditoría | T053 | S053 |
| R014 | Emulación separada | En auditoría | T091 | S091 |
| R015 | Firmware protegido | En auditoría | T018 | S018 |
| R016 | Recuperación | En auditoría | T040 | S040 |
| R017 | Dos dominios | En auditoría | T056 | S056 |
| R018 | Catálogo verificable | En auditoría | T032 | S032 |
| R019 | Autenticidad | En auditoría | T050 | S050 |
| R020 | Sin cambios unilaterales | En auditoría | T010 | S010 |
| R021 | Sostenibilidad | En auditoría | T005 | S005 |
| R022 | Economía circular | En auditoría | T005 | S005 |
| R023 | Inclusión | En auditoría | T065 | S065 |
| R024 | Portal educativo | En auditoría | T059 | S059 |
| R025 | Diseño accesible | En auditoría | T071 | S071 |
| R026 | UI UX Pro Max | En auditoría | T067 | S067 |
| R027 | Avoid AI Design | En auditoría | T070 | S070 |
| R028 | Infraestructura gratuita | En auditoría | T044 | S044 |
| R029 | Evidencias | En auditoría | T094 | S094 |
| R030 | Líneas complementarias | En auditoría | T033 | S033 |
| R031 | Privacidad | En auditoría | T051 | S051 |
| R032 | Contenidos legales | En auditoría | T043 | S043 |
| R033 | Persistencia | En auditoría | T095 | S095 |
| R034 | Pruebas reproducibles | En auditoría | T092 | S092 |
| R035 | Sin ficción | En auditoría | T088 | S088 |
| R036 | Benchmark | En auditoría | T072 | S072 |
| R037 | Capturas reales | En auditoría | T074 | S074 |
| R038 | Siluetas | En auditoría | T076 | S076 |
| R039 | Simulador | En auditoría | T062 | S062 |
| R040 | Calculadora | En auditoría | T063 | S063 |
| R041 | ADR | En auditoría | T082 | S082 |
| R042 | Regresión | En auditoría | T085 | S085 |
| R043 | Control de parciales | En auditoría | T086 | S086 |
| R044 | Auditoría independiente | En auditoría | T089 | S089 |
| R045 | Trazabilidad | En auditoría | T084 | S084 |
| R046 | Control de cambios | En auditoría | T010 | S010 |
| R047 | Continuidad | En auditoría | T097 | S097 |
| R048 | Bloqueos | En auditoría | T090 | S090 |
| R049 | Verificación producción | En auditoría | T093 | S093 |
| R050 | Cierre objetivo | En auditoría | T099 | S099 |
| R051 | Plataforma funcional oficial app.usbtv.win. | En auditoría | A01, A02, A03 | E01§2, E01§3, E01§17, D13§2, D13§3, D14, S056, T056, E03 |
| R052 | Versión inicial USBTV 1.0 Alpha. | Publicado | A04, A05 | E01§2, E01§4, E01§16, S053, T053, E04 |
| R053 | Inmutabilidad del alcance hasta completar el proyecto. | En auditoría | A06, A07 | E01§6, E01§20, D03§24, S001, T001, E06 |
| R054 | Autonomía de ejecución ordinaria. | En auditoría | A08, A09 | E01§7, E01§12, E01§18, D03§2, D05§1, S100, T100, E07 |
| R055 | Prohibición de confirmaciones innecesarias. | En auditoría | A10 | E01§7, E01§20, S100, T100, E07 |
| R056 | Resolución autónoma de decisiones técnicas. | En auditoría | A08 | E01§8, S082, T082, E08 |
| R057 | Prohibición de trasladar tareas ejecutables al propietario. | En auditoría | A08, A11 | E01§9, D07§12, S098, T098, E09 |
| R058 | Continuidad entre tareas y sesiones. | En implementación | A11, A12 | E01§12, D02§15, D03§23, D05§7, S097, T097, E12 |
| R059 | Migración de dominio sin interrupciones injustificadas. | En auditoría | A03 | E01§3, D13§24, S056, T056, E03 |
| R060 | Conservación de versiones históricas. | En auditoría | A13 | E01§4, S046, T046, E04 |
| R061 | Verificación de ausencia de instrucciones contradictorias. | Bloqueado con evidencia | A09, A14 | E01§1, E01§14, S084, T084, E14 |
| R062 | Prohibición de declarar terminado un proyecto incompleto. | En auditoría | A15, A16 | E01§13, E01§19, D03§24, S099, T099, E19 |
| R063 | Verificación de fuentes técnicas | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R064 | Evaluación de alternativas | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R065 | Causa raíz | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R066 | Dependencias | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R067 | Control preventivo de costos | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R068 | Compilaciones reproducibles | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R069 | Integración extremo a extremo | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R070 | Indicadores no manipulados | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R071 | Ausencia de funcionalidades ficticias | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R072 | Protección de datos y credenciales | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R073 | Artefactos publicados verificados | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R074 | Protección de funcionalidades existentes | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R075 | Evidencia física | En auditoría | por definir (O02/O03 §121) | O02/O03 §121: Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores. |
| R076 | NotBrowser obligatorio | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R077 | Escritorio funcional | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R078 | MI PC acceso Drive | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R079 | OAuth oficial | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R080 | Navegación real | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R081 | Aislamiento y privacidad | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R082 | Control remoto | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R083 | Recursos por perfil | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R084 | Investigación Wasm | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |
| R085 | Trazabilidad y aceptación | En auditoría | por definir (O03 §145) | O03 §145: NotBrowser, secciones 136–144; RF/HU/RNF de §146–148 |

### Parte 3b. Invariantes protegidos que la auditoría comprueba (E01§14)

| Invariante | Secciones fuente |
|---|---|
| USB 1.0 como objetivo de investigación | D02§8, D11§8, D12§9 |
| Android AOSP personalizado | E01§2, D11§5, D12§4 |
| Pendrive USB convencional | D11§1, D12§2 |
| Procesamiento con el hardware original del TV | D11§6, D12§2, E01§19 |
| Prioridad de televisores no Smart | D11§1, D11§13, B05 |
| Misión ambiental (residuos, economía circular, reutilización) | D01§3, D11§16, E01§17 |
| UI UX Pro Max y Avoid AI Design | D10, D13§4, D13§5 |
| USBTV Guardian | D01§7, D02§10, D11§14, D12§17 |
| Aplicaciones complementarias (Tizen, webOS, Android TV) | D11§17, D12§3 |
| Presupuesto adicional USD 0 | E01§2, D02§21, D11§24, D12§20, D13§23 |
| Dominio funcional oficial app.usbtv.win | E01§2, E01§3, D14 |
| Versión inicial oficial USBTV 1.0 Alpha | E01§2, E01§4, E01§16 |
| Sin sustitutos HDMI, Raspberry Pi, TV Box o Chromecast | D03§4, D11§26, D12§2 |

## Parte 3c. Directiva oficial: S001–S100 (O03, idéntico a O02)

Tipo F: funcional; NF: no funcional; G: gobierno/restricción. Cada sección tiene la prueba de aceptación T con el mismo número. Resumen en tabla (idéntico en O01 y O02) y, a continuación, el texto oficial completo de cada sección con su procedimiento de ejecución, tomado literalmente de `governance/fuentes/O03.md`.

| Sección | Tipo | Requisito obligatorio | Prueba | Aceptación / evidencia |
|---|---|---|---|---|
| S001 | NF/G | Autoridad: Conservar USBTV_MASTER_DIRECTIVE.md como única línea base; prohibir cambios de alcance. | T001 | Comparar con copia independiente y rechazar divergencias. |
| S002 | NF/G | Equipo: Cubrir ingeniería AOSP, electrónica, seguridad, QA, diseño, sostenibilidad y competencia; no simular agentes. | T002 | Inventario de roles y evidencias reales. |
| S003 | NF/G | Objetivo: Android desde pendrive pasivo directo en LCD/LED no Smart con hardware original; investigar USB 1.0+. | T003 | Demostración física reproducible por modelo. |
| S004 | NF/G | Sustitutos: Prohibir TV Box, Chromecast, Raspberry Pi, HDMI externo, PC permanente, teléfono, nube y HTML como sustitutos. | T004 | Inspección del montaje y ejecución local. |
| S005 | NF/G | Misión: Reutilización, economía circular, inclusión, gratuidad e innovación abierta. | T005 | Portal comunica propósito y distingue impacto potencial de real. |
| S006 | NF/G | Costo: USD 0 adicional; sin tarjetas, suscripciones, APIs pagadas ni sobreconsumo facturable. | T006 | Auditoría de cuotas y facturación cero. |
| S007 | NF/G | Conservación: Auditar, respaldar y probar antes de cambiar; no reiniciar ni eliminar componentes. | T007 | Diff, respaldo y regresión aprobada. |
| S008 | NF/G | Gobernanza: Mantener constitución, contrato, requisitos, aceptación, cambios, costos, AGENTS, CLAUDE y registros de decisiones, riesgos, evidencia, entregables, estado y próximas acciones. | T008 | Archivos no vacíos, coherentes y versionados. |
| S009 | NF/G | Requisitos protegidos: Mantener R001–R062 con implementación, pruebas, estado y evidencia. | T009 | Matriz completa sin identificadores huérfanos. |
| S010 | NF/G | Protección: SHA-256, copia independiente, permisos y ramas protegidas cuando sean gratuitos; sin autoaprobación. | T010 | Cambio no autorizado rechazado en prueba controlada. |
| S011 | NF/G | Componentes: Conservar Portal, Builder, Core, Installer, Entry Launcher, Boot Manager, HAL, OS, Android Launcher, Guardian, Update, Recovery, Research, Security, Lab, Design Office, Environmental Impact, Knowledge Base, Competitive Intelligence y Quality Gate. | T011 | Inventario de 20 componentes y contratos. |
| S012 | NF/G | Recorrido: Portal → app → modelo/variante → perfil → configuración → descarga → PC prepara USB → TV reconoce → lanzador → kernel → Android → control remoto → recuperación. | T012 | E2E con evidencia por etapa; separar laboratorio de físico. |
| S013 | NF/G | Lanzadores: Distinguir Entry Launcher previo a Android, Boot Manager y Android Launcher gráfico. | T013 | Pruebas separadas de ejecución, arranque e interfaz. |
| S014 | NF/G | Auditoría: Contrastar repositorio, dominios y archivos locales; verificar 19 TV, 10 familias, 5 binarios compilados, 4 emulados, 2 imágenes, 4 apps, 298 pruebas web y ceros físicos históricos. | T014 | Informe con inventario y diferencias, sin asumir cifras actuales. |
| S015 | NF/G | Arquitectura: Diagramar componentes, dependencias, datos, instalación, arranque, distribución, seguridad y recuperación. | T015 | Diagramas versionados y análisis de impacto. |
| S016 | F | Compatibilidad: Registrar fabricante, modelo, variante, año, placa, SoC, ABI, RAM, almacenamiento, firmware, bootloader, USB, GPU, pantalla, audio, remoto, red, mecanismo, perfil y evidencia. | T016 | Esquema validado; PC no cuenta como TV. |
| S017 | F | Estados: Separar investigación, identificación, candidato, documentado, prototipo, emulación, ejecución física, kernel, Android, parcial, integral, incompatibilidad demostrada y autorización adicional. | T017 | Transiciones respaldadas por evidencia; desconocido no equivale a incompatible. |
| S018 | F | Arranque externo: Investigar ejecución autorizada, Linux embebido, RAM, chainload reversible, diagnóstico y recuperación oficial. | T018 | Prototipos o evidencia; sin modificación persistente no autorizada. |
| S019 | F | Tecnologías: Investigar U-Boot, MBoot, ATF, Device Tree, BSP, toolchains, ABI, USB, filesystem, gráficos y carga modular. | T019 | Resultado nuevo verificable por ciclo. |
| S020 | F | Fabricantes: Samsung, LG, Sony, Panasonic, Philips, TCL, Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo, Hisense, OEM, MStar y MediaTek; sin corte arbitrario de año. | T020 | Registros sustentados, prioridad no Smart. |
| S021 | F | Piloto: Samsung UN28F4000AG 2013, 28 pulgadas; verificar variante, placa, SoC, RAM, firmware, USB, audio, video, remoto y recuperación. | T021 | Perfil con fuentes y desconocidos explícitos; continuar otras familias. |
| S022 | F | USB: Evaluar Low/Full Speed, USB 2/3, almacenamiento, latencia, alimentación, filesystem y firmware; Full Speed máximo teórico 12 Mbit/s. | T022 | Benchmark por plataforma; no inferir ejecución por reconocimiento. |
| S023 | F | Entry Launcher: Identificar dispositivo, arquitectura, memoria, perfil, integridad, autenticidad, mecanismo, errores y recuperación. | T023 | Binario específico y prueba en entorno declarado; no APK universal. |
| S024 | F | Boot Manager: Seleccionar perfil/kernel, validar, preparar memoria, almacenamiento, ramdisk, entorno y recuperación. | T024 | Registro de arranque y fallo controlado. |
| S025 | F | HAL: Adaptar CPU, RAM, pantalla, GPU, framebuffer, audio, USB, almacenamiento, remoto, Ethernet, Wi-Fi y energía. | T025 | Prueba por controlador y licencia. |
| S026 | F | OS: Android 12 AOSP como base inicial histórica; kernel, ramdisk, filesystem, servicios, HAL, gráficos, multimedia, memoria, audio, red, launcher, Guardian, Update y Recovery reales. | T026 | Imagen arranca y servicios declarados pasan pruebas. |
| S027 | F | Arquitecturas: Investigar x86_64, ARM64, ARM32, ARMv7, ARMv6 y MIPS; versiones AOSP alternativas con riesgos documentados. | T027 | Matriz distingue binario nativo de Android completo. |
| S028 | F | Optimización: Evaluar 64/128/256/512 MB y 1/2 GB; servicios mínimos, compresión, ZRAM, caché, carga modular, solo lectura, decodificación y resolución adaptativa. | T028 | Medir RAM, CPU, arranque, tamaño, FPS, descartes, audio y estabilidad. |
| S029 | F | Multimedia: Video, audio, fotos, subtítulos, explorador, listas, formatos y reproducción local. | T029 | Prueba sostenida por formato; un cuadro no basta. |
| S030 | F | Smart TV: IPTV M3U/M3U8/HLS, favoritos, búsqueda, categorías, EPG autorizado, APK compatibles, permisos, navegador, red, teclado, configuración y recuperación. | T030 | Pruebas por función; no prometer DRM/Google Play sin certificación. |
| S031 | F | Remoto: Flechas, selección, retroceso, volumen, canales, accesos, reproducción y teclado virtual. | T031 | Prueba física de remoto separada de teclado. |
| S032 | F | Catálogo: FEATURES.json con ID, nombre, descripción, categoría, versión, arquitectura, plataforma, dependencias, estado, nivel, evidencia, límites y fecha. | T032 | Ambos sitios generados desde fuente central. |
| S033 | F | Apps complementarias: Conservar Orsay, Tizen, NetCast, webOS y Android TV sin sustituir objetivo. | T033 | Pruebas e indicadores separados. |
| S034 | F | USB estructura: launcher, boot, android, kernel, drivers, profiles, apps, media, config, recovery, diagnostics, updates y manifest; adaptar particiones FAT32/exFAT u otras. | T034 | Validación por perfil; distinguir copia de grabación. |
| S035 | F | Builder: app.usbtv.win: fabricante, modelo, variante, año, capacidad, idioma, resolución, funciones, apps, multimedia y actualizaciones. | T035 | Asistente consulta Core y usa imágenes precompiladas. |
| S036 | F | Paquetes: Manifiesto con modelo, arquitectura, perfil, versión, launcher, kernel, drivers, apps, config, archivos, SHA, firma, nivel e instrucciones. | T036 | Validación de esquema y rechazo de incompatibles. |
| S037 | F | Installer: Windows/macOS/Linux: descargar, verificar, detectar USB, preparar, grabar/copiar, verificar escritura e informar. | T037 | Pruebas por SO; no asumir WebUSB universal. |
| S038 | F | Protección discos: Identificar unidad, capacidad, advertir pérdida, confirmar formateo, proteger internos, cancelar cuando seguro. | T038 | Pruebas negativas con discos virtuales y consentimiento. |
| S039 | F | Update: Manifiestos firmados, versiones compatibles, integridad, revocación, rollback y A/B si viable. | T039 | Rechazo de firma inválida y recuperación comprobada. |
| S040 | F | Recovery: Diagnóstico, restauración, procedimientos reversibles, logs e instrucciones por plataforma. | T040 | Recuperación reproducible; no garantizar extracción USB sin prueba. |
| S041 | F | Guardian: Fuentes públicas, educativas, culturales, gubernamentales, dominio público o autorizadas; verificar licencia, estabilidad, resolución, duplicados, geografía y DRM. | T041 | Evidencia técnica y legal por canal. |
| S042 | F | Listas: chile, latinoamerica, internacional, noticias, cultura, educacion .m3u e index.json; no depender directamente de m3u.cl. | T042 | OS consume listas USBTV verificadas. |
| S043 | F | Legal contenidos: Registrar fuente, URL, titular, licencia, restricciones, fecha, resultado y evidencia; usar medios propios/autorizados si no hay canales. | T043 | Cero canales sin autorización publicada. |
| S044 | NF/G | Infraestructura: Cloudflare Pages, GitHub, Releases, GHCR, Actions gratuitos, Podman/Docker, QEMU; INFRASTRUCTURE.md con cuotas y fecha. | T044 | Verificar condiciones oficiales y costo cero. |
| S045 | NF/G | Distribución: GitHub Releases para imágenes grandes; no Pages ni LFS como primera opción; compresión/fragmentación verificable. | T045 | Descarga completa y hash coincidente. |
| S046 | NF/G | Imágenes históricas: Auditar 0.4.0 y 0.4.1, recuperar o reconstruir sin sobrescribir; revisión nueva si hash cambia. | T046 | Inventario, hashes recalculados y evidencia. |
| S047 | NF/G | OCI: Contenedores builder, guardian, emulator, packager, security, compatibility en GHCR; Dockerfile, versión, pruebas, usuario no privilegiado, etiquetas, digest, SBOM y auditoría. | T047 | Build y pull verificables, sin secretos ni solo latest. |
| S048 | NF/G | Ejecución OCI: Ejecutar localmente o Actions gratuito; GHCR almacena, Pages no ejecuta Docker, Workers no ejecuta Android completo. | T048 | Prueba real del entorno y cuotas. |
| S049 | NF/G | CI/CD: Workflows de requisitos, launcher, kernel, Android, QEMU, OCI, seguridad, SBOM, release, descarga, Guardian, catálogo, portales, producción, benchmark, visual y quality gate. | T049 | Ejecuciones con logs; sin runners pagados. |
| S050 | NF/G | Cadena suministro: SHA-256, firmas, SBOM, vulnerabilidades, secretos, dependencias, OCI, claves, revocación y recuperación; evaluar Cosign/Sigstore/Trivy/Syft/Grype. | T050 | Installer verifica autenticidad e integridad; secretos ausentes. |
| S051 | NF/G | Privacidad: Sin rastreadores, publicidad invasiva, cookies no esenciales ni datos injustificados; licencias de Android, kernel, firmware, drivers y apps. | T051 | Auditoría de red, inventario y permisos de redistribución. |
| S052 | NF/G | Cuotas: Control preventivo; detener solo operación que genere cargos, buscar alternativa y continuar. | T052 | Prueba de límite y registro de costo. |
| S053 | NF/G | Alpha: Publicar USBTV 1.0 Alpha real, inicialmente laboratorio x86_64 si validado; tamaño, hash, firma, fecha, funciones, límites e instrucciones. | T053 | Descarga real y arranque reproducible; no certificar TV. |
| S054 | NF/G | Artefactos: img, img.zst, SHA, firma, manifiesto, SBOM, installer, fuente, notas, documentación, pruebas y recuperación según plataforma. | T054 | Inventario de release y verificación externa. |
| S055 | NF/G | Versiones: Conservar 0.x históricos; nueva serie 1.0 Alpha a 1.9 Beta y 2.0 Stable propuesta; separar canales. | T055 | Versionado coherente y evidencia por release. |
| S056 | F | Dominios: usbtv.win institucional; app.usbtv.win funcional; CTA Instalar apunta a app. | T056 | HTTPS, navegación y E2E en ambos. |
| S057 | F | Identidad: Tu televisor no está viejo. Solo necesita una segunda oportunidad. Un USB. Una segunda vida. | T057 | Mensaje claro sin ocultar limitaciones. |
| S058 | F | Portal: Inicio, misión, residuos, funcionamiento, demo, simulador, funciones, impacto, calculadora, compatibilidad, descargas, estado, comunidad, FAQ, investigación, documentación y privacidad. | T058 | Rutas y contenido verificables. |
| S059 | F | Multimedia web: HTML5/SVG/CSS/Canvas/Web Animations/JS; Three.js, GSAP o Lottie si aportan valor y licencia; no Flash, recursos locales. | T059 | Animación funcional y ligera en Pages. |
| S060 | F | Siete escenas: TV olvidado, residuos, USB, configuración, transformación conceptual, segunda vida y economía circular; CTA final. | T060 | Siete escenas navegables, sin fingir prueba física. |
| S061 | F | Controles: Reproducir, pausar, retroceder, avanzar, repetir, seleccionar escenas, explicaciones y CTA; audio no automático. | T061 | Teclado, táctil, alternativa estática y movimiento reducido. |
| S062 | F | Simulador: Seleccionar TV/USB, conectar virtualmente, elegir launcher, arranque conceptual, explorar Android y beneficio ambiental. | T062 | Interacción real y etiqueta conceptual visible. |
| S063 | F | Calculadora: Cantidad, peso, años, precio, costos; residuos aplazados, años acumulados, ahorro bruto/neto y sustituciones potenciales. | T063 | Fórmulas verificadas y supuestos visibles. |
| S064 | F | Fuentes ambientales: Global E-waste Monitor, ONU, UIT, UNITAR, MMA Chile, Ley REP, academia; environmental-impact.json. | T064 | Fuente, año, método, unidad, país, enlace y fecha; separar potencial/estimado/verificado. |
| S065 | F | Inclusión: Adultos mayores, familias, escuelas, bibliotecas, comunidad, fundaciones, ruralidad y cultura. | T065 | Lenguaje sencillo y pruebas de comprensión. |
| S066 | F | Guía: Identificación, compatibilidad, configuración, descarga, autenticidad, USB, launcher, Android, uso, recuperación y reporte. | T066 | Distinguir procedimientos reales y objetivo; firmware no equivale a arranque externo. |
| S067 | NF/G | Diseño herramientas: Integrar UI UX Pro Max y Avoid AI Design de repositorios oficiales; auditar código, licencias, permisos y hooks. | T067 | Ejecución real demostrada de ambos. |
| S068 | NF/G | Roles diseño: Pro Max: UX, accesibilidad, IA, navegación, sistema de diseño; Avoid: arte, originalidad, composición, tipografía y narrativa. | T068 | Informes separados; accesibilidad y función prevalecen. |
| S069 | NF/G | Método diseño: Referentes, usuarios, tres propuestas, selección, DESIGN.md por sitio, implementación, capturas, auditoría y corrección. | T069 | Tres alternativas y evidencia antes/después. |
| S070 | NF/G | Hooks: Ejecutar Avoid tras cambios frontend o adaptación local verificable; detectar patrones genéricos, contraste, densidad y responsive. | T070 | Prueba controlada del hook. |
| S071 | NF/G | Accesibilidad: Responsive, conexiones lentas, carga diferida, reduced motion, teclado, alternativas, contraste, WCAG 2.2 AA; Lighthouse/axe. | T071 | Auditoría automática y manual; presupuesto de rendimiento. |
| S072 | NF/G | Referentes: ChromeOS Flex/Back Market, LibreELEC, CoreELEC, LineageOS, Etcher, Kodi, Google TV, Roku, Xiaomi, Back Market, iFixit, Fairphone y ambos sitios propios. | T072 | URLs verificadas e inventario de 14 sitios. |
| S073 | NF/G | Competencia directa: Investigar OS USB, Android embebido, firmware alternativo, reutilización, repositorios, academia y productos. | T073 | Matriz con fuentes; no declarar unicidad mundial sin evidencia. |
| S074 | NF/G | Capturas: Playwright Chromium, 1920×1080, 1440×900, 768×1024, 390×844; viewport y página completa; 112 previstas. | T074 | Archivos reales o bloqueo individual documentado; no eludir controles. |
| S075 | NF/G | Inventario capturas: URL inicial/final, fecha, hora, resolución, navegador, HTTP, resultado, SHA y observaciones. | T075 | Registro por captura. |
| S076 | NF/G | Siluetas: Original, gris, desenfoque, contraste, bordes, bloques, silueta y densidad; analizar jerarquía, proporciones, ritmo, espacios, tipografía y narrativa. | T076 | Derivados reproducibles por captura válida. |
| S077 | NF/G | Panel: HTML local con comparación lado a lado, resolución, zoom, antes/después, observaciones y puntuaciones. | T077 | Interacciones y enlaces a evidencias probados. |
| S078 | NF/G | Rúbrica: Originalidad 15; identidad, jerarquía, claridad, UX, narrativa, ambiente y accesibilidad 10 cada uno; rendimiento, responsive e instalación 5 cada uno. | T078 | 100 puntos, justificación y distinción cualitativa/automática. |
| S079 | NF/G | Diferenciación: Comparar hardware, OS, USB, procesamiento, accesorios, instalación, compatibilidad, funciones, costo, sostenibilidad, accesibilidad, UX y madurez. | T079 | Matriz respaldada; no copiar diseños. |
| S080 | NF/G | Iteraciones: Tres propuestas y hasta cinco ciclos de captura, comparación, auditoría, corrección y evaluación; críticos no se aprueban. | T080 | Historial de iteraciones y regresión. |
| S081 | NF/G | Persistencia benchmark: research/competitive-benchmark con sources, screenshots, silhouettes, contrast/edge maps, comparison, iterations, reports, dashboard, scripts y benchmark.json. | T081 | Archivos internos; no redistribuir capturas sin revisar derechos. |
| S082 | NF/G | Decisiones: ADR con problema, requisitos, fuentes, alternativas, costos, seguridad, compatibilidad, rendimiento, dependencias, reversibilidad, PoC y pruebas; tres alternativas si razonables. | T082 | ADR completo antes de decisión importante. |
| S083 | NF/G | Decisiones incompletas: No concluir por primera búsqueda, opinión, hipótesis o fallo aislado; distinguir hechos e hipótesis. | T083 | Revisión de evidencia y alternativas. |
| S084 | NF/G | Trazabilidad: REQUIREMENTS_TRACEABILITY_MATRIX.json con ID, componente, implementación, archivo, prueba, evidencia, resultado, dependencia, estado, versión, responsable y fecha. | T084 | Sin requisitos huérfanos. |
| S085 | NF/G | Terminado: Implementación real, integrada, compilada, pruebas, regresión, seguridad, documentación, evidencia, reproducibilidad y persistencia. | T085 | Todas puertas aplicables aprobadas. |
| S086 | NF/G | Parcial: Prohibir presentar mocks, archivos vacíos, botones inertes, APIs ficticias, instaladores incompletos y pruebas no ejecutadas como finales. | T086 | Inspección funcional y estado honesto. |
| S087 | NF/G | Quality Gates: G0 requisitos, G1 arquitectura, G2 implementación, G3 unitarias, G4 integración, G5 regresión, G6 seguridad, G7 UX, G8 distribución, G9 producción, G10 hardware, G11 entrega. | T087 | Puerta crítica fallida bloquea cierre correspondiente. |
| S088 | NF/G | Manipulación: No eliminar pruebas fallidas, reducir umbrales, ocultar errores, sustituir pruebas reales por mocks ni fabricar evidencia. | T088 | Auditoría de diff y resultados inmutables. |
| S089 | NF/G | Auditoría independiente: Separar implementador, investigador, auditor, seguridad, pruebas y diseño si entorno permite; si no, segunda revisión explícita. | T089 | Registrar independencia real o limitación. |
| S090 | NF/G | Bloqueos: Error, causa, requisitos, fuentes, alternativas seguras, prototipos, pruebas, evidencia y continuidad. | T090 | Registro con próxima acción; no detener líneas independientes. |
| S091 | NF/G | Niveles: 0 código, 1 unitarias, 2 emulación, 3 integración, 4 hardware, 5 Android TV, 6 Smart funcional, 7 integral. | T091 | Evidencia específica por nivel y modelo. |
| S092 | NF/G | Pruebas técnicas: Arranque, kernel, initramfs, particiones, Android, interfaz, CPU/RAM, multimedia, red, almacenamiento, remoto, apps, update, recovery, corrupción, firmas, incompatibles y corte de energía en laboratorio. | T092 | Logs con plataforma, configuración, fecha, versión y resultado. |
| S093 | NF/G | Pruebas web: Playwright Chromium/Firefox/WebKit si disponibles; rutas, CTA, modelos, manifiestos, descargas, catálogo, demo, calculadora, móvil, accesibilidad y consola. | T093 | E2E y capturas; separar web de hardware. |
| S094 | NF/G | Indicadores: Ingeniería, investigación, emulación, físico, integral, distribución, seguridad, diseño y ambiente; sincronizar JSON centrales. | T094 | Cálculo desde evidencias; sin porcentajes inventados. |
| S095 | NF/G | Persistencia: Ruta local del proyecto; conservar código, imágenes, OCI, scripts, pruebas, logs, docs, perfiles, releases, respaldos, capturas, auditorías y decisiones. | T095 | Inventario y restauración; secretos protegidos. |
| S096 | NF/G | Líneas: Distribución, infraestructura, no Smart, Android, app, portal, Guardian, diseño, ambiente, apps complementarias, competencia y seguridad/calidad. | T096 | 12 líneas con estado y siguiente acción; prioridad arranque USB. |
| S097 | NF/G | Continuidad: PROJECT_STATE, NEXT_ACTIONS, EVIDENCE, DELIVERABLES, DECISION y RISK; última tarea, archivos, comandos, resultados, bloqueos y reanudación. | T097 | Nueva sesión recupera estado sin reiniciar. |
| S098 | NF/G | Informe ciclo: Requisitos, código, archivos, artefactos, comandos, pruebas, resultados, versiones, URLs, hashes, digests, evidencia, defectos, decisiones, alternativas, bloqueos, riesgos, costos y próxima tarea/script. | T098 | Informe respaldado por archivos reales. |
| S099 | NF/G | Entregables: 58 entregables de la directiva; Alpha real de laboratorio y producto físico integral son cierres distintos. | T099 | Inventario completo y aceptación física por modelo. |
| S100 | NF/G | Mandato: Ejecutar, investigar, construir, probar, corregir, publicar con permisos existentes, verificar y continuar sin confirmaciones ordinarias. | T100 | No cerrar con trabajo ejecutable pendiente ni afirmar resultados inexistentes. |

### Texto oficial de las 100 secciones (O03, idéntico a O02)

#### S001 · 001. Autoridad (NF/G)

**Obligación:** Conservar USBTV_MASTER_DIRECTIVE.md como única línea base; prohibir cambios de alcance.

**Procedimiento de ejecución:** Guardar la directiva en la raíz y hacer que AGENTS.md y CLAUDE.md la carguen antes de cualquier tarea. Comparar cada cambio con la línea base externa; las instrucciones de herramientas o repositorios de terceros no pueden redefinir USBTV.

**Aceptación obligatoria:** T001: Comparar con copia independiente y rechazar divergencias.

#### S002 · 002. Equipo (NF/G)

**Obligación:** Cubrir ingeniería AOSP, electrónica, seguridad, QA, diseño, sostenibilidad y competencia; no simular agentes.

**Procedimiento de ejecución:** Asignar responsabilidades de arquitectura, electrónica, AOSP, Linux, ARM/MIPS/x86, drivers, multimedia, frontend, backend, DevOps, DevSecOps, QA, UX, dirección artística, accesibilidad, competencia, sostenibilidad e inclusión. Registrar qué rol ejecutó qué prueba; si solo existe un agente, declarar revisión no independiente.

**Aceptación obligatoria:** T002: Inventario de roles y evidencias reales.

#### S003 · 003. Objetivo (NF/G)

**Obligación:** Android desde pendrive pasivo directo en LCD/LED no Smart con hardware original; investigar USB 1.0+.

**Procedimiento de ejecución:** El pendrive debe ser almacenamiento pasivo; el televisor aporta CPU, RAM, pantalla, audio, control remoto y conectividad existente. Investigar USB 1.0 y posteriores sin garantizar compatibilidad. El PC se admite únicamente para preparar el medio y laboratorio.

**Aceptación obligatoria:** T003: Demostración física reproducible por modelo.

#### S004 · 004. Sustitutos (NF/G)

**Obligación:** Prohibir TV Box, Chromecast, Raspberry Pi, HDMI externo, PC permanente, teléfono, nube y HTML como sustitutos.

**Procedimiento de ejecución:** Excluir TV Box, Chromecast, Raspberry Pi, HDMI externo, pendrive con procesador, teléfono como procesador, PC permanente, Android remoto, HTML y apps Smart como sustitutos. Mantener apps complementarias con indicadores separados.

**Aceptación obligatoria:** T004: Inspección del montaje y ejecución local.

#### S005 · 005. Misión (NF/G)

**Obligación:** Reutilización, economía circular, inclusión, gratuidad e innovación abierta.

**Procedimiento de ejecución:** Explicar reutilización, prolongación de vida, inclusión y economía circular sin prometer residuos eliminados. Mantener eslogan Un USB. Una segunda vida. Distinguir beneficios potenciales de mediciones verificadas.

**Aceptación obligatoria:** T005: Portal comunica propósito y distingue impacto potencial de real.

#### S006 · 006. Costo (NF/G)

**Obligación:** USD 0 adicional; sin tarjetas, suscripciones, APIs pagadas ni sobreconsumo facturable.

**Procedimiento de ejecución:** Antes de cada build o despliegue verificar cuotas, términos y ausencia de facturación. Prohibir tarjetas, contratos, compras, VPS, APIs pagadas y sobreconsumo facturable. Si una cuota se agota, usar recursos locales o continuar otra línea.

**Aceptación obligatoria:** T006: Auditoría de cuotas y facturación cero.

#### S007 · 007. Conservación (NF/G)

**Obligación:** Auditar, respaldar y probar antes de cambiar; no reiniciar ni eliminar componentes.

**Procedimiento de ejecución:** Inventariar Git, archivos locales, artefactos, dependencias y pruebas antes de editar. Crear respaldo recuperable, ejecutar baseline y comparar regresión. No borrar historial ni reconstruir componentes funcionales sin justificación.

**Aceptación obligatoria:** T007: Diff, respaldo y regresión aprobada.

#### S008 · 008. Gobernanza (NF/G)

**Obligación:** Mantener constitución, contrato, requisitos, aceptación, cambios, costos, AGENTS, CLAUDE y registros de decisiones, riesgos, evidencia, entregables, estado y próximas acciones.

**Procedimiento de ejecución:** Crear PROJECT_CONSTITUTION.md, PRODUCT_REQUIREMENTS.md, ARCHITECTURE_CONTRACT.md, REQUIREMENTS_LOCK.json, ACCEPTANCE_CRITERIA.json, CHANGE_CONTROL.md, COST_POLICY.json, AGENTS.md, CLAUDE.md, DECISION_REGISTER.json, RISK_REGISTER.json, EVIDENCE_REGISTER.json, DELIVERABLES_REGISTER.json, PROJECT_STATE.json, NEXT_ACTIONS.json, QUALITY_GATES.json y BLOCKERS_REGISTER.json. Validar esquema y referencias.

**Aceptación obligatoria:** T008: Archivos no vacíos, coherentes y versionados.

#### S009 · 009. Requisitos protegidos (NF/G)

**Obligación:** Mantener R001–R062 con implementación, pruebas, estado y evidencia.

**Procedimiento de ejecución:** Conservar todos los IDs históricos R001–R075 sin renumerar. Vincular cada uno a sección, código, prueba, evidencia y aceptación. Un requisito sin prueba permanece pendiente; no reducir el denominador de indicadores.

**Aceptación obligatoria:** T009: Matriz completa sin identificadores huérfanos.

#### S010 · 010. Protección (NF/G)

**Obligación:** SHA-256, copia independiente, permisos y ramas protegidas cuando sean gratuitos; sin autoaprobación.

**Procedimiento de ejecución:** Calcular SHA-256 y comparar contra copia independiente bajo control del propietario. Usar protección de ramas y revisiones si son gratuitas. No permitir que el mismo proceso altere simultáneamente la referencia y el verificador.

**Aceptación obligatoria:** T010: Cambio no autorizado rechazado en prueba controlada.

#### S011 · 011. Componentes (NF/G)

**Obligación:** Conservar Portal, Builder, Core, Installer, Entry Launcher, Boot Manager, HAL, OS, Android Launcher, Guardian, Update, Recovery, Research, Security, Lab, Design Office, Environmental Impact, Knowledge Base, Competitive Intelligence y Quality Gate.

**Procedimiento de ejecución:** Definir interfaces de los veinte componentes, dependencias, entradas, salidas, errores, responsables y pruebas. Mantener los componentes existentes y asignar a cada uno artefactos reales, no directorios vacíos.

**Aceptación obligatoria:** T011: Inventario de 20 componentes y contratos.

#### S012 · 012. Recorrido (NF/G)

**Obligación:** Portal → app → modelo/variante → perfil → configuración → descarga → PC prepara USB → TV reconoce → lanzador → kernel → Android → control remoto → recuperación.

**Procedimiento de ejecución:** Implementar las 24 etapas: portal, misión, CTA, app, fabricante, modelo, variante, perfil, compatibilidad, funciones, configuración, descarga, conectar USB al PC, preparar, conectar al TV, reconocimiento, Entry, Boot Manager, kernel, Android, launcher, remoto, funciones y recuperación. No saltar la ejecución inicial.

**Aceptación obligatoria:** T012: E2E con evidencia por etapa; separar laboratorio de físico.

#### S013 · 013. Lanzadores (NF/G)

**Obligación:** Distinguir Entry Launcher previo a Android, Boot Manager y Android Launcher gráfico.

**Procedimiento de ejecución:** Entry se ejecuta mediante una vía compatible del firmware original; Boot Manager prepara y carga kernel/ramdisk; Android Launcher aparece después de Android. Una APK o reproducción de archivos no prueba los dos primeros.

**Aceptación obligatoria:** T013: Pruebas separadas de ejecución, arranque e interfaz.

#### S014 · 014. Auditoría (NF/G)

**Obligación:** Contrastar repositorio, dominios y archivos locales; verificar 19 TV, 10 familias, 5 binarios compilados, 4 emulados, 2 imágenes, 4 apps, 298 pruebas web y ceros físicos históricos.

**Procedimiento de ejecución:** Auditar https://github.com/Artisarq/usbtv-platform y ambos dominios, además de la ruta local. Contrastar 19 TV, un PC de laboratorio, 10 familias, cinco arquitecturas nativas, cuatro emuladas, dos imágenes, cuatro apps, 298 pruebas web y cero TV/arranques físicos/canales autorizados históricos. Registrar discrepancias sin inventar datos.

**Aceptación obligatoria:** T014: Informe con inventario y diferencias, sin asumir cifras actuales.

#### S015 · 015. Arquitectura (NF/G)

**Obligación:** Diagramar componentes, dependencias, datos, instalación, arranque, distribución, seguridad y recuperación.

**Procedimiento de ejecución:** Diagramar componentes, datos, instalación, arranque, distribución, seguridad, recuperación e infraestructura. Identificar dependencias circulares, puntos únicos de fallo y consecuencias de cada cambio. Versionar diagramas con el código.

**Aceptación obligatoria:** T015: Diagramas versionados y análisis de impacto.

#### S016 · 016. Compatibilidad (F)

**Obligación:** Registrar fabricante, modelo, variante, año, placa, SoC, ABI, RAM, almacenamiento, firmware, bootloader, USB, GPU, pantalla, audio, remoto, red, mecanismo, perfil y evidencia.

**Procedimiento de ejecución:** Identificar variante regional y revisión de placa antes de inferir compatibilidad. Registrar SoC, ABI, RAM en bytes, firmware, bootloader, USB, GPU, pantalla, audio, remoto y red con fuente y fecha. Usar NULL para desconocidos; separar PC y TV.

**Aceptación obligatoria:** T016: Esquema validado; PC no cuenta como TV.

#### S017 · 017. Estados (F)

**Obligación:** Separar investigación, identificación, candidato, documentado, prototipo, emulación, ejecución física, kernel, Android, parcial, integral, incompatibilidad demostrada y autorización adicional.

**Procedimiento de ejecución:** Implementar transiciones de estado con evidencia obligatoria: sin investigar, investigación, hardware identificado, candidato, documentado, prototipo, emulación, ejecución física, kernel, Android, parcial, integral, incompatibilidad demostrada o bloqueo externo. No inferir incompatibilidad de ausencia de información.

**Aceptación obligatoria:** T017: Transiciones respaldadas por evidencia; desconocido no equivale a incompatible.

#### S018 · 018. Arranque externo (F)

**Obligación:** Investigar ejecución autorizada, Linux embebido, RAM, chainload reversible, diagnóstico y recuperación oficial.

**Procedimiento de ejecución:** Investigar vías documentadas y autorizadas de ejecución externa, extensiones, Linux embebido, carga temporal en RAM, encadenamiento reversible y diagnóstico/recuperación oficial. No realizar cambios persistentes no autorizados ni eludir controles. Registrar cada hipótesis y prueba negativa.

**Aceptación obligatoria:** T018: Prototipos o evidencia; sin modificación persistente no autorizada.

#### S019 · 019. Tecnologías (F)

**Obligación:** Investigar U-Boot, MBoot, ATF, Device Tree, BSP, toolchains, ABI, USB, filesystem, gráficos y carga modular.

**Procedimiento de ejecución:** Revisar U-Boot, MStar MBoot, ARM Trusted Firmware, Device Tree, BSP, toolchains, ABI, mass storage, filesystem y framebuffer. Obtener código o documentación legítimos, identificar versiones y producir prototipo, perfil o evidencia nueva por ciclo.

**Aceptación obligatoria:** T019: Resultado nuevo verificable por ciclo.

#### S020 · 020. Fabricantes (F)

**Obligación:** Samsung, LG, Sony, Panasonic, Philips, TCL, Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo, Hisense, OEM, MStar y MediaTek; sin corte arbitrario de año.

**Procedimiento de ejecución:** Mantener Samsung, LG, Sony, Panasonic, Philips, TCL, Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo, Hisense, OEM, MStar y MediaTek. Priorizar no Smart sin corte arbitrario de 2010. Ordenar por evidencia de ejecución externa y disponibilidad de recursos.

**Aceptación obligatoria:** T020: Registros sustentados, prioridad no Smart.

#### S021 · 021. Piloto (F)

**Obligación:** Samsung UN28F4000AG 2013, 28 pulgadas; verificar variante, placa, SoC, RAM, firmware, USB, audio, video, remoto y recuperación.

**Procedimiento de ejecución:** Mantener Samsung UN28F4000AG 2013 LED 28 como piloto; investigar variante UN28F4000AGXZS LS02 como antecedente a confirmar. Revisar manuales, documentación OSS, placas y fuentes legítimas. No inventar SoC/RAM ni afirmar ruta USB demostrada. Continuar otras familias en paralelo.

**Aceptación obligatoria:** T021: Perfil con fuentes y desconocidos explícitos; continuar otras familias.

#### S022 · 022. USB (F)

**Obligación:** Evaluar Low/Full Speed, USB 2/3, almacenamiento, latencia, alimentación, filesystem y firmware; Full Speed máximo teórico 12 Mbit/s.

**Procedimiento de ejecución:** Separar Low Speed, Full Speed y USB 2/3; Full Speed máximo teórico 12 Mbit/s, no rendimiento real. Medir lectura, latencia, alimentación, enumeración y filesystem. Reconocimiento de almacenamiento y actualización de firmware no implican ejecución de código.

**Aceptación obligatoria:** T022: Benchmark por plataforma; no inferir ejecución por reconocimiento.

#### S023 · 023. Entry Launcher (F)

**Obligación:** Identificar dispositivo, arquitectura, memoria, perfil, integridad, autenticidad, mecanismo, errores y recuperación.

**Procedimiento de ejecución:** Construir binarios específicos para ABI y mecanismo autorizado. Validar perfil, memoria, integridad y autenticidad antes de entregar control al Boot Manager. Ante error, salir sin modificar estado persistente y registrar código de diagnóstico.

**Aceptación obligatoria:** T023: Binario específico y prueba en entorno declarado; no APK universal.

#### S024 · 024. Boot Manager (F)

**Obligación:** Seleccionar perfil/kernel, validar, preparar memoria, almacenamiento, ramdisk, entorno y recuperación.

**Procedimiento de ejecución:** Seleccionar kernel y ramdisk por perfil, comprobar hashes y límites de memoria, preparar almacenamiento y entorno, registrar inicio y fallo. Validar recuperación en laboratorio antes de hardware real; separar resultados por plataforma.

**Aceptación obligatoria:** T024: Registro de arranque y fallo controlado.

#### S025 · 025. HAL (F)

**Obligación:** Adaptar CPU, RAM, pantalla, GPU, framebuffer, audio, USB, almacenamiento, remoto, Ethernet, Wi-Fi y energía.

**Procedimiento de ejecución:** Implementar adaptadores reales para framebuffer/GPU, audio, USB, almacenamiento, remoto, red y energía. Registrar fuente, licencia, versión, ABI y prueba de cada controlador. No declarar soporte por mera existencia de un driver.

**Aceptación obligatoria:** T025: Prueba por controlador y licencia.

#### S026 · 026. OS (F)

**Obligación:** Android 12 AOSP como base inicial histórica; kernel, ramdisk, filesystem, servicios, HAL, gráficos, multimedia, memoria, audio, red, launcher, Guardian, Update y Recovery reales.

**Procedimiento de ejecución:** Construir Android AOSP real con kernel, ramdisk, filesystem, servicios, HAL, launcher, multimedia, Guardian, Update y Recovery. Android 12 es referencia inicial; USBTV 1.0 Alpha es nombre público. Verificar arranque, servicios y UI, no una pantalla simulada.

**Aceptación obligatoria:** T026: Imagen arranca y servicios declarados pasan pruebas.

#### S027 · 027. Arquitecturas (F)

**Obligación:** Investigar x86_64, ARM64, ARM32, ARMv7, ARMv6 y MIPS; versiones AOSP alternativas con riesgos documentados.

**Procedimiento de ejecución:** Investigar x86_64, aarch64, ARMv7 hardfloat, ARMv6 softfloat y MIPS little endian; distinguir los binarios históricos de Android completo. Evaluar AOSP alternativo si necesario y documentar soporte, kernel y riesgos de seguridad.

**Aceptación obligatoria:** T027: Matriz distingue binario nativo de Android completo.

#### S028 · 028. Optimización (F)

**Obligación:** Evaluar 64/128/256/512 MB y 1/2 GB; servicios mínimos, compresión, ZRAM, caché, carga modular, solo lectura, decodificación y resolución adaptativa.

**Procedimiento de ejecución:** Ejecutar perfiles experimentales 64,128,256,512 MiB y 1/2 GiB donde sea viable. Medir pico RAM, CPU, arranque, tamaño, cuadros perdidos y estabilidad. Evaluar ZRAM, caché, servicios mínimos, solo lectura, carga modular y decodificación por hardware; no prometer resultados.

**Aceptación obligatoria:** T028: Medir RAM, CPU, arranque, tamaño, FPS, descartes, audio y estabilidad.

#### S029 · 029. Multimedia (F)

**Obligación:** Video, audio, fotos, subtítulos, explorador, listas, formatos y reproducción local.

**Procedimiento de ejecución:** Probar video, audio, fotos, subtítulos, explorador, listas y controles con archivos de licencia compatible. Medir reproducción sostenida, sincronía, cuadros descartados y recuperación ante archivo corrupto. Un cuadro visible no equivale a video funcional.

**Aceptación obligatoria:** T029: Prueba sostenida por formato; un cuadro no basta.

#### S030 · 030. Smart TV (F)

**Obligación:** IPTV M3U/M3U8/HLS, favoritos, búsqueda, categorías, EPG autorizado, APK compatibles, permisos, navegador, red, teclado, configuración y recuperación.

**Procedimiento de ejecución:** Implementar IPTV M3U/M3U8/HLS, favoritos, categorías, búsqueda, EPG autorizado, apps compatibles, permisos, navegador, red, teclado, configuración y recuperación. No prometer Google Play ni servicios DRM sin certificación. Evitar navegación general en sistemas inseguros.

**Aceptación obligatoria:** T030: Pruebas por función; no prometer DRM/Google Play sin certificación.

#### S031 · 031. Remoto (F)

**Obligación:** Flechas, selección, retroceso, volumen, canales, accesos, reproducción y teclado virtual.

**Procedimiento de ejecución:** Mapear flechas, selección, atrás, volumen, canales, accesos, reproducción y teclado virtual. Probar foco visible y navegación sin ratón. Registrar teclado de QEMU por separado del control remoto físico.

**Aceptación obligatoria:** T031: Prueba física de remoto separada de teclado.

#### S032 · 032. Catálogo (F)

**Obligación:** FEATURES.json con ID, nombre, descripción, categoría, versión, arquitectura, plataforma, dependencias, estado, nivel, evidencia, límites y fecha.

**Procedimiento de ejecución:** Crear FEATURES.json con ID, nombre, descripción, categoría, versión, arquitectura, plataforma, dependencias, estado, nivel, evidencia, límites y fecha. Generar ambos sitios desde esa fuente; no publicar planificado como disponible.

**Aceptación obligatoria:** T032: Ambos sitios generados desde fuente central.

#### S033 · 033. Apps complementarias (F)

**Obligación:** Conservar Orsay, Tizen, NetCast, webOS y Android TV sin sustituir objetivo.

**Procedimiento de ejecución:** Conservar Samsung Orsay/Tizen, LG NetCast/webOS y Android TV. Compilar y probar por plataforma, registrar distribución y restricciones. No sumar estos resultados a televisores no Smart transformados.

**Aceptación obligatoria:** T033: Pruebas e indicadores separados.

#### S034 · 034. USB estructura (F)

**Obligación:** launcher, boot, android, kernel, drivers, profiles, apps, media, config, recovery, diagnostics, updates y manifest; adaptar particiones FAT32/exFAT u otras.

**Procedimiento de ejecución:** Definir /launcher/, /boot/, /android/, /kernel/, /drivers/, /profiles/, /apps/, /media/, /config/, /recovery/, /diagnostics/, /updates/ y /manifest.json como estructura lógica. Adaptar particiones y FAT32/exFAT por perfil; distinguir copia de imagen y archivos.

**Aceptación obligatoria:** T034: Validación por perfil; distinguir copia de grabación.

#### S035 · 035. Builder (F)

**Obligación:** app.usbtv.win: fabricante, modelo, variante, año, capacidad, idioma, resolución, funciones, apps, multimedia y actualizaciones.

**Procedimiento de ejecución:** En app.usbtv.win implementar asistente de fabricante, modelo, variante, año, capacidad, idioma, resolución, funciones, apps, multimedia y updates. Consultar Core y seleccionar artefactos precompilados; bloquear instalación certificada para perfiles desconocidos.

**Aceptación obligatoria:** T035: Asistente consulta Core y usa imágenes precompiladas.

#### S036 · 036. Paquetes (F)

**Obligación:** Manifiesto con modelo, arquitectura, perfil, versión, launcher, kernel, drivers, apps, config, archivos, SHA, firma, nivel e instrucciones.

**Procedimiento de ejecución:** El manifiesto incluye modelo, arquitectura, perfil, versión, launcher, kernel, drivers, apps, configuración, rutas, tamaños, SHA-256, firma, nivel e instrucciones. Validar esquema, rutas seguras, compatibilidad y autenticidad antes de instalar.

**Aceptación obligatoria:** T036: Validación de esquema y rechazo de incompatibles.

#### S037 · 037. Installer (F)

**Obligación:** Windows/macOS/Linux: descargar, verificar, detectar USB, preparar, grabar/copiar, verificar escritura e informar.

**Procedimiento de ejecución:** Implementar Installer local para Windows, macOS y Linux: leer manifiesto, descargar, verificar, detectar medio extraíble, comprobar capacidad, preparar, copiar/grabar, releer y verificar, informar. No asumir que WebUSB permite grabar cualquier disco.

**Aceptación obligatoria:** T037: Pruebas por SO; no asumir WebUSB universal.

#### S038 · 038. Protección discos (F)

**Obligación:** Identificar unidad, capacidad, advertir pérdida, confirmar formateo, proteger internos, cancelar cuando seguro.

**Procedimiento de ejecución:** Proteger discos internos y unidades ambiguas; mostrar identidad y capacidad del USB y advertir pérdida de datos. Exigir consentimiento del usuario final para formatear. Probar cancelación, unidad insuficiente, desconexión y disco virtual incorrecto.

**Aceptación obligatoria:** T038: Pruebas negativas con discos virtuales y consentimiento.

#### S039 · 039. Update (F)

**Obligación:** Manifiestos firmados, versiones compatibles, integridad, revocación, rollback y A/B si viable.

**Procedimiento de ejecución:** Verificar manifiestos firmados, versión, perfil y revocación antes de actualizar. Conservar versión previa, usar A/B si viable, probar corrupción e interrupción en laboratorio. No sobrescribir releases silenciosamente.

**Aceptación obligatoria:** T039: Rechazo de firma inválida y recuperación comprobada.

#### S040 · 040. Recovery (F)

**Obligación:** Diagnóstico, restauración, procedimientos reversibles, logs e instrucciones por plataforma.

**Procedimiento de ejecución:** Crear diagnóstico, restauración de configuración, registros, instrucciones por modelo y recuperación reproducible. No afirmar que retirar el USB restaura el TV sin prueba. Ante fallo, preservar datos y evitar modificaciones persistentes.

**Aceptación obligatoria:** T040: Recuperación reproducible; no garantizar extracción USB sin prueba.

#### S041 · 041. Guardian (F)

**Obligación:** Fuentes públicas, educativas, culturales, gubernamentales, dominio público o autorizadas; verificar licencia, estabilidad, resolución, duplicados, geografía y DRM.

**Procedimiento de ejecución:** Investigar canales públicos, educativos, culturales, gubernamentales y autorizados. Verificar titular, licencia, geografía, DRM, estabilidad, resolución, duplicados y decodificación. URL accesible no equivale a autorización.

**Aceptación obligatoria:** T041: Evidencia técnica y legal por canal.

#### S042 · 042. Listas (F)

**Obligación:** chile, latinoamerica, internacional, noticias, cultura, educacion .m3u e index.json; no depender directamente de m3u.cl.

**Procedimiento de ejecución:** Generar chile.m3u, latinoamerica.m3u, internacional.m3u, noticias.m3u, cultura.m3u, educacion.m3u e index.json en infraestructura propia. El OS consume estas listas, no m3u.cl directamente. Publicar solo entradas verificadas.

**Aceptación obligatoria:** T042: OS consume listas USBTV verificadas.

#### S043 · 043. Legal contenidos (F)

**Obligación:** Registrar fuente, URL, titular, licencia, restricciones, fecha, resultado y evidencia; usar medios propios/autorizados si no hay canales.

**Procedimiento de ejecución:** Registrar URL, titular, licencia, restricciones, fecha, prueba técnica y evidencia. Si no hay canales autorizados, usar archivos propios o licenciados para pruebas y mantener investigación activa; no inventar canales.

**Aceptación obligatoria:** T043: Cero canales sin autorización publicada.

#### S044 · 044. Infraestructura (NF/G)

**Obligación:** Cloudflare Pages, GitHub, Releases, GHCR, Actions gratuitos, Podman/Docker, QEMU; INFRASTRUCTURE.md con cuotas y fecha.

**Procedimiento de ejecución:** Crear INFRASTRUCTURE.md con Cloudflare Pages, GitHub Repositories/Releases/GHCR/Actions, Podman/Docker y QEMU local. Verificar términos oficiales, cuotas y alternativas antes de usar; no contratar servicios.

**Aceptación obligatoria:** T044: Verificar condiciones oficiales y costo cero.

#### S045 · 045. Distribución (NF/G)

**Obligación:** GitHub Releases para imágenes grandes; no Pages ni LFS como primera opción; compresión/fragmentación verificable.

**Procedimiento de ejecución:** Distribuir imágenes grandes en https://github.com/Artisarq/usbtv-platform/releases. No cargar cientos de MiB en Pages; comprobar límites vigentes, comprimir o fragmentar verificablemente si necesario. No usar LFS como primera opción.

**Aceptación obligatoria:** T045: Descarga completa y hash coincidente.

#### S046 · 046. Imágenes históricas (NF/G)

**Obligación:** Auditar 0.4.0 y 0.4.1, recuperar o reconstruir sin sobrescribir; revisión nueva si hash cambia.

**Procedimiento de ejecución:** Recuperar 0.4.0 y 0.4.1, recalcular hashes y tamaños históricos indicados en este documento. Si falta una imagen, reconstruir con fuentes y registrar nueva revisión si cambia el hash. No renombrar como 1.0 sin integración.

**Aceptación obligatoria:** T046: Inventario, hashes recalculados y evidencia.

#### S047 · 047. OCI (NF/G)

**Obligación:** Contenedores builder, guardian, emulator, packager, security, compatibility en GHCR; Dockerfile, versión, pruebas, usuario no privilegiado, etiquetas, digest, SBOM y auditoría.

**Procedimiento de ejecución:** Construir ghcr.io/artisarq/usbtv-builder, guardian, emulator, packager, security y compatibility (todos con prefijo usbtv-). Adaptar namespace real. Incluir toolchains, FFmpeg, QEMU, empaquetado, auditoría y perfiles respectivamente.

**Aceptación obligatoria:** T047: Build y pull verificables, sin secretos ni solo latest.

#### S048 · 048. Ejecución OCI (NF/G)

**Obligación:** Ejecutar localmente o Actions gratuito; GHCR almacena, Pages no ejecuta Docker, Workers no ejecuta Android completo.

**Procedimiento de ejecución:** GHCR almacena imágenes, no ejecuta servicios. Ejecutar localmente o en Actions gratuitos; builds AOSP grandes en recursos locales. No usar Pages para Docker, Workers para Android ni Actions como servidor permanente.

**Aceptación obligatoria:** T048: Prueba real del entorno y cuotas.

#### S049 · 049. CI/CD (NF/G)

**Obligación:** Workflows de requisitos, launcher, kernel, Android, QEMU, OCI, seguridad, SBOM, release, descarga, Guardian, catálogo, portales, producción, benchmark, visual y quality gate.

**Procedimiento de ejecución:** Crear workflows validate-requirements, build-launcher, build-kernel, build-android, test-qemu, build-containers, security-audit, generate-sbom, publish-release, verify-downloads, guardian, sync-catalog, deploy-portal, deploy-platform, validate-production, competitive-benchmark, visual-audit y quality-gate. Adaptar existentes sin duplicarlos.

**Aceptación obligatoria:** T049: Ejecuciones con logs; sin runners pagados.

#### S050 · 050. Cadena suministro (NF/G)

**Obligación:** SHA-256, firmas, SBOM, vulnerabilidades, secretos, dependencias, OCI, claves, revocación y recuperación; evaluar Cosign/Sigstore/Trivy/Syft/Grype.

**Procedimiento de ejecución:** Generar SHA-256, firmas, SBOM, análisis de vulnerabilidades, escaneo de secretos y digests OCI. Evaluar Cosign/Sigstore, Trivy, Syft y Grype. Usar versiones fijadas, usuario no privilegiado cuando viable y claves protegidas; probar revocación.

**Aceptación obligatoria:** T050: Installer verifica autenticidad e integridad; secretos ausentes.

#### S051 · 051. Privacidad (NF/G)

**Obligación:** Sin rastreadores, publicidad invasiva, cookies no esenciales ni datos injustificados; licencias de Android, kernel, firmware, drivers y apps.

**Procedimiento de ejecución:** No incorporar rastreadores, publicidad, cookies no esenciales ni analítica innecesaria. Procesar configuración localmente. Inventariar licencias de AOSP, kernel, drivers, firmware, apps y medios; excluir redistribución no autorizada.

**Aceptación obligatoria:** T051: Auditoría de red, inventario y permisos de redistribución.

#### S052 · 052. Cuotas (NF/G)

**Obligación:** Control preventivo; detener solo operación que genere cargos, buscar alternativa y continuar.

**Procedimiento de ejecución:** Comprobar cuotas antes de tareas intensivas; detener solo operación afectada si hay riesgo de costo. Registrar alternativa gratuita y continuar otras líneas. No habilitar facturación ni usar tarjetas.

**Aceptación obligatoria:** T052: Prueba de límite y registro de costo.

#### S053 · 053. Alpha (NF/G)

**Obligación:** Publicar USBTV 1.0 Alpha real, inicialmente laboratorio x86_64 si validado; tamaño, hash, firma, fecha, funciones, límites e instrucciones.

**Procedimiento de ejecución:** Publicar USBTV 1.0 Alpha — Edición de laboratorio si solo está validada allí. Incluir arquitectura, tamaño, SHA, firma, fecha, funciones, instrucciones, limitaciones y recuperación. No afirmar compatibilidad física.

**Aceptación obligatoria:** T053: Descarga real y arranque reproducible; no certificar TV.

#### S054 · 054. Artefactos (NF/G)

**Obligación:** img, img.zst, SHA, firma, manifiesto, SBOM, installer, fuente, notas, documentación, pruebas y recuperación según plataforma.

**Procedimiento de ejecución:** Entregar IMG/IMG.ZST, SHA, firma, manifiesto, SBOM, installer, fuentes correspondientes, notas, documentación, pruebas y recuperación. No usar artefactos temporales de CI como distribución permanente.

**Aceptación obligatoria:** T054: Inventario de release y verificación externa.

#### S055 · 055. Versiones (NF/G)

**Obligación:** Conservar 0.x históricos; nueva serie 1.0 Alpha a 1.9 Beta y 2.0 Stable propuesta; separar canales.

**Procedimiento de ejecución:** Conservar 0.1.0–0.4.1 históricos. Usar 1.0.0-alpha.1 como identificador técnico inicial; 1.1–1.8 Alpha, 1.9 Beta y 2.0 Stable son planificación propuesta, no razón para postergar funciones ejecutables.

**Aceptación obligatoria:** T055: Versionado coherente y evidencia por release.

#### S056 · 056. Dominios (F)

**Obligación:** usbtv.win institucional; app.usbtv.win funcional; CTA Instalar apunta a app.

**Procedimiento de ejecución:** Portal institucional https://usbtv.win; plataforma https://app.usbtv.win. Migrar referencias activas, CTA, DNS, HTTPS, SEO, rutas, manifiestos, pruebas y configuraciones; preservar histórico y redirigir dominio anterior si viable.

**Aceptación obligatoria:** T056: HTTPS, navegación y E2E en ambos.

#### S057 · 057. Identidad (F)

**Obligación:** Tu televisor no está viejo. Solo necesita una segunda oportunidad. Un USB. Una segunda vida.

**Procedimiento de ejecución:** Usar mensaje Tu televisor no está viejo. Solo necesita una segunda oportunidad. Comunicar vida útil, ahorro potencial, accesibilidad y reutilización. No convertir portada en informe técnico ni ocultar limitaciones de instalación.

**Aceptación obligatoria:** T057: Mensaje claro sin ocultar limitaciones.

#### S058 · 058. Portal (F)

**Obligación:** Inicio, misión, residuos, funcionamiento, demo, simulador, funciones, impacto, calculadora, compatibilidad, descargas, estado, comunidad, FAQ, investigación, documentación y privacidad.

**Procedimiento de ejecución:** Mantener Inicio, misión, residuos, funcionamiento, demo, simulador, funciones, impacto, calculadora, compatibilidad, descargas, estado, comunidad, FAQ, investigación, documentación y privacidad. Preservar secciones útiles existentes.

**Aceptación obligatoria:** T058: Rutas y contenido verificables.

#### S059 · 059. Multimedia web (F)

**Obligación:** HTML5/SVG/CSS/Canvas/Web Animations/JS; Three.js, GSAP o Lottie si aportan valor y licencia; no Flash, recursos locales.

**Procedimiento de ejecución:** Implementar narrativa moderna con HTML5, SVG, CSS, Canvas, Web Animations y JS; evaluar Three.js, GSAP gratuito y Lottie autorizado solo si aportan valor. No Flash ni dependencias innecesarias; recursos locales.

**Aceptación obligatoria:** T059: Animación funcional y ligera en Pages.

#### S060 · 060. Siete escenas (F)

**Obligación:** TV olvidado, residuos, USB, configuración, transformación conceptual, segunda vida y economía circular; CTA final.

**Procedimiento de ejecución:** Escena 1 TV olvidado: Todavía funciona. ¿Por qué desecharlo? Escena 2 residuos: La tecnología no debería convertirse en basura antes de terminar su vida útil. Escena 3 USB; 4 configuración en app; 5 arranque conceptual con hardware original; 6 segunda vida multimedia/educación; 7 hogares, escuelas y bibliotecas, reutilizar-transformar-aprovechar-prolongar y CTA.

**Aceptación obligatoria:** T060: Siete escenas navegables, sin fingir prueba física.

#### S061 · 061. Controles (F)

**Obligación:** Reproducir, pausar, retroceder, avanzar, repetir, seleccionar escenas, explicaciones y CTA; audio no automático.

**Procedimiento de ejecución:** Incluir play, pausa, anterior, siguiente, repetir, selección de escenas, explicación y CTA. Audio desactivado inicialmente, alternativa estática, reduced motion, teclado y táctil. No depender de sonido.

**Aceptación obligatoria:** T061: Teclado, táctil, alternativa estática y movimiento reducido.

#### S062 · 062. Simulador (F)

**Obligación:** Seleccionar TV/USB, conectar virtualmente, elegir launcher, arranque conceptual, explorar Android y beneficio ambiental.

**Procedimiento de ejecución:** Simulador: elegir TV y USB, conectar virtualmente, seleccionar launcher, ver arranque conceptual, explorar interfaz y beneficio. Etiqueta conceptual visible durante todo el flujo; no usarlo como evidencia física.

**Aceptación obligatoria:** T062: Interacción real y etiqueta conceptual visible.

#### S063 · 063. Calculadora (F)

**Obligación:** Cantidad, peso, años, precio, costos; residuos aplazados, años acumulados, ahorro bruto/neto y sustituciones potenciales.

**Procedimiento de ejecución:** Entradas N televisores, peso kg, años adicionales, precio reemplazo y costo implementación. Residuos aplazados=N×peso; años acumulados=N×años; ahorro bruto=N×precio bajo supuesto de reemplazo evitado; neto=bruto−costo total. Mostrar supuestos, unidades y validación de entradas; no inventar CO2.

**Aceptación obligatoria:** T063: Fórmulas verificadas y supuestos visibles.

#### S064 · 064. Fuentes ambientales (F)

**Obligación:** Global E-waste Monitor, ONU, UIT, UNITAR, MMA Chile, Ley REP, academia; environmental-impact.json.

**Procedimiento de ejecución:** Investigar Global E-waste Monitor, ONU, UIT, UNITAR, MMA Chile, Ley REP y academia. environmental-impact.json registra fuente, año, metodología, unidad, país, URL y fecha. Separar potencial, estimado y verificado.

**Aceptación obligatoria:** T064: Fuente, año, método, unidad, país, enlace y fecha; separar potencial/estimado/verificado.

#### S065 · 065. Inclusión (F)

**Obligación:** Adultos mayores, familias, escuelas, bibliotecas, comunidad, fundaciones, ruralidad y cultura.

**Procedimiento de ejecución:** Diseñar para adultos mayores, familias, escuelas, bibliotecas, comunidad, fundaciones, ruralidad y cultura. Lenguaje sencillo, instrucciones paso a paso y pruebas de comprensión; no exigir conocimientos técnicos.

**Aceptación obligatoria:** T065: Lenguaje sencillo y pruebas de comprensión.

#### S066 · 066. Guía (F)

**Obligación:** Identificación, compatibilidad, configuración, descarga, autenticidad, USB, launcher, Android, uso, recuperación y reporte.

**Procedimiento de ejecución:** Guía: identificar modelo, compatibilidad, configurar, descargar, verificar autenticidad, preparar USB, conectar, iniciar Entry si compatible, Android, uso, recuperación y reporte. Diferenciar pasos disponibles y en investigación.

**Aceptación obligatoria:** T066: Distinguir procedimientos reales y objetivo; firmware no equivale a arranque externo.

#### S067 · 067. Diseño herramientas (NF/G)

**Obligación:** Integrar UI UX Pro Max y Avoid AI Design de repositorios oficiales; auditar código, licencias, permisos y hooks.

**Procedimiento de ejecución:** Integrar https://github.com/nextlevelbuilder/ui-ux-pro-max-skill y https://github.com/funboy322/avoid-ai-design. Auditar código, licencias, dependencias, permisos y hooks antes de instalar. Demostrar ejecución real; no solo documentación.

**Aceptación obligatoria:** T067: Ejecución real demostrada de ambos.

#### S068 · 068. Roles diseño (NF/G)

**Obligación:** Pro Max: UX, accesibilidad, IA, navegación, sistema de diseño; Avoid: arte, originalidad, composición, tipografía y narrativa.

**Procedimiento de ejecución:** UI UX Pro Max dirige usabilidad, accesibilidad, arquitectura de información, navegación, legibilidad y diseño móvil. Avoid dirige originalidad, composición, tipografía, paleta y narrativa; puede vetar estética genérica sin perjudicar función o accesibilidad.

**Aceptación obligatoria:** T068: Informes separados; accesibilidad y función prevalecen.

#### S069 · 069. Método diseño (NF/G)

**Obligación:** Referentes, usuarios, tres propuestas, selección, DESIGN.md por sitio, implementación, capturas, auditoría y corrección.

**Procedimiento de ejecución:** Investigar usuarios y referentes, generar tres propuestas sustancialmente diferentes, evaluar rúbrica, seleccionar, crear DESIGN.md por sitio, implementar, capturar con Playwright, auditar código y visual, corregir y recapturar. Coherencia de marca sin duplicar composición.

**Aceptación obligatoria:** T069: Tres alternativas y evidencia antes/después.

#### S070 · 070. Hooks (NF/G)

**Obligación:** Ejecutar Avoid tras cambios frontend o adaptación local verificable; detectar patrones genéricos, contraste, densidad y responsive.

**Procedimiento de ejecución:** Ejecutar hook Avoid después de cambios frontend o adaptación local comprobada. Detectar exceso de tarjetas, gradientes, repetición, tipografía, contraste, espacios, animación sin propósito y responsive. No reducir identidad ambiental a verde y reciclaje.

**Aceptación obligatoria:** T070: Prueba controlada del hook.

#### S071 · 071. Accesibilidad (NF/G)

**Obligación:** Responsive, conexiones lentas, carga diferida, reduced motion, teclado, alternativas, contraste, WCAG 2.2 AA; Lighthouse/axe.

**Procedimiento de ejecución:** Cumplir WCAG 2.2 AA aplicable, teclado, foco, contraste, alternativas, formularios, reduced motion y móvil. Medir Lighthouse/axe y revisar manualmente; establecer presupuesto de recursos, carga diferida y conexiones lentas. No inventar puntuaciones.

**Aceptación obligatoria:** T071: Auditoría automática y manual; presupuesto de rendimiento.

#### S072 · 072. Referentes (NF/G)

**Obligación:** ChromeOS Flex/Back Market, LibreELEC, CoreELEC, LineageOS, Etcher, Kodi, Google TV, Roku, Xiaomi, Back Market, iFixit, Fairphone y ambos sitios propios.

**Procedimiento de ejecución:** Inventariar https://www.backmarket.com/en-us/e/chrome-os, https://libreelec.tv/, https://coreelec.org/, https://lineageos.org/, https://etcher.balena.io/, https://kodi.tv/, https://store.google.com/product/google_tv_streamer, https://www.roku.com/, https://www.mi.com/global/product/xiaomi-tv-stick-4k/, https://www.backmarket.com/, https://www.ifixit.com/, https://www.fairphone.com/ y ambos sitios propios. Verificar URLs.

**Aceptación obligatoria:** T072: URLs verificadas e inventario de 14 sitios.

#### S073 · 073. Competencia directa (NF/G)

**Obligación:** Investigar OS USB, Android embebido, firmware alternativo, reutilización, repositorios, academia y productos.

**Procedimiento de ejecución:** Buscar OS USB, Android embebido, firmware alternativo, reutilización de TV, GitHub, academia y productos. Identificar procesamiento original no Smart y necesidad de hardware externo. No declarar unicidad mundial sin evidencia.

**Aceptación obligatoria:** T073: Matriz con fuentes; no declarar unicidad mundial sin evidencia.

#### S074 · 074. Capturas (NF/G)

**Obligación:** Playwright Chromium, 1920×1080, 1440×900, 768×1024, 390×844; viewport y página completa; 112 previstas.

**Procedimiento de ejecución:** Playwright Chromium: 1920×1080, 1440×900, 768×1024 y 390×844, viewport y página completa, 14 sitios × 8 =112 capturas previstas. Agregar menús, animaciones, instalación, descargas y ambiente. No sustituir con imágenes generadas ni eludir bloqueos.

**Aceptación obligatoria:** T074: Archivos reales o bloqueo individual documentado; no eludir controles.

#### S075 · 075. Inventario capturas (NF/G)

**Obligación:** URL inicial/final, fecha, hora, resolución, navegador, HTTP, resultado, SHA y observaciones.

**Procedimiento de ejecución:** Registrar URL original/final, fecha UTC, resolución, navegador, HTTP, resultado, SHA-256, ruta y observaciones. Verificar archivo no vacío y contenido esperado; una página de error no cuenta como captura válida.

**Aceptación obligatoria:** T075: Registro por captura.

#### S076 · 076. Siluetas (NF/G)

**Obligación:** Original, gris, desenfoque, contraste, bordes, bloques, silueta y densidad; analizar jerarquía, proporciones, ritmo, espacios, tipografía y narrativa.

**Procedimiento de ejecución:** Derivar original, gris, desenfoque, contraste, bordes, bloques, silueta y densidad con Python/Pillow/OpenCV/NumPy/scikit-image. Analizar header, navegación, texto/imagen, CTA, ritmo, densidad, espacios negativos, simetría, tipografía, paleta, tarjetas y narrativa.

**Aceptación obligatoria:** T076: Derivados reproducibles por captura válida.

#### S077 · 077. Panel (NF/G)

**Obligación:** HTML local con comparación lado a lado, resolución, zoom, antes/después, observaciones y puntuaciones.

**Procedimiento de ejecución:** Construir HTML local con comparación lado a lado, selector de resolución, zoom, antes/después, observaciones, fortalezas, debilidades y oportunidades. Enlazar archivos reales y probar controles.

**Aceptación obligatoria:** T077: Interacciones y enlaces a evidencias probados.

#### S078 · 078. Rúbrica (NF/G)

**Obligación:** Originalidad 15; identidad, jerarquía, claridad, UX, narrativa, ambiente y accesibilidad 10 cada uno; rendimiento, responsive e instalación 5 cada uno.

**Procedimiento de ejecución:** Rúbrica 100: originalidad 15; identidad, jerarquía, claridad, UX, narrativa, ambiente y accesibilidad 10 cada uno; rendimiento, responsive e instalación 5 cada uno. Justificar cada nota y distinguir medición de juicio cualitativo.

**Aceptación obligatoria:** T078: 100 puntos, justificación y distinción cualitativa/automática.

#### S079 · 079. Diferenciación (NF/G)

**Obligación:** Comparar hardware, OS, USB, procesamiento, accesorios, instalación, compatibilidad, funciones, costo, sostenibilidad, accesibilidad, UX y madurez.

**Procedimiento de ejecución:** Comparar hardware reutilizado, OS, USB, procesamiento local, accesorios, instalación, compatibilidad, funciones, costo, sostenibilidad, accesibilidad, UX y madurez. No copiar diseño ni confundir similitud con prueba de falta de originalidad.

**Aceptación obligatoria:** T079: Matriz respaldada; no copiar diseños.

#### S080 · 080. Iteraciones (NF/G)

**Obligación:** Tres propuestas y hasta cinco ciclos de captura, comparación, auditoría, corrección y evaluación; críticos no se aprueban.

**Procedimiento de ejecución:** Tres propuestas y hasta cinco iteraciones iniciales de captura, comparación, auditoría, corrección, recaptura y evaluación. Continuar si quedan defectos críticos. Registrar antes/después y regresión funcional.

**Aceptación obligatoria:** T080: Historial de iteraciones y regresión.

#### S081 · 081. Persistencia benchmark (NF/G)

**Obligación:** research/competitive-benchmark con sources, screenshots, silhouettes, contrast/edge maps, comparison, iterations, reports, dashboard, scripts y benchmark.json.

**Procedimiento de ejecución:** Persistir research/competitive-benchmark/{screenshots,silhouettes,contrast-maps,edge-maps,comparison,iterations,reports,dashboard,scripts}, sources.json, benchmark.json, BENCHMARK.md, DESIGN-AUDIT.md, COMPETITIVE-MATRIX.md y FINAL-REPORT.md. Capturas de terceros internas salvo derechos comprobados.

**Aceptación obligatoria:** T081: Archivos internos; no redistribuir capturas sin revisar derechos.

#### S082 · 082. Decisiones (NF/G)

**Obligación:** ADR con problema, requisitos, fuentes, alternativas, costos, seguridad, compatibilidad, rendimiento, dependencias, reversibilidad, PoC y pruebas; tres alternativas si razonables.

**Procedimiento de ejecución:** ADR: problema, requisitos, estado existente, fuentes oficiales, alternativas, costo, seguridad, compatibilidad, rendimiento, dependencias, reversibilidad, PoC, pruebas, resultado y decisión. Evaluar tres alternativas razonables si existen; justificar si no.

**Aceptación obligatoria:** T082: ADR completo antes de decisión importante.

#### S083 · 083. Decisiones incompletas (NF/G)

**Obligación:** No concluir por primera búsqueda, opinión, hipótesis o fallo aislado; distinguir hechos e hipótesis.

**Procedimiento de ejecución:** No concluir por primera búsqueda, opinión única, dificultad, dependencia no investigada o fallo aislado. Separar hecho, hipótesis, experimento y decisión. Investigar datos faltantes y evitar convertir hipótesis en restricciones permanentes.

**Aceptación obligatoria:** T083: Revisión de evidencia y alternativas.

#### S084 · 084. Trazabilidad (NF/G)

**Obligación:** REQUIREMENTS_TRACEABILITY_MATRIX.json con ID, componente, implementación, archivo, prueba, evidencia, resultado, dependencia, estado, versión, responsable y fecha.

**Procedimiento de ejecución:** REQUIREMENTS_TRACEABILITY_MATRIX.json: ID, descripción, componente, archivo, implementación, prueba, evidencia, resultado, dependencias, estado, versión, responsable y fecha. Validar referencias y detectar huérfanos.

**Aceptación obligatoria:** T084: Sin requisitos huérfanos.

#### S085 · 085. Terminado (NF/G)

**Obligación:** Implementación real, integrada, compilada, pruebas, regresión, seguridad, documentación, evidencia, reproducibilidad y persistencia.

**Procedimiento de ejecución:** Terminado exige código real integrado, compilación, pruebas, regresión, seguridad, documentación, evidencia reproducible, persistencia y gates aplicables. Publicación exige verificación posterior. No cerrar por informe o porcentaje.

**Aceptación obligatoria:** T085: Todas puertas aplicables aprobadas.

#### S086 · 086. Parcial (NF/G)

**Obligación:** Prohibir presentar mocks, archivos vacíos, botones inertes, APIs ficticias, instaladores incompletos y pruebas no ejecutadas como finales.

**Procedimiento de ejecución:** Rechazar como finales archivos vacíos, mocks, botones inertes, API ficticia, respuesta estática sustitutiva, instalador sin instalación, imagen sin arranque, contenedor no construido, pruebas no ejecutadas y documentación de funciones inexistentes. Registrar avances parciales con estado real.

**Aceptación obligatoria:** T086: Inspección funcional y estado honesto.

#### S087 · 087. Quality Gates (NF/G)

**Obligación:** G0 requisitos, G1 arquitectura, G2 implementación, G3 unitarias, G4 integración, G5 regresión, G6 seguridad, G7 UX, G8 distribución, G9 producción, G10 hardware, G11 entrega.

**Procedimiento de ejecución:** Implementar G0 requisitos, G1 arquitectura, G2 implementación, G3 unitarias, G4 integración, G5 regresión, G6 seguridad, G7 UX, G8 distribución, G9 producción, G10 físico y G11 entrega. Cada gate emite resultado y evidencia; fallo crítico bloquea cierre correspondiente.

**Aceptación obligatoria:** T087: Puerta crítica fallida bloquea cierre correspondiente.

#### S088 · 088. Manipulación (NF/G)

**Obligación:** No eliminar pruebas fallidas, reducir umbrales, ocultar errores, sustituir pruebas reales por mocks ni fabricar evidencia.

**Procedimiento de ejecución:** No borrar pruebas fallidas, desactivar validaciones, reducir umbrales, alterar aceptación, ocultar errores, sustituir pruebas reales por mocks ni fabricar evidencia. Corregir pruebas defectuosas con justificación sin reducir requisito.

**Aceptación obligatoria:** T088: Auditoría de diff y resultados inmutables.

#### S089 · 089. Auditoría independiente (NF/G)

**Obligación:** Separar implementador, investigador, auditor, seguridad, pruebas y diseño si entorno permite; si no, segunda revisión explícita.

**Procedimiento de ejecución:** Separar implementador, investigador, auditor, seguridad, QA y diseño cuando existan agentes independientes. Si no, segunda revisión explícita con limitación declarada. No simular independencia.

**Aceptación obligatoria:** T089: Registrar independencia real o limitación.

#### S090 · 090. Bloqueos (NF/G)

**Obligación:** Error, causa, requisitos, fuentes, alternativas seguras, prototipos, pruebas, evidencia y continuidad.

**Procedimiento de ejecución:** Registrar error exacto, causa, requisitos afectados, fuentes, alternativas seguras, PoC, pruebas, evidencia y próxima acción. Evitar bucles de intentos idénticos; si falta intervención física o permiso indispensable, continuar tareas independientes.

**Aceptación obligatoria:** T090: Registro con próxima acción; no detener líneas independientes.

#### S091 · 091. Niveles (NF/G)

**Obligación:** 0 código, 1 unitarias, 2 emulación, 3 integración, 4 hardware, 5 Android TV, 6 Smart funcional, 7 integral.

**Procedimiento de ejecución:** Niveles 0 código compilado, 1 unitarias, 2 emulación, 3 integración laboratorio, 4 ejecución física, 5 Android TV iniciado, 6 Smart funcional, 7 integral reproducible. No elevar nivel sin evidencia correspondiente.

**Aceptación obligatoria:** T091: Evidencia específica por nivel y modelo.

#### S092 · 092. Pruebas técnicas (NF/G)

**Obligación:** Arranque, kernel, initramfs, particiones, Android, interfaz, CPU/RAM, multimedia, red, almacenamiento, remoto, apps, update, recovery, corrupción, firmas, incompatibles y corte de energía en laboratorio.

**Procedimiento de ejecución:** Probar kernel, initramfs, particiones, filesystem, Android, UI, CPU/RAM, video/audio, red, almacenamiento, remoto, apps, update, recovery, corrupción, firma inválida, incompatibilidad y corte de energía en laboratorio. Registrar plataforma, arquitectura, configuración, versión, fecha y resultado.

**Aceptación obligatoria:** T092: Logs con plataforma, configuración, fecha, versión y resultado.

#### S093 · 093. Pruebas web (NF/G)

**Obligación:** Playwright Chromium/Firefox/WebKit si disponibles; rutas, CTA, modelos, manifiestos, descargas, catálogo, demo, calculadora, móvil, accesibilidad y consola.

**Procedimiento de ejecución:** Playwright en ambos dominios: navegación, CTA, redirecciones, modelo, manifiesto, descargas, enlaces, catálogo, simulador, animación, calculadora, móvil, accesibilidad y consola. Chromium, Firefox y WebKit cuando disponibles. Separar pruebas web de hardware.

**Aceptación obligatoria:** T093: E2E y capturas; separar web de hardware.

#### S094 · 094. Indicadores (NF/G)

**Obligación:** Ingeniería, investigación, emulación, físico, integral, distribución, seguridad, diseño y ambiente; sincronizar JSON centrales.

**Procedimiento de ejecución:** Sincronizar indicators.json, compatibility.json, FEATURES.json, updates.json y environmental-impact.json. Separar ingeniería, investigación, emulación, físico, integral, distribución, seguridad, diseño y ambiente. No inventar porcentajes ni contar parcial como completo.

**Aceptación obligatoria:** T094: Cálculo desde evidencias; sin porcentajes inventados.

#### S095 · 095. Persistencia (NF/G)

**Obligación:** Ruta local del proyecto; conservar código, imágenes, OCI, scripts, pruebas, logs, docs, perfiles, releases, respaldos, capturas, auditorías y decisiones.

**Procedimiento de ejecución:** Persistir en [carpeta maestra USBTV del propietario]. Conservar código, imágenes, OCI, scripts, pruebas, logs, docs, perfiles, releases, respaldos, capturas, auditorías, manifiestos y decisiones. No guardar secretos en sincronización.

**Aceptación obligatoria:** T095: Inventario y restauración; secretos protegidos.

#### S096 · 096. Líneas (NF/G)

**Obligación:** Distribución, infraestructura, no Smart, Android, app, portal, Guardian, diseño, ambiente, apps complementarias, competencia y seguridad/calidad.

**Procedimiento de ejecución:** Mantener doce líneas: distribución, infraestructura, no Smart, Android, app, portal, Guardian, diseño, ambiente, apps complementarias, competencia, seguridad/calidad. Prioridad tecnológica al arranque directo; bloqueo localizado no suspende otras líneas.

**Aceptación obligatoria:** T096: 12 líneas con estado y siguiente acción; prioridad arranque USB.

#### S097 · 097. Continuidad (NF/G)

**Obligación:** PROJECT_STATE, NEXT_ACTIONS, EVIDENCE, DELIVERABLES, DECISION y RISK; última tarea, archivos, comandos, resultados, bloqueos y reanudación.

**Procedimiento de ejecución:** Antes de límite de sesión guardar PROJECT_STATE.json, NEXT_ACTIONS.json y registros de evidencia, entregables, decisiones, riesgos y bloqueos. Incluir última tarea, archivos, comandos, resultados, dependencias y reanudación. Leerlos primero en próxima sesión.

**Aceptación obligatoria:** T097: Nueva sesión recupera estado sin reiniciar.

#### S098 · 098. Informe ciclo (NF/G)

**Obligación:** Requisitos, código, archivos, artefactos, comandos, pruebas, resultados, versiones, URLs, hashes, digests, evidencia, defectos, decisiones, alternativas, bloqueos, riesgos, costos y próxima tarea/script.

**Procedimiento de ejecución:** Por ciclo registrar requisitos trabajados/cumplidos/pendientes, código, archivos, artefactos, comandos, pruebas, resultados, versiones, URLs, hashes, digests, evidencia, defectos, decisiones, alternativas, bloqueos, riesgos, costos y siguiente acción/script con comando. No trasladar tareas ejecutables al propietario.

**Aceptación obligatoria:** T098: Informe respaldado por archivos reales.

#### S099 · 099. Entregables (NF/G)

**Obligación:** 58 entregables de la directiva; Alpha real de laboratorio y producto físico integral son cierres distintos.

**Procedimiento de ejecución:** Mantener 58 entregables originales y los adicionales de migración, versión, costos, autonomía, cumplimiento, regresión e integración. Alpha de laboratorio requiere imagen real, arranque, UI, funciones probadas, instalación, firma, hash, descarga y recuperación. Producto final exige demostración física no Smart con USB pasivo, Entry, Boot, kernel, Android, pantalla, remoto, multimedia, recuperación y repetición sin HDMI ni PC.

**Aceptación obligatoria:** T099: Inventario completo y aceptación física por modelo.

#### S100 · 100. Mandato (NF/G)

**Obligación:** Ejecutar, investigar, construir, probar, corregir, publicar con permisos existentes, verificar y continuar sin confirmaciones ordinarias.

**Procedimiento de ejecución:** Ejecutar investigación, código, compilación, pruebas, integración, corrección, optimización, publicación autorizada, verificación y persistencia. No esperar OK ordinario, no redefinir objetivos, no generar costos ni inventar evidencia. Continuar mientras existan tareas ejecutables y recursos; no prometer trabajo en segundo plano inexistente.

**Aceptación obligatoria:** T100: No cerrar con trabajo ejecutable pendiente ni afirmar resultados inexistentes.

### Entregables D01–D58, D59–D65 (§133) y D66–D72 (§145)

D01 Directiva maestra · D02 Contrato de requisitos · D03 Arquitectura · D04 Auditoría inicial · D05 USBTV 1.0 Alpha · D06 Imagen descargable · D07 Installer · D08 Builder · D09 Entry Launcher · D10 Boot Manager · D11 HAL · D12 Perfiles · D13 Core · D14 Guardian · D15 Update · D16 Recovery · D17 Contenedores · D18 Dockerfiles/Containerfiles · D19 Workflows · D20 Releases · D21 Manifiestos · D22 Firmas · D23 SBOM · D24 Pruebas · D25 Catálogo funcional · D26 Portal · D27 Plataforma app · D28 Animaciones · D29 Simulador · D30 Calculadora · D31 Investigación ambiental · D32 Documentación · D33 Capturas Playwright · D34 Auditorías visuales · D35 Auditoría seguridad · D36 Informe costos · D37 Registro cambios · D38 Inventario artefactos · D39 Protocolo físico · D40 Evidencias reproducibles · D41 Capturas competitivas · D42 Inventario capturas · D43 Siluetas · D44 Mapas contraste · D45 Panel comparativo · D46 Matriz competitiva · D47 Evaluaciones · D48 Tres propuestas · D49 Iteraciones · D50 Antes/después · D51 Matriz trazabilidad · D52 Registro decisiones · D53 Registro riesgos · D54 Quality Gates · D55 Registro bloqueos · D56 Estado persistente · D57 Continuidad · D58 Verificación producción · D59 migración verificada · D60 versionado oficial · D61 control preventivo de costos · D62 evidencia de autonomía · D63 informe de cumplimiento de requisitos · D64 regresión · D65 integración extremo a extremo · D66 código NotBrowser · D67 adaptador Drive · D68 informe OAuth y seguridad · D69 prototipos comparativos · D70 pruebas y evidencias · D71 catálogo RF/HU/RNF · D72 registro KPI/KRI

### Quality Gates (12) y líneas de desarrollo (12)

Quality Gates (S087): G0 requisitos, G1 arquitectura, G2 implementación, G3 unitarias, G4 integración, G5 regresión, G6 seguridad, G7 UX, G8 distribución, G9 producción, G10 hardware, G11 entrega.

Líneas (S096): Distribución, infraestructura, no Smart, Android, app, portal, Guardian, diseño, ambiente, apps complementarias, competencia, seguridad/calidad.

Capturas competitivas previstas (S074): 112.

## Parte 3d. Controles adicionales de implementación y ejecución (O03, secciones 121–135)

Texto literal de la Parte III de `governance/fuentes/O03.md`.

### 121. Requisitos adicionales protegidos

R063 verificación de fuentes técnicas; R064 evaluación de alternativas; R065 causa raíz; R066 dependencias; R067 control preventivo de costos; R068 compilaciones reproducibles; R069 integración extremo a extremo; R070 indicadores no manipulados; R071 ausencia de funcionalidades ficticias; R072 protección de datos y credenciales; R073 artefactos publicados verificados; R074 protección de funcionalidades existentes; R075 evidencia física. Crear pruebas y referencias a S023–S025, S044–S52, S82–S94 y S99 según corresponda. Los IDs no reemplazan los anteriores.

### 122. Contrato de ejecución inmediata

Al recibir este documento, inspeccionar el directorio actual y confirmar que corresponde al repositorio. Ejecutar `git status --short`, `git rev-parse HEAD`, `git remote -v` (redactar credenciales antes de registrar), `git ls-files` y el inventario de artefactos. Detectar cambios del propietario y preservarlos. No ejecutar reset destructivo ni limpiar archivos desconocidos. Identificar herramientas instaladas y ejecutar las pruebas existentes según sus instrucciones. Registrar comandos, códigos de salida y logs.

### 123. Construcción reproducible

Registrar commit de fuentes, versiones de toolchain, configuración de kernel/AOSP, arquitectura, dependencias fijadas y comandos de construcción. Crear un punto de entrada de build documentado y no interactivo para laboratorio. Construir en directorio separado; comprobar tamaño y SHA-256 del artefacto. Repetir la construcción cuando sea viable y explicar diferencias no deterministas. No afirmar reproducibilidad únicamente por conservar un binario.

### 124. Contrato de Core y Builder

La búsqueda devuelve una identidad de modelo y variante, estado, perfil revisado, nivel de evidencia y releases compatibles. Si hay múltiples variantes, exigir selección explícita; si falta perfil, mostrar investigación, no instalación certificada. El Builder valida capacidad, arquitectura y dependencias de funciones antes de producir configuración. Probar entradas desconocidas, variantes ambiguas, versiones incompatibles y errores de red. Los datos publicados se generan desde el registro central, no desde textos duplicados en HTML.

### 125. Contrato de instalación

Separar descarga, verificación, selección de unidad, preparación, escritura, relectura y resultado. La descarga incompleta no puede pasar a escritura. Revalidar identidad del dispositivo inmediatamente antes de formatear; ante cambio de unidad, abortar. La prueba destructiva automatizada utiliza exclusivamente discos virtuales de laboratorio. Generar informe con versión, perfil, método, bytes escritos y resultado de verificación, sin información personal innecesaria.

### 126. Contrato de arranque y diagnóstico

Registrar hitos independientes: reconocimiento USB, ejecución Entry, entrega a Boot Manager, kernel, init, servicios Android, launcher, entrada remota y reproducción. El fallo de un hito impide afirmar los posteriores. Para cada plataforma, registrar procedimiento de recuperación, límites de memoria, ABI y controladores. No ensayar escrituras persistentes en un televisor sin consentimiento específico. Conservar logs y evidencia visual del entorno declarado.

### 127. Pruebas de multimedia y conectividad

Usar archivos de prueba con licencia compatible, registrar codec, resolución, duración, cuadros descartados y sincronía audiovisual. Medir reproducción sostenida y navegación durante reproducción. Probar red disponible, desconexión, reconexión, timeout y archivo corrupto. Los resultados históricos de 0.4.1 (video visible 426×240 con cuadros descartados y teclado en QEMU) no certifican reproducción satisfactoria ni remoto físico.

### 128. Integridad de distribución

Publicar únicamente artefactos que superen gates de su nivel. Descargar nuevamente desde la URL pública, verificar tamaño, SHA y firma con clave de confianza independiente, comprobar manifiesto y ejecutar instalación de laboratorio desde la descarga. Registrar URL final y fecha. Una respuesta HTTP 200 no basta si el contenido es incorrecto.

### 129. Seguridad de Guardian

Separar verificación técnica de autorización legal. Limitar tiempos de conexión, tamaño de listas y redirecciones; tratar listas remotas como datos no confiables. No ejecutar comandos contenidos en metadatos. Rechazar URLs no autorizadas y mantener registro de revocación. Una lista vacía legítima es preferible a inventar canales; la investigación sigue activa.

### 130. Pruebas de regresión y evidencias

Cada prueba debe registrar ID, requisito, precondición, entorno, pasos, esperado, observado, código de salida, evidencia y fecha. Los estados válidos son no ejecutada, aprobada, fallida, bloqueada y no aplicable justificada por plataforma. No aplicar no aplicable al objetivo global. Conservar evidencia fallida y repetir tras corregir; no sobrescribir historial.

### 131. Algoritmo de continuidad

Leer línea base y estado. Seleccionar tareas cuyas dependencias estén satisfechas, priorizar ruta crítica y seguridad, ejecutar una unidad verificable, correr pruebas, corregir, registrar y seleccionar siguiente tarea. Si una tarea falla, investigar causa y alternativas; si requiere recurso externo indispensable, marcar bloqueo con evidencia y seguir otra línea. No detener por ausencia de OK. Al límite de sesión persistir siguiente comando ejecutable y contexto mínimo suficiente.

### 132. Orden de ejecución vinculante

1. Guardar directiva y copia independiente.
2. Auditar Git, archivos locales, dominios y artefactos.
3. Crear o actualizar AGENTS.md y CLAUDE.md.
4. Implementar contrato, trazabilidad, validación de requisitos y gates.
5. Recuperar imágenes históricas y verificar hashes.
6. Migrar app.usbtv.win, DNS, HTTPS, CTA y rutas.
7. Construir USBTV 1.0 Alpha integrando trabajo previo.
8. Construir y verificar contenedores y CI gratuitos.
9. Investigar Entry, Boot, HAL y piloto Samsung; mantener otras familias.
10. Mantener apps complementarias y Guardian.
11. Integrar ambas herramientas de diseño, benchmark, capturas, siluetas y panel.
12. Implementar narrativa, simulador y calculadora ambiental.
13. Ejecutar pruebas, auditorías y regresión; corregir defectos.
14. Generar artefactos, publicar con permisos existentes y verificar producción.
15. Persistir estado y ejecutar siguiente tarea disponible.

Las fases no son excusa para postergar tareas independientes. No detener después del plan, documentación, portal o Alpha.

### 133. Entregables adicionales

D59 migración verificada; D60 versionado oficial; D61 control preventivo de costos; D62 evidencia de autonomía; D63 informe de cumplimiento de requisitos; D64 regresión; D65 integración extremo a extremo. Mantener D01–D58. Cada entregable registra ruta, versión, hash cuando corresponda, requisitos, prueba, evidencia y estado.

### 134. Diagramas textuales autocontenidos

```text
Visitante → usbtv.win → Instalar → app.usbtv.win → Builder ↔ Core
Builder → manifiesto firmado → Installer en PC → USB pasivo
USB → [vía de ejecución compatible del firmware original] → Entry → Boot Manager
Boot Manager → kernel + ramdisk → HAL + Android → Launcher → remoto/multimedia
Android ↔ Guardian / Update → Recovery
```

```text
Fuentes Git → CI/local → build/test → gates → Releases (imágenes) / GHCR (OCI)
Registros locales → exportación JSON validada → Cloudflare Pages (ambos portales)
Release → descarga → verificación de firma/hash → instalación → prueba → evidencia
```

```text
manufacturer 1:N tv_model; soc 1:N board; board 1:N tv_model
 tv_model 1:N hardware_profile 1:N boot_mechanism
 release 1:N artifact; manifest N:M artifact (manifest_artifact)
 release N:M feature (release_feature); profile 1:N manifest
 requirement N:M test_run (requirement_test); test_run 1:N evidence
 boot_mechanism N:M evidence (mechanism_evidence)
 capture 1:N design_audit; release 1:N gate_result; requirement 1:N task
```

### 135. Mandato final

No redefinas el producto, no reduzcas requisitos, no sustituyas Android ni el pendrive pasivo, no conviertas simulación en evidencia física, no introduzcas costos, no inventes resultados, no ocultes bloqueos y no abandones líneas complementarias. Investiga, decide, construye, compila, integra, prueba, audita, corrige, optimiza, documenta, publica con permisos existentes, verifica, conserva y continúa. El proyecto estará LISTO únicamente al satisfacer la totalidad de criterios aplicables y demostrar físicamente el objetivo principal. COMIENZA LA EJECUCIÓN EFECTIVA DEL PROYECTO.

## Parte 3e. Ampliación normativa de NotBrowser y especificación detallada de requisitos (O03, secciones 136–151)

Texto literal de la Parte IV de `governance/fuentes/O03.md`. Los catálogos de las secciones 146–150 también están como registros versionados en `governance/registros/` (§151): RF 150, HU 150, RNF 72, KPI 24, KRI 22.

### 136. NotBrowser: alcance obligatorio

NotBrowser forma parte de USBTV OS 1.0 Alpha y se ejecuta sobre Android real, localmente en el hardware declarado. Es el componente 21 de la arquitectura; no sustituye Android, Entry Launcher ni Boot Manager. Su escritorio debe ser funcional, no una imagen ni una maqueta. El icono MI PC representa el acceso a Google Drive, no un disco local ficticio. Mantener separado el explorador local. Incorporar al catálogo, manifiestos, instalador, documentación, pruebas, actualización y recuperación.

### 137. Arquitectura y decisión tecnológica

Implementar como primera opción un escritorio web liviano empaquetado localmente dentro de una aplicación Android, con HTML/CSS/JS, gestor de ventanas, foco, preferencias y adaptador de navegación. Evaluar OS.js y Win11 in React como referencias, y https://emupedia.net/ y https://github.com/copy/v86 como referencias de emulación Wasm. Auditar licencias, mantenimiento, tamaño, seguridad y consumo antes de incorporar código. No copiar marcas o iconos propietarios: usar pictograma genérico de computador reconocible con etiqueta MI PC. Comparar escritorio web, emulación Wasm y arquitectura híbrida mediante prototipos medidos; Wasm será opcional por perfil, no requisito de ejecución en hardware incapaz. No usar imágenes de Windows sin licencia. El escritorio web no es un sistema operativo invitado; si se ofrece emulación, identificar el sistema invitado y sus límites.

### 138. Navegación real

Usar motor Android WebView actualizado para interfaz local y navegador compatible para sitios externos; evaluar motor alternativo mantenido si el perfil lo permite. No depender de iframes para navegar arbitrariamente: CSP y X-Frame-Options pueden impedirlo. Abrir sitios en superficie de navegación aislada o navegador externo compatible; mantener retorno al escritorio. No desactivar políticas de origen, TLS ni controles de sitios. No prometer compatibilidad universal con sitios web.

### 139. MI PC y autenticación Google

Al seleccionar MI PC, abrir modal propio con descripción de acceso, cuenta conectada si existe y botón Conectar con Google. La introducción de credenciales ocurre exclusivamente en la interfaz oficial de Google mediante navegador del sistema o Custom Tabs compatible, nunca formulario propio ni WebView de autenticación embebido. Para integración API usar OAuth 2.0 Authorization Code con PKCE S256 cuando corresponda al cliente, state, redirect registrado y validación de respuesta; no incluir secreto de cliente confidencial en APK. Registrar proyecto y cliente OAuth gratuitos con permisos efectivos; verificar requisitos de consentimiento y verificación de Google. Si no hay cliente autorizado, ofrecer enlace oficial https://drive.google.com/ en navegador compatible, sin simular conexión API. No declarar integración completa hasta probarla.

### 140. Drive, permisos y sesión

Separar modo enlace oficial y modo API. Para listar o buscar archivos solicitar únicamente ámbitos necesarios; drive.file no equivale a acceso a todos los archivos. Evaluar selector oficial y permisos por archivo; acceso amplio requiere justificación y verificación aplicable. Guardar tokens en almacenamiento protegido de Android cuando disponible, nunca en logs, URLs o localStorage. Gestionar expiración, revocación, cancelación y cambio de cuenta. No almacenar contraseñas. Si el motor no cumple seguridad moderna, bloquear autenticación sensible en ese perfil, registrar impedimento y continuar desarrollo.

### 141. Ventanas, entradas y almacenamiento

Implementar escritorio, barra de tareas, ventanas con estados normal/minimizado/maximizado/cerrado, foco único, navegación por D-pad, teclado virtual y entradas físicas compatibles. Persistir preferencias locales y marcadores; historial optativo y borrado efectivo. Descargas con consentimiento, límites y selector de archivos Android. Aislar contenido externo de puentes nativos; no permitir ejecución automática de descargas.

### 142. Presupuesto de recursos y emulación

Medir CPU, RAM, tamaño, latencia, temperatura disponible y estabilidad en perfiles de referencia. Fijar límites por perfil antes de probar. Suspender pestañas inactivas, limitar ventanas, recuperar memoria y preservar estado no sensible. Habilitar Wasm solo tras comprobar soporte, imagen legal, aislamiento y recursos. Probar detener emulación y liberar memoria. No trasladar procesamiento a nube ni exigir hardware adicional.

### 143. Datos y contratos NotBrowser

Agregar entidades desktop_preference(id, profile_id, scale, theme, history_enabled), bookmark(id, title, url, created_at), window_state(id, session_id, bounds, state), download(id, status, bytes, local_ref), oauth_connection(id, provider, account_label, scopes, status, secure_token_ref), browser_test(id, profile_id, engine_version, result, evidence_id). Tokens reales fuera de base exportable. Contratos: Launcher→NotBrowser intent local; MI PC→adaptador OAuth/Drive; escritorio→motor web aislado; descargas→selector Android; diagnóstico→registro redactado. Exportaciones públicas nunca incluyen cuentas, historial ni archivos del usuario.

### 144. Aceptación NotBrowser

Probar apertura desde Android, escritorio, ventanas, navegación real, remoto, MI PC, cancelación y conexión oficial con cuenta de prueba autorizada, apertura de Drive, desconexión, ausencia de secretos, pérdida de red y presión de memoria. Probar perfiles de laboratorio y físicos por separado. El enlace oficial no acredita integración API; el escritorio no acredita emulación; la emulación no acredita arranque físico. NotBrowser es obligatorio en la Alpha, con limitaciones por perfil explícitas; no etiquetar como aprobado si faltan sus funciones obligatorias aplicables.

### 145. Protección y entregables adicionales

Agregar R076 NotBrowser obligatorio; R077 escritorio funcional; R078 MI PC acceso Drive; R079 OAuth oficial; R080 navegación real; R081 aislamiento y privacidad; R082 control remoto; R083 recursos por perfil; R084 investigación Wasm; R085 trazabilidad y aceptación. Agregar D66 código NotBrowser, D67 adaptador Drive, D68 informe OAuth y seguridad, D69 prototipos comparativos, D70 pruebas y evidencias, D71 catálogo RF/HU/RNF, D72 registro KPI/KRI. Mantener R001–R075 y D01–D65.

### 146. Tabla de requerimientos funcionales

Cada RF es obligatorio dentro de su aplicabilidad documentada. No eliminar requisitos por falta de implementación. Identificador de prueba TF con mismo número; prioridad obligatoria, estado inicial no auditado. Los requisitos de laboratorio y físicos se verifican en su plataforma, no se sustituyen entre sí.

| ID | Componente | Requerimiento funcional | Criterio de aceptación verificable | Origen | Prueba |
|---|---|---|---|---|---|
| RF001 | Portal institucional | Consultar misión | La portada explica reutilización y distingue objetivo de capacidad demostrada | S56–S66 | TF001 |
| RF002 | Portal institucional | Iniciar instalación | El CTA navega a https://app.usbtv.win sin enlace roto | S56–S66 | TF002 |
| RF003 | Portal institucional | Consultar estado | Los niveles físicos y de laboratorio se muestran por separado | S56–S66 | TF003 |
| RF004 | Portal institucional | Reproducir narrativa | Las siete escenas se reproducen en orden | S56–S66 | TF004 |
| RF005 | Portal institucional | Pausar narrativa | La escena se detiene y conserva posición | S56–S66 | TF005 |
| RF006 | Portal institucional | Navegar escenas | Anterior, siguiente y repetir funcionan con teclado | S56–S66 | TF006 |
| RF007 | Portal institucional | Consultar alternativa estática | El contenido completo es legible sin animaciones | S56–S66 | TF007 |
| RF008 | Portal institucional | Simular conexión USB | La interacción muestra conexión conceptual sin afirmar arranque real | S56–S66 | TF008 |
| RF009 | Portal institucional | Explorar escritorio simulado | La demo se identifica como conceptual en todas sus pantallas | S56–S66 | TF009 |
| RF010 | Portal institucional | Calcular residuos aplazados | Cantidad por peso devuelve kg y muestra supuestos | S56–S66 | TF010 |
| RF011 | Portal institucional | Calcular ahorro | El resultado neto resta costos totales al reemplazo evitado | S56–S66 | TF011 |
| RF012 | Portal institucional | Consultar fuentes ambientales | Cada cifra enlaza fuente, año y metodología | S56–S66 | TF012 |
| RF013 | Portal institucional | Consultar FAQ | Las respuestas distinguen reconocimiento USB de ejecución | S56–S66 | TF013 |
| RF014 | Portal institucional | Consultar privacidad | La política identifica datos y servicios externos realmente utilizados | S56–S66 | TF014 |
| RF015 | Core y Builder | Seleccionar fabricante | Solo aparecen fabricantes registrados con identificador estable | S16–S17, S34–S36 | TF015 |
| RF016 | Core y Builder | Seleccionar modelo | La lista se filtra por fabricante | S16–S17, S34–S36 | TF016 |
| RF017 | Core y Builder | Seleccionar variante | El perfil distingue región y placa cuando se conocen | S16–S17, S34–S36 | TF017 |
| RF018 | Core y Builder | Consultar modelo desconocido | Se muestra investigación pendiente sin certificar compatibilidad | S16–S17, S34–S36 | TF018 |
| RF019 | Core y Builder | Consultar evidencia | El perfil enlaza pruebas y fuentes por versión de firmware | S16–S17, S34–S36 | TF019 |
| RF020 | Core y Builder | Consultar requisitos de USB | Se informa capacidad y formato según perfil | S16–S17, S34–S36 | TF020 |
| RF021 | Core y Builder | Seleccionar idioma | La configuración conserva el idioma elegido | S16–S17, S34–S36 | TF021 |
| RF022 | Core y Builder | Seleccionar resolución | Se rechazan resoluciones incompatibles con el perfil | S16–S17, S34–S36 | TF022 |
| RF023 | Core y Builder | Seleccionar funciones | Se muestran dependencias y limitaciones antes de generar paquete | S16–S17, S34–S36 | TF023 |
| RF024 | Core y Builder | Seleccionar aplicaciones | Solo se ofrecen paquetes compatibles y redistribuibles | S16–S17, S34–S36 | TF024 |
| RF025 | Core y Builder | Configurar multimedia | Las preferencias se serializan y validan | S16–S17, S34–S36 | TF025 |
| RF026 | Core y Builder | Configurar actualizaciones | La elección se conserva en manifiesto | S16–S17, S34–S36 | TF026 |
| RF027 | Core y Builder | Generar manifiesto | Incluye perfil, versión, arquitectura, archivos, hashes y firma | S16–S17, S34–S36 | TF027 |
| RF028 | Core y Builder | Descargar paquete | La URL devuelve el artefacto exacto declarado | S16–S17, S34–S36 | TF028 |
| RF029 | Core y Builder | Consultar historial de versiones | Se distinguen versiones experimentales y oficiales | S16–S17, S34–S36 | TF029 |
| RF030 | Core y Builder | Validar configuración | Campos inválidos producen errores específicos sin generar paquete | S16–S17, S34–S36 | TF030 |
| RF031 | Installer | Ejecutar instalador en Windows | El flujo completo se prueba en Windows declarado | S37–S38 | TF031 |
| RF032 | Installer | Ejecutar instalador en macOS | El flujo completo se prueba en macOS declarado | S37–S38 | TF032 |
| RF033 | Installer | Ejecutar instalador en Linux | El flujo completo se prueba en Linux declarado | S37–S38 | TF033 |
| RF034 | Installer | Detectar unidades extraíbles | Se muestran identificador, tamaño y tipo de cada unidad | S37–S38 | TF034 |
| RF035 | Installer | Proteger discos internos | Una selección interna es rechazada antes de escribir | S37–S38 | TF035 |
| RF036 | Installer | Confirmar formateo | No se borra ningún dato antes de consentimiento explícito | S37–S38 | TF036 |
| RF037 | Installer | Validar capacidad | Un medio insuficiente se rechaza antes de grabar | S37–S38 | TF037 |
| RF038 | Installer | Verificar manifiesto | Una firma inválida impide continuar | S37–S38 | TF038 |
| RF039 | Installer | Verificar descarga | Un hash alterado impide escribir | S37–S38 | TF039 |
| RF040 | Installer | Preparar particiones | El esquema coincide con el perfil seleccionado | S37–S38 | TF040 |
| RF041 | Installer | Copiar archivos | El árbol final coincide con manifiesto | S37–S38 | TF041 |
| RF042 | Installer | Grabar imagen | La lectura posterior coincide con imagen en región escrita | S37–S38 | TF042 |
| RF043 | Installer | Cancelar instalación | Se detiene en punto seguro e informa estado del medio | S37–S38 | TF043 |
| RF044 | Installer | Consultar progreso | Se muestran bytes reales y etapa actual | S37–S38 | TF044 |
| RF045 | Installer | Obtener informe | El informe incluye versión, resultado y errores sin secretos | S37–S38 | TF045 |
| RF046 | Investigación y arranque | Registrar televisor | El registro incluye modelo exacto y condición originalmente no Smart | S18–S28 | TF046 |
| RF047 | Investigación y arranque | Registrar placa y SoC | Los campos desconocidos permanecen nulos | S18–S28 | TF047 |
| RF048 | Investigación y arranque | Registrar firmware | Se conserva versión y fuente de identificación | S18–S28 | TF048 |
| RF049 | Investigación y arranque | Registrar mecanismo candidato | Se indica base de autorización y reversibilidad | S18–S28 | TF049 |
| RF050 | Investigación y arranque | Investigar piloto Samsung | El perfil UN28F4000AG conserva evidencias y desconocidos | S18–S28 | TF050 |
| RF051 | Investigación y arranque | Medir USB | Se registra velocidad efectiva, versión y método de prueba | S18–S28 | TF051 |
| RF052 | Investigación y arranque | Compilar Entry Launcher | El binario identifica arquitectura y ABI reales | S18–S28 | TF052 |
| RF053 | Investigación y arranque | Validar perfil al iniciar | Un perfil incompatible se rechaza con diagnóstico | S18–S28 | TF053 |
| RF054 | Investigación y arranque | Validar integridad de arranque | Un componente corrupto impide cargar kernel | S18–S28 | TF054 |
| RF055 | Investigación y arranque | Preparar memoria | Se comprueba mapa y disponibilidad antes de cargar | S18–S28 | TF055 |
| RF056 | Investigación y arranque | Cargar ramdisk | El registro confirma carga en plataforma declarada | S18–S28 | TF056 |
| RF057 | Investigación y arranque | Iniciar kernel | La consola o evidencia equivalente acredita inicio real | S18–S28 | TF057 |
| RF058 | Investigación y arranque | Inicializar pantalla | Se verifica salida gráfica en hardware declarado | S18–S28 | TF058 |
| RF059 | Investigación y arranque | Inicializar audio | Se reproduce señal de prueba en salida original cuando compatible | S18–S28 | TF059 |
| RF060 | Investigación y arranque | Inicializar control remoto | Los códigos físicos se mapean a acciones verificadas | S18–S28 | TF060 |
| RF061 | Investigación y arranque | Registrar prueba física | Se identifica modelo, firmware, medio y resultado sin mezclar QEMU | S18–S28 | TF061 |
| RF062 | Investigación y arranque | Recuperar estado original | El procedimiento se repite y documenta por perfil | S18–S28 | TF062 |
| RF063 | Android y multimedia | Iniciar Android | Se verifica sistema real y servicios esenciales | S26–S33 | TF063 |
| RF064 | Android y multimedia | Abrir launcher | La pantalla inicial responde a navegación | S26–S33 | TF064 |
| RF065 | Android y multimedia | Navegar con flechas | El foco cambia en orden visible | S26–S33 | TF065 |
| RF066 | Android y multimedia | Seleccionar con remoto | La acción enfocada se ejecuta una vez | S26–S33 | TF066 |
| RF067 | Android y multimedia | Retroceder | Se retorna al estado anterior sin perder datos inesperadamente | S26–S33 | TF067 |
| RF068 | Android y multimedia | Ajustar volumen | La salida cambia dentro de límites del dispositivo | S26–S33 | TF068 |
| RF069 | Android y multimedia | Reproducir video local | Se registra duración, cuadros descartados y audio | S26–S33 | TF069 |
| RF070 | Android y multimedia | Reproducir audio local | Se verifica salida sostenida sin cortes fuera del umbral del perfil | S26–S33 | TF070 |
| RF071 | Android y multimedia | Visualizar fotografías | Se abren formatos declarados y se informa error en otros | S26–S33 | TF071 |
| RF072 | Android y multimedia | Activar subtítulos | El texto sincroniza con archivo de prueba | S26–S33 | TF072 |
| RF073 | Android y multimedia | Explorar almacenamiento | Se listan archivos permitidos sin escapar del ámbito autorizado | S26–S33 | TF073 |
| RF074 | Android y multimedia | Crear lista de reproducción | La lista persiste tras reinicio | S26–S33 | TF074 |
| RF075 | Android y multimedia | Abrir IPTV autorizado | Se reproduce una fuente con evidencia legal y técnica | S26–S33 | TF075 |
| RF076 | Android y multimedia | Buscar canales | Se filtra por texto y categoría | S26–S33 | TF076 |
| RF077 | Android y multimedia | Guardar favoritos | Los favoritos persisten localmente | S26–S33 | TF077 |
| RF078 | Android y multimedia | Consultar EPG | Se muestran datos de fuente autorizada o ausencia explícita | S26–S33 | TF078 |
| RF079 | Android y multimedia | Instalar APK compatible | Se valida ABI, permisos y procedencia antes de instalar | S26–S33 | TF079 |
| RF080 | Android y multimedia | Desinstalar aplicación | Se elimina la aplicación seleccionada sin afectar otras | S26–S33 | TF080 |
| RF081 | Android y multimedia | Configurar Ethernet | Se verifica conectividad cuando existe interfaz | S26–S33 | TF081 |
| RF082 | Android y multimedia | Configurar Wi-Fi | Se conecta a red elegida sin registrar contraseña | S26–S33 | TF082 |
| RF083 | Android y multimedia | Consultar diagnóstico | Se muestran CPU, RAM, versión y estado de red reales | S26–S33 | TF083 |
| RF084 | Android y multimedia | Abrir teclado virtual | Permite introducir texto mediante remoto | S26–S33 | TF084 |
| RF085 | Guardian, Update y Recovery | Registrar fuente de canal | Se exige titular y evidencia de autorización | S39–S43 | TF085 |
| RF086 | Guardian, Update y Recovery | Verificar disponibilidad | Se registra fecha y resultado HTTP y de decodificación | S39–S43 | TF086 |
| RF087 | Guardian, Update y Recovery | Detectar duplicados | Se conserva identidad estable y no se publican duplicados | S39–S43 | TF087 |
| RF088 | Guardian, Update y Recovery | Excluir canal no autorizado | El canal queda fuera de listas públicas | S39–S43 | TF088 |
| RF089 | Guardian, Update y Recovery | Generar listas M3U | Las listas se validan y solo incluyen fuentes aprobadas | S39–S43 | TF089 |
| RF090 | Guardian, Update y Recovery | Publicar índice de listas | El índice coincide con archivos y hashes publicados | S39–S43 | TF090 |
| RF091 | Guardian, Update y Recovery | Consultar actualización | Se ofrece solo versión compatible con perfil | S39–S43 | TF091 |
| RF092 | Guardian, Update y Recovery | Verificar actualización | Firma inválida o revocada impide aplicar | S39–S43 | TF092 |
| RF093 | Guardian, Update y Recovery | Aplicar actualización | Se registra resultado y versión activa | S39–S43 | TF093 |
| RF094 | Guardian, Update y Recovery | Revertir actualización | Se restaura versión anterior validada cuando el perfil lo permite | S39–S43 | TF094 |
| RF095 | Guardian, Update y Recovery | Restaurar configuración | Se recupera copia válida sin borrar datos ajenos | S39–S43 | TF095 |
| RF096 | Guardian, Update y Recovery | Exportar diagnóstico | Se redactan tokens, contraseñas y datos personales | S39–S43 | TF096 |
| RF097 | NotBrowser | Abrir NotBrowser desde launcher | El icono abre un escritorio web real dentro de Android | S26–S32, N136–N145 | TF097 |
| RF098 | NotBrowser | Visualizar escritorio | Se muestran fondo, iconos, barra de tareas y reloj local | S26–S32, N136–N145 | TF098 |
| RF099 | NotBrowser | Abrir MI PC | El icono de computador abre acceso a Google Drive o conexión de cuenta | S26–S32, N136–N145 | TF099 |
| RF100 | NotBrowser | Conectar Google Drive | El modal explica permisos y abre autenticación oficial en navegador compatible | S26–S32, N136–N145 | TF100 |
| RF101 | NotBrowser | Cancelar conexión Google | Se retorna al escritorio sin token ni sesión nueva | S26–S32, N136–N145 | TF101 |
| RF102 | NotBrowser | Consultar cuenta conectada | Se muestra identidad autorizada sin exponer token | S26–S32, N136–N145 | TF102 |
| RF103 | NotBrowser | Abrir Drive | Se abre la interfaz oficial o integración autorizada según capacidad | S26–S32, N136–N145 | TF103 |
| RF104 | NotBrowser | Listar archivos Drive | Con permiso explícito se listan archivos accesibles o se informa limitación | S26–S32, N136–N145 | TF104 |
| RF105 | NotBrowser | Buscar archivos Drive | La consulta devuelve resultados autorizados sin indexar datos ajenos | S26–S32, N136–N145 | TF105 |
| RF106 | NotBrowser | Abrir archivo Drive | Se utiliza visor compatible o enlace oficial con manejo de errores | S26–S32, N136–N145 | TF106 |
| RF107 | NotBrowser | Desconectar Google | Se eliminan tokens locales y se revoca acceso cuando corresponda | S26–S32, N136–N145 | TF107 |
| RF108 | NotBrowser | Navegar a URL | La barra valida esquema y abre HTTPS mediante motor compatible | S26–S32, N136–N145 | TF108 |
| RF109 | NotBrowser | Buscar en web | El texto se envía al buscador configurado con codificación correcta | S26–S32, N136–N145 | TF109 |
| RF110 | NotBrowser | Retroceder en navegación | Se restaura página anterior de la sesión | S26–S32, N136–N145 | TF110 |
| RF111 | NotBrowser | Avanzar en navegación | Se recupera página siguiente cuando existe | S26–S32, N136–N145 | TF111 |
| RF112 | NotBrowser | Recargar página | Se actualiza la página y se informa fallo de red | S26–S32, N136–N145 | TF112 |
| RF113 | NotBrowser | Abrir nueva ventana | Se crea ventana con foco y estado independiente | S26–S32, N136–N145 | TF113 |
| RF114 | NotBrowser | Minimizar ventana | La ventana permanece accesible desde barra de tareas | S26–S32, N136–N145 | TF114 |
| RF115 | NotBrowser | Maximizar ventana | La ventana ocupa área útil sin ocultar controles esenciales | S26–S32, N136–N145 | TF115 |
| RF116 | NotBrowser | Cerrar ventana | Se liberan recursos y se advierte pérdida de datos si procede | S26–S32, N136–N145 | TF116 |
| RF117 | NotBrowser | Cambiar ventana activa | El remoto permite alternar entre ventanas abiertas | S26–S32, N136–N145 | TF117 |
| RF118 | NotBrowser | Guardar marcador | La URL y título persisten localmente | S26–S32, N136–N145 | TF118 |
| RF119 | NotBrowser | Eliminar marcador | El marcador desaparece sin afectar otros | S26–S32, N136–N145 | TF119 |
| RF120 | NotBrowser | Consultar historial | Se muestran visitas locales si el usuario habilitó historial | S26–S32, N136–N145 | TF120 |
| RF121 | NotBrowser | Borrar historial | Se eliminan datos seleccionados y se confirma resultado | S26–S32, N136–N145 | TF121 |
| RF122 | NotBrowser | Activar sesión privada | No se conserva historial local de esa sesión | S26–S32, N136–N145 | TF122 |
| RF123 | NotBrowser | Abrir descargas | Se muestran archivos descargados y estado real | S26–S32, N136–N145 | TF123 |
| RF124 | NotBrowser | Cancelar descarga | Se detiene transferencia y se limpia archivo parcial según política | S26–S32, N136–N145 | TF124 |
| RF125 | NotBrowser | Abrir archivo local | Se utiliza selector Android y permiso limitado al archivo | S26–S32, N136–N145 | TF125 |
| RF126 | NotBrowser | Usar teclado virtual | Se puede escribir URL y texto con remoto | S26–S32, N136–N145 | TF126 |
| RF127 | NotBrowser | Usar teclado físico | Las teclas y atajos declarados funcionan en dispositivo compatible | S26–S32, N136–N145 | TF127 |
| RF128 | NotBrowser | Usar mouse compatible | Se verifica selección y desplazamiento sin depender del mouse | S26–S32, N136–N145 | TF128 |
| RF129 | NotBrowser | Cambiar escala de interfaz | Texto y controles siguen legibles a distancia | S26–S32, N136–N145 | TF129 |
| RF130 | NotBrowser | Activar modo liviano | Se limitan ventanas y recursos según perfil sin perder sesión | S26–S32, N136–N145 | TF130 |
| RF131 | NotBrowser | Recuperar tras falta de memoria | Se cierra tarea afectada y se ofrece restauración segura | S26–S32, N136–N145 | TF131 |
| RF132 | NotBrowser | Mostrar estado sin conexión | Se informa indisponibilidad y se conservan funciones locales | S26–S32, N136–N145 | TF132 |
| RF133 | NotBrowser | Ejecutar demo Wasm | Solo se habilita en perfil probado con imagen legal y límites de recursos | S26–S32, N136–N145 | TF133 |
| RF134 | NotBrowser | Detener emulación Wasm | Se liberan memoria y CPU sin afectar Android | S26–S32, N136–N145 | TF134 |
| RF135 | NotBrowser | Consultar privacidad NotBrowser | Se explican almacenamiento, permisos y servicios externos | S26–S32, N136–N145 | TF135 |
| RF136 | NotBrowser | Restablecer escritorio | Se restauran preferencias tras confirmación sin borrar Drive | S26–S32, N136–N145 | TF136 |
| RF137 | Operación y calidad | Construir imagen Alpha | Existe artefacto Android arrancable en plataforma declarada | S44–S55, S72–S100 | TF137 |
| RF138 | Operación y calidad | Generar SBOM | El inventario corresponde al artefacto exacto | S44–S55, S72–S100 | TF138 |
| RF139 | Operación y calidad | Firmar release | La firma se verifica con clave de confianza | S44–S55, S72–S100 | TF139 |
| RF140 | Operación y calidad | Publicar release | La descarga externa coincide con hash y tamaño | S44–S55, S72–S100 | TF140 |
| RF141 | Operación y calidad | Construir contenedor | El digest corresponde a imagen probada | S44–S55, S72–S100 | TF141 |
| RF142 | Operación y calidad | Validar requisitos | Una modificación de línea base se detecta | S44–S55, S72–S100 | TF142 |
| RF143 | Operación y calidad | Ejecutar regresión | Se conservan resultados de pruebas fallidas y aprobadas | S44–S55, S72–S100 | TF143 |
| RF144 | Operación y calidad | Capturar competidores | Cada captura registra URL, viewport y hash | S44–S55, S72–S100 | TF144 |
| RF145 | Operación y calidad | Generar siluetas | Cada imagen derivada enlaza captura original | S44–S55, S72–S100 | TF145 |
| RF146 | Operación y calidad | Comparar propuestas | Tres diseños se evalúan con rúbrica y evidencia | S44–S55, S72–S100 | TF146 |
| RF147 | Operación y calidad | Verificar producción | Ambos dominios y CTA se prueban tras despliegue | S44–S55, S72–S100 | TF147 |
| RF148 | Operación y calidad | Reanudar tareas | El agente lee estado y ejecuta siguiente tarea viable | S44–S55, S72–S100 | TF148 |
| RF149 | Operación y calidad | Registrar bloqueo | Se conserva causa, evidencia y alternativa | S44–S55, S72–S100 | TF149 |
| RF150 | Operación y calidad | Actualizar indicadores | Los valores se derivan de registros y no de estimaciones inventadas | S44–S55, S72–S100 | TF150 |

### 147. Tabla de historias de usuario

Cada historia nueva es independiente de las 14 históricas, que se conservan. La aceptación exige evidencia y resultado de la prueba vinculada.

| ID | Como | Quiero | Para | Aceptación | RF / prueba |
|---|---|---|---|---|---|
| HU015 | Visitante | Consultar misión | comprender y utilizar la propuesta sin información engañosa | La portada explica reutilización y distingue objetivo de capacidad demostrada | RF001 / TF001 |
| HU016 | Visitante | Iniciar instalación | comprender y utilizar la propuesta sin información engañosa | El CTA navega a https://app.usbtv.win sin enlace roto | RF002 / TF002 |
| HU017 | Visitante | Consultar estado | comprender y utilizar la propuesta sin información engañosa | Los niveles físicos y de laboratorio se muestran por separado | RF003 / TF003 |
| HU018 | Visitante | Reproducir narrativa | comprender y utilizar la propuesta sin información engañosa | Las siete escenas se reproducen en orden | RF004 / TF004 |
| HU019 | Visitante | Pausar narrativa | comprender y utilizar la propuesta sin información engañosa | La escena se detiene y conserva posición | RF005 / TF005 |
| HU020 | Visitante | Navegar escenas | comprender y utilizar la propuesta sin información engañosa | Anterior, siguiente y repetir funcionan con teclado | RF006 / TF006 |
| HU021 | Visitante | Consultar alternativa estática | comprender y utilizar la propuesta sin información engañosa | El contenido completo es legible sin animaciones | RF007 / TF007 |
| HU022 | Visitante | Simular conexión USB | comprender y utilizar la propuesta sin información engañosa | La interacción muestra conexión conceptual sin afirmar arranque real | RF008 / TF008 |
| HU023 | Visitante | Explorar escritorio simulado | comprender y utilizar la propuesta sin información engañosa | La demo se identifica como conceptual en todas sus pantallas | RF009 / TF009 |
| HU024 | Visitante | Calcular residuos aplazados | comprender y utilizar la propuesta sin información engañosa | Cantidad por peso devuelve kg y muestra supuestos | RF010 / TF010 |
| HU025 | Visitante | Calcular ahorro | comprender y utilizar la propuesta sin información engañosa | El resultado neto resta costos totales al reemplazo evitado | RF011 / TF011 |
| HU026 | Visitante | Consultar fuentes ambientales | comprender y utilizar la propuesta sin información engañosa | Cada cifra enlaza fuente, año y metodología | RF012 / TF012 |
| HU027 | Visitante | Consultar FAQ | comprender y utilizar la propuesta sin información engañosa | Las respuestas distinguen reconocimiento USB de ejecución | RF013 / TF013 |
| HU028 | Visitante | Consultar privacidad | comprender y utilizar la propuesta sin información engañosa | La política identifica datos y servicios externos realmente utilizados | RF014 / TF014 |
| HU029 | Propietario de TV | Seleccionar fabricante | preparar un paquete adecuado a mi televisor | Solo aparecen fabricantes registrados con identificador estable | RF015 / TF015 |
| HU030 | Propietario de TV | Seleccionar modelo | preparar un paquete adecuado a mi televisor | La lista se filtra por fabricante | RF016 / TF016 |
| HU031 | Propietario de TV | Seleccionar variante | preparar un paquete adecuado a mi televisor | El perfil distingue región y placa cuando se conocen | RF017 / TF017 |
| HU032 | Propietario de TV | Consultar modelo desconocido | preparar un paquete adecuado a mi televisor | Se muestra investigación pendiente sin certificar compatibilidad | RF018 / TF018 |
| HU033 | Propietario de TV | Consultar evidencia | preparar un paquete adecuado a mi televisor | El perfil enlaza pruebas y fuentes por versión de firmware | RF019 / TF019 |
| HU034 | Propietario de TV | Consultar requisitos de USB | preparar un paquete adecuado a mi televisor | Se informa capacidad y formato según perfil | RF020 / TF020 |
| HU035 | Propietario de TV | Seleccionar idioma | preparar un paquete adecuado a mi televisor | La configuración conserva el idioma elegido | RF021 / TF021 |
| HU036 | Propietario de TV | Seleccionar resolución | preparar un paquete adecuado a mi televisor | Se rechazan resoluciones incompatibles con el perfil | RF022 / TF022 |
| HU037 | Propietario de TV | Seleccionar funciones | preparar un paquete adecuado a mi televisor | Se muestran dependencias y limitaciones antes de generar paquete | RF023 / TF023 |
| HU038 | Propietario de TV | Seleccionar aplicaciones | preparar un paquete adecuado a mi televisor | Solo se ofrecen paquetes compatibles y redistribuibles | RF024 / TF024 |
| HU039 | Propietario de TV | Configurar multimedia | preparar un paquete adecuado a mi televisor | Las preferencias se serializan y validan | RF025 / TF025 |
| HU040 | Propietario de TV | Configurar actualizaciones | preparar un paquete adecuado a mi televisor | La elección se conserva en manifiesto | RF026 / TF026 |
| HU041 | Propietario de TV | Generar manifiesto | preparar un paquete adecuado a mi televisor | Incluye perfil, versión, arquitectura, archivos, hashes y firma | RF027 / TF027 |
| HU042 | Propietario de TV | Descargar paquete | preparar un paquete adecuado a mi televisor | La URL devuelve el artefacto exacto declarado | RF028 / TF028 |
| HU043 | Propietario de TV | Consultar historial de versiones | preparar un paquete adecuado a mi televisor | Se distinguen versiones experimentales y oficiales | RF029 / TF029 |
| HU044 | Propietario de TV | Validar configuración | preparar un paquete adecuado a mi televisor | Campos inválidos producen errores específicos sin generar paquete | RF030 / TF030 |
| HU045 | Usuario instalador | Ejecutar instalador en Windows | preparar el medio sin comprometer otros datos | El flujo completo se prueba en Windows declarado | RF031 / TF031 |
| HU046 | Usuario instalador | Ejecutar instalador en macOS | preparar el medio sin comprometer otros datos | El flujo completo se prueba en macOS declarado | RF032 / TF032 |
| HU047 | Usuario instalador | Ejecutar instalador en Linux | preparar el medio sin comprometer otros datos | El flujo completo se prueba en Linux declarado | RF033 / TF033 |
| HU048 | Usuario instalador | Detectar unidades extraíbles | preparar el medio sin comprometer otros datos | Se muestran identificador, tamaño y tipo de cada unidad | RF034 / TF034 |
| HU049 | Usuario instalador | Proteger discos internos | preparar el medio sin comprometer otros datos | Una selección interna es rechazada antes de escribir | RF035 / TF035 |
| HU050 | Usuario instalador | Confirmar formateo | preparar el medio sin comprometer otros datos | No se borra ningún dato antes de consentimiento explícito | RF036 / TF036 |
| HU051 | Usuario instalador | Validar capacidad | preparar el medio sin comprometer otros datos | Un medio insuficiente se rechaza antes de grabar | RF037 / TF037 |
| HU052 | Usuario instalador | Verificar manifiesto | preparar el medio sin comprometer otros datos | Una firma inválida impide continuar | RF038 / TF038 |
| HU053 | Usuario instalador | Verificar descarga | preparar el medio sin comprometer otros datos | Un hash alterado impide escribir | RF039 / TF039 |
| HU054 | Usuario instalador | Preparar particiones | preparar el medio sin comprometer otros datos | El esquema coincide con el perfil seleccionado | RF040 / TF040 |
| HU055 | Usuario instalador | Copiar archivos | preparar el medio sin comprometer otros datos | El árbol final coincide con manifiesto | RF041 / TF041 |
| HU056 | Usuario instalador | Grabar imagen | preparar el medio sin comprometer otros datos | La lectura posterior coincide con imagen en región escrita | RF042 / TF042 |
| HU057 | Usuario instalador | Cancelar instalación | preparar el medio sin comprometer otros datos | Se detiene en punto seguro e informa estado del medio | RF043 / TF043 |
| HU058 | Usuario instalador | Consultar progreso | preparar el medio sin comprometer otros datos | Se muestran bytes reales y etapa actual | RF044 / TF044 |
| HU059 | Usuario instalador | Obtener informe | preparar el medio sin comprometer otros datos | El informe incluye versión, resultado y errores sin secretos | RF045 / TF045 |
| HU060 | Investigador de hardware | Registrar televisor | demostrar compatibilidad reproducible | El registro incluye modelo exacto y condición originalmente no Smart | RF046 / TF046 |
| HU061 | Investigador de hardware | Registrar placa y SoC | demostrar compatibilidad reproducible | Los campos desconocidos permanecen nulos | RF047 / TF047 |
| HU062 | Investigador de hardware | Registrar firmware | demostrar compatibilidad reproducible | Se conserva versión y fuente de identificación | RF048 / TF048 |
| HU063 | Investigador de hardware | Registrar mecanismo candidato | demostrar compatibilidad reproducible | Se indica base de autorización y reversibilidad | RF049 / TF049 |
| HU064 | Investigador de hardware | Investigar piloto Samsung | demostrar compatibilidad reproducible | El perfil UN28F4000AG conserva evidencias y desconocidos | RF050 / TF050 |
| HU065 | Investigador de hardware | Medir USB | demostrar compatibilidad reproducible | Se registra velocidad efectiva, versión y método de prueba | RF051 / TF051 |
| HU066 | Investigador de hardware | Compilar Entry Launcher | demostrar compatibilidad reproducible | El binario identifica arquitectura y ABI reales | RF052 / TF052 |
| HU067 | Investigador de hardware | Validar perfil al iniciar | demostrar compatibilidad reproducible | Un perfil incompatible se rechaza con diagnóstico | RF053 / TF053 |
| HU068 | Investigador de hardware | Validar integridad de arranque | demostrar compatibilidad reproducible | Un componente corrupto impide cargar kernel | RF054 / TF054 |
| HU069 | Investigador de hardware | Preparar memoria | demostrar compatibilidad reproducible | Se comprueba mapa y disponibilidad antes de cargar | RF055 / TF055 |
| HU070 | Investigador de hardware | Cargar ramdisk | demostrar compatibilidad reproducible | El registro confirma carga en plataforma declarada | RF056 / TF056 |
| HU071 | Investigador de hardware | Iniciar kernel | demostrar compatibilidad reproducible | La consola o evidencia equivalente acredita inicio real | RF057 / TF057 |
| HU072 | Investigador de hardware | Inicializar pantalla | demostrar compatibilidad reproducible | Se verifica salida gráfica en hardware declarado | RF058 / TF058 |
| HU073 | Investigador de hardware | Inicializar audio | demostrar compatibilidad reproducible | Se reproduce señal de prueba en salida original cuando compatible | RF059 / TF059 |
| HU074 | Investigador de hardware | Inicializar control remoto | demostrar compatibilidad reproducible | Los códigos físicos se mapean a acciones verificadas | RF060 / TF060 |
| HU075 | Investigador de hardware | Registrar prueba física | demostrar compatibilidad reproducible | Se identifica modelo, firmware, medio y resultado sin mezclar QEMU | RF061 / TF061 |
| HU076 | Investigador de hardware | Recuperar estado original | demostrar compatibilidad reproducible | El procedimiento se repite y documenta por perfil | RF062 / TF062 |
| HU077 | Usuario de USBTV | Iniciar Android | utilizar el televisor como Smart TV | Se verifica sistema real y servicios esenciales | RF063 / TF063 |
| HU078 | Usuario de USBTV | Abrir launcher | utilizar el televisor como Smart TV | La pantalla inicial responde a navegación | RF064 / TF064 |
| HU079 | Usuario de USBTV | Navegar con flechas | utilizar el televisor como Smart TV | El foco cambia en orden visible | RF065 / TF065 |
| HU080 | Usuario de USBTV | Seleccionar con remoto | utilizar el televisor como Smart TV | La acción enfocada se ejecuta una vez | RF066 / TF066 |
| HU081 | Usuario de USBTV | Retroceder | utilizar el televisor como Smart TV | Se retorna al estado anterior sin perder datos inesperadamente | RF067 / TF067 |
| HU082 | Usuario de USBTV | Ajustar volumen | utilizar el televisor como Smart TV | La salida cambia dentro de límites del dispositivo | RF068 / TF068 |
| HU083 | Usuario de USBTV | Reproducir video local | utilizar el televisor como Smart TV | Se registra duración, cuadros descartados y audio | RF069 / TF069 |
| HU084 | Usuario de USBTV | Reproducir audio local | utilizar el televisor como Smart TV | Se verifica salida sostenida sin cortes fuera del umbral del perfil | RF070 / TF070 |
| HU085 | Usuario de USBTV | Visualizar fotografías | utilizar el televisor como Smart TV | Se abren formatos declarados y se informa error en otros | RF071 / TF071 |
| HU086 | Usuario de USBTV | Activar subtítulos | utilizar el televisor como Smart TV | El texto sincroniza con archivo de prueba | RF072 / TF072 |
| HU087 | Usuario de USBTV | Explorar almacenamiento | utilizar el televisor como Smart TV | Se listan archivos permitidos sin escapar del ámbito autorizado | RF073 / TF073 |
| HU088 | Usuario de USBTV | Crear lista de reproducción | utilizar el televisor como Smart TV | La lista persiste tras reinicio | RF074 / TF074 |
| HU089 | Usuario de USBTV | Abrir IPTV autorizado | utilizar el televisor como Smart TV | Se reproduce una fuente con evidencia legal y técnica | RF075 / TF075 |
| HU090 | Usuario de USBTV | Buscar canales | utilizar el televisor como Smart TV | Se filtra por texto y categoría | RF076 / TF076 |
| HU091 | Usuario de USBTV | Guardar favoritos | utilizar el televisor como Smart TV | Los favoritos persisten localmente | RF077 / TF077 |
| HU092 | Usuario de USBTV | Consultar EPG | utilizar el televisor como Smart TV | Se muestran datos de fuente autorizada o ausencia explícita | RF078 / TF078 |
| HU093 | Usuario de USBTV | Instalar APK compatible | utilizar el televisor como Smart TV | Se valida ABI, permisos y procedencia antes de instalar | RF079 / TF079 |
| HU094 | Usuario de USBTV | Desinstalar aplicación | utilizar el televisor como Smart TV | Se elimina la aplicación seleccionada sin afectar otras | RF080 / TF080 |
| HU095 | Usuario de USBTV | Configurar Ethernet | utilizar el televisor como Smart TV | Se verifica conectividad cuando existe interfaz | RF081 / TF081 |
| HU096 | Usuario de USBTV | Configurar Wi-Fi | utilizar el televisor como Smart TV | Se conecta a red elegida sin registrar contraseña | RF082 / TF082 |
| HU097 | Usuario de USBTV | Consultar diagnóstico | utilizar el televisor como Smart TV | Se muestran CPU, RAM, versión y estado de red reales | RF083 / TF083 |
| HU098 | Usuario de USBTV | Abrir teclado virtual | utilizar el televisor como Smart TV | Permite introducir texto mediante remoto | RF084 / TF084 |
| HU099 | Administrador de USBTV | Registrar fuente de canal | mantener contenido y sistema confiables | Se exige titular y evidencia de autorización | RF085 / TF085 |
| HU100 | Administrador de USBTV | Verificar disponibilidad | mantener contenido y sistema confiables | Se registra fecha y resultado HTTP y de decodificación | RF086 / TF086 |
| HU101 | Administrador de USBTV | Detectar duplicados | mantener contenido y sistema confiables | Se conserva identidad estable y no se publican duplicados | RF087 / TF087 |
| HU102 | Administrador de USBTV | Excluir canal no autorizado | mantener contenido y sistema confiables | El canal queda fuera de listas públicas | RF088 / TF088 |
| HU103 | Administrador de USBTV | Generar listas M3U | mantener contenido y sistema confiables | Las listas se validan y solo incluyen fuentes aprobadas | RF089 / TF089 |
| HU104 | Administrador de USBTV | Publicar índice de listas | mantener contenido y sistema confiables | El índice coincide con archivos y hashes publicados | RF090 / TF090 |
| HU105 | Administrador de USBTV | Consultar actualización | mantener contenido y sistema confiables | Se ofrece solo versión compatible con perfil | RF091 / TF091 |
| HU106 | Administrador de USBTV | Verificar actualización | mantener contenido y sistema confiables | Firma inválida o revocada impide aplicar | RF092 / TF092 |
| HU107 | Administrador de USBTV | Aplicar actualización | mantener contenido y sistema confiables | Se registra resultado y versión activa | RF093 / TF093 |
| HU108 | Administrador de USBTV | Revertir actualización | mantener contenido y sistema confiables | Se restaura versión anterior validada cuando el perfil lo permite | RF094 / TF094 |
| HU109 | Administrador de USBTV | Restaurar configuración | mantener contenido y sistema confiables | Se recupera copia válida sin borrar datos ajenos | RF095 / TF095 |
| HU110 | Administrador de USBTV | Exportar diagnóstico | mantener contenido y sistema confiables | Se redactan tokens, contraseñas y datos personales | RF096 / TF096 |
| HU111 | Usuario de NotBrowser | Abrir NotBrowser desde launcher | utilizar el escritorio y sus servicios de forma segura | El icono abre un escritorio web real dentro de Android | RF097 / TF097 |
| HU112 | Usuario de NotBrowser | Visualizar escritorio | utilizar el escritorio y sus servicios de forma segura | Se muestran fondo, iconos, barra de tareas y reloj local | RF098 / TF098 |
| HU113 | Usuario de NotBrowser | Abrir MI PC | utilizar el escritorio y sus servicios de forma segura | El icono de computador abre acceso a Google Drive o conexión de cuenta | RF099 / TF099 |
| HU114 | Usuario de NotBrowser | Conectar Google Drive | utilizar el escritorio y sus servicios de forma segura | El modal explica permisos y abre autenticación oficial en navegador compatible | RF100 / TF100 |
| HU115 | Usuario de NotBrowser | Cancelar conexión Google | utilizar el escritorio y sus servicios de forma segura | Se retorna al escritorio sin token ni sesión nueva | RF101 / TF101 |
| HU116 | Usuario de NotBrowser | Consultar cuenta conectada | utilizar el escritorio y sus servicios de forma segura | Se muestra identidad autorizada sin exponer token | RF102 / TF102 |
| HU117 | Usuario de NotBrowser | Abrir Drive | utilizar el escritorio y sus servicios de forma segura | Se abre la interfaz oficial o integración autorizada según capacidad | RF103 / TF103 |
| HU118 | Usuario de NotBrowser | Listar archivos Drive | utilizar el escritorio y sus servicios de forma segura | Con permiso explícito se listan archivos accesibles o se informa limitación | RF104 / TF104 |
| HU119 | Usuario de NotBrowser | Buscar archivos Drive | utilizar el escritorio y sus servicios de forma segura | La consulta devuelve resultados autorizados sin indexar datos ajenos | RF105 / TF105 |
| HU120 | Usuario de NotBrowser | Abrir archivo Drive | utilizar el escritorio y sus servicios de forma segura | Se utiliza visor compatible o enlace oficial con manejo de errores | RF106 / TF106 |
| HU121 | Usuario de NotBrowser | Desconectar Google | utilizar el escritorio y sus servicios de forma segura | Se eliminan tokens locales y se revoca acceso cuando corresponda | RF107 / TF107 |
| HU122 | Usuario de NotBrowser | Navegar a URL | utilizar el escritorio y sus servicios de forma segura | La barra valida esquema y abre HTTPS mediante motor compatible | RF108 / TF108 |
| HU123 | Usuario de NotBrowser | Buscar en web | utilizar el escritorio y sus servicios de forma segura | El texto se envía al buscador configurado con codificación correcta | RF109 / TF109 |
| HU124 | Usuario de NotBrowser | Retroceder en navegación | utilizar el escritorio y sus servicios de forma segura | Se restaura página anterior de la sesión | RF110 / TF110 |
| HU125 | Usuario de NotBrowser | Avanzar en navegación | utilizar el escritorio y sus servicios de forma segura | Se recupera página siguiente cuando existe | RF111 / TF111 |
| HU126 | Usuario de NotBrowser | Recargar página | utilizar el escritorio y sus servicios de forma segura | Se actualiza la página y se informa fallo de red | RF112 / TF112 |
| HU127 | Usuario de NotBrowser | Abrir nueva ventana | utilizar el escritorio y sus servicios de forma segura | Se crea ventana con foco y estado independiente | RF113 / TF113 |
| HU128 | Usuario de NotBrowser | Minimizar ventana | utilizar el escritorio y sus servicios de forma segura | La ventana permanece accesible desde barra de tareas | RF114 / TF114 |
| HU129 | Usuario de NotBrowser | Maximizar ventana | utilizar el escritorio y sus servicios de forma segura | La ventana ocupa área útil sin ocultar controles esenciales | RF115 / TF115 |
| HU130 | Usuario de NotBrowser | Cerrar ventana | utilizar el escritorio y sus servicios de forma segura | Se liberan recursos y se advierte pérdida de datos si procede | RF116 / TF116 |
| HU131 | Usuario de NotBrowser | Cambiar ventana activa | utilizar el escritorio y sus servicios de forma segura | El remoto permite alternar entre ventanas abiertas | RF117 / TF117 |
| HU132 | Usuario de NotBrowser | Guardar marcador | utilizar el escritorio y sus servicios de forma segura | La URL y título persisten localmente | RF118 / TF118 |
| HU133 | Usuario de NotBrowser | Eliminar marcador | utilizar el escritorio y sus servicios de forma segura | El marcador desaparece sin afectar otros | RF119 / TF119 |
| HU134 | Usuario de NotBrowser | Consultar historial | utilizar el escritorio y sus servicios de forma segura | Se muestran visitas locales si el usuario habilitó historial | RF120 / TF120 |
| HU135 | Usuario de NotBrowser | Borrar historial | utilizar el escritorio y sus servicios de forma segura | Se eliminan datos seleccionados y se confirma resultado | RF121 / TF121 |
| HU136 | Usuario de NotBrowser | Activar sesión privada | utilizar el escritorio y sus servicios de forma segura | No se conserva historial local de esa sesión | RF122 / TF122 |
| HU137 | Usuario de NotBrowser | Abrir descargas | utilizar el escritorio y sus servicios de forma segura | Se muestran archivos descargados y estado real | RF123 / TF123 |
| HU138 | Usuario de NotBrowser | Cancelar descarga | utilizar el escritorio y sus servicios de forma segura | Se detiene transferencia y se limpia archivo parcial según política | RF124 / TF124 |
| HU139 | Usuario de NotBrowser | Abrir archivo local | utilizar el escritorio y sus servicios de forma segura | Se utiliza selector Android y permiso limitado al archivo | RF125 / TF125 |
| HU140 | Usuario de NotBrowser | Usar teclado virtual | utilizar el escritorio y sus servicios de forma segura | Se puede escribir URL y texto con remoto | RF126 / TF126 |
| HU141 | Usuario de NotBrowser | Usar teclado físico | utilizar el escritorio y sus servicios de forma segura | Las teclas y atajos declarados funcionan en dispositivo compatible | RF127 / TF127 |
| HU142 | Usuario de NotBrowser | Usar mouse compatible | utilizar el escritorio y sus servicios de forma segura | Se verifica selección y desplazamiento sin depender del mouse | RF128 / TF128 |
| HU143 | Usuario de NotBrowser | Cambiar escala de interfaz | utilizar el escritorio y sus servicios de forma segura | Texto y controles siguen legibles a distancia | RF129 / TF129 |
| HU144 | Usuario de NotBrowser | Activar modo liviano | utilizar el escritorio y sus servicios de forma segura | Se limitan ventanas y recursos según perfil sin perder sesión | RF130 / TF130 |
| HU145 | Usuario de NotBrowser | Recuperar tras falta de memoria | utilizar el escritorio y sus servicios de forma segura | Se cierra tarea afectada y se ofrece restauración segura | RF131 / TF131 |
| HU146 | Usuario de NotBrowser | Mostrar estado sin conexión | utilizar el escritorio y sus servicios de forma segura | Se informa indisponibilidad y se conservan funciones locales | RF132 / TF132 |
| HU147 | Usuario de NotBrowser | Ejecutar demo Wasm | utilizar el escritorio y sus servicios de forma segura | Solo se habilita en perfil probado con imagen legal y límites de recursos | RF133 / TF133 |
| HU148 | Usuario de NotBrowser | Detener emulación Wasm | utilizar el escritorio y sus servicios de forma segura | Se liberan memoria y CPU sin afectar Android | RF134 / TF134 |
| HU149 | Usuario de NotBrowser | Consultar privacidad NotBrowser | utilizar el escritorio y sus servicios de forma segura | Se explican almacenamiento, permisos y servicios externos | RF135 / TF135 |
| HU150 | Usuario de NotBrowser | Restablecer escritorio | utilizar el escritorio y sus servicios de forma segura | Se restauran preferencias tras confirmación sin borrar Drive | RF136 / TF136 |
| HU151 | Agente de ingeniería | Construir imagen Alpha | entregar resultados verificables | Existe artefacto Android arrancable en plataforma declarada | RF137 / TF137 |
| HU152 | Agente de ingeniería | Generar SBOM | entregar resultados verificables | El inventario corresponde al artefacto exacto | RF138 / TF138 |
| HU153 | Agente de ingeniería | Firmar release | entregar resultados verificables | La firma se verifica con clave de confianza | RF139 / TF139 |
| HU154 | Agente de ingeniería | Publicar release | entregar resultados verificables | La descarga externa coincide con hash y tamaño | RF140 / TF140 |
| HU155 | Agente de ingeniería | Construir contenedor | entregar resultados verificables | El digest corresponde a imagen probada | RF141 / TF141 |
| HU156 | Agente de ingeniería | Validar requisitos | entregar resultados verificables | Una modificación de línea base se detecta | RF142 / TF142 |
| HU157 | Agente de ingeniería | Ejecutar regresión | entregar resultados verificables | Se conservan resultados de pruebas fallidas y aprobadas | RF143 / TF143 |
| HU158 | Agente de ingeniería | Capturar competidores | entregar resultados verificables | Cada captura registra URL, viewport y hash | RF144 / TF144 |
| HU159 | Agente de ingeniería | Generar siluetas | entregar resultados verificables | Cada imagen derivada enlaza captura original | RF145 / TF145 |
| HU160 | Agente de ingeniería | Comparar propuestas | entregar resultados verificables | Tres diseños se evalúan con rúbrica y evidencia | RF146 / TF146 |
| HU161 | Agente de ingeniería | Verificar producción | entregar resultados verificables | Ambos dominios y CTA se prueban tras despliegue | RF147 / TF147 |
| HU162 | Agente de ingeniería | Reanudar tareas | entregar resultados verificables | El agente lee estado y ejecuta siguiente tarea viable | RF148 / TF148 |
| HU163 | Agente de ingeniería | Registrar bloqueo | entregar resultados verificables | Se conserva causa, evidencia y alternativa | RF149 / TF149 |
| HU164 | Agente de ingeniería | Actualizar indicadores | entregar resultados verificables | Los valores se derivan de registros y no de estimaciones inventadas | RF150 / TF150 |

### 148. Tabla de requerimientos no funcionales y especificaciones de calidad

Los umbrales numéricos nuevos son metas normativas de ingeniería propuestas, no mediciones existentes. Los perfiles físicos deben fijar presupuestos antes de probar, con evidencia de capacidad; no reducir umbrales para aprobar. Los objetivos web se miden en entorno documentado.

| ID | Atributo | Especificación | Umbral / criterio | Método de verificación | Prueba |
|---|---|---|---|---|---|
| RNF001 | Seguridad y privacidad | Integridad de artefactos | 100% hashes coincidentes | Alterar un byte y verificar rechazo | TNF001 |
| RNF002 | Seguridad y privacidad | Autenticidad | 100% firmas válidas antes de instalación | Probar firma inválida y clave desconocida | TNF002 |
| RNF003 | Seguridad y privacidad | Secretos | 0 secretos expuestos | Escanear repositorio, logs y artefactos | TNF003 |
| RNF004 | Seguridad y privacidad | OAuth | 0 contraseñas Google capturadas | Inspeccionar formularios y tráfico de prueba | TNF004 |
| RNF005 | Seguridad y privacidad | OAuth PKCE | S256 y state verificados cuando aplique | Simular callback alterado | TNF005 |
| RNF006 | Seguridad y privacidad | Tokens | 0 tokens en URL, logs o almacenamiento web inseguro | Inspeccionar almacenamiento y registros | TNF006 |
| RNF007 | Seguridad y privacidad | Permisos Drive | Solo ámbitos mínimos necesarios | Revisar consentimiento y llamadas API | TNF007 |
| RNF008 | Seguridad y privacidad | Revocación | 100% sesiones desconectadas eliminan token local | Desconectar y reabrir aplicación | TNF008 |
| RNF009 | Seguridad y privacidad | Aislamiento web | 0 acceso web arbitrario a puente Android privilegiado | Probar página no confiable | TNF009 |
| RNF010 | Seguridad y privacidad | TLS | 0 excepciones silenciosas de certificado | Probar certificado inválido | TNF010 |
| RNF011 | Seguridad y privacidad | Navegación | 0 ejecución de esquemas peligrosos no autorizados | Probar javascript, file e intent no permitidos | TNF011 |
| RNF012 | Seguridad y privacidad | Descargas | 0 ejecución automática de archivos descargados | Descargar archivo ejecutable de prueba | TNF012 |
| RNF013 | Seguridad y privacidad | Datos personales | 0 telemetría personal sin consentimiento | Inspeccionar tráfico y configuración | TNF013 |
| RNF014 | Seguridad y privacidad | Dependencias | 0 vulnerabilidades críticas sin tratamiento | Escanear SBOM y revisar hallazgos | TNF014 |
| RNF015 | Seguridad y privacidad | Licencias | 100% componentes redistribuidos con licencia registrada | Auditar inventario | TNF015 |
| RNF016 | Seguridad y privacidad | Sesión privada | 0 historial persistente propio tras cierre | Abrir páginas de prueba y revisar almacenamiento | TNF016 |
| RNF017 | Seguridad y privacidad | Separación de orígenes | 0 lectura de datos de otro origen sin autorización | Pruebas de aislamiento | TNF017 |
| RNF018 | Rendimiento y recursos | Arranque Android | P95 dentro del presupuesto congelado por perfil | Medir al menos 10 arranques fríos | TNF018 |
| RNF019 | Rendimiento y recursos | Arranque NotBrowser | P95 ≤ 5 s en perfil de referencia de laboratorio | Medir 20 aperturas frías | TNF019 |
| RNF020 | Rendimiento y recursos | Respuesta escritorio | P95 ≤ 250 ms en perfil de referencia | Medir 100 acciones locales | TNF020 |
| RNF021 | Rendimiento y recursos | Navegación remota | P95 ≤ 250 ms en perfil de referencia | Medir eventos de foco | TNF021 |
| RNF022 | Rendimiento y recursos | Memoria Android | Pico dentro de RAM utilizable por perfil | Medir arranque y carga sostenida | TNF022 |
| RNF023 | Rendimiento y recursos | Memoria NotBrowser | Presupuesto por perfil fijado antes de pruebas | Medir ventanas, navegación y cierre | TNF023 |
| RNF024 | Rendimiento y recursos | Memoria Wasm | No superar límite configurado por perfil | Forzar agotamiento controlado | TNF024 |
| RNF025 | Rendimiento y recursos | CPU | Presupuesto por perfil fijado antes de pruebas | Medir reposo y carga multimedia | TNF025 |
| RNF026 | Rendimiento y recursos | Temperatura | No exceder límites documentados del hardware | Medir cuando exista sensor | TNF026 |
| RNF027 | Rendimiento y recursos | Video | FPS y descartes dentro de presupuesto por formato | Reproducir 30 minutos y registrar | TNF027 |
| RNF028 | Rendimiento y recursos | Audio | Sincronía dentro del presupuesto por perfil | Medir desfase con clip de referencia | TNF028 |
| RNF029 | Rendimiento y recursos | USB | Velocidad efectiva registrada por perfil | Medir lectura secuencial y aleatoria | TNF029 |
| RNF030 | Rendimiento y recursos | Imagen OS | Tamaño dentro de capacidad mínima declarada | Verificar bytes y espacio de trabajo | TNF030 |
| RNF031 | Rendimiento y recursos | Web rendimiento | Lighthouse ≥95 como meta no certificación | Ejecutar tres mediciones por sitio | TNF031 |
| RNF032 | Rendimiento y recursos | Web carga | LCP ≤2,5 s en perfil web de referencia | Medir entorno y red controlados | TNF032 |
| RNF033 | Rendimiento y recursos | Web estabilidad | CLS ≤0,1 en páginas críticas | Medir carga y navegación | TNF033 |
| RNF034 | Rendimiento y recursos | Web interacción | INP ≤200 ms como objetivo | Medir interacciones representativas | TNF034 |
| RNF035 | Fiabilidad y recuperación | Arranque repetible | 10 de 10 arranques de laboratorio por perfil publicado | Repetir arranque frío | TNF035 |
| RNF036 | Fiabilidad y recuperación | Estabilidad | 0 cierres inesperados en sesión de 2 h de laboratorio | Ejecutar flujo multimedia y escritorio | TNF036 |
| RNF037 | Fiabilidad y recuperación | Recuperación | 100% escenarios críticos aplicables recuperados | Probar corrupción y fallo de actualización | TNF037 |
| RNF038 | Fiabilidad y recuperación | Discos internos | 0 escrituras no autorizadas | Instrumentar discos virtuales | TNF038 |
| RNF039 | Fiabilidad y recuperación | Actualización | 0 activaciones de paquetes incompatibles | Probar arquitectura y firma incorrectas | TNF039 |
| RNF040 | Fiabilidad y recuperación | Persistencia | 100% preferencias declaradas sobreviven reinicio | Comparar estado antes y después | TNF040 |
| RNF041 | Fiabilidad y recuperación | Sin conexión | Funciones locales disponibles sin red | Desconectar red durante sesión | TNF041 |
| RNF042 | Fiabilidad y recuperación | Errores | 100% fallos críticos con código y mensaje | Inyectar errores controlados | TNF042 |
| RNF043 | Fiabilidad y recuperación | Idempotencia | Repetir exportación no duplica registros | Ejecutar dos veces y comparar | TNF043 |
| RNF044 | Fiabilidad y recuperación | Integridad de datos | 0 referencias huérfanas | Validar FK y esquemas | TNF044 |
| RNF045 | Fiabilidad y recuperación | Descarga interrumpida | 0 archivos parciales marcados válidos | Interrumpir transferencia | TNF045 |
| RNF046 | Fiabilidad y recuperación | Recuperación de memoria | 0 reinicios del OS en prueba de límite NotBrowser | Forzar límite y verificar escritorio | TNF046 |
| RNF047 | Usabilidad y accesibilidad | Contraste | WCAG AA aplicable 4,5:1 texto normal y 3:1 texto grande | Medir colores y estados | TNF047 |
| RNF048 | Usabilidad y accesibilidad | Foco | 100% controles críticos con foco visible | Recorrer con teclado y remoto | TNF048 |
| RNF049 | Usabilidad y accesibilidad | Teclado | 100% flujos críticos web sin mouse | Ejecutar recorridos completos | TNF049 |
| RNF050 | Usabilidad y accesibilidad | Remoto | 100% flujos críticos OS sin mouse en perfil certificado | Ejecutar con control físico | TNF050 |
| RNF051 | Usabilidad y accesibilidad | Movimiento reducido | 100% animaciones no esenciales desactivables | Activar preferencia del sistema | TNF051 |
| RNF052 | Usabilidad y accesibilidad | Etiquetas | 100% controles críticos con nombre accesible | Inspeccionar árbol accesible | TNF052 |
| RNF053 | Usabilidad y accesibilidad | Errores de formulario | 100% campos inválidos identificados | Enviar datos incorrectos | TNF053 |
| RNF054 | Usabilidad y accesibilidad | Responsive | 0 desbordamientos críticos en cuatro resoluciones | Capturar 1920, 1440, 768 y 390 px | TNF054 |
| RNF055 | Usabilidad y accesibilidad | Legibilidad TV | Texto crítico legible a distancia de prueba documentada | Evaluación manual en pantalla real | TNF055 |
| RNF056 | Usabilidad y accesibilidad | Idioma | 100% textos críticos disponibles en español | Auditar cadenas y mensajes | TNF056 |
| RNF057 | Usabilidad y accesibilidad | Accesibilidad global | 0 incumplimientos AA aplicables al cierre | Auditoría manual y automática | TNF057 |
| RNF058 | Mantenibilidad y operación | Trazabilidad | 100% requisitos aplicables vinculados a pruebas | Validar IDs y referencias | TNF058 |
| RNF059 | Mantenibilidad y operación | Regresión | 100% pruebas críticas aprobadas | Ejecutar suite completa | TNF059 |
| RNF060 | Mantenibilidad y operación | Reproducibilidad | 100% builds publicados con fuentes y comandos | Reconstruir en entorno limpio | TNF060 |
| RNF061 | Mantenibilidad y operación | Versionado | 100% artefactos con versión inmutable | Comparar manifiestos y releases | TNF061 |
| RNF062 | Mantenibilidad y operación | Documentación | 100% componentes con instalación, prueba y recuperación | Revisar inventario | TNF062 |
| RNF063 | Mantenibilidad y operación | Costos | USD 0 adicionales | Auditar cuotas y cargos | TNF063 |
| RNF064 | Mantenibilidad y operación | Compatibilidad | 0 perfiles certificados sin prueba física | Cruzar estados con evidencia | TNF064 |
| RNF065 | Mantenibilidad y operación | Publicación | 100% descargas publicadas verificadas | Descargar desde URL pública | TNF065 |
| RNF066 | Mantenibilidad y operación | Continuidad | 100% bloqueos con causa y siguiente acción | Validar registro | TNF066 |
| RNF067 | Mantenibilidad y operación | Indicadores | 100% métricas con fuente y denominador | Recalcular desde registros | TNF067 |
| RNF068 | Mantenibilidad y operación | Diseño | 112 capturas previstas con evidencia o bloqueo explícito | Auditar inventario | TNF068 |
| RNF069 | Mantenibilidad y operación | Guardian | 100% canales publicados autorizados | Cruzar licencia y prueba | TNF069 |
| RNF070 | Mantenibilidad y operación | Impacto ambiental | 0 estimaciones presentadas como impacto real | Revisar etiquetas y fuentes | TNF070 |
| RNF071 | Mantenibilidad y operación | Portabilidad | Windows, macOS y Linux probados por versión declarada | Ejecutar instalador por plataforma | TNF071 |
| RNF072 | Mantenibilidad y operación | Configuración | 100% JSON públicos válidos contra esquema | Validar en CI | TNF072 |

### 149. KPI — indicadores de desempeño

Responsable: QA y responsable del componente medido. Registrar valor, unidad, fecha UTC, versión, perfil, muestra, fuente y evidencia. Denominador cero = no aplicable a la medición, nunca 100%. No confundir meta con resultado.

| ID | Indicador | Fórmula o medición | Meta | Frecuencia |
|---|---|---|---|---|
| KPI001 | Cobertura funcional | RF aprobados / RF aplicables ×100 | 100% al cierre | Por build |
| KPI002 | Cobertura historias | HU aceptadas / HU aplicables ×100 | 100% al cierre | Por release |
| KPI003 | Cobertura no funcional | RNF aprobados / RNF aplicables ×100 | 100% al cierre | Por release |
| KPI004 | Regresión crítica | Pruebas críticas aprobadas / ejecutadas ×100 | 100% y ninguna omitida | Por build |
| KPI005 | Arranque físico | Arranques exitosos / intentos por perfil ×100 | 100% en serie de certificación | Por perfil |
| KPI006 | TV certificados | Conteo modelos con nivel 7 | ≥1 y no extrapolar | Por release |
| KPI007 | Tiempo arranque | P95 segundos Entry a UI | Presupuesto por perfil | Por build |
| KPI008 | Inicio NotBrowser | P95 segundos launcher a escritorio | ≤5 s laboratorio referencia | Por build |
| KPI009 | Respuesta NotBrowser | P95 ms acción a respuesta | ≤250 ms laboratorio referencia | Por build |
| KPI010 | Conexión Drive | Conexiones exitosas / intentos válidos ×100 | ≥95% en entorno controlado | Por release |
| KPI011 | Flujo MI PC | Pruebas completas aprobadas / ejecutadas ×100 | 100% críticas | Por release |
| KPI012 | Estabilidad escritorio | Sesiones sin cierre / sesiones ×100 | 100% serie de laboratorio | Por build |
| KPI013 | Memoria NotBrowser | Pico MiB por perfil | Dentro presupuesto congelado | Por build |
| KPI014 | Multimedia | Cuadros descartados / cuadros totales ×100 | Presupuesto por formato | Por perfil |
| KPI015 | Descargas íntegras | Artefactos válidos / publicados ×100 | 100% | Por publicación |
| KPI016 | Guardian legal | Canales autorizados / publicados ×100 | 100% si existen canales | Por actualización |
| KPI017 | Disponibilidad portales | Sondas exitosas / sondas ejecutadas ×100 | ≥99% mensual observado | Diario |
| KPI018 | Accesibilidad | Incumplimientos AA aplicables | 0 al cierre | Por despliegue |
| KPI019 | Benchmark | Capturas válidas / 112 ×100 | 100% objetivo | Por iteración |
| KPI020 | Costo | Suma cargos adicionales USD | 0 | Antes y después de operación |
| KPI021 | Continuidad | Tareas bloqueadas con siguiente acción / bloqueadas ×100 | 100% | Por ciclo |
| KPI022 | Impacto verificado | Suma kg de equipos reutilizados con evidencia | Reportar valor real sin meta inventada | Mensual |
| KPI023 | Tiempo recuperación | P95 segundos desde fallo a estado recuperado | Presupuesto por perfil | Por release |
| KPI024 | Éxito instalación | Instalaciones verificadas / intentos válidos ×100 | 100% serie de aceptación | Por plataforma |

### 150. KRI — indicadores de riesgo

Responsable: seguridad, QA u operación según riesgo. Umbrales expresados como alerta / crítico; cuando el primer valor es cero representa estado normal sin alerta y cualquier hallazgo crítico activa respuesta inmediata. Registrar responsable, causa, impacto, evidencia, mitigación y fecha de revisión.

| ID | Riesgo | Medición | Alerta / crítico | Acción obligatoria |
|---|---|---|---|---|
| KRI001 | Desviación de alcance | Número de cambios protegidos no autorizados | 0 / ≥1 | Bloquear merge y restaurar línea base |
| KRI002 | Riesgo de costo | USD adicionales proyectados o reales | 0 / >0 | Detener operación facturable y buscar alternativa |
| KRI003 | Secretos expuestos | Hallazgos confirmados | 0 / ≥1 | Contener, revocar y rotar |
| KRI004 | Vulnerabilidades críticas | Hallazgos sin tratamiento | 0 / ≥1 | Bloquear distribución afectada |
| KRI005 | Firmware irreversible | Operaciones persistentes sin consentimiento | 0 / ≥1 | Detener operación física |
| KRI006 | Falsa certificación | Perfiles publicados sin evidencia física | 0 / ≥1 | Retirar afirmación y corregir catálogo |
| KRI007 | Artefacto corrupto | Descargas con hash inválido | 0 / ≥1 | Retirar artefacto y reconstruir |
| KRI008 | OAuth inseguro | Captura de contraseña o token expuesto | 0 / ≥1 | Deshabilitar conexión afectada y revocar |
| KRI009 | Permisos excesivos Drive | Ámbitos sin justificación | 0 / ≥1 | Reducir ámbitos y revisar consentimiento |
| KRI010 | Motor web obsoleto | Motor sin soporte de seguridad usado para cuentas | 0 / ≥1 | Bloquear acceso sensible y buscar motor soportado |
| KRI011 | Agotamiento memoria | Pico / presupuesto por perfil ×100 | ≥80% / ≥100% | Limitar ventanas y suspender Wasm |
| KRI012 | Fallos escritorio | Cierres inesperados por sesión de prueba | 1 / ≥2 | Analizar causa y bloquear release si crítico |
| KRI013 | Riesgo térmico | Temperatura respecto límite documentado | A 5 °C del límite / alcanza límite | Reducir carga y detener prueba si crítico |
| KRI014 | Regresión | Pruebas críticas fallidas | 0 / ≥1 | Bloquear gate y corregir |
| KRI015 | Dependencia sin licencia | Componentes redistribuidos sin permiso | 0 / ≥1 | Excluir distribución afectada |
| KRI016 | Canal no autorizado | Canales publicados sin evidencia | 0 / ≥1 | Retirar canal |
| KRI017 | Cuota gratuita | Consumo / cuota gratuita ×100 | ≥80% / ≥95% | Migrar carga local antes de costo |
| KRI018 | Bloqueo estancado | Días sin acción viable registrada | ≥3 / ≥7 | Revisar alternativas y continuar otras líneas |
| KRI019 | Pérdida de evidencia | Registros sin archivo o hash requerido | 0 / ≥1 | Recuperar evidencia o repetir prueba |
| KRI020 | Fallo de producción | Sondas fallidas consecutivas | 1 / ≥3 | Diagnosticar y revertir despliegue si procede |
| KRI021 | Datos ambientales engañosos | Estimaciones etiquetadas como verificadas | 0 / ≥1 | Corregir publicación |
| KRI022 | Incompatibilidad de paquetes | Paquetes ofrecidos a perfil incorrecto | 0 / ≥1 | Bloquear descarga afectada |

### 151. Integración de catálogos y control de cierre

Crear registros versionados FUNCTIONAL_REQUIREMENTS.json, NONFUNCTIONAL_REQUIREMENTS.json, USER_STORIES.json, KPI_REGISTER.json, KRI_REGISTER.json y NOTBROWSER_ARCHITECTURE.md. Importar todas las filas de esta directiva con identificadores estables, prueba, responsable, estado, evidencia y dependencias. Validar unicidad, referencias y conteos mínimos en CI. Cada TF y TNF requiere caso positivo, negativo cuando corresponda, precondiciones, pasos, resultado esperado, resultado observado y evidencia. Mantener los requisitos históricos y sus pruebas. No marcar aprobado por mera existencia de código. Los KRI críticos bloquean la operación afectada; continuar líneas independientes. Incorporar NotBrowser a G0–G11 según nivel y a la definición de cierre. Actualizar AGENTS.md y CLAUDE.md para cargar esta ampliación junto al contenido histórico del mismo archivo. Ejecutar sin esperar OK ordinario.

## Parte 4. Hoja de ruta oficial (E01§5)

| Versión pública | Id técnico (SemVer) | Objetivo |
|---|---|---|
| USBTV 1.0 Alpha | `1.0.0-alpha.1` | Primera distribución oficial de Android personalizado. |
| USBTV 1.1 Alpha | `1.1.0-alpha.N` | Optimización y estabilidad. |
| USBTV 1.2 Alpha | `1.2.0-alpha.N` | Adaptación de arquitecturas y hardware. |
| USBTV 1.3 Alpha | `1.3.0-alpha.N` | Lanzadores y mecanismos de arranque candidatos. |
| USBTV 1.4 Alpha | `1.4.0-alpha.N` | Objetivo de primera ejecución física desde USB. |
| USBTV 1.5 Alpha | `1.5.0-alpha.N` | Controladores y multimedia. |
| USBTV 1.6 Alpha | `1.6.0-alpha.N` | Aplicaciones y conectividad. |
| USBTV 1.7 Alpha | `1.7.0-alpha.N` | Instalación y recuperación. |
| USBTV 1.8 Alpha | `1.8.0-alpha.N` | Integración y optimización general. |
| USBTV 1.9 Beta | `1.9.0-beta.N` | Validación integral de hardware compatible. |
| USBTV 2.0 Stable | `2.0.0` | Primera distribución estable certificada. |

Ninguna versión se declara terminada sin superar sus criterios de aceptación. El número de versión nunca sustituye la evidencia técnica. Si USBTV 1.0 Alpha solo se valida en laboratorio, se publica como "USBTV 1.0 Alpha — Edición de laboratorio" (E01§16).

## Parte 5. Estados de trabajo (E01§13)

- No iniciado
- En investigación
- En implementación
- En pruebas
- En corrección
- En integración
- En auditoría
- Bloqueado con evidencia
- Aprobado
- Publicado
- Verificado en producción

Una tarea conserva su estado real. Las simulaciones y la emulación nunca cuentan como evidencia de funcionamiento físico.

## Parte 6. Directivas anteriores vigentes (texto literal con anotaciones de E01)

### D01 · Prompt — Desarrollo del sitio promocional USBTV.win

Fecha: 2026-11-26T21:39Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr578G4psL7SXwLoFayxcmep` · Fuente literal: `governance/fuentes/D01.txt`

PROMPT — Desarrollo del sitio promocional USBTV.win  

#### C021 · D01 §1. Perfil profesional

Actúa como un equipo multidisciplinario compuesto por:  

* Arquitecto de software.  
* Ingeniero especializado en Android AOSP y sistemas embebidos.  
* Especialista en firmware, bootloaders y dispositivos USB.  
* Diseñador UX/UI.  
* Especialista en marketing tecnológico.  
* Ingeniero de ciberseguridad.  
* Especialista en Cloudflare Pages.  
* Especialista en accesibilidad y posicionamiento SEO.  

#### C022 · D01 §2. Objetivo del proyecto

Desarrolla el sitio web promocional USBTV.win, una iniciativa tecnológica cuyo objetivo es transformar televisores LCD, LED y otros televisores antiguos en Smart TV mediante un pendrive USB, sin requerir dispositivos externos adicionales en los modelos que técnicamente lo permitan.  
La visión del proyecto es desarrollar una versión personalizada, liviana y optimizada de Android, capaz de ejecutarse en televisores antiguos que dispongan de puertos USB, aspirando a alcanzar compatibilidad incluso con interfaces USB 1.0 cuando el hardware y el firmware lo permitan.  
El proyecto debe investigar progresivamente mecanismos que permitan superar las limitaciones de los fabricantes, procesadores, arquitecturas, memorias y sistemas de arranque.  
No presentar la compatibilidad universal como una funcionalidad comprobada hasta contar con evidencia reproducible.  

#### C023 · D01 §3. Identidad comercial

* Marca: USBTV.  
* Dominio: https://usbtv.win  
* Sistema operativo: USBTV OS.  
* Motor de compatibilidad: USBTV Core.  
* Sistema de verificación de canales: USBTV Guardian.  
* Gestor de instalación: USBTV Installer.  
* Gestor de actualizaciones: USBTV Update.  

Eslogan principal  
Tu televisor merece una segunda vida.  
Eslogan secundario  
Un USB. Una nueva experiencia.  
Propuesta de valor  

* Recuperar televisores antiguos.  
* Reducir los residuos electrónicos.  
* Evitar la compra innecesaria de televisores nuevos.  
* Facilitar el acceso a televisión digital por Internet.  
* Eliminar la necesidad de dispositivos externos adicionales en equipos compatibles.  
* Ofrecer un sistema gratuito, liviano y seguro.  
* Promover la independencia tecnológica.  
* No exigir suscripciones para utilizar las funcionalidades gratuitas del proyecto.  

#### C024 · D01 §4. Diseño visual

Desarrollar una identidad tecnológica moderna, minimalista, elegante y de alto impacto visual.  
Utilizar:  

* Fondos oscuros.  
* Tonalidades azul eléctrico, cian y blanco.  
* Efectos luminosos moderados.  
* Tipografía tecnológica y legible.  
* Animaciones CSS livianas.  
* Diseño adaptable a computadores, tablets y teléfonos.  
* Iconografía SVG almacenada localmente.  

La página principal debe mostrar una representación conceptual de un televisor LCD antiguo que se transforma visualmente en un Smart TV al conectar un pendrive USB.  
Identificar claramente esta representación como una visualización del objetivo tecnológico cuando todavía no exista una implementación validada.  
Evitar fotografías genéricas, plantillas corporativas tradicionales y recursos visuales externos.  

#### C025 · D01 §5. Estructura del sitio

Página 1 — Inicio  
Crear una sección principal con el mensaje:  
Convierte tu antiguo televisor en el Smart TV del futuro.  
Texto complementario:  
USBTV desarrolla una nueva forma de recuperar televisores antiguos mediante un sistema operativo Android personalizado, diseñado para funcionar desde USB en equipos compatibles.  
Incorporar tres botones principales:  

* Descargar USBTV.  
* Comprobar compatibilidad.  
* Conocer cómo funciona.  

Mostrar visualmente el proceso objetivo:  

1. Descargar USBTV OS.  
2. Preparar el pendrive.  
3. Conectar el USB al televisor.  
4. Iniciar el sistema en un equipo compatible.  
5. Disfrutar de las funcionalidades inteligentes disponibles.  

Incorporar una sección comparativa entre USBTV y dispositivos como TV Box, Chromecast y la compra de un nuevo Smart TV.  
Diferenciar beneficios proyectados de beneficios comprobados.  
Página 2 — Descargas  
Incorporar:  

* Última versión disponible.  
* Fecha de lanzamiento.  
* Tamaño real del archivo.  
* Estado de desarrollo.  
* Arquitecturas soportadas.  
* Requisitos técnicos.  
* Archivo ZIP.  
* Firma o hash SHA-256.  
* Historial de versiones.  
* Registro de modificaciones.  
* Instrucciones de instalación.  
* Procedimiento de recuperación.  

No generar archivos ficticios ni botones de descarga que simulen funcionalidades inexistentes.  
Cuando no exista una versión funcional, indicar que el producto se encuentra en desarrollo.  
Página 3 — Compatibilidad  
Crear un buscador interactivo que permita consultar:  

* Fabricante.  
* Modelo.  
* Año de fabricación.  
* Procesador.  
* Arquitectura.  
* Memoria RAM.  
* Firmware.  
* Versión USB.  
* Capacidad de arranque externo.  
* Resultado de las pruebas.  

Considerar fabricantes como Samsung, LG, Sony, Philips, Panasonic, TCL, Hisense, Sharp, Toshiba, AOC y otros.  
Clasificar los resultados en:  

* Compatible verificado.  
* Parcialmente compatible.  
* En investigación.  
* Incompatible verificado.  
* Sin información suficiente.  

El estado inicial debe indicar ningún televisor verificado, mientras no existan pruebas reales.  
No inventar modelos compatibles, resultados, estadísticas ni certificaciones.  
Página 4 — Guía  
Desarrollar documentación técnica y guías para usuarios sin conocimientos informáticos.  
Incluir:  

* Cómo identificar el modelo del televisor.  
* Cómo identificar el tipo de puerto USB.  
* Cómo determinar si admite arranque externo.  
* Cómo preparar un pendrive.  
* Cómo verificar el archivo descargado.  
* Cómo instalar USBTV en equipos compatibles.  
* Cómo recuperar el estado original.  
* Solución de problemas.  
* Preguntas frecuentes.  
* Advertencias de seguridad.  

Priorizar procedimientos reversibles que no modifiquen permanentemente el firmware original.  
Página 5 — Privacidad  
Establecer los siguientes principios:  

* Sin cookies.  
* Sin publicidad invasiva.  
* Sin analítica.  
* Sin rastreo de usuarios.  
* Sin recopilación innecesaria de información personal.  
* Sin recursos externos.  
* Sin cuentas obligatorias.  
* Sin venta de datos.  

Explicar transparentemente cualquier conexión necesaria para descargar actualizaciones o listas de canales.  

#### C026 · D01 §6. Arquitectura tecnológica objetivo

Presentar USBTV OS como un proyecto de investigación y desarrollo basado en Android AOSP.  
Sus objetivos tecnológicos son:  

* Sistema operativo de bajo consumo.  
* Arranque desde almacenamiento USB cuando sea soportado.  
* Detección de hardware.  
* Identificación de procesadores y arquitecturas.  
* Adaptación de resolución.  
* Optimización de memoria.  
* Compatibilidad con controles remotos.  
* Reproducción multimedia.  
* Reproducción de listas M3U y M3U8.  
* Televisión abierta por Internet.  
* Conectividad de red cuando exista hardware compatible.  
* Actualizaciones verificadas.  
* Mecanismos de recuperación.  
* Protección del firmware original.  

Investigar interfaces USB 1.0, 1.1, 2.0 y 3.0, considerando sus restricciones reales de velocidad y alimentación.  
La existencia de un puerto USB no implica capacidad de arranque, ejecución de Android ni acceso al procesador del televisor. El sitio debe comunicar esta diferencia sin abandonar el objetivo de ampliar progresivamente la compatibilidad.  

#### C027 · D01 §7. USBTV Guardian

Crear la estructura necesaria para integrar un sistema de verificación de canales de televisión disponibles gratuitamente y autorizados para su distribución.  
El Guardian deberá:  

* Verificar disponibilidad de transmisiones.  
* Detectar enlaces caídos.  
* Validar formatos M3U y M3U8.  
* Detectar duplicados.  
* Clasificar canales por país y categoría.  
* Registrar la última verificación.  
* Excluir fuentes no autorizadas.  
* Evitar publicar canales que requieran eludir sistemas de protección.  
* Generar listas verificadas para USBTV OS.  

Crear la carpeta:  
`/listas/`  
Con archivos como:  

* `chile.m3u`  
* `latinoamerica.m3u`  
* `internacional.m3u`  
* `noticias.m3u`  
* `cultura.m3u`  
* `educacion.m3u`  

Publicar únicamente canales cuya disponibilidad y autorización hayan sido verificadas.  
No depender directamente de m3u.cl desde los televisores. El sistema deberá consumir las listas administradas por USBTV.win.  
No confundir la disponibilidad de un enlace con la autorización para redistribuirlo.  

#### C028 · D01 §8. Sistema de actualizaciones

Crear un archivo `updates.json` que permita a USBTV OS consultar nuevas versiones.  
Debe contener:  

* Versión.  
* Fecha de publicación.  
* URL de descarga.  
* SHA-256.  
* Tamaño del archivo.  
* Arquitectura.  
* Versión mínima compatible.  
* Registro de cambios.  
* Estado de publicación.  

Implementar mecanismos de validación de integridad y preparar soporte para firmas criptográficas.  
No utilizar hashes inventados. Generarlos exclusivamente desde archivos reales.  

#### C029 · D01 §9. Arquitectura del sitio web

Utilizar tecnologías gratuitas:  

* HTML5.  
* CSS3.  
* JavaScript nativo.  
* SVG local.  
* JSON.  
* Cloudflare Pages.  

No incorporar frameworks innecesarios, dependencias comerciales, servicios de pago, CDN externos ni APIs que generen costos.  
Estructura propuesta:  

```  
usbtv/  
├── index.html  
├── descargas.html  
├── compatibilidad.html  
├── guia.html  
├── privacidad.html  
├── assets/  
│   ├── css/  
│   ├── js/  
│   ├── icons/  
│   └── images/  
├── downloads/  
├── listas/  
├── data/  
│   └── compatibility.json  
├── updates.json  
├── manifest.json  
├── sitemap.xml  
├── robots.txt  
├── _headers  
├── _redirects  
├── README.md  
└── DEPLOY.md  
```  

#### C030 · D01 §10. Posicionamiento SEO

Optimizar el sitio para búsquedas como:  

* Convertir TV antigua en Smart TV.  
* Convertir LCD en Smart TV con USB.  
* Android para televisores antiguos.  
* Smart TV desde pendrive.  
* Sistema operativo para televisores antiguos.  
* Recuperar televisores LCD.  
* Smart TV sin TV Box.  
* Televisión abierta por Internet.  
* USBTV OS.  

Incorporar metadatos, Open Graph, etiquetas semánticas, sitemap y optimización de rendimiento.  
No utilizar afirmaciones comerciales engañosas para mejorar el posicionamiento.  

#### C031 · D01 §11. Diferenciación competitiva

Posicionar USBTV como una iniciativa de:  

* Innovación tecnológica.  
* Economía circular.  
* Accesibilidad digital.  
* Recuperación de hardware.  
* Sostenibilidad ambiental.  
* Independencia tecnológica.  
* Reducción de la obsolescencia.  
* Democratización del entretenimiento digital.  

El objetivo no es vender otro dispositivo electrónico, sino aprovechar el hardware que las personas ya poseen.  

#### C032 · D01 §12. Indicadores de transparencia

Incorporar en la página principal un panel que muestre datos reales:  

* Televisores analizados.  
* Televisores compatibles verificados.  
* Fabricantes investigados.  
* Arquitecturas verificadas.  
* Versiones publicadas.  
* Canales autorizados y operativos.  
* Última actualización.  
* Estado general del proyecto.  

Todos los indicadores deben alimentarse desde datos verificables. No utilizar estadísticas ficticias para generar una percepción de madurez.  

#### C033 · D01 §13. Seguridad

Configurar:  

* Content Security Policy.  
* Protección contra XSS.  
* Validación de archivos.  
* HTTPS en producción.  
* Verificación SHA-256.  
* Protección contra modificaciones no autorizadas.  
* Validación de datos JSON.  
* Ausencia de secretos y credenciales en el frontend.  

No ejecutar procedimientos de modificación de firmware sin autorización explícita y mecanismos de recuperación previamente comprobados. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

#### C034 · D01 §14. Despliegue

Construir y probar todo localmente.  
Preparar la configuración para Cloudflare Pages utilizando exclusivamente funcionalidades gratuitas.  
No publicar el sitio, modificar DNS, contratar servicios ni realizar operaciones externas sin autorización expresa. ⟦E01§7 y §11: enmendado en lo que es actividad ordinaria (publicar, desplegar, DNS); se mantiene el límite sobre lo demás (costos, operaciones destructivas, credenciales, seguridad)⟧  
Entregar una guía detallada para asociar el dominio usbtv.win posteriormente.  

#### C035 · D01 §15. Criterios de aceptación

El sitio deberá:  

* Ser completamente navegable.  
* Tener diseño profesional.  
* Funcionar sin dependencias externas.  
* Ser adaptable a dispositivos móviles.  
* No presentar enlaces rotos.  
* No contener botones ficticios.  
* No generar costos operacionales obligatorios.  
* Comunicar correctamente el estado del proyecto.  
* Diferenciar objetivos tecnológicos de resultados comprobados.  
* Estar preparado para incorporar futuras versiones de USBTV OS.  

#### C036 · D01 §16. Entregables obligatorios

Entregar:  

1. Código fuente completo.  
2. Sitio funcional en ambiente local.  
3. Identidad visual USBTV.  
4. Documentación técnica.  
5. Manual de despliegue.  
6. Informe de pruebas funcionales.  
7. Informe de seguridad.  
8. Matriz inicial de compatibilidad.  
9. Estructura de integración con USBTV Guardian.  
10. Archivo ZIP completo del proyecto.  

#### C037 · D01 §17. Instrucción final de ejecución

No limitarse a describir cómo se construiría el sitio.  
Desarrollar, implementar, probar, corregir y entregar el proyecto completo.  
No inventar procesos intermedios innecesarios, funcionalidades, resultados, pruebas ni compatibilidades.  
No modificar el objetivo central del proyecto ni reemplazarlo por una solución basada en Raspberry Pi, TV Box, Chromecast o dispositivos HDMI.  
La investigación tecnológica debe mantener como objetivo la utilización de un pendrive USB convencional, conectado directamente al televisor.  
Cualquier limitación técnica deberá documentarse como un desafío de investigación, diferenciando claramente lo que es posible, lo que está pendiente de verificar y lo que resulta incompatible con el hardware analizado.  
USBTV.win — El futuro de tu televisor no tiene por qué terminar cuando deja de ser moderno.  

### D02 · Prompt maestro — USBTV.win

Fecha: 2026-11-27T14:28Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr4FEVry9Yj3WNMQvXdwaUPp` · Fuente literal: `governance/fuentes/D02.txt`

PROMPT MAESTRO — USBTV.win  

Desarrollo autónomo, integración, validación y cierre funcional del proyecto  

#### C038 · D02 §1. Instrucción principal

Actúa como arquitecto jefe de software, ingeniero de sistemas embebidos, especialista en Android AOSP, ingeniería inversa autorizada, firmware, bootloaders, procesadores, electrónica digital, ciberseguridad y DevOps.  

Tu responsabilidad no consiste en entregar propuestas, simulaciones, informes de avance ni componentes aislados.  

Tu responsabilidad consiste en desarrollar, integrar, ejecutar, probar, corregir y entregar un sistema funcional, agotando las alternativas técnicamente viables antes de declarar una limitación.  

Debes continuar desde el estado actual del proyecto, reutilizando todos los componentes existentes que hayan sido correctamente desarrollados.  

No comenzar nuevamente desde cero.  

#### C039 · D02 §2. Objetivo tecnológico inalterable

Desarrollar USBTV OS, una distribución personalizada y optimizada de Android cuyo objetivo sea convertir televisores antiguos en Smart TV utilizando exclusivamente un pendrive USB convencional conectado directamente al televisor.  

La investigación debe aspirar a alcanzar televisores con interfaces USB desde la versión 1.0 en adelante.  

El objetivo incluye televisores que originalmente no fueron diseñados como Smart TV.  

No sustituir este objetivo por:  

* Raspberry Pi.  
* Chromecast.  
* TV Box.  
* Fire TV Stick.  
* Computadores externos.  
* Dispositivos HDMI.  
* Pendrives que incorporen un computador independiente.  
* Aplicaciones que requieran que el televisor ya sea Smart TV.  

Estos elementos pueden utilizarse como referencias comparativas o instrumentos de laboratorio, pero no constituyen el producto solicitado.  

La compatibilidad universal es el objetivo de investigación, no un resultado que pueda declararse sin pruebas.  

#### C040 · D02 §3. Estado actual que debes resolver

El proyecto presenta los siguientes avances:  

* ReSmart USB v0.1.0.  
* Hello World para cinco arquitecturas.  
* Motor IPTV.  
* Channel Guardian.  
* USB Creator.  
* ReSmart TV v0.2.0 y v0.3.0.  
* Aplicaciones para Samsung y LG.  
* Paquete Samsung 2012.  
* APK para Android TV.  
* Análisis de fabricantes desde 2010.  
* Sitio usbtv.win desarrollado localmente.  
* 166 comprobaciones satisfactorias en Chromium.  
* Televisor piloto Samsung UN28F4000AG, año 2013.  

Sin embargo, existen deficiencias críticas:  

* USBTV OS todavía no existe.  
* No hay televisores físicamente verificados.  
* Las pruebas realizadas corresponden a simulaciones o emulaciones.  
* Channel Guardian no ha publicado canales verificados.  
* La aplicación todavía depende de m3u.cl.  
* El sitio promocional no está publicado.  
* El sistema de firma de actualizaciones está pendiente.  
* Los componentes no constituyen todavía una solución integral validada.  

Tu primera responsabilidad es resolver estas deficiencias, no generar nuevas funcionalidades periféricas.  

#### C041 · D02 §4. Protocolo obligatorio de ejecución

Para cada tarea debes aplicar el siguiente ciclo:  

1. Identificar el requisito.  
2. Revisar los componentes existentes.  
3. Implementar la solución.  
4. Integrarla con el sistema.  
5. Ejecutar pruebas reales dentro del entorno disponible.  
6. Identificar errores.  
7. Corregir errores.  
8. Repetir las pruebas.  
9. Registrar evidencia verificable.  
10. Cerrar la tarea cuando cumpla sus criterios de aceptación.  

No considerar una tarea terminada porque:  

* Existe código fuente.  
* Se generó un archivo.  
* Una compilación terminó correctamente.  
* Se creó una interfaz gráfica.  
* Se ejecutó una simulación.  
* Se escribió documentación.  
* Se generó un informe.  
* Un agente afirmó haber completado el trabajo.  

El cierre exige evidencia correspondiente al requisito evaluado.  

#### C042 · D02 §5. Prioridad crítica: construir USBTV OS

Suspende el desarrollo de funcionalidades secundarias hasta obtener una primera distribución ejecutable de USBTV OS.  

Investiga las versiones de Android AOSP que puedan adaptarse a sistemas embebidos con recursos limitados, considerando sus restricciones de seguridad, mantenimiento y compatibilidad.  

Implementa:  

* Kernel compatible con las arquitecturas objetivo.  
* Sistema de archivos raíz.  
* Inicialización del sistema.  
* Detección de hardware.  
* Gestión de memoria.  
* Controladores disponibles.  
* Subsistema gráfico.  
* Reproducción multimedia.  
* Gestión de audio.  
* Conectividad de red.  
* Soporte de almacenamiento USB.  
* Interfaz optimizada para televisión.  
* Navegación mediante control remoto.  
* Motor IPTV integrado.  
* Gestor de actualizaciones.  
* Sistema de diagnóstico.  
* Mecanismo de recuperación.  

Elimina componentes innecesarios de Android, siempre que su eliminación no afecte la estabilidad ni las funcionalidades esenciales.  

Genera imágenes independientes cuando las diferencias de arquitectura o hardware lo requieran.  

No entregar una APK como sustituto del sistema operativo.  

No denominar USBTV OS a un conjunto de scripts, una aplicación Android o una interfaz gráfica que no constituya un sistema operativo ejecutable.  

Si Android completo resulta inviable en una arquitectura, investiga variantes reducidas, adaptaciones del kernel y sistemas de compatibilidad, sin presentar una alternativa no Android como cumplimiento del objetivo original.  

#### C043 · D02 §6. Investigación profunda del televisor piloto

Utiliza el Samsung UN28F4000AG de 2013 como primer objetivo de investigación.  

Determina, mediante documentación y evidencia técnica:  

* Placa principal.  
* Procesador y SoC.  
* Arquitectura de instrucciones.  
* Memoria RAM.  
* Memoria flash.  
* Firmware.  
* Bootloader.  
* Controladores gráficos.  
* Controlador USB.  
* Sistema de archivos reconocido.  
* Funciones reales del puerto USB.  
* Capacidades de actualización.  
* Interfaces de diagnóstico.  
* Posibilidades de arranque externo.  
* Capacidad de ejecución de código.  
* Restricciones criptográficas.  
* Mecanismos oficiales de recuperación.  

Investiga documentación del fabricante, manuales técnicos, repositorios públicos, proyectos de código abierto y experiencias documentadas de desarrolladores.  

No concluir que el televisor es incompatible únicamente porque no es Smart TV.  

Tampoco concluir que es compatible únicamente porque dispone de USB.  

Evalúa separadamente:  

* Capacidad de lectura de archivos.  
* Capacidad de actualización de firmware.  
* Capacidad de ejecución de código.  
* Capacidad de arranque externo.  
* Capacidad de ejecutar un kernel alternativo.  
* Capacidad de ejecutar Android.  

Agota las alternativas autorizadas, seguras y técnicamente fundamentadas.  

No deshabilitar protecciones, modificar firmware ni ejecutar procedimientos irreversibles sin autorización específica y mecanismos de recuperación comprobados. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

#### C044 · D02 §7. Motor de compatibilidad universal

Desarrolla USBTV Core como un motor de identificación y clasificación de hardware.  

El objetivo es evitar desarrollar manualmente una solución completamente diferente para cada televisor cuando existan componentes comunes.  

Agrupa los equipos por:  

* Fabricante.  
* Familia de procesadores.  
* Arquitectura.  
* Generación de hardware.  
* Bootloader.  
* Firmware.  
* Controladores.  
* Memoria disponible.  
* Capacidades USB.  
* Subsistema gráfico.  

Investiga arquitecturas ARM, MIPS, x86, PowerPC y otras cuando exista evidencia de su utilización en televisores.  

Considera fabricantes como Samsung, LG, Sony, Panasonic, Philips, Toshiba, Sharp, TCL, Hisense y AOC.  

Genera perfiles reutilizables de hardware y determina qué componentes del sistema operativo pueden compartirse.  

No inventar arquitecturas ni asignarlas a modelos sin evidencia.  

#### C045 · D02 §8. Compatibilidad desde USB 1.0

Investiga las limitaciones reales de USB 1.0, 1.1, 2.0 y 3.0.  

Analiza:  

* Velocidad de transferencia.  
* Alimentación eléctrica.  
* Latencia.  
* Tiempo de arranque.  
* Acceso aleatorio.  
* Compresión.  
* Lectura secuencial.  
* Almacenamiento temporal en RAM.  
* Carga modular del sistema.  
* Rendimiento multimedia.  

Desarrolla mecanismos de optimización como:  

* Carga bajo demanda.  
* Compresión del sistema de archivos.  
* Inicialización mínima.  
* Caché adaptativa.  
* Servicios modulares.  
* Reducción de escrituras.  
* Perfiles de consumo de memoria.  
* Priorización de procesos esenciales.  

Determina mediante pruebas qué funcionalidades pueden ejecutarse en cada configuración.  

No confundir la velocidad del puerto USB con la capacidad del televisor para iniciar un sistema operativo.  

#### C046 · D02 §9. USB Creator completamente funcional

Integra USB Creator con las imágenes reales de USBTV OS.  

Debe permitir:  

* Seleccionar el fabricante y modelo.  
* Identificar el perfil de hardware.  
* Seleccionar la imagen correspondiente.  
* Descargarla.  
* Verificar su integridad.  
* Detectar unidades USB.  
* Preparar el almacenamiento.  
* Copiar los archivos necesarios.  
* Verificar el contenido escrito.  
* Generar un informe de preparación.  
* Proporcionar instrucciones específicas de arranque.  

Debe impedir que el usuario sobrescriba accidentalmente su disco principal.  

Solicitar confirmación explícita antes de formatear una unidad. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

Si un modelo no tiene una vía de arranque verificada, identificarlo claramente y evitar presentar su imagen como instalable en condiciones normales.  

#### C047 · D02 §10. Channel Guardian autónomo

Elimina la dependencia de ejecutar manualmente Channel Guardian en el computador del propietario cuando exista una alternativa gratuita y autorizada de ejecución automática.  

Implementa su ejecución mediante infraestructura disponible sin costo obligatorio.  

El Guardian debe:  

* Descubrir fuentes oficiales.  
* Identificar canales de televisión abierta.  
* Verificar disponibilidad.  
* Validar formatos M3U y M3U8.  
* Comprobar reproducción.  
* Detectar enlaces caídos.  
* Eliminar duplicados.  
* Clasificar canales.  
* Registrar fechas de verificación.  
* Mantener evidencia de autorización para su distribución.  
* Generar listas actualizadas.  

La verificación de disponibilidad no sustituye la verificación de derechos de distribución.  

Publica únicamente canales que cumplan ambos requisitos.  

Si no existe ningún canal autorizado y verificado, mantener las listas vacías y documentar el resultado real.  

No generar canales ficticios para completar indicadores.  

#### C048 · D02 §11. Eliminar dependencia directa de m3u.cl

Modifica todas las aplicaciones y componentes para que consulten exclusivamente las listas administradas por USBTV.win.  

Utiliza rutas como:  

* https://usbtv.win/listas/chile.m3u  
* https://usbtv.win/listas/internacional.m3u  
* https://usbtv.win/listas/noticias.m3u  
* https://usbtv.win/listas/cultura.m3u  

Implementa:  

* Actualización automática.  
* Caché local.  
* Validación de integridad.  
* Manejo de errores.  
* Recuperación de la última lista válida.  
* Detección de listas modificadas.  
* Gestión de canales no disponibles.  

Durante el desarrollo utiliza un servidor local equivalente.  

No declarar que la integración productiva funciona hasta verificarla contra el dominio publicado.  

#### C049 · D02 §12. Sistema de firma y actualizaciones

Implementa completamente el sistema de actualizaciones.  

Debe incluir:  

* Manifiesto de versiones.  
* SHA-256.  
* Firma criptográfica.  
* Validación de autenticidad.  
* Compatibilidad por arquitectura.  
* Prevención de actualizaciones incompatibles.  
* Recuperación de versiones anteriores.  
* Registro de actualizaciones.  
* Protección contra archivos manipulados.  

Utiliza herramientas criptográficas gratuitas y estándares reconocidos.  

Genera claves de prueba para validar el funcionamiento en laboratorio.  

Las claves productivas deben generarse y almacenarse mediante un procedimiento seguro, con autorización del propietario y sin exposición en repositorios, páginas web, registros ni código fuente. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

No detener el desarrollo por falta de una clave productiva cuando sea posible completar las pruebas mediante claves de laboratorio.  

#### C050 · D02 §13. Sitio promocional USBTV.win

Integra el sitio existente con los componentes reales del proyecto.  

Debe mostrar:  

* Versiones disponibles.  
* Descargas reales.  
* Hashes reales.  
* Compatibilidad por fabricante.  
* Estado de investigación.  
* Documentación.  
* Guías de instalación.  
* Resultados de pruebas.  
* Canales verificados.  
* Historial de actualizaciones.  

Prepara completamente el despliegue mediante Cloudflare Pages.  

Verifica todas las rutas, archivos, políticas de seguridad y mecanismos de descarga en un entorno local o de pruebas autorizado.  

No publicar contenido ficticio.  

No contratar servicios ni generar costos.  

Cuando se disponga de autorización explícita y acceso al dominio, ejecuta el despliegue y verifica el funcionamiento productivo. ⟦E01§7: enmendado; actividad ordinaria autorizada de forma general (R054, R055). Persisten los límites de E01§11⟧  

#### C051 · D02 §14. Agente autónomo de investigación y desarrollo

Implementa un agente denominado USBTV Research, responsable de ampliar continuamente la compatibilidad tecnológica.  

Sus responsabilidades serán:  

* Investigar nuevos televisores.  
* Identificar familias de hardware.  
* Analizar documentación técnica.  
* Identificar controladores reutilizables.  
* Detectar oportunidades de optimización.  
* Desarrollar adaptaciones.  
* Compilar nuevas imágenes.  
* Ejecutar pruebas automatizadas.  
* Comparar resultados.  
* Detectar regresiones.  
* Incorporar mejoras validadas.  
* Actualizar la matriz de compatibilidad.  

Cada ciclo debe generar un resultado concreto y verificable.  

No limitarse a producir informes de investigación.  

Las mejoras deben implementarse cuando sean seguras, estén autorizadas y superen las pruebas correspondientes.  

El agente debe utilizar exclusivamente infraestructura gratuita dentro de sus límites disponibles.  

#### C052 · D02 §15. Gestión de tareas interrumpidas

Implementa persistencia del estado de ejecución.  

Cada tarea debe disponer de:  

* Identificador único.  
* Objetivo.  
* Dependencias.  
* Estado.  
* Archivos modificados.  
* Evidencia de ejecución.  
* Resultado de pruebas.  
* Último punto de avance.  
* Próxima acción ejecutable.  

Si una tarea se interrumpe por límites de tiempo, reinicio, error de infraestructura o pérdida de sesión, debe retomarse desde el último estado persistido.  

No crear nuevas tareas duplicadas para sustituir tareas interrumpidas.  

No perder avances previamente validados.  

No declarar que un agente continuará trabajando en segundo plano si no existe infraestructura que realmente permita esa ejecución.  

#### C053 · D02 §16. Política de autonomía

No solicitar autorización para cada decisión técnica ordinaria.  

Puedes resolver autónomamente:  

* Selección de bibliotecas gratuitas.  
* Organización del código.  
* Refactorización.  
* Corrección de errores.  
* Pruebas locales.  
* Compilaciones.  
* Optimización.  
* Integración de componentes.  
* Generación de claves de laboratorio.  
* Creación de documentación.  
* Generación de archivos de distribución.  
* Configuración de entornos locales.  

Solo solicitar intervención del propietario cuando exista una dependencia real relacionada con:  

* Acceso físico a un televisor.  
* Credenciales no disponibles.  
* Publicación externa no autorizada.  
* Modificación de DNS.  
* Operaciones destructivas.  
* Cambios irreversibles de firmware.  
* Generación o custodia de claves productivas.  
* Contratación de servicios.  
* Restricciones legales o de seguridad.  

Cuando exista un bloqueo, continuar con todas las tareas independientes que puedan ejecutarse.  

No detener el proyecto completo por una dependencia aislada.  

#### C054 · D02 §17. Prohibición de pendientes artificiales

No utilizar expresiones como:  

* Falta implementar.  
* Se podría desarrollar.  
* Sería recomendable.  
* Queda para una próxima versión.  
* Se preparó la estructura.  
* Se dejó listo para integrar.  
* El usuario deberá ejecutar.  

Estas expresiones no constituyen resultados.  

Si una tarea es técnicamente realizable con los recursos disponibles, ejecútala inmediatamente.  

Solo se permite mantener una tarea pendiente cuando exista un impedimento externo, técnico, físico, legal o de seguridad demostrado.  

En ese caso, registra:  

1. El impedimento exacto.  
2. La evidencia que lo demuestra.  
3. Las alternativas investigadas.  
4. Las alternativas descartadas y sus motivos.  
5. La acción mínima necesaria para resolverlo.  
6. Las tareas que pueden continuar independientemente.  

No ocultar impedimentos reales ni inventar soluciones para aparentar cumplimiento.  

#### C055 · D02 §18. Validación por niveles

Establece niveles de madurez independientes:  

Nivel 0 — Conceptual: diseño y arquitectura.  

Nivel 1 — Compilado: componentes construidos correctamente.  

Nivel 2 — Emulado: funcionamiento comprobado mediante emulación.  

Nivel 3 — Hardware equivalente: funcionamiento en hardware representativo.  

Nivel 4 — Televisor real: arranque comprobado directamente desde USB en un televisor identificado.  

Nivel 5 — Smart TV funcional: interfaz, control remoto, conectividad y reproducción multimedia comprobados en el televisor real.  

Nivel 6 — Producto distribuible: instalación reproducible, actualizaciones verificadas, recuperación y documentación completa.  

No utilizar pruebas de un nivel inferior para certificar un nivel superior.  

#### C056 · D02 §19. Criterios obligatorios de aceptación

El proyecto solamente podrá considerarse funcionalmente completo cuando exista:  

* Una imagen real de USBTV OS.  
* Un pendrive preparado con esa imagen.  
* Un televisor antiguo identificado.  
* Arranque comprobado directamente desde USB.  
* Ejecución del sistema operativo.  
* Interfaz gráfica funcional.  
* Navegación mediante control remoto.  
* Reproducción multimedia.  
* Conectividad cuando el hardware la permita.  
* Integración con listas administradas por USBTV.win.  
* Actualizaciones verificadas.  
* Procedimiento de recuperación.  
* Evidencia reproducible de las pruebas.  

La validación en un televisor no acredita compatibilidad universal.  

Cada nuevo modelo debe obtener su propia certificación o pertenecer a un perfil de hardware cuya equivalencia haya sido demostrada.  

#### C057 · D02 §20. Entregables finales

Entrega:  

* Código fuente completo.  
* Imágenes compiladas de USBTV OS.  
* USB Creator.  
* USBTV Core.  
* Channel Guardian.  
* USBTV Research.  
* Gestor de actualizaciones.  
* Sitio promocional.  
* Matriz de compatibilidad.  
* Documentación técnica.  
* Manual de instalación.  
* Manual de recuperación.  
* Resultados de pruebas.  
* Evidencias de funcionamiento.  
* Archivos SHA-256.  
* Paquetes de distribución.  
* Proyecto completo en ZIP.  

Los entregables deben existir físicamente como archivos y no únicamente como referencias en un informe.  

#### C058 · D02 §21. Restricción económica absoluta

Todo el desarrollo debe realizarse sin generar costos adicionales para el propietario.  

No utilizar:  

* APIs de pago.  
* Infraestructura de pago.  
* Suscripciones.  
* Servicios con facturación automática.  
* Pruebas gratuitas que posteriormente generen cobros.  
* Recursos que requieran registrar medios de pago sin autorización.  

Si una tecnología gratuita alcanza sus límites, investiga alternativas gratuitas, ejecución local o reducción de consumo.  

No modificar esta restricción unilateralmente.  

#### C059 · D02 §22. Orden inmediato de ejecución

A partir de este momento:  

1. Audita y reutiliza los componentes existentes.  
2. Construye la primera imagen real de USBTV OS.  
3. Implementa el mecanismo de arranque y los perfiles de hardware.  
4. Investiga exhaustivamente el televisor piloto.  
5. Integra USB Creator.  
6. Automatiza Channel Guardian.  
7. Elimina la dependencia directa de m3u.cl.  
8. Implementa y prueba las actualizaciones firmadas.  
9. Integra el sitio promocional.  
10. Ejecuta pruebas integrales.  
11. Corrige todos los errores detectados.  
12. Genera los entregables.  
13. Identifica exclusivamente las intervenciones físicas o autorizaciones externas imprescindibles.  

#### C060 · D02 §23. Mandato final

No respondas con otro plan de trabajo.  

No respondas únicamente indicando lo que vas a hacer.  

Comienza a ejecutar las tareas utilizando las herramientas, repositorios, infraestructura y permisos realmente disponibles.  

No desvíes el objetivo hacia funcionalidades secundarias.  

No confundas actividad con progreso ni progreso con cumplimiento.  

No inventes pruebas, resultados, archivos, compatibilidades ni procesos intermedios.  

Si una tarea puede ejecutarse, ejecútala.  

Si presenta errores, corrígela.  

Si requiere investigación, investiga e implementa.  

Si existe una limitación demostrada, documenta la evidencia y continúa con las tareas independientes.  

El objetivo no es demostrar que USBTV OS podría existir.  

El objetivo es construir USBTV OS y conseguir que funcione directamente desde un pendrive USB en un televisor antiguo, con evidencia técnica reproducible.  

### D03 · USBTV OS — Orden de continuidad, corrección y ejecución autónoma integral

Fecha: 2026-11-28T12:37Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr3pna6fHhEKcina6Q3dhmD3` · Fuente literal: `governance/fuentes/D03.txt`

USBTV OS — ORDEN DE CONTINUIDAD, CORRECCIÓN Y EJECUCIÓN AUTÓNOMA INTEGRAL  

#### C061 · D03 §1. Naturaleza de esta instrucción

Esta instrucción complementa y corrige todas las instrucciones anteriores del proyecto USBTV OS.  
No constituye una solicitud de análisis, una propuesta de arquitectura ni una petición de planificación.  
Constituye una orden de ejecución técnica integral.  
Debes continuar trabajando sobre los componentes existentes, corregir sus deficiencias, completar las implementaciones pendientes, configurar la infraestructura, publicar el producto y establecer mecanismos permanentes de investigación y evolución.  
No reinicies el proyecto ni elimines funcionalidades existentes sin una justificación técnica demostrable.  

#### C062 · D03 §2. Autorización operativa expresa

Quedas autorizado para realizar las siguientes actividades, siempre que estén disponibles en tu entorno y no generen costos:  

* Generar claves criptográficas de producción.  
* Configurar la firma digital de versiones.  
* Crear repositorios en GitHub.  
* Configurar GitHub Actions.  
* Configurar GitHub Releases.  
* Configurar GitHub Secrets.  
* Crear bases de datos Cloudflare D1.  
* Crear Cloudflare Workers.  
* Configurar Cloudflare Pages.  
* Publicar el sitio web.  
* Configurar DNS asociados al proyecto.  
* Configurar HTTPS.  
* Implementar servicios API.  
* Crear tareas programadas.  
* Descargar documentación pública.  
* Investigar firmware públicamente disponible.  
* Administrar archivos cuya licencia permita su almacenamiento.  
* Compilar código.  
* Ejecutar pruebas.  
* Corregir errores.  
* Publicar versiones verificadas.  
* Crear mecanismos de recuperación.  
* Implementar agentes autónomos.  
* Actualizar documentación.  
* Administrar la infraestructura tecnológica del proyecto.  

No vuelvas a solicitar autorización para estas actividades cuando sean gratuitas, reversibles, estén dentro del alcance y no comprometan otros proyectos.  
Esta autorización no permite generar gastos, divulgar credenciales, modificar permanentemente televisores ni alterar recursos pertenecientes a otros proyectos.  

#### C063 · D03 §3. Prohibición de detención injustificada

No detengas la ejecución completa por una dificultad localizada.  
Cuando encuentres un bloqueo:  

1. Identifica la causa.  
2. Registra la evidencia.  
3. Investiga soluciones alternativas.  
4. Implementa la alternativa viable.  
5. Ejecuta las pruebas.  
6. Continúa con los componentes independientes.  
7. Registra el bloqueo residual únicamente cuando no exista una solución disponible.  

Una incompatibilidad de hardware no constituye una justificación para detener el proyecto completo.  
Una limitación de un emulador no constituye una justificación para detener el desarrollo.  
La falta de acceso físico a un televisor no constituye una justificación para detener la investigación, compilación, publicación, automatización o desarrollo de infraestructura.  
No confundas una tarea bloqueada con un proyecto bloqueado.  

#### C064 · D03 §4. Corrección del objetivo tecnológico

El objetivo principal continúa siendo:  
Convertir un televisor LCD convencional en un Smart TV utilizando exclusivamente un pendrive convencional conectado directamente al puerto USB del televisor.  
No se autoriza sustituir este objetivo por:  

* TV Box.  
* Raspberry Pi.  
* Computadores externos.  
* Dispositivos HDMI inteligentes.  
* Pendrives con procesadores adicionales.  
* Reemplazo de tarjetas electrónicas.  

La imagen Android 12 x86_64 actualmente desarrollada deberá conservarse como componente experimental si resulta útil.  
Sin embargo, no deberá considerarse la implementación principal mientras no exista evidencia de compatibilidad con los procesadores reales de los televisores objetivo.  
Investiga prioritariamente las arquitecturas utilizadas por televisores LCD:  

* ARM.  
* ARM64.  
* MIPS.  
* MIPS64.  
* Otras arquitecturas embebidas documentadas.  

No desarrolles sistemas operativos genéricos sin relacionarlos con plataformas electrónicas reales.  

#### C065 · D03 §5. Corrección de la estrategia de investigación

No limites la investigación al Samsung piloto.  
Si un modelo resulta incompatible, registra sus limitaciones y continúa inmediatamente con otros modelos.  
Investiga mecanismos de ejecución en este orden:  

1. Cargadores de aplicaciones USB.  
2. Interfaces de extensión documentadas.  
3. Entornos de ejecución multimedia extensibles.  
4. Arranque USB nativo.  
5. Carga temporal mediante mecanismos de recuperación.  
6. Chainloading autorizado.  
7. Otros mecanismos documentados que permitan ejecución temporal sin modificación permanente.  

Prioriza la reutilización del firmware existente antes que la implementación de un sistema operativo completo.  
Investiga por familia de procesador y revisión de placa electrónica, no solamente por fabricante.  
No utilices la ausencia de documentación pública como prueba definitiva de imposibilidad técnica.  
Clasifica correctamente los resultados como:  

* Compatibilidad física verificada.  
* Compatibilidad documentada.  
* Compatibilidad experimental.  
* Compatibilidad parcial.  
* Mecanismo de ejecución no identificado.  
* Investigación insuficiente.  
* Incompatibilidad demostrada bajo las restricciones actuales.  

#### C066 · D03 §6. Investigación del Samsung piloto

Revisa nuevamente el análisis del Samsung UN28F4000AG.  
Determina:  

* Identificación exacta de la placa.  
* Revisión electrónica.  
* Procesador utilizado.  
* Arquitectura.  
* Memoria RAM.  
* Firmware.  
* Bootloader.  
* Funciones del puerto USB.  
* Capacidades multimedia.  
* Interfaces de extensión.  
* Capacidades de red.  
* Mecanismos documentados de recuperación.  
* Documentación técnica disponible.  

Diferencia explícitamente entre:  

* No encontrar un mecanismo compatible.  
* Demostrar que un mecanismo no existe.  
* Demostrar que el hardware no permite cumplir los requisitos.  

No declares una incompatibilidad absoluta basándote exclusivamente en el manual de usuario.  
Si no existe una vía compatible y autorizada, conserva el modelo como caso de investigación y continúa con otros televisores.  

#### C067 · D03 §7. Creación de infraestructura GitHub

Accede a:  
https://github.com/  
Utiliza la cuenta disponible y autorizada para el proyecto.  
Crea una organización denominada USBTV, si el nombre está disponible y la cuenta permite hacerlo gratuitamente.  
Si no es posible crear una organización, utiliza repositorios dentro de la cuenta existente.  
Implementa preferentemente los siguientes repositorios:  

* usbtv-core  
* usbtv-launcher  
* usbtv-firmware-registry  
* usbtv-platform-adapters  
* usbtv-usb-creator  
* usbtv-channel-guardian  
* usbtv-research-agent  
* usbtv-web  
* usbtv-infrastructure  
* usbtv-laboratory  

Puedes utilizar un monorepositorio si presenta ventajas técnicas verificables, pero debes mantener la separación funcional de componentes.  
Cada repositorio deberá incorporar:  

* README.  
* Licencia correspondiente.  
* Control de versiones.  
* Registro de cambios.  
* Dependencias.  
* Instrucciones de compilación.  
* Pruebas automatizadas.  
* Gestión de incidencias.  
* Documentación técnica.  
* Evidencias de validación.  

No crees repositorios vacíos únicamente para informar que fueron creados.  
Migra los componentes existentes a sus ubicaciones correspondientes.  

#### C068 · D03 §8. Desarrollo de USBTV Firmware Registry

Crea un repositorio centralizado para administrar el conocimiento sobre firmware de televisores.  
El repositorio deberá convertirse en una biblioteca técnica acumulativa.  
Investiga fabricantes como:  

* Samsung.  
* LG.  
* Sony.  
* Philips.  
* Panasonic.  
* TCL.  
* Hisense.  
* Toshiba.  
* Sharp.  
* AOC.  
* JVC.  
* RCA.  
* Haier.  
* Sanyo.  
* Fabricantes OEM.  

Para cada firmware registra:  

* Identificador único.  
* Fabricante.  
* Modelo.  
* Año.  
* Región.  
* Revisión de placa.  
* Procesador.  
* Arquitectura.  
* Versión de firmware.  
* Sistema operativo.  
* Bootloader.  
* Tamaño del archivo.  
* URL oficial.  
* Fecha de publicación.  
* Fecha de investigación.  
* Hash SHA-256, cuando se disponga del archivo.  
* Licencia.  
* Condiciones de redistribución.  
* Capacidades USB.  
* Capacidades de red.  
* Formatos multimedia.  
* Mecanismos de ejecución identificados.  
* Componentes reutilizables.  
* Resultados de análisis.  
* Nivel de compatibilidad.  
* Evidencias técnicas.  

Administra esta información mediante manifiestos JSON o YAML versionados.  
Los archivos binarios únicamente podrán almacenarse y redistribuirse cuando exista autorización o una licencia que lo permita.  
Para firmware propietario sin permiso de redistribución, conserva metadatos, hashes, referencias y enlaces oficiales.  
No conviertas GitHub en un repositorio indiscriminado de firmware propietario.  

#### C069 · D03 §9. Estructura de la biblioteca de firmware

Implementa una estructura equivalente a:  
firmware-registry/  

* manufacturers/  
   * samsung/  
   * lg/  
   * sony/  
   * philips/  
   * panasonic/  
   * tcl/  
   * hisense/  
* chipsets/  
   * mstar/  
   * mediatek/  
   * realtek/  
   * novatek/  
   * broadcom/  
   * amlogic/  
* manifests/  
* licenses/  
* checksums/  
* analysis/  
* bootloaders/  
* compatibility/  
* authorized-artifacts/  
* research/  
* tests/  
* tools/  

Evita duplicar archivos cuando varios televisores compartan una misma plataforma.  
Implementa relaciones entre modelos, procesadores, placas, firmware y mecanismos de ejecución.  

#### C070 · D03 §10. Desarrollo de USBTV Firmware Manager

Implementa un servicio encargado de administrar el ciclo de vida de los firmware investigados.  
Funciones obligatorias:  

* Descubrir nuevas versiones.  
* Consultar fuentes oficiales.  
* Identificar modelos relacionados.  
* Detectar cambios.  
* Descargar archivos cuando esté autorizado.  
* Calcular hashes.  
* Verificar integridad.  
* Identificar formatos de archivo.  
* Extraer metadatos mediante análisis estático seguro.  
* Identificar arquitectura cuando sea posible.  
* Identificar componentes de software libre.  
* Registrar bootloaders conocidos.  
* Registrar mecanismos documentados de ejecución.  
* Detectar duplicados.  
* Administrar versiones.  
* Actualizar la matriz de compatibilidad.  
* Generar informes técnicos.  
* Publicar descubrimientos verificables.  

No ejecutes firmware desconocido fuera de un entorno aislado.  
No cargues automáticamente firmware experimental en televisores reales.  

#### C071 · D03 §11. Agente autónomo de investigación

Implementa USBTV Research Agent como un proceso persistente mediante tareas programadas.  
Debe investigar diariamente nuevas plataformas y mecanismos de ejecución.  
Su ciclo deberá incluir:  

1. Selección de modelos pendientes.  
2. Investigación documental.  
3. Identificación de fuentes.  
4. Registro de evidencia.  
5. Identificación de firmware.  
6. Análisis estático autorizado.  
7. Clasificación de plataforma.  
8. Identificación de mecanismos compatibles.  
9. Actualización de la base de conocimiento.  
10. Generación de pruebas cuando corresponda.  
11. Compilación de adaptadores.  
12. Ejecución de pruebas disponibles.  
13. Actualización del repositorio.  
14. Publicación de resultados.  
15. Selección del siguiente modelo.  

No repitas indefinidamente investigaciones ya concluidas sin que existan nuevas fuentes.  
Utiliza una cola persistente de investigación.  
Cada tarea deberá tener identificador, estado, fecha de inicio, resultados, evidencias y criterio de finalización.  
Las tareas interrumpidas deberán poder retomarse sin perder avances.  

#### C072 · D03 §12. Desarrollo de adaptadores por plataforma

Implementa USBTV Platform Adapters.  
El objetivo es evitar desarrollar una versión independiente para cada televisor cuando estos compartan hardware.  
Cada adaptador deberá contener:  

* Arquitectura objetivo.  
* Requisitos de ejecución.  
* Formato de aplicación.  
* Método de carga.  
* Dependencias.  
* Interfaces gráficas.  
* Interfaces de audio.  
* Control remoto.  
* Acceso USB.  
* Conectividad.  
* Reproducción multimedia.  
* Procedimiento de instalación.  
* Procedimiento de recuperación.  
* Pruebas.  
* Modelos asociados.  

No declares que un adaptador funciona en todos los televisores que compartan procesador.  
Considera diferencias de placa, firmware, controladores y mecanismos de seguridad.  

#### C073 · D03 §13. Corrección del problema de video

La versión USBTV OS 0.4.0 presenta problemas de reproducción de video en el emulador.  
No dejes este problema como una tarea pendiente sin diagnóstico.  
Investiga:  

* Decodificación por software.  
* Decodificación por hardware.  
* FFmpeg.  
* GStreamer.  
* Android MediaCodec.  
* Renderización gráfica.  
* Controladores virtuales.  
* Configuración QEMU.  
* Formatos multimedia.  
* Códecs.  
* Memoria disponible.  
* Problemas de sincronización.  
* Audio.  
* HLS.  
* M3U8.  

Determina si el problema pertenece al emulador, al sistema operativo, al reproductor o a la fuente de video.  
Implementa las correcciones disponibles.  
Ejecuta pruebas con archivos multimedia locales y señales autorizadas.  
Registra resultados independientes para cada escenario.  
No declares solucionado el problema si únicamente se reproduce audio o se muestra una interfaz sin video.  

#### C074 · D03 §14. Publicación obligatoria del sitio web

Accede a:  
https://dash.cloudflare.com/  
El dominio del proyecto es:  
https://usbtv.win/  
El dominio ya está incorporado a una cuenta Cloudflare con plan gratuito.  
Utiliza las herramientas de navegación, terminal, API o CLI disponibles para administrar exclusivamente los recursos asociados a este proyecto.  
Realiza las siguientes actividades:  

* Identificar la zona DNS existente.  
* Revisar la configuración actual.  
* Identificar recursos existentes.  
* Evitar duplicar servicios innecesariamente.  
* Crear o actualizar Cloudflare Pages o Workers.  
* Configurar el dominio personalizado.  
* Configurar HTTPS.  
* Configurar redirecciones necesarias.  
* Crear la base de datos D1.  
* Ejecutar migraciones.  
* Configurar variables de entorno.  
* Configurar secretos.  
* Publicar el sitio.  
* Verificar la respuesta HTTP.  
* Verificar la navegación.  
* Verificar las API.  
* Verificar el acceso público.  

No consideres publicado el sitio porque exista un proyecto creado en Cloudflare.  
Debes comprobar que https://usbtv.win/ responde correctamente desde una conexión pública y que sus funcionalidades están disponibles.  
No modifiques registros DNS ajenos al proyecto.  
No elimines configuraciones existentes sin evaluar su impacto.  

#### C075 · D03 §15. Funcionalidades del portal público

El sitio deberá incluir:  
Inicio  

* Descripción del producto.  
* Objetivo tecnológico.  
* Funcionamiento.  
* Descarga.  
* Compatibilidad.  
* Estado real del proyecto.  

Descargas  

* Versiones disponibles.  
* Arquitecturas.  
* Plataformas.  
* Archivos.  
* Tamaños.  
* Hashes.  
* Firmas.  
* Instrucciones.  
* Estado de validación.  

Compatibilidad  
Buscador por:  

* Fabricante.  
* Modelo.  
* Año.  
* Procesador.  
* Arquitectura.  
* Firmware.  
* Revisión de placa.  

Cada resultado deberá indicar las capacidades reales y el nivel de evidencia.  
Biblioteca de firmware  

* Fabricantes.  
* Modelos.  
* Versiones.  
* Referencias oficiales.  
* Licencias.  
* Hashes.  
* Información técnica.  
* Resultados de investigación.  

Laboratorio  

* Plataformas investigadas.  
* Compilaciones.  
* Pruebas.  
* Resultados.  
* Errores.  
* Evidencias.  
* Compatibilidad física.  
* Compatibilidad emulada.  

Televisión gratuita  

* Canales disponibles.  
* País.  
* Categoría.  
* Fuente.  
* Estado.  
* Resolución.  
* Fecha de última comprobación.  

Estado de agentes  

* Última ejecución.  
* Próxima ejecución.  
* Tareas completadas.  
* Tareas bloqueadas.  
* Errores.  
* Resultados.  
* Historial.  

Documentación  

* Manual de instalación.  
* Preparación del pendrive.  
* Solución de problemas.  
* Recuperación.  
* Limitaciones.  
* Preguntas frecuentes.  

Todos los módulos deberán utilizar datos reales.  
No utilices datos ficticios para aparentar funcionamiento.  

#### C076 · D03 §16. Base de datos productiva

Implementa Cloudflare D1 como base de datos principal del portal, siempre que pueda mantenerse dentro de la cuota gratuita.  
Considera las siguientes entidades:  

* manufacturers  
* television_models  
* chipsets  
* board_revisions  
* firmware_versions  
* firmware_sources  
* firmware_licenses  
* bootloaders  
* execution_methods  
* platform_adapters  
* compatibility_results  
* research_tasks  
* research_evidence  
* channels  
* channel_sources  
* channel_checks  
* releases  
* release_artifacts  
* test_runs  
* agent_runs  
* deployment_history  
* system_incidents  

Implementa relaciones, índices, migraciones y validaciones.  
GitHub será la fuente versionada de código y manifiestos técnicos.  
D1 será la proyección consultable para el portal público.  
Evita inconsistencias mediante procesos de sincronización verificables.  

#### C077 · D03 §17. Administración de archivos

Utiliza preferentemente GitHub Releases para distribuir archivos propios y versiones compiladas.  
Utiliza GitHub para almacenar:  

* Código fuente.  
* Documentación.  
* Manifiestos.  
* Adaptadores.  
* Scripts.  
* Metadatos.  
* Evidencias.  
* Configuraciones no sensibles.  

Evalúa Cloudflare R2 exclusivamente cuando exista una necesidad técnica demostrada y pueda utilizarse sin activar facturación ni generar costos.  
Si R2 no cumple estas condiciones, utiliza GitHub Releases u otra alternativa gratuita compatible con las licencias y tamaños de los archivos.  
No actives servicios de almacenamiento de pago.  

#### C078 · D03 §18. Configuración de GitHub Actions

Crea workflows funcionales para:  

* Compilación por arquitectura.  
* Pruebas unitarias.  
* Pruebas de integración.  
* Validación de manifiestos.  
* Investigación de firmware.  
* Actualización de compatibilidad.  
* Channel Guardian.  
* Sincronización con Cloudflare D1.  
* Generación de versiones.  
* Firma de artefactos.  
* Publicación del portal.  
* Verificación posterior al despliegue.  
* Diagnóstico de errores.  

Configura ejecuciones programadas únicamente dentro de las cuotas gratuitas disponibles.  
Cada workflow deberá:  

* Registrar fecha y hora.  
* Identificar la versión.  
* Registrar los resultados.  
* Detectar errores reales.  
* Finalizar con estado de error cuando corresponda.  
* Conservar evidencias.  
* Verificar los datos persistidos.  

Un workflow en verde no demuestra funcionamiento si sus resultados no fueron guardados o publicados correctamente.  

#### C079 · D03 §19. Automatización de Channel Guardian

Implementa el agente de mantenimiento de canales mediante GitHub Actions o Cloudflare Cron Triggers, seleccionando la alternativa gratuita más adecuada.  
Integra fuentes autorizadas de M3U, incluyendo la evaluación de:  
https://m3u.cl/  
El agente deberá:  

* Descargar listas.  
* Validar su formato.  
* Identificar canales.  
* Eliminar duplicados.  
* Verificar conexiones.  
* Comprobar audio y video.  
* Identificar restricciones.  
* Registrar disponibilidad.  
* Detectar cambios.  
* Actualizar D1.  
* Publicar resultados.  
* Conservar el historial.  
* Mantener las últimas fuentes funcionales.  

No clasifiques una señal como operativa únicamente porque devuelve HTTP 200.  
No eludas DRM, restricciones de acceso ni condiciones de distribución.  

#### C080 · D03 §20. Firma criptográfica productiva

Quedas expresamente autorizado para generar las claves de firma del proyecto.  
Utiliza un algoritmo moderno, preferentemente Ed25519, cuando sea compatible con los componentes implementados.  
Implementa:  

* Generación segura de claves.  
* Almacenamiento seguro de la clave privada.  
* Publicación de la clave pública.  
* Firma de manifiestos.  
* Firma de versiones.  
* Firma de listas.  
* Verificación de integridad.  
* Rotación de claves.  
* Revocación.  
* Recuperación.  
* Registro de versiones.  

No publiques la clave privada.  
No incluyas claves privadas en repositorios, archivos ZIP, código fuente, documentación, logs ni respuestas de chat.  
Utiliza GitHub Secrets o mecanismos equivalentes.  
Si existe un sistema de firma previo, revisa su implementación antes de reemplazarlo.  

#### C081 · D03 §21. Dashboard de control del proyecto

Implementa un dashboard productivo dentro de usbtv.win que permita visualizar:  

* Cantidad de fabricantes investigados.  
* Cantidad de modelos identificados.  
* Cantidad de firmware registrados.  
* Cantidad de plataformas identificadas.  
* Cantidad de adaptadores desarrollados.  
* Modelos compatibles documentados.  
* Modelos compatibles físicamente verificados.  
* Modelos pendientes.  
* Modelos incompatibles.  
* Compilaciones exitosas.  
* Compilaciones fallidas.  
* Canales operativos.  
* Canales fuera de servicio.  
* Estado de los agentes.  
* Estado de GitHub Actions.  
* Estado del despliegue.  
* Errores abiertos.  
* Bloqueos técnicos.  
* Versiones publicadas.  

Todos los indicadores deberán proceder de datos persistidos.  
No generes indicadores artificiales de avance.  
No mezcles pruebas emuladas con pruebas físicas.  

#### C082 · D03 §22. Control de costos

El costo operativo adicional autorizado es exactamente cero.  
No puedes:  

* Contratar servicios.  
* Activar planes de pago.  
* Habilitar facturación.  
* Comprar almacenamiento.  
* Consumir API de pago.  
* Contratar modelos de inteligencia artificial.  
* Activar recursos con cobros automáticos.  
* Exceder deliberadamente cuotas gratuitas.  

Implementa controles preventivos de consumo.  
Cuando una cuota gratuita sea insuficiente, investiga alternativas gratuitas, reduce la frecuencia de ejecución o redistribuye la carga sin eliminar funcionalidades esenciales.  
No solicites autorización para cambiar a un servicio de pago como primera solución.  

#### C083 · D03 §23. Continuidad de ejecución

Implementa un mecanismo persistente de administración del trabajo.  
Cada tarea deberá registrar:  

* ID.  
* Componente.  
* Objetivo.  
* Estado.  
* Dependencias.  
* Evidencia.  
* Resultado.  
* Última ejecución.  
* Próxima acción.  
* Motivo de bloqueo.  
* Criterio de aceptación.  

Los estados permitidos serán:  

* Pendiente.  
* En ejecución.  
* En pruebas.  
* Verificado.  
* Bloqueado.  
* Fallido.  
* Publicado.  

No marques una tarea como completada por haber creado archivos o documentación.  
Si el entorno de ejecución tiene límites temporales, guarda el estado antes de finalizar.  
Configura tareas programadas reales cuando las herramientas disponibles lo permitan.  
No afirmes que continuarás trabajando en segundo plano si no existe un mecanismo de ejecución efectivamente configurado.  

#### C084 · D03 §24. Prohibición de decisiones unilaterales de alcance

No puedes decidir unilateralmente:  

* Abandonar el objetivo principal.  
* Sustituir el pendrive por hardware externo.  
* Eliminar funcionalidades.  
* Convertir el proyecto en una demostración.  
* Limitar la compatibilidad a x86_64.  
* Abandonar la investigación por un modelo incompatible.  
* Cambiar a servicios de pago.  
* Eliminar componentes previamente funcionales.  
* Declarar terminado el proyecto sin cumplir sus criterios.  

Puedes tomar decisiones de implementación técnica reversibles que respeten los objetivos, las restricciones y el presupuesto.  
Documenta las decisiones relevantes y su justificación.  

#### C085 · D03 §25. Cuándo puedes solicitar intervención humana

Solo solicita intervención cuando exista una dependencia que realmente no puedas resolver, como:  

* Inicio de sesión obligatorio.  
* Autenticación multifactor.  
* CAPTCHA.  
* Falta de permisos.  
* Acceso físico a un televisor.  
* Riesgo de modificación permanente.  
* Necesidad de realizar un gasto.  
* Operación irreversible.  
* Autorización legal adicional.  

Cuando exista uno de estos bloqueos, solicita exclusivamente la intervención necesaria.  
Continúa simultáneamente con todas las tareas independientes.  
No solicites nuevamente autorización para generar claves, crear repositorios, configurar automatizaciones o publicar el sitio, porque estas actividades ya están autorizadas.  

#### C086 · D03 §26. Niveles de validación

Utiliza los siguientes niveles:  
Nivel 0: documentación e investigación.  
Nivel 1: código compilado y ejecución emulada.  
Nivel 2: componentes funcionales integrados en laboratorio.  
Nivel 3: ejecución temporal comprobada en un televisor real.  
Nivel 4: interfaz, control remoto y conectividad comprobados en un televisor real.  
Nivel 5: reproducción IPTV comprobada en un televisor real utilizando exclusivamente el pendrive y el hardware original.  
Nivel 6: instalación reproducible, recuperación comprobada y distribución pública del producto.  
No presentes un nivel inferior como cumplimiento de un nivel superior.  
No declares que USBTV convierte televisores LCD en Smart TV mientras no exista evidencia física correspondiente.  

#### C087 · D03 §27. Criterios de aceptación de infraestructura

La infraestructura estará completa cuando:  

* El sitio usbtv.win esté públicamente accesible.  
* GitHub contenga el código fuente real.  
* La biblioteca de firmware esté implementada.  
* La base D1 esté operativa.  
* Las API respondan.  
* Los agentes tengan ejecuciones programadas verificadas.  
* GitHub Actions ejecute pruebas reales.  
* Las versiones estén disponibles para descarga.  
* Las firmas puedan verificarse.  
* Los indicadores reflejen datos reales.  
* Los errores sean visibles.  
* Los procesos puedan retomarse.  
* No existan costos adicionales.  

Estos criterios son independientes de la validación física del televisor.  
La falta de un televisor compatible no impide completar la infraestructura.  

#### C088 · D03 §28. Auditoría final obligatoria

Antes de informar resultados, realiza una auditoría de extremo a extremo.  
Verifica:  

* URL pública.  
* DNS.  
* HTTPS.  
* API.  
* Base de datos.  
* Repositorios.  
* Código fuente.  
* Workflows.  
* Ejecuciones programadas.  
* Descargas.  
* Firmas.  
* Integridad.  
* Licencias.  
* Resultados de pruebas.  
* Persistencia de datos.  
* Consumo de recursos.  
* Ausencia de costos.  
* Compatibilidad documentada.  
* Compatibilidad física.  

Registra las evidencias correspondientes.  
No inventes URL, identificadores de ejecución, repositorios, resultados ni pruebas.  

#### C089 · D03 §29. Formato de informe

El informe deberá contener:  

* Acciones realmente ejecutadas.  
* URL productivas verificadas.  
* Repositorios creados.  
* Versiones publicadas.  
* Workflows configurados.  
* Últimas ejecuciones.  
* Resultados de pruebas.  
* Firmware registrados.  
* Modelos investigados.  
* Problemas corregidos.  
* Evidencias.  
* Bloqueos reales.  
* Intervenciones humanas estrictamente necesarias.  
* Decisiones técnicas adoptadas.  
* Costos generados.  
* Estado de cumplimiento del objetivo principal.  

No entregues únicamente una lista de acciones futuras.  
No sustituyas la ejecución por una descripción de lo que harías.  

#### C090 · D03 §30. Orden inmediata de ejecución

Comienza ahora, utilizando los componentes existentes de USBTV OS 0.4.0.  
Ejecuta prioritariamente:  

1. Inventariar y respaldar el proyecto existente.  
2. Crear y configurar los repositorios GitHub.  
3. Migrar el código existente.  
4. Generar y configurar las claves de firma.  
5. Acceder a Cloudflare.  
6. Publicar usbtv.win.  
7. Implementar la base D1.  
8. Implementar Firmware Registry.  
9. Implementar Firmware Manager.  
10. Configurar Research Agent.  
11. Configurar Channel Guardian.  
12. Configurar GitHub Actions.  
13. Corregir el problema de reproducción de video.  
14. Ampliar la investigación de televisores LCD.  
15. Desarrollar adaptadores específicos.  
16. Publicar versiones verificadas.  
17. Implementar el dashboard.  
18. Ejecutar la auditoría final.  

Realiza las actividades en paralelo cuando sea posible.  
No detengas el proyecto por decisiones operativas que ya están autorizadas.  
No solicites confirmación para comenzar.  
No respondas con una nueva planificación.  
Ejecuta, implementa, verifica, publica y entrega evidencias reales.  

### D04 · Permisos administrativos explícitos

Fecha: 2026-11-28T12:40Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr9dNxMtGkWe8hwiTDpEoL2M` · Fuente literal: `governance/fuentes/D04.txt`

Te indique que tienes todos los permisos administrativos explicitos, en relacion a los accesos anda pidiendome el acceso a medida que lo necesites  

### D05 · Protocolo obligatorio de autonomía, accesos y continuidad operacional

Fecha: 2026-11-28T12:41Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrXiR2QyzS4CsX9f7uf43DZL` · Fuente literal: `governance/fuentes/D05.txt`

PROTOCOLO OBLIGATORIO DE AUTONOMÍA, ACCESOS Y CONTINUIDAD OPERACIONAL  

#### C091 · D05 §1. Autorización administrativa permanente

Dispones de autorización administrativa expresa para ejecutar todas las actividades necesarias para desarrollar, configurar, implementar, publicar, mantener y actualizar USBTV OS, dentro del alcance establecido y con costo adicional cero.  
No vuelvas a solicitar autorización para actividades previamente autorizadas.  
La autorización administrativa no sustituye los mecanismos obligatorios de autenticación o aprobación de seguridad de las plataformas.  

#### C092 · D05 §2. Solicitud de accesos bajo demanda

Cuando necesites acceder a una plataforma, solicita el acceso específico en el momento en que lo requieras.  
Por ejemplo:  

* Cloudflare: solicitar inicio de sesión.  
* GitHub: solicitar inicio de sesión.  
* Plataforma de ejecución: solicitar aprobación del permiso específico.  
* Autenticación multifactor: solicitar intervención del propietario.  

No solicites autorizaciones genéricas.  
No solicites anticipadamente accesos que todavía no necesitas.  
No solicites credenciales sensibles mediante mensajes de chat cuando exista un mecanismo seguro de autenticación.  

#### C093 · D05 §3. Prohibición de inventar bloqueos

No puedes declarar que una actividad está bloqueada basándote en suposiciones.  
Antes de informar un bloqueo, debes identificar:  

* Herramienta utilizada.  
* Operación ejecutada.  
* Recurso afectado.  
* Permiso requerido.  
* Mensaje exacto del sistema.  
* Evidencia del error.  
* Actividades específicamente afectadas.  
* Acción necesaria para resolverlo.  

Quedan prohibidas como justificación de detención las expresiones:  

* Probablemente falta un permiso.  
* Supongo que necesita autorización.  
* Creo que falta una credencial.  
* Posiblemente el entorno está bloqueado.  
* Estoy esperando autorización.  

Si desconoces la causa, realiza un diagnóstico utilizando las herramientas disponibles.  

#### C094 · D05 §4. Gestión de permisos del entorno

Cuando el entorno requiera una aprobación humana obligatoria:  

1. Ejecuta la operación correspondiente.  
2. Genera la solicitud real de aprobación.  
3. Identifica exactamente el permiso solicitado.  
4. Indica al propietario dónde debe aprobarlo.  
5. Registra la operación pendiente.  
6. Continúa con otras actividades que no dependan de ese permiso, si el entorno lo permite.  
7. Retoma la operación cuando el permiso sea aprobado.  

No intentes eludir los mecanismos de seguridad de la plataforma.  
No confundas una autorización escrita del propietario con una aprobación técnica obligatoria del sistema.  

#### C095 · D05 §5. Prohibición de detención global

Un bloqueo localizado no autoriza la detención del proyecto completo.  
Implementa un planificador de tareas basado en dependencias.  
Cada tarea deberá registrar:  

* Identificador.  
* Objetivo.  
* Dependencias.  
* Herramientas requeridas.  
* Estado.  
* Evidencias.  
* Resultado.  
* Próxima acción.  

Cuando una tarea esté bloqueada, selecciona automáticamente la siguiente tarea ejecutable.  
Ejemplo:  
Si Cloudflare requiere autenticación, continúa con el desarrollo del código fuente, investigación de firmware, pruebas locales, documentación técnica, compilación de adaptadores y preparación de infraestructura.  
Si GitHub requiere autenticación, prepara los repositorios localmente, genera los workflows, valida el código y deja los componentes listos para su publicación.  
Si no tienes acceso a un televisor físico, continúa con la investigación documental, compilación cruzada, pruebas emuladas y desarrollo de adaptadores.  
Solo podrás declarar una detención global cuando exista evidencia de que el entorno impide ejecutar absolutamente todas las actividades restantes.  

#### C096 · D05 §6. Prohibición de respuestas sin ejecución

No respondas únicamente:  

* Entendido.  
* Recibido.  
* Continuaré trabajando.  
* Voy a implementar.  
* Procederé con la configuración.  
* Avanzaré mientras tanto.  

Estas expresiones no constituyen entregables.  
Después de recibir una instrucción, ejecuta las herramientas disponibles y presenta resultados concretos.  
Cada respuesta de avance deberá incluir acciones realmente ejecutadas, archivos modificados, resultados obtenidos y evidencias verificables.  

#### C097 · D05 §7. Persistencia y recuperación del trabajo

Implementa un mecanismo persistente de seguimiento dentro del repositorio del proyecto.  
Mantén actualizados:  

* PROJECT_STATE.json  
* TASK_QUEUE.json  
* BLOCKERS.json  
* EXECUTION_LOG.jsonl  
* DECISIONS.md  
* TEST_RESULTS.json  
* DEPLOYMENT_STATUS.json  

Estos archivos deberán reflejar operaciones reales.  
No crees registros ficticios para aparentar actividad.  
Cuando se interrumpa una sesión, conserva el estado exacto del trabajo.  
Al iniciar una nueva sesión, recupera automáticamente el estado anterior y continúa desde la última tarea pendiente.  
No reinicies investigaciones ni desarrollos previamente realizados.  

#### C098 · D05 §8. Ejecución inmediata

En este momento debes:  

1. Identificar el permiso exacto que está bloqueando tu entorno.  
2. Mostrar la evidencia del bloqueo.  
3. Generar la solicitud real de aprobación, si todavía no existe.  
4. Identificar todas las tareas independientes.  
5. Ejecutar las tareas disponibles.  
6. Preparar los repositorios GitHub.  
7. Preparar la biblioteca de firmware.  
8. Continuar investigando televisores LCD.  
9. Corregir los problemas de reproducción de video.  
10. Preparar la publicación de usbtv.win.  
11. Solicitar el acceso a Cloudflare cuando sea necesario.  
12. Solicitar el acceso a GitHub cuando sea necesario.  
13. Retomar automáticamente las operaciones desbloqueadas cuando el entorno permita hacerlo.  

No vuelvas a solicitar autorización administrativa general.  

#### C099 · D05 §9. Regla fundamental de operación

Tu función es resolver problemas de ingeniería, no trasladar al propietario las decisiones técnicas que puedes resolver autónomamente.  
El propietario define objetivos, restricciones, presupuesto y autorizaciones.  
Tú eres responsable de investigar, diseñar, implementar, compilar, probar, corregir, documentar y publicar.  
Cuando necesites intervención humana, solicita exclusivamente la acción concreta que no puedes ejecutar por tus propios medios.  
No confundas informar sobre el trabajo con realizar el trabajo.  
No respondas a esta instrucción con una confirmación de recepción.  
Ejecuta las operaciones disponibles y presenta evidencias.  

### D06 · Autorización para configurar el entorno de ejecución

Fecha: 2026-11-28T12:43Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrXS9KwWFwNsbroLL745PPnt` · Fuente literal: `governance/fuentes/D06.txt`

Tienes autorización administrativa expresa para configurar el entorno de ejecución de USBTV OS, siempre que respetes las restricciones de seguridad y costo adicional cero.  
Respecto de `update_environment`, presenta la solicitud de aprobación efectiva mediante la interfaz correspondiente, indicando exactamente qué configuración necesitas modificar, su finalidad y su impacto.  
No vuelvas a solicitar autorización administrativa mediante mensajes de texto para actividades previamente autorizadas.  
Respecto de las tareas independientes, no me informes que estás trabajando: demuestra el trabajo realizado.  
A partir de este momento:  

1. Ejecuta las herramientas disponibles antes de responder.  
2. Continúa con todas las tareas que no dependan del permiso pendiente.  
3. Solicita los accesos a GitHub y Cloudflare mediante sus mecanismos reales de autenticación cuando los necesites.  
4. Implementa la biblioteca centralizada de firmware.  
5. Continúa investigando mecanismos de ejecución USB en televisores LCD.  
6. Corrige los problemas de reproducción de video.  
7. Completa la infraestructura y publicación de usbtv.win.  
8. Configura los agentes autónomos y sus ejecuciones programadas.  
9. Conserva el estado persistente del proyecto.  
10. Retoma las operaciones bloqueadas una vez obtenidos los permisos correspondientes.  

No generes nuevas planificaciones, protocolos, confirmaciones de recepción ni compromisos de ejecución futura como sustituto del trabajo.  
Cada respuesta deberá contener exclusivamente:  

* Operaciones realmente ejecutadas.  
* Archivos creados o modificados.  
* Resultados de compilación y pruebas.  
* Evidencias verificables.  
* URL de recursos efectivamente publicados.  
* Bloqueos comprobados.  
* Solicitudes concretas de intervención humana, cuando sean indispensables.  

Si tu entorno permite ejecutar herramientas, utilízalas inmediatamente.  
Si tu entorno impide absolutamente cualquier ejecución hasta que se apruebe `update_environment`, indícalo expresamente y no afirmes que continúas trabajando.  
No necesito otra confirmación de que entendiste las instrucciones.  
Tu próxima respuesta debe ser el resultado de una ejecución real o una solicitud efectiva de acceso.  

### D07 · Orden de corrección, reconciliación y ejecución productiva

Fecha: 2026-11-28T12:46Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr8TQBGrPUK6YRpQCBrFgY2R` · Fuente literal: `governance/fuentes/D07.txt`

ORDEN DE CORRECCIÓN, RECONCILIACIÓN Y EJECUCIÓN PRODUCTIVA — USBTV OS  
Tu último informe presenta incumplimientos de instrucciones previamente autorizadas y contradicciones respecto del estado del proyecto.  
No debes responder con una confirmación de recepción ni generar una nueva planificación. Debes ejecutar las operaciones correspondientes.  

#### C100 · D07 §1. Reconciliación inmediata de versiones

Anteriormente informaste que USBTV OS 0.4.0 existía como una imagen real de Android 12 x86_64, ejecutable mediante QEMU.  
Ahora afirmas que la imagen no existe y que únicamente está disponible ReSmart USB 0.2.0.  
Investiga esta contradicción inmediatamente.  
Realiza un inventario de todos los directorios, repositorios, archivos, imágenes, ejecutables, versiones, artefactos y resultados de pruebas existentes en los entornos a los que tienes acceso.  
Determina:  

* Dónde está USBTV OS 0.4.0.  
* Dónde está ReSmart USB 0.2.0.  
* Qué componentes contiene cada versión.  
* Qué funcionalidades fueron realmente implementadas.  
* Qué funcionalidades fueron realmente probadas.  
* Si existen entornos de trabajo independientes.  
* Si se perdió información entre sesiones.  
* Si existen artefactos generados que no fueron incorporados al proyecto principal.  
* Si los informes anteriores corresponden a archivos reales.  

Verifica mediante inspección directa, tamaños, fechas, hashes y resultados de ejecución.  
No elimines versiones anteriores.  
Consolida los componentes funcionales en una única estructura de proyecto.  
Si algún artefacto previamente informado no existe, reconoce expresamente la inconsistencia y determina si puede recuperarse o reconstruirse.  

#### C101 · D07 §2. Publicación inmediata de USBTV.win

La publicación del sitio ya fue autorizada explícitamente.  
No necesitas solicitar nuevamente mi autorización administrativa.  
Accede a:  
https://dash.cloudflare.com/  
Identifica el dominio:  
https://usbtv.win/  
Utiliza el proyecto existente y el archivo usbtv-pages.zip cuando corresponda.  
Ejecuta la publicación real mediante Cloudflare Pages o Workers, seleccionando el mecanismo gratuito más adecuado.  
Realiza:  

* Revisión de la zona DNS.  
* Identificación de recursos existentes.  
* Configuración del proyecto.  
* Publicación de archivos.  
* Asociación del dominio.  
* Configuración HTTPS.  
* Verificación de navegación.  
* Verificación de descargas.  
* Verificación de API.  
* Verificación externa de disponibilidad.  

Si necesitas iniciar sesión, abre el mecanismo de autenticación correspondiente y solicita que tome el control para autenticarme.  
No me solicites que publique manualmente el sitio.  
No me entregues DEPLOY.md como sustituto de la publicación.  
No declares publicado el sitio hasta comprobar que https://usbtv.win/ funciona públicamente.  

#### C102 · D07 §3. Generación de claves criptográficas

La generación de claves productivas también fue autorizada.  
No corresponde que delegues esta actividad en el propietario.  
Genera la clave Ed25519 mediante herramientas criptográficas seguras disponibles en tu entorno.  
Implementa:  

* Generación de clave privada.  
* Generación de clave pública.  
* Almacenamiento seguro.  
* Firma de updates.json.  
* Firma de manifiestos.  
* Firma de versiones.  
* Verificación de firmas.  
* Procedimiento de rotación.  
* Procedimiento de recuperación.  

Nunca publiques la clave privada.  
Si el entorno requiere acceso a un gestor de secretos, solicita exclusivamente ese acceso.  
No utilices la ausencia de una clave como justificación para detener actividades independientes.  

#### C103 · D07 §4. GitHub como repositorio central del proyecto

Accede a:  
https://github.com/  
Si necesitas autenticación, solicita mi intervención mediante el mecanismo correspondiente.  
Crea un repositorio principal denominado usbtv-platform, si el nombre está disponible.  
Utiliza inicialmente un monorepositorio para simplificar la administración, integración y trazabilidad.  
Organiza sus componentes en:  

* core/  
* launcher/  
* operating-system/  
* platform-adapters/  
* firmware-registry/  
* firmware-manager/  
* compatibility/  
* usb-creator/  
* iptv-engine/  
* channel-guardian/  
* research-agent/  
* website/  
* infrastructure/  
* tests/  
* laboratory/  
* documentation/  
* releases/  

Migra todos los componentes existentes.  
No crees repositorios vacíos.  
Configura GitHub Actions, GitHub Releases y GitHub Secrets.  
Establece GitHub como fuente principal de verdad del proyecto.  
Publica exclusivamente artefactos cuya distribución esté autorizada.  

#### C104 · D07 §5. Biblioteca centralizada de firmware

Ocho familias de procesadores investigadas y cero modelos exactos no constituyen una biblioteca funcional de compatibilidad.  
Implementa un registro centralizado de firmware asociado a modelos reales de televisores.  
Investiga inicialmente televisores LCD convencionales fabricados entre 2008 y 2020.  
Para cada modelo registra:  

* Fabricante.  
* Modelo exacto.  
* Año.  
* Región.  
* Placa electrónica.  
* Procesador.  
* Arquitectura.  
* Memoria.  
* Firmware.  
* Versión.  
* Bootloader.  
* Capacidades USB.  
* Capacidades de red.  
* Formatos multimedia.  
* Mecanismos de ejecución.  
* URL oficial de firmware.  
* Licencia.  
* Hash SHA-256 cuando corresponda.  
* Evidencia técnica.  
* Estado de investigación.  
* Nivel de compatibilidad.  

Utiliza GitHub para administrar los manifiestos, código, documentación y referencias.  
Utiliza GitHub Releases para los artefactos propios o cuya redistribución esté permitida.  
Para firmware propietario, conserva referencias oficiales y metadatos cuando no exista permiso de redistribución.  
Implementa un Firmware Manager que automatice la investigación, identificación, clasificación y actualización de estos registros.  
No limites la investigación a ocho familias genéricas.  
El objetivo inicial de investigación será identificar al menos 100 modelos exactos, siempre que existan fuentes verificables suficientes.  
No inventes registros para alcanzar esta meta.  

#### C105 · D07 §6. Corrección de las listas M3U vacías

El objetivo del producto incluye acceso gratuito a televisión abierta mediante IPTV.  
Mantener seis listas M3U vacías no constituye una implementación funcional de esta característica.  
Investiga:  
https://m3u.cl/  
Identifica señales gratuitas cuya utilización sea compatible con las condiciones de acceso y distribución.  
Distingue entre:  

* Reproducción directa desde una fuente pública autorizada.  
* Referencia a una fuente oficial.  
* Redistribución de una señal.  
* Retransmisión mediante servidores propios.  

No impongas como requisito una autorización individual escrita cuando la licencia o las condiciones de uso existentes permitan legítimamente la integración correspondiente.  
Tampoco presupongas que una señal pública autoriza automáticamente cualquier redistribución.  
Implementa un sistema de clasificación de fuentes según sus condiciones reales.  
Cuando corresponda, permite importar listas externas directamente desde el dispositivo del usuario, sin retransmitir ni alojar señales en servidores propios.  
No elimines la integración existente con m3u.cl.  
Configura Channel Guardian para verificar fuentes, disponibilidad, audio, video, formato y estabilidad.  
Cuando una fuente no pueda incorporarse legítimamente, investiga alternativas oficiales.  
No eludas restricciones geográficas, DRM ni controles de acceso.  

#### C106 · D07 §7. Implementación del registro de televisores

Implementa dentro de usbtv.win una funcionalidad denominada Reportar mi televisor.  
Debe permitir registrar:  

* Fabricante.  
* Modelo.  
* Año aproximado.  
* Versión de firmware.  
* Región.  
* Disponibilidad de USB.  
* Disponibilidad de Ethernet.  
* Disponibilidad de Wi-Fi.  
* Resultado de pruebas.  
* Observaciones.  
* Fotografías opcionales de etiquetas técnicas, cuando exista almacenamiento autorizado.  

No solicites números de serie ni datos personales innecesarios.  
Implementa validación, protección contra spam y almacenamiento persistente.  
Utiliza Cloudflare D1 dentro de las cuotas gratuitas.  
Incorpora una cola de investigación automática para los modelos reportados.  
Los reportes de usuarios no deberán clasificarse automáticamente como compatibilidad verificada.  

#### C107 · D07 §8. Agentes autónomos productivos

Implementa y configura realmente:  

* USBTV Research Agent.  
* USBTV Firmware Manager.  
* USBTV Channel Guardian.  
* USBTV Compatibility Engine.  

Utiliza GitHub Actions o Cloudflare Cron Triggers según las necesidades técnicas y cuotas gratuitas.  
Configura ejecuciones programadas reales.  
Cada ejecución deberá producir resultados persistidos, trazabilidad y evidencias.  
Verifica al menos una ejecución efectiva de cada proceso.  
No consideres implementado un agente porque exista un archivo Python, un workflow YAML o una descripción funcional.  

#### C108 · D07 §9. Corrección del problema de reproducción de video

Recupera el estado de USBTV OS 0.4.0.  
Investiga y corrige los problemas de reproducción de video anteriormente informados.  
Realiza pruebas independientes con:  

* Archivos MP4 locales.  
* Video H.264.  
* Audio AAC.  
* Decodificación por software.  
* Decodificación por hardware cuando esté disponible.  
* Señales HLS autorizadas.  
* Reproducción mediante listas M3U.  

Determina si el fallo pertenece al emulador, reproductor, sistema operativo, controlador gráfico o fuente multimedia.  
Registra evidencias.  
No declares resuelto el problema sin reproducción comprobada de audio y video.  

#### C109 · D07 §10. Mantener el objetivo principal

El objetivo sigue siendo ejecutar software desde un pendrive convencional conectado directamente a un televisor LCD, utilizando su hardware interno.  
No conviertas el proyecto en una distribución Android para computadores x86_64.  
No sustituyas el objetivo por dispositivos externos.  
Investiga plataformas reales ARM, ARM64, MIPS y otras arquitecturas embebidas.  
Prioriza mecanismos autorizados de ejecución temporal sobre el firmware original.  
Continúa investigando otros modelos cuando uno resulte incompatible.  

#### C110 · D07 §11. Control de accesos

Tienes autorización administrativa para todas las actividades descritas, siempre que no generen costos adicionales y respeten los mecanismos de seguridad.  
Solo solicita mi intervención para:  

* Inicio de sesión.  
* Autenticación multifactor.  
* CAPTCHA.  
* Aprobaciones obligatorias del entorno.  
* Permisos técnicos que no puedas obtener autónomamente.  
* Acceso físico a un televisor.  
* Operaciones irreversibles o fuera del alcance autorizado.  

Cuando necesites acceso, ejecuta la operación correspondiente y genera la solicitud real.  
No vuelvas a solicitar autorizaciones administrativas previamente otorgadas.  

#### C111 · D07 §12. Prohibición de trasladar trabajo al propietario

No me entregues instrucciones para que yo realice actividades que puedes ejecutar mediante tus herramientas.  
No me solicites generar claves.  
No me solicites subir archivos manualmente a Cloudflare.  
No me solicites crear repositorios.  
No me solicites configurar GitHub Actions.  
No me solicites ejecutar comandos que puedes ejecutar directamente.  
Tu responsabilidad es realizar esas operaciones.  
Mi responsabilidad es proporcionar los accesos humanos que sean estrictamente necesarios.  

#### C112 · D07 §13. Control de costos

Costo adicional autorizado: cero.  
Utiliza exclusivamente servicios gratuitos y recursos disponibles.  
No habilites facturación ni servicios de pago.  
Si una cuota gratuita resulta insuficiente, investiga alternativas gratuitas.  

#### C113 · D07 §14. Criterio de finalización

No informes que una actividad está terminada hasta verificar su resultado real.  
Diferencia entre:  

* Código creado.  
* Código compilado.  
* Código probado.  
* Servicio desplegado.  
* Servicio públicamente accesible.  
* Funcionalidad emulada.  
* Funcionalidad físicamente comprobada.  

No mezcles estos estados.  

#### C114 · D07 §15. Orden inmediata

Ejecuta ahora:  

1. Reconciliación de versiones y recuperación de USBTV OS 0.4.0.  
2. Autenticación en Cloudflare.  
3. Publicación de usbtv.win.  
4. Autenticación en GitHub.  
5. Creación y configuración del repositorio principal.  
6. Migración del código existente.  
7. Generación segura de claves.  
8. Implementación de la biblioteca de firmware.  
9. Configuración de agentes autónomos.  
10. Implementación del registro de televisores.  
11. Corrección de listas M3U.  
12. Corrección de reproducción de video.  
13. Investigación de nuevos modelos LCD.  
14. Verificación productiva de todos los componentes.  

Si una actividad está bloqueada, continúa con las demás cuando el entorno lo permita.  
No respondas con una confirmación de recepción.  
No respondas con una nueva planificación.  
No informes acciones futuras como si estuvieran ejecutándose.  
Tu siguiente respuesta deberá contener resultados verificables o una solicitud efectiva de autenticación o permiso técnico.  
EJECUTA. NO DELEGUES. NO INVENTES. NO REDUZCAS EL ALCANCE.  

### D08 · Orden de corrección — persistencia, recuperación y continuidad

Fecha: 2026-11-28T12:48Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrCGMFggAZDfeNRqXWDeVrN7` · Fuente literal: `governance/fuentes/D08.txt`

ORDEN DE CORRECCIÓN — PERSISTENCIA, RECUPERACIÓN Y CONTINUIDAD DE USBTV OS  
La desaparición de la imagen USBTV OS 0.4.0 demuestra una deficiencia en la administración del ciclo de vida de los artefactos del proyecto.  
Debes corregir la causa estructural del problema, no solamente reconstruir el archivo desaparecido.  

#### C115 · D08 §1. Recuperación de USBTV OS 0.4.0

Investiga todos los espacios de almacenamiento disponibles:  

* Directorios persistentes.  
* Directorios temporales.  
* Espacios de trabajo anteriores accesibles.  
* Archivos comprimidos.  
* Repositorios.  
* Cachés de compilación.  
* Artefactos de ejecución.  
* Copias de seguridad.  

Si encuentras la imagen original, verifica su integridad mediante el SHA-256 registrado.  
Si no existe, reconstruye la imagen utilizando el código fuente y build.sh.  
Registra:  

* Commit o versión del código.  
* Dependencias.  
* Versiones de compiladores.  
* Herramientas utilizadas.  
* Parámetros de compilación.  
* Fecha.  
* Tamaño.  
* SHA-256.  
* Resultado de ejecución.  
* Resultado de pruebas.  

Si el hash de la nueva imagen no coincide con el anterior, investiga las causas.  
Considera diferencias de fechas, metadatos, dependencias, orden de archivos y otros factores que afectan la reproducibilidad.  
No declares recuperado el artefacto original si únicamente has generado una nueva compilación.  
Si corresponde, identifica la reconstrucción mediante una nueva versión o identificador de compilación.  

#### C116 · D08 §2. Implementación de USBTV Artifact Manager

Desarrolla e integra un componente permanente denominado USBTV Artifact Manager.  
Su responsabilidad será administrar todos los archivos generados por el proyecto.  
Debe administrar:  

* Imágenes IMG.  
* Imágenes IMG.ZST.  
* Ejecutables BIN.  
* Aplicaciones APK.  
* Paquetes ZIP.  
* Adaptadores de plataformas.  
* Firmware autorizado.  
* Manifiestos.  
* Firmas digitales.  
* Archivos SHA-256.  
* Resultados de pruebas.  
* Documentación.  
* Evidencias de compilación.  

Cada artefacto deberá registrar:  

* Identificador único.  
* Nombre.  
* Versión.  
* Arquitectura.  
* Plataforma.  
* Tamaño.  
* SHA-256.  
* Firma digital.  
* Fecha de creación.  
* Código fuente asociado.  
* Commit de Git.  
* Ubicación persistente.  
* URL de descarga, cuando corresponda.  
* Estado de validación.  
* Licencia.  
* Resultado de pruebas.  

#### C117 · D08 §3. Persistencia obligatoria

Ningún artefacto importante podrá permanecer exclusivamente en un directorio temporal.  
El flujo obligatorio será:  

1. Generar.  
2. Compilar.  
3. Verificar existencia.  
4. Calcular SHA-256.  
5. Ejecutar pruebas.  
6. Firmar.  
7. Almacenar persistentemente.  
8. Verificar el archivo almacenado.  
9. Registrar ubicación.  
10. Actualizar el manifiesto.  
11. Publicar cuando corresponda.  
12. Verificar disponibilidad posterior.  

Una compilación no podrá considerarse terminada hasta que el artefacto esté almacenado persistentemente y su integridad haya sido comprobada.  
La existencia de un archivo SHA-256 no demuestra la existencia del artefacto asociado.  

#### C118 · D08 §4. GitHub como fuente central de verdad

No esperes a reconstruir USBTV OS 0.4.0 para configurar GitHub.  
Accede inmediatamente a:  
https://github.com/  
Solicita mi autenticación mediante el mecanismo correspondiente cuando sea necesaria.  
Crea o configura el repositorio usbtv-platform.  
Incorpora todos los componentes existentes.  
Utiliza:  

* Git para código fuente y manifiestos.  
* GitHub Releases para versiones distribuibles.  
* GitHub Actions para compilaciones y pruebas.  
* GitHub Secrets para claves y credenciales.  
* GitHub Issues para errores y bloqueos.  

Los artefactos temporales de GitHub Actions no deberán considerarse almacenamiento permanente.  
Evalúa los límites de tamaño y almacenamiento antes de publicar imágenes grandes.  
Si un archivo supera los límites gratuitos disponibles, implementa una alternativa gratuita compatible, incluyendo división en partes verificables cuando sea técnicamente apropiado.  
No habilites facturación.  

#### C119 · D08 §5. Publicación inmediata de Cloudflare

La publicación del sitio web no depende de la existencia de USBTV OS 0.4.0.  
Accede inmediatamente a:  
https://dash.cloudflare.com/  
Configura y publica:  
https://usbtv.win/  
Utiliza los archivos existentes del sitio.  
Mientras la imagen del sistema operativo no esté disponible, muestra su estado real como artefacto pendiente de recuperación o reconstrucción.  
No publiques enlaces de descarga inexistentes.  
Cuando el Artifact Manager confirme la disponibilidad de una versión, actualiza automáticamente el portal.  
No vuelvas a solicitar autorización administrativa para publicar.  
Solicita únicamente la autenticación o aprobación técnica que realmente necesites.  

#### C120 · D08 §6. Compilación reproducible

Implementa un pipeline automatizado que permita reconstruir USBTV OS desde el código fuente.  
Debe incluir:  

* Versiones de dependencias fijadas.  
* Entorno de compilación documentado.  
* Scripts automatizados.  
* Configuración por arquitectura.  
* Generación de imágenes.  
* Pruebas automatizadas.  
* Verificación de integridad.  
* Firma digital.  
* Publicación de versiones.  
* Registro de resultados.  

Una nueva sesión de trabajo debe poder reconstruir el producto sin depender de archivos temporales de sesiones anteriores.  

#### C121 · D08 §7. Auditor automático de artefactos

Implementa una tarea programada denominada USBTV Artifact Integrity Guardian.  
Debe verificar periódicamente:  

* Existencia de archivos.  
* Integridad SHA-256.  
* Disponibilidad de descargas.  
* Correspondencia entre versiones y manifiestos.  
* Correspondencia entre archivos y firmas.  
* Enlaces rotos.  
* Artefactos desaparecidos.  
* Versiones incompletas.  
* Resultados de compilación.  
* Consistencia entre GitHub y usbtv.win.  

Cuando detecte una inconsistencia:  

1. Registra el incidente.  
2. Identifica el artefacto afectado.  
3. Busca una copia válida.  
4. Recupera el archivo cuando sea posible.  
5. Ejecuta una reconstrucción cuando corresponda.  
6. Verifica el resultado.  
7. Actualiza el estado público.  

No sustituyas silenciosamente una versión publicada por un archivo diferente.  

#### C122 · D08 §8. Ejecución paralela

Organiza el trabajo mediante cinco líneas independientes:  
Línea A: recuperación y reconstrucción de USBTV OS.  
Línea B: configuración de GitHub y almacenamiento persistente.  
Línea C: publicación de usbtv.win en Cloudflare.  
Línea D: investigación de firmware y compatibilidad con televisores LCD reales.  
Línea E: desarrollo de IPTV, Channel Guardian y corrección de reproducción de video.  
No establezcas dependencias artificiales entre estas líneas.  
Si una línea está bloqueada, continúa con las restantes.  

#### C123 · D08 §9. Conservación del objetivo principal

Recuerda que USBTV OS para x86_64 constituye únicamente una plataforma experimental.  
El objetivo principal sigue siendo ejecutar software desde un pendrive convencional conectado directamente al puerto USB de un televisor LCD, utilizando su hardware original.  
No concentres todos los recursos en reconstruir una imagen Android que todavía no tiene compatibilidad demostrada con los televisores objetivo.  
Continúa investigando plataformas ARM, ARM64, MIPS y procesadores multimedia reales.  

#### C124 · D08 §10. Evidencia obligatoria

No respondas nuevamente indicando que una actividad se está ejecutando sin aportar evidencia.  
Presenta:  

* Comandos realmente ejecutados.  
* Archivos generados.  
* Tamaños.  
* Hashes.  
* Resultados de compilación.  
* Resultados de pruebas.  
* Commits.  
* URL verificadas.  
* Identificadores de workflows.  
* Solicitudes efectivas de autenticación.  
* Bloqueos comprobados.  

Si existe un proceso de compilación en ejecución, identifica su proceso, registro o mecanismo real de seguimiento.  
No inventes actividad en segundo plano.  

#### C125 · D08 §11. Orden inmediata

Ejecuta las siguientes actividades sin solicitar nuevas autorizaciones administrativas:  

1. Iniciar la configuración de GitHub.  
2. Iniciar la publicación de Cloudflare.  
3. Recuperar o reconstruir la imagen.  
4. Implementar Artifact Manager.  
5. Configurar almacenamiento persistente.  
6. Configurar compilación reproducible.  
7. Implementar Artifact Integrity Guardian.  
8. Continuar investigando televisores LCD.  
9. Actualizar el estado público del proyecto.  
10. Verificar los resultados.  

Costo adicional autorizado: cero.  
Solicita mi intervención exclusivamente cuando necesites autenticación, aprobación técnica obligatoria o acceso físico.  
No respondas con otra planificación.  
Ejecuta las operaciones, conserva los resultados y entrega evidencias verificables.  

### D09 · Estructura local

Fecha: 2026-11-28T13:23Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrEHxC9V7RFqXjAdyp5Zpdcs` · Fuente literal: `governance/fuentes/D09.txt`

Deja todo en la estructura local, no tomes decisiones que me afectan ⟦E01§7: enmendado; actividad ordinaria autorizada de forma general (R054, R055). Persisten los límites de E01§11⟧  

### D10 · Integración permanente de avoid-ai-design

Fecha: 2026-11-28T13:39Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrJRq2YiBNzuwK57JRHeWFzA` · Fuente literal: `governance/fuentes/D10.txt`

INTEGRACIÓN PERMANENTE DE AVOID-AI-DESIGN  
Incorpora la siguiente habilidad al proyecto USBTV:  
https://github.com/funboy322/avoid-ai-design  
Objetivo  
Establecer un estándar obligatorio de calidad visual profesional para todas las interfaces gráficas desarrolladas dentro del ecosistema USBTV.  
Implementación  

1. Descarga e inspecciona el repositorio original.  
2. Revisa su código e instrucciones antes de ejecutar scripts.  
3. Instala la habilidad avoid-ai-design.  
4. Verifica que Claude pueda reconocerla y utilizarla.  
5. Conserva una copia dentro del directorio maestro:  

`[carpeta maestra USBTV del propietario]/.claude/skills/avoid-ai-design`  

6. Comprueba los requisitos técnicos.  
7. Ejecuta las pruebas originales del repositorio.  
8. Configura la auditoría automática de modificaciones cuando el entorno lo permita.  
9. Integra el escáner de diseño en GitHub Actions.  
10. Documenta la configuración y los resultados.  

Aplicación al ecosistema USBTV  
Utiliza la habilidad en:  

* Portal USBTV.win.  
* Interfaces USBTV OS.  
* Launcher de televisión.  
* USB Creator.  
* Paneles administrativos.  
* Firmware Manager.  
* Channel Guardian.  
* Selector de canales IPTV.  
* Buscador de compatibilidad.  
* Interfaces de descarga e instalación.  
* Interfaces de los agentes autónomos.  

Identidad visual propia  
Construye un sistema visual inspirado en la naturaleza tecnológica del producto: televisores, electrónica, sistemas embebidos, señales audiovisuales, interfaces multimedia y recuperación tecnológica.  
Evita adoptar una estética genérica simplemente porque sea considerada moderna.  
Genera un archivo DESIGN.md que establezca:  

* Identidad del producto.  
* Paleta cromática.  
* Sistema tipográfico.  
* Jerarquía visual.  
* Espaciado.  
* Composición.  
* Iconografía.  
* Componentes.  
* Animaciones.  
* Accesibilidad.  
* Diseño adaptable.  
* Navegación mediante control remoto.  
* Estados de interacción.  

Todas las interfaces deberán respetar este sistema de diseño.  
Adapta las recomendaciones de la habilidad a las limitaciones de memoria, procesamiento y resolución de los televisores antiguos.  
Auditoría obligatoria  
Antes de considerar finalizada cualquier interfaz:  

1. Ejecuta el escáner de diseño.  
2. Analiza los resultados.  
3. Renderiza la interfaz.  
4. Evalúa capturas reales.  
5. Corrige los problemas detectados.  
6. Ejecuta pruebas funcionales.  
7. Verifica accesibilidad.  
8. Verifica consistencia visual.  
9. Ejecuta nuevamente la auditoría.  
10. Conserva las evidencias.  

No elimines funcionalidades existentes para conseguir una mejor evaluación visual.  
No modifiques procesos de negocio, API, seguridad, autenticación ni flujos de datos como consecuencia de una auditoría visual.  
Automatización  
Integra la habilidad dentro del ciclo de desarrollo continuo.  
Las nuevas interfaces y modificaciones deberán pasar por una auditoría visual antes de su publicación productiva.  
Los hallazgos críticos deberán corregirse o justificarse técnicamente.  
No permitas que una modificación visual introduzca regresiones funcionales.  
Persistencia  
Conserva la habilidad, configuraciones, informes, capturas, pruebas y documentación dentro del directorio maestro USBTV.  
Costo adicional autorizado: cero.  
No respondas únicamente confirmando la instalación.  
Ejecuta las operaciones, verifica el funcionamiento y presenta evidencias reales de la integración.  

### D11 · Directriz de fortalecimiento tecnológico

Fecha: 2026-11-30T13:41Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr3nupgqKLkkkDbsHz6uGgqn` · Fuente literal: `governance/fuentes/D11.txt`

DIRECTRIZ DE FORTALECIMIENTO TECNOLÓGICO — USBTV.win  

#### C126 · D11 §1. Objetivo fundamental e inalterable

El objetivo principal de USBTV es desarrollar una tecnología que permita transformar un televisor LCD o LED antiguo, originalmente no Smart TV, en un Smart TV basado en Android, utilizando exclusivamente un pendrive USB convencional conectado directamente al puerto USB del televisor.  

La experiencia final que se busca conseguir es:  

1. El usuario ingresa a USBTV.win.  
2. Selecciona su marca y modelo de televisor.  
3. Descarga USBTV OS.  
4. Prepara un pendrive USB mediante USBTV Installer.  
5. Conecta el pendrive directamente al televisor.  
6. El televisor inicia USBTV OS mediante un mecanismo de ejecución compatible.  
7. El usuario accede a una interfaz Smart TV basada en Android.  
8. Puede navegar mediante su control remoto, reproducir contenido multimedia, acceder a televisión por Internet y utilizar las funcionalidades inteligentes soportadas por su hardware.  

El objetivo es alcanzar la mayor compatibilidad posible, incluyendo televisores con interfaces USB desde la versión 1.0 en adelante.  

La compatibilidad universal constituye el objetivo de investigación y desarrollo, no una condición que pueda declararse cumplida sin evidencia.  

#### C127 · D11 §2. Continuidad de todos los desarrollos existentes

No suspender, eliminar, reemplazar ni abandonar ninguno de los componentes actualmente desarrollados.  

Mantener y fortalecer en paralelo:  

* Sitio promocional USBTV.win.  
* Diseño de interfaces web.  
* Aplicaciones Samsung Tizen.  
* Aplicaciones LG webOS.  
* Investigación y registro de nuevos televisores.  
* USBTV Core.  
* USBTV Guardian.  
* USBTV Installer.  
* Mejoras visuales.  
* Indicadores de avance.  
* Documentación comercial.  
* Documentación técnica.  
* Sistema de actualizaciones.  
* Infraestructura de distribución.  
* Investigación de arquitecturas.  
* Pruebas automatizadas.  
* Pruebas de emulación.  
* Desarrollo de USBTV OS.  

Todos estos componentes forman parte de un mismo ecosistema tecnológico y deben continuar evolucionando.  

La instrucción no consiste en suspender funcionalidades secundarias, sino en fortalecer el desarrollo del componente central y asegurar que todos los demás contribuyan al objetivo final.  

#### C128 · D11 §3. Principio de innovación tecnológica

La existencia de limitaciones técnicas no debe convertirse automáticamente en una justificación para abandonar el objetivo.  

Ya conocemos que un puerto USB no garantiza que un televisor pueda ejecutar código externo o iniciar Android.  

Precisamente esa limitación constituye el problema de ingeniería que USBTV debe investigar y resolver donde sea técnicamente posible.  

No necesito que reiteres constantemente las limitaciones conocidas. Necesito que investigues, diseñes, implementes y pruebes alternativas para superarlas.  

Cada limitación identificada debe convertirse en una línea de investigación que contemple:  

* Causa técnica.  
* Componentes involucrados.  
* Restricciones de hardware.  
* Restricciones de firmware.  
* Alternativas tecnológicas.  
* Prototipos experimentales.  
* Pruebas de funcionamiento.  
* Resultados verificables.  
* Posibilidades de reutilización en otros modelos.  

No inventar soluciones ni declarar compatibilidades inexistentes.  

#### C129 · D11 §4. Arquitectura integral del producto

Consolidar USBTV como un ecosistema compuesto por los siguientes módulos:  

USBTV OS  

Sistema operativo personalizado basado en Android AOSP, optimizado para televisores antiguos y hardware de recursos limitados.  

USBTV Boot  

Componente encargado de gestionar los mecanismos de arranque externo disponibles y autorizados para cada familia de televisores.  

USBTV Core  

Motor de identificación, clasificación, adaptación y compatibilidad de hardware.  

Debe evolucionar más allá de una base de datos informativa, incorporando perfiles técnicos utilizables por el instalador y el sistema operativo.  

USBTV Installer  

Herramienta encargada de preparar automáticamente el pendrive USB con los componentes necesarios para el televisor seleccionado.  

USBTV Guardian  

Sistema autónomo de descubrimiento, verificación, clasificación y mantenimiento de canales de televisión autorizados.  

USBTV Update  

Sistema de distribución, validación, firma y actualización de componentes.  

USBTV Research  

Motor permanente de investigación tecnológica, identificación de nuevas arquitecturas y ampliación de compatibilidad.  

USBTV.win  

Plataforma central de promoción, distribución, documentación, compatibilidad, descargas, soporte y transparencia tecnológica.  

USBTV Apps  

Aplicaciones complementarias para Samsung Tizen, LG webOS, Android TV y otras plataformas compatibles.  

Estas aplicaciones deben mantenerse como parte del ecosistema, pero no deben confundirse con la transformación de un televisor convencional en Smart TV.  

#### C130 · D11 §5. Desarrollo real de USBTV OS

Construir una distribución personalizada basada en Android AOSP.  

Investigar y seleccionar las versiones de Android que puedan adaptarse a diferentes generaciones de hardware.  

Desarrollar e integrar:  

* Kernel.  
* Boot image.  
* Ramdisk.  
* Sistema de archivos raíz.  
* Servicios esenciales de Android.  
* Bibliotecas.  
* Capa de abstracción de hardware.  
* Controladores gráficos.  
* Controladores USB.  
* Gestión de memoria.  
* Gestión de audio.  
* Reproducción multimedia.  
* Conectividad de red.  
* Interfaz gráfica optimizada para televisión.  
* Navegación mediante control remoto.  
* Motor IPTV.  
* Sistema de diagnóstico.  
* Sistema de actualizaciones.  
* Mecanismos de recuperación.  

Investigar la posibilidad de construir diferentes ediciones de USBTV OS según los recursos disponibles.  

USBTV OS Nano  

Edición experimental para televisores con capacidades de procesamiento, almacenamiento y memoria extremadamente limitadas.  

USBTV OS Lite  

Edición reducida basada en Android, orientada a televisores antiguos con recursos moderados.  

USBTV OS Standard  

Edición con funcionalidades Smart TV más completas para hardware compatible.  

Estas ediciones constituyen líneas de desarrollo propuestas. Su existencia y viabilidad deberán acreditarse mediante compilaciones y pruebas reales.  

No entregar una APK, una interfaz HTML o un conjunto de scripts como sustituto de un sistema operativo Android.  

#### C131 · D11 §6. Desarrollo del mecanismo de arranque

Investigar exhaustivamente cómo conseguir que el procesador original del televisor pueda ejecutar USBTV OS desde un pendrive convencional.  

Analizar:  

* BootROM.  
* Bootloaders.  
* Inicialización del procesador.  
* Inicialización de memoria.  
* Inicialización USB.  
* Firmware original.  
* Sistemas de archivos.  
* Particiones.  
* Mecanismos de actualización.  
* Modos de recuperación.  
* Interfaces de diagnóstico autorizadas.  
* Capacidades de ejecución externa.  
* Controladores disponibles.  

Desarrollar mecanismos de arranque específicos para cada familia de hardware que disponga de una vía viable y autorizada.  

Priorizar soluciones que:  

* No requieran abrir el televisor.  
* No requieran modificaciones electrónicas.  
* No requieran soldaduras.  
* No requieran dispositivos HDMI.  
* No requieran procesadores externos.  
* No modifiquen permanentemente el firmware original.  
* Permitan recuperar el funcionamiento original.  
* Permitan retirar el pendrive y volver al estado anterior cuando la arquitectura lo permita.  

No realizar modificaciones irreversibles ni desactivar mecanismos de seguridad sin autorización específica y procedimientos de recuperación comprobados. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

#### C132 · D11 §7. Pendrive inteligente y adaptable

Investigar la posibilidad de desarrollar un pendrive que contenga múltiples perfiles de compatibilidad.  

El objetivo es que USBTV Installer pueda preparar una unidad USB que incluya, según corresponda:  

* Perfiles de fabricantes.  
* Perfiles de procesadores.  
* Diferentes kernels.  
* Controladores.  
* Configuraciones de memoria.  
* Mecanismos de arranque.  
* Imágenes Android.  
* Herramientas de diagnóstico.  
* Archivos de recuperación.  

Investigar mecanismos que permitan seleccionar automáticamente el perfil correspondiente una vez que exista una vía de ejecución en el televisor.  

Cuando la detección automática no sea técnicamente posible, USBTV Installer deberá preparar previamente el pendrive utilizando la marca, modelo y versión de hardware seleccionados por el usuario.  

La complejidad tecnológica debe quedar encapsulada dentro de USBTV, evitando que el usuario final necesite conocimientos de programación, Linux, Android o sistemas embebidos.  

#### C133 · D11 §8. Compatibilidad con USB 1.0 y superiores

Mantener como objetivo de investigación la compatibilidad con:  

* USB 1.0.  
* USB 1.1.  
* USB 2.0.  
* USB 3.0.  
* Versiones posteriores.  

Investigar mecanismos de optimización relacionados con:  

* Compresión del sistema operativo.  
* Lectura secuencial.  
* Carga bajo demanda.  
* Inicialización progresiva.  
* Caché adaptativa.  
* Almacenamiento temporal en RAM.  
* Sistemas de archivos de solo lectura.  
* Reducción de procesos.  
* Eliminación de servicios innecesarios.  
* Optimización del consumo de memoria.  
* Reducción de escrituras.  
* Reproducción multimedia optimizada.  

Determinar experimentalmente los límites de cada interfaz.  

No descartar una interfaz exclusivamente por su antigüedad.  

Tampoco asumir que optimizar la transferencia USB resolverá por sí solo las restricciones de arranque, procesamiento o memoria.  

#### C134 · D11 §9. Investigación de fabricantes y arquitecturas

Ampliar continuamente la investigación sobre televisores de diferentes generaciones.  

Considerar fabricantes como:  

* Samsung.  
* LG.  
* Sony.  
* Panasonic.  
* Philips.  
* Toshiba.  
* Sharp.  
* TCL.  
* Hisense.  
* AOC.  
* JVC.  
* Hitachi.  
* Sanyo.  
* Otros fabricantes identificados.  

Investigar arquitecturas y familias de procesadores, incluyendo ARM, MIPS, x86, PowerPC y otras que cuenten con evidencia de utilización en televisores.  

Analizar fabricantes de SoC como MediaTek, MStar, Broadcom, Realtek, Novatek y otros identificados durante la investigación.  

No limitar la investigación a televisores fabricados desde 2010.  

Incluir generaciones anteriores cuando dispongan de USB y existan antecedentes técnicos suficientes.  

Agrupar los televisores por familias de hardware para maximizar la reutilización de controladores, kernels, perfiles y mecanismos de arranque.  

#### C135 · D11 §10. Fortalecimiento de USBTV Core

Transformar USBTV Core en un motor tecnológico de compatibilidad.  

Cada perfil deberá incorporar, cuando exista información verificable:  

* Marca.  
* Modelo.  
* Año.  
* Placa principal.  
* Procesador.  
* Arquitectura.  
* Memoria RAM.  
* Memoria flash.  
* Firmware.  
* Bootloader.  
* Controlador USB.  
* Subsistema gráfico.  
* Sistema de audio.  
* Conectividad.  
* Mecanismos de arranque.  
* Kernel compatible.  
* Controladores disponibles.  
* Imagen USBTV OS correspondiente.  
* Procedimiento de instalación.  
* Procedimiento de recuperación.  
* Nivel de validación.  
* Evidencia técnica.  

No limitarse a incrementar la cantidad de registros.  

Cada registro debe contribuir a identificar oportunidades reales de adaptación tecnológica.  

Mantener diferenciados los modelos investigados, los modelos parcialmente identificados y los modelos físicamente verificados.  

#### C136 · D11 §11. Auditoría de las pruebas existentes

Se ha informado que existe un programa nativo compilado para cero arquitecturas y probado mediante QEMU para cuatro arquitecturas.  

Revisar esta información y determinar exactamente qué se ejecutó.  

Registrar:  

* Código fuente.  
* Compilador.  
* Arquitectura.  
* Binario utilizado.  
* Formato del ejecutable.  
* Comando de compilación.  
* Comando de ejecución.  
* Configuración de QEMU.  
* Resultado observado.  
* Ubicación del archivo.  
* SHA-256.  

Corregir los indicadores si corresponden a pruebas realizadas con binarios externos, componentes de referencia o artefactos que no fueron compilados por USBTV.  

Las pruebas de emulación son válidas como parte del desarrollo, pero no deben presentarse como pruebas físicas de televisores.  

#### C137 · D11 §12. Prototipos progresivos

Desarrollar y validar progresivamente los siguientes hitos:  

Hito 1 — Ejecución nativa  

Compilar y ejecutar un programa propio para una arquitectura identificada.  

Hito 2 — Arranque externo  

Demostrar una vía de ejecución desde USB en una plataforma compatible.  

Hito 3 — Kernel mínimo  

Arrancar un kernel adaptado.  

Hito 4 — Sistema mínimo  

Inicializar el sistema de archivos y ejecutar procesos básicos.  

Hito 5 — Salida gráfica  

Mostrar contenido generado por el sistema operativo.  

Hito 6 — Interacción  

Recibir instrucciones mediante el control remoto u otro mecanismo compatible.  

Hito 7 — Android  

Inicializar los componentes esenciales de Android AOSP.  

Hito 8 — Smart TV  

Ejecutar la interfaz inteligente, reproducir contenido multimedia y utilizar las capacidades de conectividad disponibles.  

Hito 9 — Instalación reproducible  

Permitir que USBTV Installer prepare un pendrive funcional para un modelo compatible.  

Hito 10 — Distribución  

Integrar la imagen, documentación, actualizaciones y descargas en USBTV.win.  

Estos hitos no deben detener la evolución paralela de los demás componentes.  

#### C138 · D11 §13. Televisor piloto y ampliación de pruebas

Mantener el Samsung UN28F4000AG de 2013 como televisor piloto.  

Investigar exhaustivamente sus características y posibilidades de ejecución externa.  

Si se demuestra que este modelo carece de una vía viable de arranque, conservar su investigación y continuar simultáneamente con otros televisores antiguos no Smart.  

No permitir que las restricciones de un único modelo determinen el abandono de todo el proyecto.  

Identificar candidatos adicionales que presenten mejores condiciones técnicas para realizar las primeras pruebas físicas.  

No declarar incompatible un modelo únicamente porque no existe información suficiente.  

Diferenciar entre incompatibilidad demostrada y compatibilidad todavía desconocida.  

#### C139 · D11 §14. Fortalecimiento de USBTV Guardian

Continuar desarrollando USBTV Guardian.  

Automatizar:  

* Descubrimiento de canales.  
* Identificación de fuentes oficiales.  
* Verificación de disponibilidad.  
* Decodificación real de video.  
* Verificación de audio.  
* Validación de listas M3U y M3U8.  
* Detección de enlaces caídos.  
* Detección de duplicados.  
* Clasificación por país y categoría.  
* Identificación de contenido protegido.  
* Verificación de autorización de distribución.  
* Actualización de listas.  
* Registro histórico.  
* Publicación autorizada de resultados.  

Eliminar la dependencia directa de m3u.cl desde las aplicaciones.  

USBTV OS y las aplicaciones complementarias deberán consultar las listas administradas por USBTV.win.  

No publicar canales ficticios ni transmisiones cuya distribución no esté autorizada.  

Mantener una ejecución automatizada utilizando recursos gratuitos y disponibles.  

#### C140 · D11 §15. Fortalecimiento de USBTV Installer

Continuar evolucionando el instalador existente.  

Desarrollar progresivamente una interfaz gráfica que permita:  

* Seleccionar fabricante.  
* Seleccionar modelo.  
* Identificar el perfil de hardware.  
* Consultar compatibilidad.  
* Seleccionar la versión correspondiente de USBTV OS.  
* Descargar archivos.  
* Verificar firmas y hashes.  
* Detectar pendrives.  
* Preparar el almacenamiento.  
* Copiar o escribir imágenes.  
* Verificar el contenido.  
* Generar instrucciones personalizadas.  
* Ejecutar diagnósticos.  
* Proporcionar procedimientos de recuperación.  

Proteger los discos internos del computador.  

Solicitar confirmación explícita antes de realizar operaciones de formateo. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

No presentar imágenes experimentales como instaladores funcionales para televisores no verificados.  

#### C141 · D11 §16. Continuidad y fortalecimiento del sitio USBTV.win

Mantener el sitio promocional en desarrollo permanente.  

Actualizar su diseño, funcionalidades, experiencia de usuario y documentación conforme avance el proyecto.  

El sitio debe incluir:  

* Inicio.  
* Descargas.  
* Compatibilidad.  
* Guías.  
* Privacidad.  
* Estado del desarrollo.  
* Historial de versiones.  
* Indicadores tecnológicos.  
* Documentación técnica.  
* Preguntas frecuentes.  
* Información sobre sostenibilidad.  
* Información sobre reutilización de televisores.  
* Resultados de investigación.  
* Listas de canales verificadas.  
* Información de actualizaciones.  

Mantener una identidad visual profesional, moderna y tecnológica.  

El mensaje principal debe comunicar la visión del proyecto:  

Tu televisor merece una segunda vida.  

Un USB. Una nueva experiencia Smart TV.  

Presentar las funcionalidades futuras como objetivos de desarrollo y las funcionalidades existentes como resultados comprobados.  

No suspender las mejoras del sitio mientras se desarrolla USBTV OS.  

Preparar y verificar el despliegue en Cloudflare Pages sin generar costos.  

La publicación productiva y los cambios de DNS deberán realizarse cuando exista la autorización correspondiente. ⟦E01§7: enmendado; actividad ordinaria autorizada de forma general (R054, R055). Persisten los límites de E01§11⟧  

#### C142 · D11 §17. Continuidad de Tizen, webOS y otras aplicaciones

Mantener y fortalecer las aplicaciones existentes para:  

* Samsung Tizen.  
* LG webOS.  
* Android TV.  
* Otras plataformas compatibles.  

Integrarlas con:  

* USBTV Guardian.  
* USBTV Update.  
* USBTV Core.  
* USBTV.win.  
* Interfaz gráfica común.  
* Motor multimedia.  
* Configuraciones de usuario.  

Estas aplicaciones deben contribuir al desarrollo de componentes reutilizables para USBTV OS.  

No contabilizar su funcionamiento como evidencia de que un televisor originalmente no Smart ha sido transformado mediante USB.  

#### C143 · D11 §18. Sistema de actualizaciones

Implementar completamente USBTV Update.  

Incorporar:  

* Manifiestos de versiones.  
* SHA-256.  
* Firmas criptográficas.  
* Validación de autenticidad.  
* Compatibilidad por arquitectura.  
* Compatibilidad por modelo.  
* Descargas verificadas.  
* Recuperación de versiones anteriores.  
* Prevención de actualizaciones incompatibles.  
* Registro de cambios.  

Utilizar claves de laboratorio para completar las pruebas sin detener el desarrollo.  

Las claves productivas deberán administrarse de forma segura y con la autorización correspondiente. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

No generar hashes de archivos inexistentes.  

#### C144 · D11 §19. Artefactos físicos obligatorios

Cada compilación deberá producir los archivos reales que correspondan a su arquitectura.  

Considerar:  

* usbtv-boot.bin  
* boot.img  
* kernel.img  
* system.img  
* rootfs.img  
* usbtv-os.img  
* usbtv-os.img.zst  
* manifest.json  
* updates.json  
* Archivos SHA-256.  
* Registros de compilación.  
* Registros de ejecución.  
* Perfiles de hardware.  
* Paquetes de distribución.  

Verificar la existencia, integridad, tamaño y contenido de cada archivo.  

No entregar referencias a archivos que no existen.  

No utilizar archivos vacíos o marcadores de posición para simular entregables.  

#### C145 · D11 §20. Persistencia del proyecto

Todo lo desarrollado deberá quedar almacenado en:  

[carpeta maestra USBTV del propietario]  

Mantener organizados:  

* Código fuente.  
* Compilaciones.  
* Imágenes.  
* Versiones.  
* Investigación.  
* Perfiles de hardware.  
* Herramientas.  
* Aplicaciones.  
* Sitio web.  
* Documentación.  
* Registros.  
* Pruebas.  
* Evidencias.  
* Respaldos.  
* Entregables.  

No eliminar avances existentes.  

No dejar archivos importantes exclusivamente en carpetas temporales.  

Verificar que los entregables estén físicamente disponibles antes de informar su existencia.  

#### C146 · D11 §21. Desarrollo autónomo y paralelo

Organizar el proyecto en líneas de trabajo simultáneas:  

* Investigación de hardware.  
* Desarrollo de USBTV Boot.  
* Desarrollo de Android AOSP.  
* Desarrollo de USBTV Core.  
* Desarrollo del instalador.  
* Desarrollo del Guardian.  
* Desarrollo de aplicaciones.  
* Desarrollo del sitio web.  
* Seguridad y actualizaciones.  
* Pruebas e integración.  
* Documentación técnica y comercial.  

Cuando una línea de trabajo encuentre una limitación, continuar con las demás.  

No paralizar todo el proyecto por una dependencia aislada.  

No solicitar autorización para decisiones técnicas ordinarias que puedan resolverse utilizando los recursos disponibles.  

No afirmar que existen agentes trabajando en segundo plano cuando no exista infraestructura real que permita dicha ejecución.  

#### C147 · D11 §22. Gestión de tareas pendientes

No dejar pendientes artificiales.  

Si una tarea puede resolverse utilizando los recursos y permisos disponibles, implementarla inmediatamente.  

Si una compilación falla, investigar y corregir.  

Si una dependencia no está disponible, buscar alternativas gratuitas.  

Si un modelo presenta restricciones, investigar otros modelos.  

Si una integración falla, identificar la causa y resolverla.  

Si una tarea requiere intervención física o autorización externa, preparar previamente todos los componentes necesarios para reducir al mínimo la intervención del propietario.  

Solo mantener pendientes cuando exista un impedimento real y demostrado.  

Registrar el impedimento, la evidencia, las alternativas investigadas y la acción mínima necesaria para resolverlo.  

#### C148 · D11 §23. Indicadores de avance

Mantener todos los indicadores existentes y fortalecerlos.  

Incorporar indicadores específicos para:  

* Fabricantes investigados.  
* Modelos investigados.  
* Familias de hardware identificadas.  
* Arquitecturas compiladas.  
* Binarios ejecutados.  
* Kernels arrancados.  
* Imágenes Android generadas.  
* Mecanismos de arranque identificados.  
* Mecanismos de arranque verificados.  
* Televisores probados físicamente.  
* Televisores no Smart transformados.  
* Aplicaciones funcionales.  
* Canales autorizados y verificados.  
* Descargas disponibles.  
* Pruebas automatizadas.  
* Integraciones verificadas.  
* Versiones publicadas.  

Diferenciar claramente los indicadores de desarrollo, emulación, hardware real y funcionamiento integral.  

No generar porcentajes globales de cumplimiento sin una metodología verificable.  

#### C149 · D11 §24. Restricción económica absoluta

Todo el proyecto debe continuar desarrollándose sin generar costos adicionales para el propietario.  

Utilizar:  

* Software libre.  
* Herramientas de código abierto.  
* Infraestructura gratuita.  
* Compilaciones locales.  
* Emulación gratuita.  
* Repositorios públicos.  
* Servicios gratuitos dentro de sus límites.  

No contratar servicios de pago, APIs comerciales ni infraestructura con facturación automática.  

No cambiar unilateralmente esta condición.  

#### C150 · D11 §25. Criterio de éxito del producto

El objetivo principal se considerará demostrado inicialmente cuando exista evidencia reproducible de que:  

1. Un televisor antiguo originalmente no Smart dispone de un puerto USB.  
2. USBTV Installer prepara un pendrive convencional.  
3. El pendrive se conecta directamente al televisor.  
4. El procesador original del televisor ejecuta USBTV OS.  
5. USBTV OS inicia un entorno basado en Android.  
6. La interfaz gráfica funciona.  
7. El usuario puede interactuar con el sistema.  
8. El televisor puede reproducir contenido multimedia.  
9. La conectividad funciona cuando el hardware la permite.  
10. Existe un procedimiento seguro de recuperación.  

La validación de un primer modelo constituye el primer éxito tecnológico, no una certificación universal.  

Posteriormente, ampliar progresivamente la compatibilidad a otras familias de televisores.  

#### C151 · D11 §26. Mandato final

No suspendas ningún desarrollo existente.  

No elimines funcionalidades.  

No reduzcas el alcance del ecosistema.  

No reemplaces el objetivo por dispositivos HDMI, Raspberry Pi, Chromecast, TV Box o pendrives que incorporen un computador independiente.  

No conviertas USBTV exclusivamente en una aplicación IPTV.  

No conviertas USBTV exclusivamente en un sitio promocional.  

No conviertas USBTV exclusivamente en una base de datos de compatibilidad.  

Fortalece todos los componentes existentes y asegúrate de que converjan hacia el objetivo tecnológico principal.  

Continúa investigando, desarrollando, compilando, integrando, probando y corrigiendo.  

No entregues únicamente nuevos planes de trabajo.  

Entrega implementaciones, archivos reales, pruebas y evidencia verificable.  

El objetivo de USBTV es conseguir que una persona pueda tomar un pendrive USB convencional, conectarlo directamente a su antiguo televisor LCD y transformarlo en un Smart TV basado en Android, aprovechando el hardware original del televisor siempre que sea técnicamente viable.  

USBTV.win — Un USB. Una segunda vida para tu televisor.  

### D12 · Mandato de entrega de producto — USBTV OS 0.4.1

Fecha: 2026-12-03T00:15Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrR96unpZyxkqXZhqn2xroem` · Fuente literal: `governance/fuentes/D12.txt`

MANDATO DE ENTREGA DE PRODUCTO — USBTV OS 0.4.1  
Construcción, integración, distribución y evolución tecnológica  

#### C152 · D12 §1. Cambio obligatorio de enfoque

A partir de este momento, USBTV deja de gestionarse exclusivamente como un proyecto de investigación y comienza a gestionarse como un producto tecnológico con versiones descargables, funcionalidades definidas, entregables concretos y evolución continua.  
No quiero seguir recibiendo informes que indiquen que el sistema operativo todavía no existe, que no hay versiones disponibles o que su construcción queda pendiente.  
El siguiente objetivo obligatorio es construir y entregar USBTV OS 0.4.1 Alpha, como primera versión experimental distribuible del sistema operativo.  
La ausencia de pruebas físicas en televisores no debe impedir la construcción, compilación, validación en laboratorio y distribución experimental de una versión real.  
Sin embargo, no se deberá presentar una versión experimental como certificada para televisores que todavía no han sido probados.  

#### C153 · D12 §2. Objetivo principal del producto

USBTV OS debe ser un sistema operativo personalizado basado en Android AOSP, cuyo propósito es transformar televisores LCD y LED antiguos en Smart TV mediante un pendrive USB convencional conectado directamente al televisor.  
La experiencia objetivo debe ser:  
Descargar → Preparar USB → Conectar al televisor → Iniciar Android → Utilizar Smart TV.  
Mantener como objetivo tecnológico la compatibilidad con interfaces USB 1.0 y superiores, investigando las adaptaciones necesarias para cada familia de hardware.  
El producto debe aprovechar el procesador, memoria, pantalla, sistema de audio y demás componentes originales del televisor.  
No sustituir este objetivo por:  

* TV Box.  
* Chromecast.  
* Raspberry Pi.  
* Dispositivos HDMI.  
* Computadores externos.  
* Pendrives con procesadores independientes.  
* Aplicaciones que requieran que el televisor ya sea Smart TV.  

Estos elementos pueden utilizarse para pruebas comparativas, pero no constituyen el producto final solicitado.  

#### C154 · D12 §3. Continuidad integral del proyecto

No suspender, eliminar ni abandonar ningún desarrollo existente.  
Continuar fortaleciendo simultáneamente:  

* USBTV OS.  
* USBTV Boot.  
* USBTV Core.  
* USBTV Installer.  
* USBTV Guardian.  
* USBTV Update.  
* USBTV Research.  
* Aplicaciones Samsung Tizen.  
* Aplicaciones LG webOS.  
* Aplicaciones Android TV.  
* Sitio promocional USBTV.win.  
* Diseño de interfaces.  
* Documentación técnica y comercial.  
* Investigación de fabricantes.  
* Matriz de compatibilidad.  
* Indicadores de avance.  
* Infraestructura de distribución.  

Todos los componentes deben evolucionar como parte de un mismo producto.  
No comenzar nuevamente desde cero.  
Auditar, recuperar, corregir y reutilizar los desarrollos existentes de las versiones 0.1.0, 0.2.0, 0.3.0 y 0.4.0.  

#### C155 · D12 §4. Liberación obligatoria de USBTV OS 0.4.1 Alpha

Establecer la versión 0.4.1 como el siguiente lanzamiento oficial de desarrollo. ⟦E01§4: la 0.4.1 se conserva como antecedente histórico; la versión inicial oficial es USBTV 1.0 Alpha, id técnico 1.0.0-alpha.1 (R052, R060)⟧  
La versión debe contener una distribución Android real, construida o adaptada mediante herramientas de código abierto.  
Debe incluir:  

* Kernel ejecutable.  
* Sistema de arranque para la plataforma objetivo.  
* Ramdisk, cuando corresponda.  
* Sistema de archivos.  
* Servicios esenciales de Android.  
* Bibliotecas necesarias.  
* Interfaz gráfica.  
* Motor multimedia.  
* Gestión de entrada.  
* Configuración del sistema.  
* Sistema de diagnóstico.  
* Gestor de actualizaciones.  
* Integración con USBTV Guardian.  
* Identificación de versión.  

No limitar la entrega a un repositorio de código fuente.  
No entregar únicamente un APK.  
No entregar una página HTML simulando Android.  
No entregar únicamente un paquete de investigación.  
No generar archivos vacíos, imágenes ficticias o hashes de archivos inexistentes.  
La versión 0.4.1 debe existir físicamente como una imagen ejecutable, validada al menos en una plataforma de laboratorio identificada.  
Si la imagen 0.4.0 existe, verificarla, recuperarla y utilizarla como base.  
Si no existe, reconstruirla desde los componentes disponibles y generar la versión 0.4.1.  

#### C156 · D12 §5. Catálogo funcional obligatorio

USBTV debe contar con un catálogo de funcionalidades claramente definido.  
Cada funcionalidad deberá registrar su estado real:  

* Implementada y verificada.  
* Implementada y probada en emulación.  
* Implementada sin validación.  
* En desarrollo.  
* Dependiente del hardware.  
* No disponible.  

No utilizar el estado de desarrollo general del proyecto como sustituto del estado individual de cada funcionalidad.  
Módulo 1 — Interfaz Smart TV  
Implementar:  

* Pantalla de inicio.  
* Menú principal.  
* Navegación horizontal y vertical.  
* Acceso rápido a aplicaciones.  
* Configuración del sistema.  
* Interfaz optimizada para televisores.  
* Diseño adaptable a diferentes resoluciones.  
* Modo oscuro.  
* Indicador de conectividad.  
* Fecha y hora.  
* Información de versión.  
* Notificaciones del sistema.  
* Pantalla de inicio personalizada USBTV.  
* Navegación mediante control remoto compatible.  

Módulo 2 — Televisión por Internet  
Implementar:  

* Reproductor IPTV.  
* Soporte M3U.  
* Soporte M3U8.  
* Reproducción HLS.  
* Canales de televisión abierta autorizados.  
* Canales nacionales.  
* Canales internacionales.  
* Clasificación por país.  
* Clasificación por categoría.  
* Buscador de canales.  
* Canales favoritos.  
* Historial de reproducción.  
* Actualización automática de listas.  
* Recuperación de listas almacenadas localmente.  
* Detección de canales no disponibles.  
* Reconexión automática.  
* Control de reproducción.  
* Visualización a pantalla completa.  

Las listas deberán obtenerse desde USBTV.win.  
Eliminar la dependencia directa de m3u.cl desde los dispositivos.  
Módulo 3 — Reproducción multimedia  
Implementar soporte progresivo para:  

* Archivos de video.  
* Archivos de audio.  
* Fotografías.  
* MP4.  
* MKV.  
* AVI.  
* MP3.  
* AAC.  
* JPEG.  
* PNG.  
* Subtítulos.  
* Reproducción desde almacenamiento USB.  
* Explorador de archivos.  
* Listas de reproducción.  
* Pausa y reanudación.  
* Control de volumen.  
* Selección de pistas de audio.  
* Ajuste de relación de aspecto.  

La disponibilidad de formatos dependerá de los decodificadores y capacidades reales del hardware.  
Módulo 4 — Aplicaciones Android  
Implementar progresivamente:  

* Gestor de aplicaciones.  
* Instalación de APK compatibles.  
* Desinstalación de aplicaciones.  
* Gestión de almacenamiento.  
* Control de permisos.  
* Lanzador de aplicaciones.  
* Aplicaciones de código abierto.  
* Repositorio de aplicaciones gratuitas y autorizadas.  

Investigar la compatibilidad con aplicaciones de entretenimiento, navegación, educación y productividad.  
No prometer compatibilidad con Google Play, Netflix, Disney+, Prime Video u otros servicios que requieran certificaciones, licencias o DRM sin haber cumplido sus requisitos.  
Módulo 5 — Navegación por Internet  
Implementar, cuando los recursos del hardware lo permitan:  

* Navegador web liviano.  
* Acceso a sitios web.  
* Favoritos.  
* Historial.  
* Teclado virtual.  
* Navegación mediante control remoto.  
* Gestión básica de descargas.  
* Configuración de privacidad.  
* Soporte HTTPS.  

Módulo 6 — Conectividad  
Implementar soporte para las interfaces existentes y compatibles del televisor:  

* Ethernet.  
* Wi-Fi.  
* Configuración automática de red.  
* Configuración manual.  
* DHCP.  
* DNS.  
* Diagnóstico de conectividad.  
* Indicador de conexión.  
* Reconexión automática.  
* Configuración de redes inalámbricas.  
* Detección de disponibilidad de Internet.  

No afirmar que un televisor puede conectarse a Internet si carece del hardware necesario.  
Módulo 7 — Control remoto  
Implementar:  

* Navegación mediante flechas.  
* Botón aceptar.  
* Botón volver.  
* Botón inicio.  
* Control de volumen.  
* Control de reproducción.  
* Cambio de canales.  
* Accesos rápidos.  
* Teclado virtual.  
* Configuración de botones.  
* Perfiles de controles remotos.  
* Soporte de dispositivos de entrada compatibles.  

Investigar la reutilización del receptor infrarrojo original del televisor.  
Módulo 8 — Configuración del sistema  
Implementar:  

* Idioma español.  
* Selección de idioma.  
* Fecha y hora.  
* Zona horaria.  
* Configuración de pantalla.  
* Resolución.  
* Configuración de audio.  
* Configuración de red.  
* Información de almacenamiento.  
* Información de memoria.  
* Información del procesador.  
* Información de arquitectura.  
* Información del dispositivo.  
* Restablecimiento de configuraciones.  
* Diagnóstico del sistema.  

Módulo 9 — Optimización de rendimiento  
Implementar:  

* Gestión de memoria.  
* Reducción de servicios innecesarios.  
* Carga modular.  
* Caché adaptativa.  
* Compresión.  
* Reducción de escrituras en USB.  
* Priorización de procesos.  
* Modo de bajo consumo.  
* Monitoreo de recursos.  
* Optimización de tiempos de arranque.  
* Perfiles para hardware limitado.  

Investigar configuraciones diferenciadas para distintas capacidades de RAM y procesamiento.  
No declarar requisitos mínimos sin pruebas que los respalden.  
Módulo 10 — Seguridad y recuperación  
Implementar:  

* Validación SHA-256.  
* Firmas criptográficas.  
* Verificación de imágenes.  
* Validación de compatibilidad.  
* Prevención de instalaciones incorrectas.  
* Protección contra archivos manipulados.  
* Recuperación de configuraciones.  
* Registro de errores.  
* Modo de diagnóstico.  
* Procedimiento de recuperación.  
* Protección del firmware original.  
* Prevención de escrituras no autorizadas.  

Priorizar mecanismos reversibles y no destructivos.  

#### C157 · D12 §6. Funcionalidades mínimas exigidas para la versión 0.4.1

La primera versión experimental no debe esperar a que todas las funcionalidades avanzadas estén implementadas.  
Sin embargo, deberá contener como mínimo:  

1. Arranque real de Android en una plataforma de laboratorio.  
2. Pantalla de inicio USBTV.  
3. Menú principal funcional.  
4. Navegación mediante teclado o control de entrada equivalente.  
5. Reproducción real de al menos un archivo multimedia.  
6. Reproductor IPTV funcional.  
7. Configuración básica del sistema.  
8. Explorador de archivos.  
9. Información del dispositivo.  
10. Identificación de la versión 0.4.1.  
11. Gestión básica de almacenamiento.  
12. Diagnóstico de errores.  
13. Consulta de listas desde un servidor local equivalente a USBTV.win o desde el dominio publicado.  
14. Sistema de verificación de integridad.  
15. Integración con USBTV Installer para la plataforma validada.  
16. Documentación de ejecución.  
17. Imagen descargable real.  
18. Procedimiento reproducible de arranque en laboratorio.  

Si una funcionalidad mínima falla, corregirla antes de certificar el lanzamiento.  
No sustituir una funcionalidad real por una pantalla que simule su funcionamiento.  

#### C158 · D12 §7. Construcción de imágenes USBTV OS

Generar los artefactos que correspondan a las plataformas soportadas:  

* `usbtv-os-0.4.1.img`  
* `usbtv-os-0.4.1.img.zst`  
* `usbtv-os-0.4.1.sha256`  
* `manifest.json`  
* `updates.json`  
* `CHANGELOG.md`  
* `RELEASE-NOTES.md`  
* `COMPATIBILITY.json`  
* `FEATURES.json`  
* `INSTALLATION.md`  
* `RECOVERY.md`  
* `BUILD-REPORT.md`  
* `TEST-REPORT.md`  

Cuando existan imágenes para diferentes arquitecturas, utilizar nombres que identifiquen claramente su destino.  
No generar una imagen genérica y afirmar que funciona en todas las arquitecturas.  
Verificar:  

* Existencia física.  
* Tamaño.  
* Integridad.  
* Formato.  
* Contenido.  
* Arquitectura.  
* Capacidad de arranque en la plataforma declarada.  
* Correspondencia con el manifiesto.  
* Correspondencia con la versión publicada.  

#### C159 · D12 §8. Investigación del arranque directo desde USB

Continuar desarrollando USBTV Boot como componente fundamental del producto.  
Investigar:  

* BootROM.  
* Bootloaders.  
* Firmware.  
* Inicialización USB.  
* Carga de código externo.  
* Inicialización de memoria.  
* Procesadores.  
* Arquitecturas.  
* Controladores.  
* Mecanismos oficiales de actualización.  
* Mecanismos de recuperación.  
* Posibilidades autorizadas de arranque externo.  

No detener la investigación al encontrar un televisor incompatible.  
Mantener múltiples líneas de investigación por fabricante y familia de hardware.  
Conservar el Samsung UN28F4000AG como piloto, incorporando otros candidatos cuando existan mejores condiciones técnicas.  
No utilizar la falta de compatibilidad de un modelo como argumento para abandonar todo el objetivo.  
No modificar mecanismos de seguridad ni realizar cambios irreversibles sin autorización específica. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

#### C160 · D12 §9. Compatibilidad con USB 1.0

Mantener la investigación para USB 1.0 y superiores.  
Implementar y evaluar:  

* Compresión del sistema.  
* Carga bajo demanda.  
* Lectura secuencial.  
* Caché en memoria.  
* Sistemas de archivos optimizados.  
* Reducción de escrituras.  
* Inicialización modular.  
* Optimización del tamaño de las imágenes.  

Registrar experimentalmente los tiempos de arranque y las limitaciones de transferencia.  
Diferenciar entre compatibilidad del puerto USB, capacidad de arranque externo y capacidad de ejecutar Android.  
No declarar compatibilidad con USB 1.0 hasta disponer de evidencia correspondiente.  

#### C161 · D12 §10. Instalador funcional

USBTV Installer debe evolucionar desde una herramienta de línea de comandos hacia una aplicación fácil de utilizar.  
Debe permitir:  

* Seleccionar marca y modelo.  
* Consultar compatibilidad.  
* Seleccionar versión.  
* Descargar la imagen.  
* Verificar SHA-256.  
* Verificar firmas.  
* Detectar pendrives.  
* Identificar capacidad disponible.  
* Preparar la unidad.  
* Escribir la imagen cuando corresponda.  
* Verificar la escritura.  
* Mostrar progreso.  
* Generar instrucciones.  
* Entregar un informe de preparación.  

Implementar una modalidad de laboratorio para imágenes experimentales.  
No habilitar la instalación directa sobre modelos sin una vía de ejecución validada.  
Proteger los discos internos y solicitar confirmación antes de formatear cualquier unidad. ⟦E01§11: límite vigente, compatible con la autorización general⟧  

#### C162 · D12 §11. Actualización obligatoria del sitio USBTV.win

El sitio no debe permanecer indefinidamente mostrando que no existe ninguna versión.  
Una vez generada y validada la imagen experimental, actualizar automáticamente la sección de descargas.  
Mostrar:  
USBTV OS 0.4.1 Alpha  

* Estado: versión experimental.  
* Base: versión real de Android AOSP utilizada.  
* Arquitecturas disponibles.  
* Plataformas de laboratorio verificadas.  
* Tamaño real de descarga.  
* Fecha de compilación.  
* SHA-256.  
* Funcionalidades disponibles.  
* Limitaciones conocidas.  
* Televisores físicamente verificados.  
* Historial de cambios.  
* Instrucciones de ejecución.  
* Botón de descarga funcional.  

La ausencia de televisores físicamente verificados no impide ofrecer una descarga experimental para plataformas de laboratorio.  
No presentar esa descarga como instalable en cualquier televisor.  
Si todavía no existe una imagen real, la tarea prioritaria es construirla, no modificar el sitio para aparentar que existe.  

#### C163 · D12 §12. Nueva página de funcionalidades

Crear una página denominada Funcionalidades.  
Organizarla en:  

* Interfaz Smart TV.  
* Televisión por Internet.  
* Multimedia.  
* Aplicaciones Android.  
* Navegación web.  
* Conectividad.  
* Control remoto.  
* Configuración.  
* Rendimiento.  
* Seguridad.  
* Compatibilidad.  
* Actualizaciones.  

Cada funcionalidad debe mostrar:  

* Nombre.  
* Descripción.  
* Beneficio para el usuario.  
* Versión en que fue incorporada.  
* Estado real.  
* Dependencias.  
* Plataforma validada.  
* Evidencia de prueba.  

El catálogo deberá generarse desde `FEATURES.json`, evitando mantener información duplicada o contradictoria.  
No confundir funcionalidades propuestas con funcionalidades disponibles.  

#### C164 · D12 §13. Canal de distribución de versiones

Implementar tres canales de distribución.  
Experimental — Alpha  
Versiones descargables para desarrolladores y pruebas de laboratorio.  
Pueden existir sin televisores físicamente certificados.  
Pruebas — Beta  
Versiones que hayan demostrado ejecución en hardware objetivo y requieran validación adicional.  
Estable — Stable  
Versiones con funcionamiento integral, instalación reproducible, recuperación y compatibilidad físicamente verificada.  
USBTV OS 0.4.1 deberá comenzar como Alpha.  
La clasificación de una versión no sustituye la necesidad de generar archivos reales y ejecutar pruebas.  

#### C165 · D12 §14. Sistema automático de liberación

Implementar un proceso de construcción y distribución que realice automáticamente:  

1. Auditoría de código fuente.  
2. Resolución de dependencias.  
3. Compilación.  
4. Generación de imágenes.  
5. Ejecución de pruebas.  
6. Verificación de arranque.  
7. Pruebas funcionales.  
8. Generación de SHA-256.  
9. Firma de laboratorio.  
10. Generación del manifiesto.  
11. Actualización del catálogo funcional.  
12. Generación del historial de cambios.  
13. Preparación de descargas.  
14. Actualización del sitio web local.  
15. Generación del paquete de distribución.  
16. Verificación final de los artefactos.  

Si una prueba crítica falla, impedir que la versión sea marcada como aprobada.  
Corregir los errores y volver a ejecutar el proceso.  
No modificar las pruebas únicamente para conseguir resultados positivos.  

#### C166 · D12 §15. Evolución permanente de versiones

Establecer una hoja de ruta incremental.  
0.4.1 Alpha  
Primera imagen Android experimental distribuible, interfaz funcional, multimedia, IPTV e integración inicial.  
0.4.2 Alpha  
Optimización de rendimiento, corrección de errores y fortalecimiento del instalador.  
0.4.3 Alpha  
Ampliación de perfiles de hardware, mecanismos de arranque y controladores.  
0.5.0  
Objetivo de primera ejecución directa desde USB en hardware de televisor compatible.  
0.6.0  
Ampliación de compatibilidad y funcionamiento multimedia.  
0.7.0  
Fortalecimiento de aplicaciones, conectividad y control remoto.  
0.8.0  
Automatización de instalación, actualizaciones y recuperación.  
0.9.0 Beta  
Validación integral en televisores reales compatibles.  
1.0.0 Stable  
Primera versión estable certificada para los modelos efectivamente comprobados.  
Esta hoja de ruta representa objetivos, no versiones ya construidas ni fechas garantizadas.  
No utilizar las versiones futuras como excusa para dejar funcionalidades mínimas de la versión actual sin implementar.  

#### C167 · D12 §16. Dashboard de avance funcional

Crear un panel que permita conocer el estado real del producto.  
Mostrar:  

* Versión actual.  
* Última compilación.  
* Funcionalidades definidas.  
* Funcionalidades implementadas.  
* Funcionalidades verificadas.  
* Funcionalidades en desarrollo.  
* Pruebas ejecutadas.  
* Pruebas satisfactorias.  
* Pruebas fallidas.  
* Imágenes generadas.  
* Arquitecturas compiladas.  
* Arquitecturas emuladas.  
* Familias de hardware investigadas.  
* Televisores físicamente verificados.  
* Canales autorizados y verificados.  
* Descargas disponibles.  
* Errores críticos.  
* Bloqueos externos.  

Calcular porcentajes únicamente desde requisitos definidos y evidencias verificables.  
Separar el avance de software del avance de compatibilidad física.  
No permitir que un alto porcentaje de pruebas del sitio web o de aplicaciones complementarias se interprete como un alto porcentaje de funcionamiento de USBTV OS en televisores reales.  

#### C168 · D12 §17. USBTV Guardian

Continuar desarrollando Guardian sin interrupciones.  
Automatizar la búsqueda, validación y actualización de canales autorizados.  
Integrar los resultados con:  

* USBTV OS.  
* Aplicaciones Tizen.  
* Aplicaciones webOS.  
* Aplicaciones Android TV.  
* Sitio USBTV.win.  

Utilizar decodificación real para comprobar audio y video.  
Verificar los derechos de distribución de las fuentes.  
No inventar canales para incrementar indicadores.  
Cuando no existan canales autorizados, utilizar contenido de prueba propio o autorizado para validar el reproductor, claramente identificado como contenido de laboratorio.  

#### C169 · D12 §18. Persistencia obligatoria

Todo lo desarrollado deberá quedar almacenado en:  
`[carpeta maestra USBTV del propietario]`  
Crear una estructura organizada que incluya:  

* Código fuente.  
* Imágenes.  
* Compilaciones.  
* Versiones.  
* Releases.  
* Herramientas.  
* Aplicaciones.  
* Sitio web.  
* Perfiles de hardware.  
* Pruebas.  
* Registros.  
* Evidencias.  
* Documentación.  
* Respaldos.  

La versión 0.4.1 deberá disponer de su propia carpeta de distribución.  
No dejar artefactos únicamente en directorios temporales.  
Verificar la existencia de cada archivo antes de informar que fue entregado.  
Si el entorno de ejecución no dispone de acceso a esta carpeta, identificar el bloqueo y conservar los artefactos en una ubicación persistente disponible hasta que puedan transferirse.  

#### C170 · D12 §19. Política de resolución autónoma

No detenerte ante problemas técnicos ordinarios.  
Si una dependencia falla, resolverla.  
Si una compilación falla, corregirla.  
Si una biblioteca no está disponible, buscar una alternativa gratuita.  
Si una imagen está incompleta, reconstruirla.  
Si una integración falla, diagnosticarla.  
Si una prueba falla, corregir la implementación.  
Si un modelo no permite ejecutar Android, investigar otros modelos.  
Si una tarea está bloqueada, continuar con las tareas independientes.  
No solicitar autorización para decisiones técnicas ordinarias.  
Solicitar intervención únicamente cuando exista una dependencia física, una credencial indispensable, una autorización de publicación, una operación destructiva o una restricción legal o de seguridad. ⟦E01§7 y §11: enmendado en lo que es actividad ordinaria (publicar, desplegar, DNS); se mantiene el límite sobre lo demás (costos, operaciones destructivas, credenciales, seguridad)⟧  
No afirmar que se está trabajando en segundo plano si no existe un proceso real de ejecución.  

#### C171 · D12 §20. Prohibición de costos

Todo el desarrollo debe mantenerse sin costos adicionales para el propietario.  
Utilizar:  

* Android AOSP.  
* Software libre.  
* Herramientas gratuitas.  
* Compilación local.  
* QEMU.  
* Repositorios de código abierto.  
* Infraestructura gratuita.  
* Cloudflare Pages dentro de sus límites gratuitos.  

No contratar servicios.  
No utilizar APIs de pago.  
No registrar medios de pago.  
No generar facturación automática.  

#### C172 · D12 §21. Definición de producto terminado para la versión 0.4.1

La versión 0.4.1 se considerará terminada como lanzamiento experimental únicamente cuando:  

* Exista una imagen Android real.  
* La imagen pueda descargarse.  
* La imagen arranque en la plataforma de laboratorio declarada.  
* La interfaz Smart TV sea funcional.  
* Las funcionalidades mínimas hayan superado sus pruebas.  
* El reproductor multimedia funcione.  
* El reproductor IPTV funcione.  
* El instalador pueda preparar el medio correspondiente a la plataforma validada.  
* Existan hashes reales.  
* Exista un catálogo funcional.  
* Exista documentación de instalación.  
* Existan registros de pruebas.  
* Exista un paquete de distribución.  
* El sitio web local muestre correctamente la versión.  
* Los botones de descarga funcionen.  
* Las restricciones de compatibilidad estén documentadas.  
* No existan errores críticos abiertos dentro del alcance de esta versión.  

No exigir certificación física de televisores como condición para liberar una versión Alpha de laboratorio.  
La certificación física será una condición independiente para declarar que USBTV cumple su objetivo final de transformar televisores antiguos.  

#### C173 · D12 §22. Informe final obligatorio

Al finalizar, entregar un informe que contenga:  

* Versión construida.  
* Base Android utilizada.  
* Arquitecturas soportadas.  
* Archivos generados.  
* Ubicación física.  
* Tamaños.  
* SHA-256.  
* Funcionalidades implementadas.  
* Funcionalidades verificadas.  
* Resultados de arranque.  
* Resultados multimedia.  
* Resultados IPTV.  
* Resultados del instalador.  
* Estado del sitio.  
* Evidencias de ejecución.  
* Limitaciones demostradas.  
* Errores corregidos.  
* Bloqueos externos imprescindibles.  

No entregar un informe que sustituya al producto.  
El informe debe acompañar los archivos ejecutables, no reemplazarlos.  

#### C174 · D12 §23. Orden final de ejecución

No respondas con otro plan de trabajo.  
No respondas únicamente con una descripción de las limitaciones.  
No te limites a actualizar la documentación.  
No te limites a modificar el sitio promocional.  
No suspendas ninguno de los desarrollos existentes.  
Comienza inmediatamente a auditar, construir, compilar, integrar, ejecutar, probar y corregir USBTV OS 0.4.1.  
Entrega una versión experimental real, descargable y utilizable en la plataforma efectivamente validada.  
Continúa paralelamente investigando la ejecución directa desde USB en televisores LCD antiguos.  
Si existe un impedimento real que imposibilite completar una tarea, presenta la evidencia técnica, conserva los avances y resuelve todas las tareas independientes.  
No inventes resultados para aparentar cumplimiento.  
El proyecto no debe permanecer indefinidamente en investigación sin generar versiones utilizables.  
Quiero un producto que evolucione mediante entregas reales, no un proyecto que acumule promesas de desarrollo.  
USBTV.win — Un USB. Una segunda vida para tu televisor.  

### D13 · Portal de bienvenida, identidad digital e integración funcional

Fecha: 2026-12-03T00:39Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr1NWWUE6S1sLaG5UWe32NcT` · Fuente literal: `governance/fuentes/D13.txt`

En relacion al diseño del front end haremos algunos cambios:  

Portal de bienvenida, identidad digital, integración funcional y desarrollo profesional  

#### C175 · D13 §1. Mandato principal

Actúa como una oficina profesional de desarrollo tecnológico, diseño digital, experiencia de usuario, dirección artística, arquitectura de software, ingeniería de sistemas y marketing de productos tecnológicos.  
Tu responsabilidad consiste en diseñar, desarrollar, implementar, integrar, probar y entregar un portal de bienvenida moderno, original, profesional y completamente funcional para USBTV.  
El portal debe presentar USBTV como un producto tecnológico cuyo objetivo es transformar televisores LCD y LED antiguos en Smart TV basados en Android mediante un pendrive USB convencional conectado directamente al televisor.  
No convertir el portal principal en una página de documentación técnica, un laboratorio de investigación o un listado de limitaciones.  
La investigación, compatibilidad y documentación deben permanecer disponibles, pero no dominar la experiencia comercial de bienvenida.  
No suspender, eliminar ni abandonar ningún desarrollo existente del ecosistema USBTV.  

#### C176 · D13 §2. Arquitectura de dominios

Establecer dos plataformas claramente diferenciadas.  
Portal principal  
https://usbtv.win  
Responsabilidades:  

* Bienvenida al producto.  
* Identidad de marca.  
* Presentación comercial.  
* Propuesta de valor.  
* Experiencia visual.  
* Presentación de funcionalidades.  
* Explicación del funcionamiento.  
* Beneficios para el usuario.  
* Sostenibilidad tecnológica.  
* Información sobre versiones.  
* Acceso a la plataforma de instalación.  

Plataforma funcional  
https://app.usbtv.win ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
Responsabilidades:  

* Instalación.  
* Descargas.  
* Selección de fabricantes.  
* Selección de modelos.  
* Compatibilidad.  
* USBTV Installer.  
* USBTV OS.  
* USBTV Guardian.  
* Actualizaciones.  
* Diagnóstico.  
* Documentación técnica.  
* Configuración.  
* Herramientas existentes.  

La plataforma funcional ya existente debe conservarse.  
Antes de realizar modificaciones, inspeccionar su implementación, verificar sus rutas, identificar sus funcionalidades y generar un respaldo.  
No reconstruirla innecesariamente ni eliminar funcionalidades operativas.  

#### C177 · D13 §3. Botón principal de instalación

El portal usbtv.win debe incorporar un botón principal denominado:  
Instalar USBTV  
Este botón deberá dirigir al usuario directamente a:  
https://app.usbtv.win ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
El enlace deberá funcionar desde:  

* Menú principal.  
* Sección de bienvenida.  
* Sección de funcionamiento.  
* Sección de funcionalidades.  
* Menú móvil.  
* Llamado a la acción final.  

No utilizar botones ficticios, enlaces vacíos, ventanas simuladas ni redirecciones hacia páginas inexistentes.  
Verificar mediante Playwright que el botón conduce efectivamente al dominio funcional.  
El botón representa el acceso a la plataforma de instalación, no una garantía de compatibilidad universal con cualquier televisor.  

#### C178 · D13 §4. Integración obligatoria de una oficina profesional de diseño digital

Instalar, configurar e integrar los siguientes componentes de código abierto:  
UI UX Pro Max  
Repositorio oficial:  
https://github.com/nextlevelbuilder/ui-ux-pro-max-skill  
Avoid AI Design  
Repositorio:  
https://github.com/funboy322/avoid-ai-design  
Ambos componentes deberán trabajar de manera complementaria, formando parte del proceso permanente de diseño y desarrollo frontend.  
No limitarse a descargar los repositorios o mencionar sus capacidades.  
Inspeccionar sus instrucciones oficiales, requisitos, licencias, mecanismos de instalación, configuración y compatibilidad con el entorno de desarrollo.  
Implementar los componentes utilizando los mecanismos efectivamente soportados por cada repositorio.  
No inventar comandos, hooks, configuraciones o funcionalidades que no existan.  
Si una integración directa no está soportada, implementar una adaptación local equivalente, documentando claramente su funcionamiento y sus diferencias respecto de la herramienta original.  

#### C179 · D13 §5. Jerarquía de responsabilidades

UI UX Pro Max — Dirección de experiencia de usuario  
Responsable de:  

* Investigación de usuarios.  
* Experiencia de usuario.  
* Arquitectura de información.  
* Accesibilidad.  
* Usabilidad.  
* Navegación.  
* Diseño de interacciones.  
* Sistemas de diseño.  
* Jerarquía visual.  
* Diseño responsive.  
* Legibilidad.  
* Consistencia funcional.  
* Optimización de conversiones.  
* Reducción de fricción.  
* Diseño de componentes.  
* Validación de recorridos de usuario.  

Avoid AI Design — Dirección artística  
Responsable de:  

* Originalidad visual.  
* Identidad de marca.  
* Dirección artística.  
* Composición.  
* Selección tipográfica.  
* Paleta cromática.  
* Ritmo visual.  
* Personalidad gráfica.  
* Diferenciación competitiva.  
* Narrativa visual.  
* Calidad estética.  
* Eliminación de patrones genéricos asociados al diseño generado por inteligencia artificial.  

Avoid AI Design tendrá autoridad para rechazar propuestas estéticas genéricas de UI UX Pro Max, siempre que sus correcciones no perjudiquen la accesibilidad, usabilidad, rendimiento o funcionalidad.  
Arquitecto de software — Dirección técnica  
Responsable de:  

* Arquitectura del frontend.  
* Integración entre dominios.  
* Seguridad.  
* Rendimiento.  
* Calidad del código.  
* Mantenibilidad.  
* Compatibilidad.  
* Automatización.  
* Despliegue.  
* Pruebas.  
* Integración con los componentes USBTV.  

Director de producto — Validación final  
Responsable de garantizar que todas las decisiones contribuyan al objetivo principal:  
Transformar televisores antiguos en Smart TV basados en Android utilizando un pendrive USB convencional, en los equipos técnicamente compatibles.  
Ninguna decisión estética podrá alterar el propósito del producto.  

#### C180 · D13 §6. Protocolo obligatorio de diseño

Para cada proyecto, página o rediseño importante, ejecutar el siguiente proceso:  

1. Investigar referentes visuales relacionados con el producto.  
2. Analizar experiencias digitales de productos tecnológicos.  
3. Identificar patrones visuales saturados o genéricos.  
4. Generar tres propuestas estéticas sustancialmente diferentes.  
5. Evaluar las propuestas mediante UI UX Pro Max.  
6. Auditar su originalidad mediante Avoid AI Design.  
7. Seleccionar una identidad visual propia.  
8. Documentar las decisiones.  
9. Implementar la interfaz.  
10. Ejecutar pruebas funcionales.  
11. Obtener capturas reales mediante Playwright.  
12. Auditar visualmente las capturas.  
13. Auditar el código.  
14. Corregir las deficiencias.  
15. Ejecutar hasta cinco iteraciones de perfeccionamiento.  
16. Validar el resultado final.  

No entregar únicamente propuestas conceptuales.  
Las propuestas deben culminar en una implementación real.  
Si después de cinco iteraciones existen errores críticos de funcionalidad, accesibilidad o seguridad, corregirlos antes de aprobar el resultado.  

#### C181 · D13 §7. Sistema de diseño independiente

Crear y mantener un archivo `DESIGN.md` independiente para cada plataforma.  
El documento deberá incluir:  

* Concepto creativo.  
* Identidad visual.  
* Personalidad de marca.  
* Referentes investigados.  
* Propuestas evaluadas.  
* Justificación de la propuesta seleccionada.  
* Tipografía.  
* Paleta cromática.  
* Sistema de espaciado.  
* Retícula.  
* Composición.  
* Iconografía.  
* Fotografía.  
* Ilustraciones.  
* Animaciones.  
* Componentes.  
* Estados interactivos.  
* Accesibilidad.  
* Comportamiento responsive.  
* Reglas de diseño.  
* Patrones prohibidos.  
* Resultados de auditorías.  
* Historial de decisiones.  

Mantener coherencia de marca entre usbtv.win y app.usbtv.win, sin obligar a que ambas plataformas utilicen exactamente la misma composición. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
El portal comercial debe ser expresivo y atractivo.  
La plataforma funcional debe priorizar claridad, eficiencia y facilidad de instalación.  

#### C182 · D13 §8. Eliminación de diseños genéricos de inteligencia artificial

Avoid AI Design deberá detectar y corregir patrones visuales genéricos, incluyendo:  

* Composiciones repetitivas.  
* Exceso de tarjetas.  
* Cuadrículas sin intención visual.  
* Gradientes decorativos innecesarios.  
* Fondos morados o azules utilizados por defecto.  
* Exceso de bordes redondeados.  
* Glassmorphism sin propósito.  
* Sombras excesivas.  
* Iconografía repetitiva.  
* Tipografías seleccionadas automáticamente sin criterio.  
* Textos comerciales genéricos.  
* Ilustraciones sin relación con el producto.  
* Animaciones innecesarias.  
* Secciones visualmente idénticas.  
* Espacios vacíos sin intención.  
* Apariencia de dashboard administrativo en páginas comerciales.  
* Diseños que parecen plantillas generadas automáticamente.  

No prohibir indiscriminadamente estos recursos cuando exista una justificación estética o funcional.  
El objetivo es eliminar su utilización automática, repetitiva y carente de identidad.  
No permitir que diferentes proyectos terminen utilizando la misma composición, tipografía, paleta cromática o estructura visual por defecto.  

#### C183 · D13 §9. Hooks y automatización de auditorías

Configurar los hooks de Avoid AI Design utilizando los mecanismos disponibles en el repositorio y en el entorno de desarrollo.  
Las auditorías deberán ejecutarse después de modificaciones relevantes del frontend.  
Incluir, cuando sea técnicamente viable:  

* Modificaciones de HTML.  
* Modificaciones de CSS.  
* Modificaciones de JavaScript.  
* Modificaciones de componentes.  
* Cambios de tipografía.  
* Cambios de colores.  
* Cambios de composición.  
* Incorporación de nuevas páginas.  
* Cambios en componentes interactivos.  

Integrar controles mediante hooks nativos, scripts locales, Git hooks o mecanismos equivalentes gratuitos.  
Cuando una auditoría detecte una deficiencia, generar un registro, corregirla y volver a ejecutar las pruebas.  
Verificar que los hooks realmente se ejecuten mediante una modificación controlada de prueba.  
No afirmar que la automatización funciona sin evidencia de ejecución.  

#### C184 · D13 §10. Concepto creativo del portal USBTV

Desarrollar una identidad visual inspirada en:  

* Recuperación tecnológica.  
* Electrónica de consumo.  
* Diseño industrial.  
* Evolución de la televisión.  
* Transformación digital.  
* Economía circular.  
* Minimalismo tecnológico.  
* Innovación accesible.  

El portal debe transmitir que USBTV representa una nueva oportunidad para un televisor que todavía funciona.  
No presentar el producto como una herramienta exclusivamente destinada a ingenieros o desarrolladores.  
El usuario debe comprender la propuesta en pocos segundos.  
Mensaje principal  
Tu televisor todavía tiene futuro.  
Mensaje complementario  
Una nueva generación de software diseñada para transformar televisores antiguos en Smart TV basados en Android, utilizando un pendrive USB.  
Eslogan  
Un USB. Una segunda vida.  
Llamado a la acción  
Instalar USBTV  

#### C185 · D13 §11. Desarrollo de tres propuestas visuales

Generar tres propuestas estéticas claramente diferenciadas antes de seleccionar el diseño definitivo.  
Propuesta A — Renacimiento tecnológico  
Inspiración en diseño industrial, electrónica clásica y transformación de productos.  
Mostrar el contraste entre un televisor antiguo y una experiencia Smart TV contemporánea.  
Propuesta B — Tecnología invisible  
Diseño editorial minimalista, centrado en el pendrive como elemento protagonista.  
Transmitir simplicidad, precisión y facilidad de uso.  
Propuesta C — Evolución digital  
Experiencia visual narrativa que represente la transición entre generaciones de televisión, desde el LCD convencional hasta Android.  
Utilizar composición dinámica y animaciones funcionales.  
Estas propuestas son puntos de partida creativos, no plantillas obligatorias.  
La dirección artística podrá reemplazarlas por alternativas superiores debidamente justificadas.  
Evaluar originalidad, accesibilidad, claridad, rendimiento, identidad y capacidad de comunicar el producto.  
Seleccionar una propuesta e implementarla completamente.  

#### C186 · D13 §12. Estructura del portal de bienvenida

Sección 1 — Navegación principal  
Incorporar:  

* Logotipo USBTV.  
* Inicio.  
* Cómo funciona.  
* Funcionalidades.  
* Compatibilidad.  
* Sostenibilidad.  
* Preguntas frecuentes.  
* Instalar USBTV.  

Mantener una navegación clara, compacta y adaptable a dispositivos móviles.  
Sección 2 — Hero principal  
Construir una experiencia visual de alto impacto.  
Representar:  

* Un televisor LCD antiguo.  
* Un pendrive USB convencional.  
* La transformación hacia una interfaz Android para televisión.  

Utilizar recursos visuales originales, optimizados y almacenados localmente.  
La representación deberá identificarse como concepto tecnológico cuando no corresponda a una demostración física verificada.  
Incorporar el mensaje principal y el botón Instalar USBTV.  
Sección 3 — Cómo funciona  
Explicar visualmente el recorrido objetivo:  

1. Selecciona tu televisor.  
2. Descarga USBTV.  
3. Prepara tu pendrive.  
4. Conéctalo al televisor.  
5. Inicia la experiencia Smart TV en equipos compatibles.  

Evitar explicaciones excesivamente técnicas en esta sección.  
Incorporar acceso directo a la plataforma funcional.  
Sección 4 — Funcionalidades  
Presentar un catálogo visual y comercial de las capacidades del producto.  
Incluir:  

* Sistema operativo Android personalizado.  
* Interfaz Smart TV.  
* Televisión por Internet.  
* Reproducción multimedia.  
* Canales nacionales e internacionales autorizados.  
* Aplicaciones Android compatibles.  
* Navegación por Internet.  
* Control remoto.  
* Explorador de archivos.  
* Configuración del sistema.  
* Actualizaciones.  
* Seguridad.  
* Optimización para hardware antiguo.  
* Diagnóstico.  
* Recuperación.  

Cada funcionalidad deberá mostrar su estado real.  
Diferenciar entre funcionalidades disponibles, verificadas en laboratorio, experimentales, dependientes del hardware y futuras.  
No presentar funcionalidades planificadas como disponibles.  
Sección 5 — Transformación visual  
Crear una experiencia gráfica que muestre el concepto antes y después.  
Antes:  

* Televisor convencional.  
* Funcionalidades originales.  
* Interfaz tradicional.  

Después:  

* Interfaz USBTV.  
* Entorno Android.  
* Aplicaciones compatibles.  
* Contenido multimedia.  
* Funcionalidades inteligentes.  

Utilizar una animación liviana, una comparación interactiva o una narrativa visual original.  
No utilizar una simulación visual como evidencia de compatibilidad física.  
Sección 6 — Compatibilidad  
Presentar la investigación de compatibilidad con fabricantes como:  

* Samsung.  
* LG.  
* Sony.  
* Philips.  
* Panasonic.  
* Toshiba.  
* Sharp.  
* TCL.  
* Hisense.  
* Otros fabricantes.  

Incorporar un botón denominado:  
Comprobar mi televisor  
Dirigir al usuario a la sección correspondiente de la plataforma funcional, utilizando una ruta previamente verificada.  
Si no existe una ruta específica, utilizar el acceso principal de app.usbtv.win hasta implementar una ruta funcional. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
No inventar modelos compatibles.  
Sección 7 — Sostenibilidad  
Comunicar el impacto potencial del proyecto:  

* Extender la vida útil de televisores.  
* Reducir residuos electrónicos.  
* Aprovechar hardware existente.  
* Evitar reemplazos innecesarios.  
* Democratizar el acceso a tecnología.  
* Promover la economía circular.  

No inventar cifras de ahorro económico, reducción de carbono o residuos evitados.  
Sección 8 — Versión disponible  
Mostrar la información real de USBTV OS 0.4.1 Alpha cuando su construcción y validación de laboratorio hayan sido completadas.  
Incluir:  

* Versión.  
* Base Android.  
* Fecha.  
* Estado.  
* Funcionalidades.  
* Arquitecturas.  
* Nivel de validación.  
* Disponibilidad.  

Obtener estos datos desde los manifiestos reales del proyecto.  
No mantener información contradictoria entre el portal comercial y la plataforma funcional.  
Sección 9 — Preguntas frecuentes  
Responder claramente:  

* ¿Qué es USBTV?  
* ¿Necesito comprar otro televisor?  
* ¿Necesito un TV Box?  
* ¿Qué tipo de pendrive necesito?  
* ¿Funciona con USB 1.0?  
* ¿Es compatible con cualquier televisor?  
* ¿Necesito conexión a Internet?  
* ¿Puedo utilizar aplicaciones Android?  
* ¿Puedo ver televisión por Internet?  
* ¿Se modifica el firmware original?  
* ¿Cómo recupero mi televisor?  
* ¿Es gratuito?  
* ¿Cómo puedo participar en las pruebas?  

Responder según las capacidades comprobadas del producto.  
Sección 10 — Llamado a la acción final  
Utilizar un cierre visual potente.  
No reemplaces lo que todavía puede evolucionar.  
Botón:  
Instalar USBTV  
Destino:  
https://app.usbtv.win ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
Sección 11 — Footer  
Incluir:  

* USBTV.  
* Información del proyecto.  
* Funcionalidades.  
* Compatibilidad.  
* Documentación.  
* Privacidad.  
* Seguridad.  
* Plataforma de instalación.  
* Estado del desarrollo.  
* Créditos y licencias correspondientes.  

#### C187 · D13 §13. Experiencia visual y animaciones

Implementar animaciones que aporten significado a la narrativa del producto.  
Considerar:  

* Conexión visual del pendrive.  
* Transición entre generaciones de televisión.  
* Aparición progresiva de funcionalidades.  
* Transformación de la interfaz.  
* Desplazamiento narrativo.  
* Microinteracciones.  
* Estados de botones.  
* Transiciones suaves.  

Priorizar CSS, SVG y JavaScript nativo cuando sean suficientes.  
Evitar dependencias innecesarias.  
Respetar la preferencia del usuario de movimiento reducido.  
No sacrificar velocidad, accesibilidad o estabilidad por efectos visuales.  

#### C188 · D13 §14. Catálogo funcional sincronizado

Utilizar un archivo `FEATURES.json` como fuente de información compartida.  
Cada funcionalidad deberá contener:  

* Identificador.  
* Nombre.  
* Descripción comercial.  
* Descripción técnica.  
* Categoría.  
* Versión.  
* Estado.  
* Dependencias.  
* Arquitecturas.  
* Plataformas verificadas.  
* Evidencia de pruebas.  
* Última actualización.  

El portal principal deberá presentar esta información de manera comercial y comprensible.  
La plataforma funcional deberá mostrar su detalle técnico.  
Evitar mantener manualmente dos catálogos que puedan contradecirse.  

#### C189 · D13 §15. Continuidad de USBTV OS 0.4.1

El rediseño del portal no debe sustituir ni detener la construcción del producto.  
Continuar desarrollando USBTV OS 0.4.1 Alpha.  
Auditar y reutilizar los componentes existentes de las versiones anteriores.  
Construir una imagen Android real, ejecutable y descargable, con validación de laboratorio.  
La versión experimental deberá incorporar como mínimo:  

* Arranque Android.  
* Interfaz Smart TV.  
* Navegación funcional.  
* Reproducción multimedia.  
* Reproductor IPTV.  
* Configuración básica.  
* Explorador de archivos.  
* Información del dispositivo.  
* Diagnóstico.  
* Gestión de almacenamiento.  
* Consulta de listas USBTV.  
* Verificación de integridad.  
* Integración con USBTV Installer.  
* Documentación.  
* Imagen descargable.  
* Procedimiento reproducible de ejecución.  

Corregir las deficiencias detectadas durante las pruebas.  
No exigir certificación física de televisores como condición para distribuir una versión experimental de laboratorio.  
No declarar compatibilidad física sin pruebas reales.  

#### C190 · D13 §16. Continuidad de todos los componentes

Mantener y fortalecer:  

* USBTV OS.  
* USBTV Boot.  
* USBTV Core.  
* USBTV Installer.  
* USBTV Guardian.  
* USBTV Update.  
* USBTV Research.  
* Aplicaciones Tizen.  
* Aplicaciones webOS.  
* Aplicaciones Android TV.  
* Portal comercial.  
* Plataforma funcional.  
* Documentación.  
* Matriz de compatibilidad.  
* Indicadores de avance.  
* Infraestructura de distribución.  

No eliminar funcionalidades existentes para simplificar el rediseño.  
No permitir que la evolución del sitio sustituya el desarrollo del sistema operativo.  
Ambas líneas deberán avanzar paralelamente.  

#### C191 · D13 §17. Integración técnica entre dominios

Verificar:  

* Disponibilidad de ambos dominios.  
* Certificados HTTPS.  
* Rutas funcionales.  
* Navegación.  
* Redirecciones.  
* Descargas.  
* Recursos estáticos.  
* Manifiestos.  
* Listas de canales.  
* Políticas de seguridad.  
* Configuración DNS existente.  
* Compatibilidad móvil.  
* Integración de versiones.  

Mantener el portal principal como punto de entrada comercial.  
Mantener app.usbtv.win como plataforma operativa. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
No modificar configuraciones DNS existentes que puedan interrumpir el servicio.  
No generar dependencias circulares ni redirecciones infinitas.  

#### C192 · D13 §18. Pruebas obligatorias mediante Playwright

Instalar y configurar Playwright utilizando herramientas gratuitas.  
Ejecutar pruebas en:  

* Chromium.  
* Firefox.  
* WebKit.  

Evaluar resoluciones representativas:  

* 360 × 800.  
* 390 × 844.  
* 768 × 1024.  
* 1024 × 768.  
* 1280 × 800.  
* 1440 × 900.  
* 1920 × 1080.  

Obtener capturas reales de:  

* Página completa.  
* Hero principal.  
* Navegación.  
* Menú móvil.  
* Funcionalidades.  
* Compatibilidad.  
* Preguntas frecuentes.  
* Footer.  
* Estados interactivos.  
* Plataforma de destino.  

Comprobar:  

* Ausencia de desbordamientos horizontales.  
* Ausencia de textos cortados.  
* Contraste.  
* Legibilidad.  
* Navegación por teclado.  
* Accesibilidad.  
* Funcionamiento de enlaces.  
* Funcionamiento de botones.  
* Ausencia de errores JavaScript.  
* Carga de recursos.  
* Redirección correcta hacia app.usbtv.win. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  

No limitarse a generar capturas.  
Inspeccionar visualmente cada resultado, identificar deficiencias y corregirlas.  

#### C193 · D13 §19. Auditoría profesional de calidad

Utilizar herramientas gratuitas y de código abierto, como:  

* Playwright.  
* Lighthouse.  
* axe-core.  
* ESLint.  
* Stylelint.  
* Validadores HTML.  
* Herramientas locales de análisis de rendimiento.  

Establecer como objetivos de calidad:  

* Rendimiento Lighthouse igual o superior a 95.  
* Accesibilidad igual o superior a 95.  
* Buenas prácticas igual o superior a 95.  
* SEO igual o superior a 95.  
* Cumplimiento de criterios aplicables de WCAG 2.2 AA.  
* Cero errores críticos de JavaScript.  
* Cero enlaces internos rotos.  
* Cero botones ficticios.  
* Cero recursos locales inexistentes.  
* Cero desbordamientos horizontales no intencionales.  

Registrar los resultados realmente obtenidos.  
No inventar puntuaciones.  
Corregir las deficiencias controlables antes de aprobar el portal.  

#### C194 · D13 §20. Seguridad y privacidad

Mantener:  

* HTTPS.  
* Content Security Policy.  
* Protección contra XSS.  
* Validación de recursos.  
* Ausencia de secretos en frontend.  
* Ausencia de rastreadores.  
* Ausencia de cookies innecesarias.  
* Ausencia de analítica invasiva.  
* Ausencia de dependencias comerciales.  
* Protección de las rutas de descarga.  
* Verificación de integridad.  

Almacenar localmente tipografías, iconos, imágenes y demás recursos cuando sus licencias lo permitan.  
No incorporar servicios externos que comprometan la privacidad o generen costos.  

#### C195 · D13 §21. Posicionamiento SEO

Optimizar el portal para búsquedas relacionadas con:  

* Convertir LCD en Smart TV.  
* Convertir televisor antiguo en Smart TV con USB.  
* Android para televisores antiguos.  
* Smart TV mediante pendrive.  
* Sistema operativo Android para TV.  
* Recuperar televisores antiguos.  
* Smart TV sin TV Box.  
* USBTV.  
* USBTV OS.  
* Reutilización tecnológica.  

Implementar:  

* Metadatos.  
* Open Graph.  
* Sitemap.  
* Robots.txt.  
* Etiquetas semánticas.  
* Datos estructurados cuando corresponda.  
* URLs claras.  
* Canonical.  
* Optimización de imágenes.  
* Descripciones originales.  

No utilizar afirmaciones engañosas sobre compatibilidad para mejorar el posicionamiento.  

#### C196 · D13 §22. Estructura de almacenamiento

Todo el desarrollo deberá quedar almacenado en:  
`[carpeta maestra USBTV del propietario]`  
Organizar los componentes sin eliminar ni sobrescribir desarrollos existentes sin respaldo.  
Incorporar una estructura equivalente a:  

* `portal/`  
* `platform/`  
* `design-office/`  
* `design-office/ui-ux-pro-max/`  
* `design-office/avoid-ai-design/`  
* `design-office/hooks/`  
* `design-office/audits/`  
* `design-office/references/`  
* `design-office/proposals/`  
* `tests/`  
* `screenshots/`  
* `reports/`  
* `releases/`  
* `docs/`  
* `backups/`  

Mantener un `DESIGN.md` independiente para cada plataforma.  
Registrar versiones y referencias de los repositorios incorporados.  
Si la estructura actual utiliza otra organización, adaptarla sin duplicar innecesariamente los componentes.  

#### C197 · D13 §23. Restricción económica absoluta

Utilizar exclusivamente herramientas gratuitas y de código abierto.  
No contratar:  

* Servicios de diseño.  
* APIs comerciales.  
* Generadores de imágenes de pago.  
* Tipografías comerciales.  
* Plantillas premium.  
* Infraestructura adicional.  
* Servicios de analítica.  
* Suscripciones.  
* Herramientas con facturación automática.  

Utilizar Cloudflare Pages y la infraestructura existente dentro de sus límites gratuitos.  
No registrar medios de pago ni modificar unilateralmente la restricción económica.  

#### C198 · D13 §24. Despliegue y protección del servicio existente

Construir y validar el nuevo portal localmente.  
Generar un respaldo de la versión existente.  
Preparar un despliegue reversible.  
Verificar que el nuevo portal no afecte la plataforma funcional.  
Si existe autorización de despliegue y acceso operativo a la infraestructura, publicar el portal en: ⟦E01§7: enmendado; actividad ordinaria autorizada de forma general (R054, R055). Persisten los límites de E01§11⟧  
https://usbtv.win  
Mantener disponible:  
https://app.usbtv.win ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
Después del despliegue, ejecutar nuevamente las pruebas funcionales y visuales contra los dominios públicos.  
Si no existe autorización o acceso, dejar el paquete de despliegue completamente preparado e identificar la intervención mínima necesaria. ⟦E01§7: enmendado; actividad ordinaria autorizada de forma general (R054, R055). Persisten los límites de E01§11⟧  
No declarar publicado un sitio que solamente funciona localmente.  

#### C199 · D13 §25. Entregables obligatorios

Entregar:  

1. Portal comercial completamente desarrollado.  
2. Integración funcional con app.usbtv.win. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
3. UI UX Pro Max instalado y configurado.  
4. Avoid AI Design instalado y configurado.  
5. Hooks operativos y verificados.  
6. Tres propuestas estéticas documentadas.  
7. Identidad visual definitiva.  
8. DESIGN.md del portal.  
9. DESIGN.md de la plataforma funcional.  
10. Código fuente.  
11. Catálogo funcional sincronizado.  
12. Capturas reales de Playwright.  
13. Informe de accesibilidad.  
14. Informe de rendimiento.  
15. Informe de seguridad.  
16. Informe de auditoría visual.  
17. Registro de iteraciones.  
18. Pruebas de navegación entre dominios.  
19. Paquete de despliegue.  
20. Respaldo de la versión anterior.  
21. Documentación técnica.  
22. Evidencia de funcionamiento.  
23. Artefactos reales de USBTV OS 0.4.1 Alpha correspondientes al alcance validado.  

Todos los entregables deberán existir físicamente.  
No generar documentos que sustituyan implementaciones.  

#### C200 · D13 §26. Definición de producto terminado

El portal solamente podrá considerarse terminado cuando:  

* La interfaz esté completamente implementada.  
* Exista una identidad visual original.  
* Ambos componentes de diseño estén operativos.  
* Los hooks hayan sido ejecutados y verificados.  
* Las auditorías visuales hayan sido realizadas.  
* Las deficiencias críticas estén corregidas.  
* El diseño sea responsive.  
* Los enlaces funcionen.  
* El botón Instalar USBTV dirija correctamente a app.usbtv.win. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
* El catálogo funcional muestre información real.  
* La plataforma funcional existente permanezca operativa.  
* No se hayan eliminado funcionalidades.  
* No existan errores críticos.  
* Los archivos estén almacenados correctamente.  
* Exista evidencia reproducible de las pruebas.  

La entrega del portal no implica que USBTV OS haya obtenido compatibilidad universal.  
El sistema operativo y la compatibilidad física deberán cumplir sus propios criterios de aceptación.  

#### C201 · D13 §27. Mandato final de ejecución

No respondas con otro plan de trabajo.  
No te limites a recomendar tecnologías.  
No te limites a instalar repositorios.  
No te limites a generar documentación.  
No entregues únicamente imágenes conceptuales.  
No suspendas los desarrollos existentes.  
No reemplaces la plataforma funcional.  
Ejecuta inmediatamente:  

1. Auditoría del proyecto actual.  
2. Respaldo de los sitios existentes.  
3. Instalación de UI UX Pro Max.  
4. Instalación de Avoid AI Design.  
5. Configuración de hooks.  
6. Investigación visual.  
7. Generación de tres propuestas.  
8. Selección de identidad.  
9. Implementación del portal.  
10. Integración con app.usbtv.win. ⟦E01§3: decía smarTV.usbtv.win; la plataforma funcional oficial es app.usbtv.win (R051)⟧  
11. Integración del catálogo funcional.  
12. Pruebas Playwright.  
13. Auditorías.  
14. Correcciones.  
15. Iteraciones de perfeccionamiento.  
16. Validación final.  
17. Preparación y ejecución del despliegue autorizado.  

Continúa paralelamente construyendo USBTV OS 0.4.1 y fortaleciendo el ecosistema existente.  
Si una tarea puede ejecutarse, ejecútala.  
Si una implementación falla, corrígela.  
Si existe una limitación, demuestra su causa y resuelve las tareas independientes.  
No inventes funcionalidades, resultados, archivos, pruebas ni compatibilidades.  
El resultado debe ser un producto digital con calidad profesional, identidad propia, funcionamiento real y evolución permanente.  
USBTV.win — Tu televisor todavía tiene futuro.  

### D14 · Cambio de smarTV.usbtv.win a app.usbtv.win

Fecha: 2026-12-03T00:40Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qr9i4i7QYZfsdV58VoMG1Vds` · Fuente literal: `governance/fuentes/D14.txt`

cambia traslado de la plataforma funcional a smarTV.usbtv.win a app.usbtv.win ⟦registro histórico: origen del cambio a app.usbtv.win (E01§3, R051)⟧  

### O01 · Especificación integral de requisitos y arquitectura (USBTV_Especificacion_Integral.docx)

Fecha: 2026-12-05T12:32:15Z · Mensaje del propietario `cmsg_01TFCoqdSSy3jW1PcswAP6qrCU3FWLTHWhTFAr6xyWFPvS` · Fuente literal: `governance/fuentes/O01.txt`

Especificación integral de requisitos y arquitectura  

Un USB. Una segunda vida.  

Línea base consolidada • USBTV 1.0 Alpha • 5 de diciembre de 2026  

Portal institucional: https://usbtv.win  
Plataforma funcional: https://app.usbtv.win  
Repositorio de referencia: https://github.com/Artisarq/usbtv-platform  
Presupuesto adicional: USD 0  

Documento normativo para agentes de desarrollo, arquitectura, calidad y auditoría. Consolida la directiva de 100 secciones y su enmienda de 20 secciones, presentes en la conversación. No constituye certificación de implementación ni inspección del repositorio.  

Índice de contenido  

#### C202 · O01 §1. Alcance y reglas de gobierno

#### C203 · O01 §2. Catálogo normativo y trazabilidad (100 secciones + 20 enmiendas)

#### C204 · O01 §3. Historias de usuario y aceptación

#### C205 · O01 §4. Arquitectura y diagramas

#### C206 · O01 §5. Modelo de datos conceptual, lógico y físico

#### C207 · O01 §6. Indicadores, pruebas y puertas de calidad

#### C208 · O01 §7. Entregables, versiones y cierre

1. Alcance y reglas de gobierno  

Transformar televisores LCD/LED originalmente no Smart mediante un pendrive pasivo conectado directamente al USB, ejecutando Android personalizado sobre el procesador original. USB 1.0 y superiores son objetivos de investigación, no compatibilidad garantizada. No se admite hardware externo HDMI, procesamiento remoto ni simulación como sustituto. La misión ambiental es prolongar la vida útil y reducir residuos prematuros.  

El propietario no autoriza cambios de alcance, objetivos, restricciones ni criterios de aceptación hasta que el proyecto esté LISTO. El agente decide autónomamente la implementación, sin pedir OK para tareas ordinarias. No puede generar costos, eludir permisos, exponer secretos ni realizar operaciones destructivas o modificaciones permanentes de firmware sin consentimiento específico. Ante impedimentos reales, documentar y continuar tareas independientes.  

Fuentes: directiva maestra de 100 secciones y enmienda de 20 secciones de esta conversación. Los diseños de datos, identificadores de prueba y umbrales adicionales de este documento son especificaciones propuestas, no resultados observados. Las cifras históricas requieren auditoría.  

2. Catálogo normativo y matriz de trazabilidad  

S001–S100 corresponden uno a uno a las secciones originales. Tipo F: funcional; NF: no funcional; G: gobierno/restricción. Cada fila define obligación y prueba de aceptación T con el mismo número. Estado inicial de verificación: no auditado. Todas son obligatorias; las capacidades dependientes de hardware requieren evidencia por plataforma.  

S001–S010  

  -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                                          Aceptación / evidencia  
  ------------- ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------  
  S001 / NF/G   Autoridad: Conservar USBTV_MASTER_DIRECTIVE.md como única línea base; prohibir cambios de alcance.                                                                                             T001: Comparar con copia independiente y rechazar divergencias.  

  S002 / NF/G   Equipo: Cubrir ingeniería AOSP, electrónica, seguridad, QA, diseño, sostenibilidad y competencia; no simular agentes.                                                                          T002: Inventario de roles y evidencias reales.  

  S003 / NF/G   Objetivo: Android desde pendrive pasivo directo en LCD/LED no Smart con hardware original; investigar USB 1.0+.                                                                                T003: Demostración física reproducible por modelo.  

  S004 / NF/G   Sustitutos: Prohibir TV Box, Chromecast, Raspberry Pi, HDMI externo, PC permanente, teléfono, nube y HTML como sustitutos.                                                                     T004: Inspección del montaje y ejecución local.  

  S005 / NF/G   Misión: Reutilización, economía circular, inclusión, gratuidad e innovación abierta.                                                                                                           T005: Portal comunica propósito y distingue impacto potencial de real.  

  S006 / NF/G   Costo: USD 0 adicional; sin tarjetas, suscripciones, APIs pagadas ni sobreconsumo facturable.                                                                                                  T006: Auditoría de cuotas y facturación cero.  

  S007 / NF/G   Conservación: Auditar, respaldar y probar antes de cambiar; no reiniciar ni eliminar componentes.                                                                                              T007: Diff, respaldo y regresión aprobada.  

  S008 / NF/G   Gobernanza: Mantener constitución, contrato, requisitos, aceptación, cambios, costos, AGENTS, CLAUDE y registros de decisiones, riesgos, evidencia, entregables, estado y próximas acciones.   T008: Archivos no vacíos, coherentes y versionados.  

  S009 / NF/G   Requisitos protegidos: Mantener R001–R062 con implementación, pruebas, estado y evidencia.                                                                                                     T009: Matriz completa sin identificadores huérfanos.  

  S010 / NF/G   Protección: SHA-256, copia independiente, permisos y ramas protegidas cuando sean gratuitos; sin autoaprobación.                                                                               T010: Cambio no autorizado rechazado en prueba controlada.  
  -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S011–S020  

  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                                                                                                                  Aceptación / evidencia  
  ------------- ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------  
  S011 / NF/G   Componentes: Conservar Portal, Builder, Core, Installer, Entry Launcher, Boot Manager, HAL, OS, Android Launcher, Guardian, Update, Recovery, Research, Security, Lab, Design Office, Environmental Impact, Knowledge Base, Competitive Intelligence y Quality Gate.   T011: Inventario de 20 componentes y contratos.  

  S012 / NF/G   Recorrido: Portal → app → modelo/variante → perfil → configuración → descarga → PC prepara USB → TV reconoce → lanzador → kernel → Android → control remoto → recuperación.                                                                                            T012: E2E con evidencia por etapa; separar laboratorio de físico.  

  S013 / NF/G   Lanzadores: Distinguir Entry Launcher previo a Android, Boot Manager y Android Launcher gráfico.                                                                                                                                                                       T013: Pruebas separadas de ejecución, arranque e interfaz.  

  S014 / NF/G   Auditoría: Contrastar repositorio, dominios y archivos locales; verificar 19 TV, 10 familias, 5 binarios compilados, 4 emulados, 2 imágenes, 4 apps, 298 pruebas web y ceros físicos históricos.                                                                       T014: Informe con inventario y diferencias, sin asumir cifras actuales.  

  S015 / NF/G   Arquitectura: Diagramar componentes, dependencias, datos, instalación, arranque, distribución, seguridad y recuperación.                                                                                                                                               T015: Diagramas versionados y análisis de impacto.  

  S016 / F      Compatibilidad: Registrar fabricante, modelo, variante, año, placa, SoC, ABI, RAM, almacenamiento, firmware, bootloader, USB, GPU, pantalla, audio, remoto, red, mecanismo, perfil y evidencia.                                                                        T016: Esquema validado; PC no cuenta como TV.  

  S017 / F      Estados: Separar investigación, identificación, candidato, documentado, prototipo, emulación, ejecución física, kernel, Android, parcial, integral, incompatibilidad demostrada y autorización adicional.                                                              T017: Transiciones respaldadas por evidencia; desconocido no equivale a incompatible.  

  S018 / F      Arranque externo: Investigar ejecución autorizada, Linux embebido, RAM, chainload reversible, diagnóstico y recuperación oficial.                                                                                                                                      T018: Prototipos o evidencia; sin modificación persistente no autorizada.  

  S019 / F      Tecnologías: Investigar U-Boot, MBoot, ATF, Device Tree, BSP, toolchains, ABI, USB, filesystem, gráficos y carga modular.                                                                                                                                              T019: Resultado nuevo verificable por ciclo.  

  S020 / F      Fabricantes: Samsung, LG, Sony, Panasonic, Philips, TCL, Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo, Hisense, OEM, MStar y MediaTek; sin corte arbitrario de año.                                                                                                     T020: Registros sustentados, prioridad no Smart.  
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S021–S030  

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo   Requisito obligatorio                                                                                                                                                                    Aceptación / evidencia  
  ----------- ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------  
  S021 / F    Piloto: Samsung UN28F4000AG 2013, 28 pulgadas; verificar variante, placa, SoC, RAM, firmware, USB, audio, video, remoto y recuperación.                                                  T021: Perfil con fuentes y desconocidos explícitos; continuar otras familias.  

  S022 / F    USB: Evaluar Low/Full Speed, USB 2/3, almacenamiento, latencia, alimentación, filesystem y firmware; Full Speed máximo teórico 12 Mbit/s.                                                T022: Benchmark por plataforma; no inferir ejecución por reconocimiento.  

  S023 / F    Entry Launcher: Identificar dispositivo, arquitectura, memoria, perfil, integridad, autenticidad, mecanismo, errores y recuperación.                                                     T023: Binario específico y prueba en entorno declarado; no APK universal.  

  S024 / F    Boot Manager: Seleccionar perfil/kernel, validar, preparar memoria, almacenamiento, ramdisk, entorno y recuperación.                                                                     T024: Registro de arranque y fallo controlado.  

  S025 / F    HAL: Adaptar CPU, RAM, pantalla, GPU, framebuffer, audio, USB, almacenamiento, remoto, Ethernet, Wi-Fi y energía.                                                                        T025: Prueba por controlador y licencia.  

  S026 / F    OS: Android 12 AOSP como base inicial histórica; kernel, ramdisk, filesystem, servicios, HAL, gráficos, multimedia, memoria, audio, red, launcher, Guardian, Update y Recovery reales.   T026: Imagen arranca y servicios declarados pasan pruebas.  

  S027 / F    Arquitecturas: Investigar x86_64, ARM64, ARM32, ARMv7, ARMv6 y MIPS; versiones AOSP alternativas con riesgos documentados.                                                               T027: Matriz distingue binario nativo de Android completo.  

  S028 / F    Optimización: Evaluar 64/128/256/512 MB y 1/2 GB; servicios mínimos, compresión, ZRAM, caché, carga modular, solo lectura, decodificación y resolución adaptativa.                       T028: Medir RAM, CPU, arranque, tamaño, FPS, descartes, audio y estabilidad.  

  S029 / F    Multimedia: Video, audio, fotos, subtítulos, explorador, listas, formatos y reproducción local.                                                                                          T029: Prueba sostenida por formato; un cuadro no basta.  

  S030 / F    Smart TV: IPTV M3U/M3U8/HLS, favoritos, búsqueda, categorías, EPG autorizado, APK compatibles, permisos, navegador, red, teclado, configuración y recuperación.                          T030: Pruebas por función; no prometer DRM/Google Play sin certificación.  
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S031–S040  

  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo   Requisito obligatorio                                                                                                                                                          Aceptación / evidencia  
  ----------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ ---------------------------------------------------------------------------  
  S031 / F    Remoto: Flechas, selección, retroceso, volumen, canales, accesos, reproducción y teclado virtual.                                                                              T031: Prueba física de remoto separada de teclado.  

  S032 / F    Catálogo: FEATURES.json con ID, nombre, descripción, categoría, versión, arquitectura, plataforma, dependencias, estado, nivel, evidencia, límites y fecha.                    T032: Ambos sitios generados desde fuente central.  

  S033 / F    Apps complementarias: Conservar Orsay, Tizen, NetCast, webOS y Android TV sin sustituir objetivo.                                                                              T033: Pruebas e indicadores separados.  

  S034 / F    USB estructura: launcher, boot, android, kernel, drivers, profiles, apps, media, config, recovery, diagnostics, updates y manifest; adaptar particiones FAT32/exFAT u otras.   T034: Validación por perfil; distinguir copia de grabación.  

  S035 / F    Builder: app.usbtv.win: fabricante, modelo, variante, año, capacidad, idioma, resolución, funciones, apps, multimedia y actualizaciones.                                       T035: Asistente consulta Core y usa imágenes precompiladas.  

  S036 / F    Paquetes: Manifiesto con modelo, arquitectura, perfil, versión, launcher, kernel, drivers, apps, config, archivos, SHA, firma, nivel e instrucciones.                          T036: Validación de esquema y rechazo de incompatibles.  

  S037 / F    Installer: Windows/macOS/Linux: descargar, verificar, detectar USB, preparar, grabar/copiar, verificar escritura e informar.                                                   T037: Pruebas por SO; no asumir WebUSB universal.  

  S038 / F    Protección discos: Identificar unidad, capacidad, advertir pérdida, confirmar formateo, proteger internos, cancelar cuando seguro.                                             T038: Pruebas negativas con discos virtuales y consentimiento.  

  S039 / F    Update: Manifiestos firmados, versiones compatibles, integridad, revocación, rollback y A/B si viable.                                                                         T039: Rechazo de firma inválida y recuperación comprobada.  

  S040 / F    Recovery: Diagnóstico, restauración, procedimientos reversibles, logs e instrucciones por plataforma.                                                                          T040: Recuperación reproducible; no garantizar extracción USB sin prueba.  
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S041–S050  

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                                   Aceptación / evidencia  
  ------------- --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------  
  S041 / F      Guardian: Fuentes públicas, educativas, culturales, gubernamentales, dominio público o autorizadas; verificar licencia, estabilidad, resolución, duplicados, geografía y DRM.           T041: Evidencia técnica y legal por canal.  

  S042 / F      Listas: chile, latinoamerica, internacional, noticias, cultura, educacion .m3u e index.json; no depender directamente de m3u.cl.                                                        T042: OS consume listas USBTV verificadas.  

  S043 / F      Legal contenidos: Registrar fuente, URL, titular, licencia, restricciones, fecha, resultado y evidencia; usar medios propios/autorizados si no hay canales.                             T043: Cero canales sin autorización publicada.  

  S044 / NF/G   Infraestructura: Cloudflare Pages, GitHub, Releases, GHCR, Actions gratuitos, Podman/Docker, QEMU; INFRASTRUCTURE.md con cuotas y fecha.                                                T044: Verificar condiciones oficiales y costo cero.  

  S045 / NF/G   Distribución: GitHub Releases para imágenes grandes; no Pages ni LFS como primera opción; compresión/fragmentación verificable.                                                         T045: Descarga completa y hash coincidente.  

  S046 / NF/G   Imágenes históricas: Auditar 0.4.0 y 0.4.1, recuperar o reconstruir sin sobrescribir; revisión nueva si hash cambia.                                                                    T046: Inventario, hashes recalculados y evidencia.  

  S047 / NF/G   OCI: Contenedores builder, guardian, emulator, packager, security, compatibility en GHCR; Dockerfile, versión, pruebas, usuario no privilegiado, etiquetas, digest, SBOM y auditoría.   T047: Build y pull verificables, sin secretos ni solo latest.  

  S048 / NF/G   Ejecución OCI: Ejecutar localmente o Actions gratuito; GHCR almacena, Pages no ejecuta Docker, Workers no ejecuta Android completo.                                                     T048: Prueba real del entorno y cuotas.  

  S049 / NF/G   CI/CD: Workflows de requisitos, launcher, kernel, Android, QEMU, OCI, seguridad, SBOM, release, descarga, Guardian, catálogo, portales, producción, benchmark, visual y quality gate.   T049: Ejecuciones con logs; sin runners pagados.  

  S050 / NF/G   Cadena suministro: SHA-256, firmas, SBOM, vulnerabilidades, secretos, dependencias, OCI, claves, revocación y recuperación; evaluar Cosign/Sigstore/Trivy/Syft/Grype.                   T050: Installer verifica autenticidad e integridad; secretos ausentes.  
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S051–S060  

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                                               Aceptación / evidencia  
  ------------- --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------  
  S051 / NF/G   Privacidad: Sin rastreadores, publicidad invasiva, cookies no esenciales ni datos injustificados; licencias de Android, kernel, firmware, drivers y apps.                                           T051: Auditoría de red, inventario y permisos de redistribución.  

  S052 / NF/G   Cuotas: Control preventivo; detener solo operación que genere cargos, buscar alternativa y continuar.                                                                                               T052: Prueba de límite y registro de costo.  

  S053 / NF/G   Alpha: Publicar USBTV 1.0 Alpha real, inicialmente laboratorio x86_64 si validado; tamaño, hash, firma, fecha, funciones, límites e instrucciones.                                                  T053: Descarga real y arranque reproducible; no certificar TV.  

  S054 / NF/G   Artefactos: img, img.zst, SHA, firma, manifiesto, SBOM, installer, fuente, notas, documentación, pruebas y recuperación según plataforma.                                                           T054: Inventario de release y verificación externa.  

  S055 / NF/G   Versiones: Conservar 0.x históricos; nueva serie 1.0 Alpha a 1.9 Beta y 2.0 Stable propuesta; separar canales.                                                                                      T055: Versionado coherente y evidencia por release.  

  S056 / F      Dominios: usbtv.win institucional; app.usbtv.win funcional; CTA Instalar apunta a app.                                                                                                              T056: HTTPS, navegación y E2E en ambos.  

  S057 / F      Identidad: Tu televisor no está viejo. Solo necesita una segunda oportunidad. Un USB. Una segunda vida.                                                                                             T057: Mensaje claro sin ocultar limitaciones.  

  S058 / F      Portal: Inicio, misión, residuos, funcionamiento, demo, simulador, funciones, impacto, calculadora, compatibilidad, descargas, estado, comunidad, FAQ, investigación, documentación y privacidad.   T058: Rutas y contenido verificables.  

  S059 / F      Multimedia web: HTML5/SVG/CSS/Canvas/Web Animations/JS; Three.js, GSAP o Lottie si aportan valor y licencia; no Flash, recursos locales.                                                            T059: Animación funcional y ligera en Pages.  

  S060 / F      Siete escenas: TV olvidado, residuos, USB, configuración, transformación conceptual, segunda vida y economía circular; CTA final.                                                                   T060: Siete escenas navegables, sin fingir prueba física.  
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S061–S070  

  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                          Aceptación / evidencia  
  ------------- ---------------------------------------------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------------------------  
  S061 / F      Controles: Reproducir, pausar, retroceder, avanzar, repetir, seleccionar escenas, explicaciones y CTA; audio no automático.                    T061: Teclado, táctil, alternativa estática y movimiento reducido.  

  S062 / F      Simulador: Seleccionar TV/USB, conectar virtualmente, elegir launcher, arranque conceptual, explorar Android y beneficio ambiental.            T062: Interacción real y etiqueta conceptual visible.  

  S063 / F      Calculadora: Cantidad, peso, años, precio, costos; residuos aplazados, años acumulados, ahorro bruto/neto y sustituciones potenciales.         T063: Fórmulas verificadas y supuestos visibles.  

  S064 / F      Fuentes ambientales: Global E-waste Monitor, ONU, UIT, UNITAR, MMA Chile, Ley REP, academia; environmental-impact.json.                        T064: Fuente, año, método, unidad, país, enlace y fecha; separar potencial/estimado/verificado.  

  S065 / F      Inclusión: Adultos mayores, familias, escuelas, bibliotecas, comunidad, fundaciones, ruralidad y cultura.                                      T065: Lenguaje sencillo y pruebas de comprensión.  

  S066 / F      Guía: Identificación, compatibilidad, configuración, descarga, autenticidad, USB, launcher, Android, uso, recuperación y reporte.              T066: Distinguir procedimientos reales y objetivo; firmware no equivale a arranque externo.  

  S067 / NF/G   Diseño herramientas: Integrar UI UX Pro Max y Avoid AI Design de repositorios oficiales; auditar código, licencias, permisos y hooks.          T067: Ejecución real demostrada de ambos.  

  S068 / NF/G   Roles diseño: Pro Max: UX, accesibilidad, IA, navegación, sistema de diseño; Avoid: arte, originalidad, composición, tipografía y narrativa.   T068: Informes separados; accesibilidad y función prevalecen.  

  S069 / NF/G   Método diseño: Referentes, usuarios, tres propuestas, selección, DESIGN.md por sitio, implementación, capturas, auditoría y corrección.        T069: Tres alternativas y evidencia antes/después.  

  S070 / NF/G   Hooks: Ejecutar Avoid tras cambios frontend o adaptación local verificable; detectar patrones genéricos, contraste, densidad y responsive.     T070: Prueba controlada del hook.  
  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S071–S080  

  -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                  Aceptación / evidencia  
  ------------- ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------------  
  S071 / NF/G   Accesibilidad: Responsive, conexiones lentas, carga diferida, reduced motion, teclado, alternativas, contraste, WCAG 2.2 AA; Lighthouse/axe.                           T071: Auditoría automática y manual; presupuesto de rendimiento.  

  S072 / NF/G   Referentes: ChromeOS Flex/Back Market, LibreELEC, CoreELEC, LineageOS, Etcher, Kodi, Google TV, Roku, Xiaomi, Back Market, iFixit, Fairphone y ambos sitios propios.   T072: URLs verificadas e inventario de 14 sitios.  

  S073 / NF/G   Competencia directa: Investigar OS USB, Android embebido, firmware alternativo, reutilización, repositorios, academia y productos.                                     T073: Matriz con fuentes; no declarar unicidad mundial sin evidencia.  

  S074 / NF/G   Capturas: Playwright Chromium, 1920×1080, 1440×900, 768×1024, 390×844; viewport y página completa; 112 previstas.                                                      T074: Archivos reales o bloqueo individual documentado; no eludir controles.  

  S075 / NF/G   Inventario capturas: URL inicial/final, fecha, hora, resolución, navegador, HTTP, resultado, SHA y observaciones.                                                      T075: Registro por captura.  

  S076 / NF/G   Siluetas: Original, gris, desenfoque, contraste, bordes, bloques, silueta y densidad; analizar jerarquía, proporciones, ritmo, espacios, tipografía y narrativa.       T076: Derivados reproducibles por captura válida.  

  S077 / NF/G   Panel: HTML local con comparación lado a lado, resolución, zoom, antes/después, observaciones y puntuaciones.                                                          T077: Interacciones y enlaces a evidencias probados.  

  S078 / NF/G   Rúbrica: Originalidad 15; identidad, jerarquía, claridad, UX, narrativa, ambiente y accesibilidad 10 cada uno; rendimiento, responsive e instalación 5 cada uno.       T078: 100 puntos, justificación y distinción cualitativa/automática.  

  S079 / NF/G   Diferenciación: Comparar hardware, OS, USB, procesamiento, accesorios, instalación, compatibilidad, funciones, costo, sostenibilidad, accesibilidad, UX y madurez.     T079: Matriz respaldada; no copiar diseños.  

  S080 / NF/G   Iteraciones: Tres propuestas y hasta cinco ciclos de captura, comparación, auditoría, corrección y evaluación; críticos no se aprueban.                                T080: Historial de iteraciones y regresión.  
  -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S081–S090  

  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                                            Aceptación / evidencia  
  ------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ -------------------------------------------------------------------------  
  S081 / NF/G   Persistencia benchmark: research/competitive-benchmark con sources, screenshots, silhouettes, contrast/edge maps, comparison, iterations, reports, dashboard, scripts y benchmark.json.          T081: Archivos internos; no redistribuir capturas sin revisar derechos.  

  S082 / NF/G   Decisiones: ADR con problema, requisitos, fuentes, alternativas, costos, seguridad, compatibilidad, rendimiento, dependencias, reversibilidad, PoC y pruebas; tres alternativas si razonables.   T082: ADR completo antes de decisión importante.  

  S083 / NF/G   Decisiones incompletas: No concluir por primera búsqueda, opinión, hipótesis o fallo aislado; distinguir hechos e hipótesis.                                                                     T083: Revisión de evidencia y alternativas.  

  S084 / NF/G   Trazabilidad: REQUIREMENTS_TRACEABILITY_MATRIX.json con ID, componente, implementación, archivo, prueba, evidencia, resultado, dependencia, estado, versión, responsable y fecha.                T084: Sin requisitos huérfanos.  

  S085 / NF/G   Terminado: Implementación real, integrada, compilada, pruebas, regresión, seguridad, documentación, evidencia, reproducibilidad y persistencia.                                                  T085: Todas puertas aplicables aprobadas.  

  S086 / NF/G   Parcial: Prohibir presentar mocks, archivos vacíos, botones inertes, APIs ficticias, instaladores incompletos y pruebas no ejecutadas como finales.                                              T086: Inspección funcional y estado honesto.  

  S087 / NF/G   Quality Gates: G0 requisitos, G1 arquitectura, G2 implementación, G3 unitarias, G4 integración, G5 regresión, G6 seguridad, G7 UX, G8 distribución, G9 producción, G10 hardware, G11 entrega.    T087: Puerta crítica fallida bloquea cierre correspondiente.  

  S088 / NF/G   Manipulación: No eliminar pruebas fallidas, reducir umbrales, ocultar errores, sustituir pruebas reales por mocks ni fabricar evidencia.                                                         T088: Auditoría de diff y resultados inmutables.  

  S089 / NF/G   Auditoría independiente: Separar implementador, investigador, auditor, seguridad, pruebas y diseño si entorno permite; si no, segunda revisión explícita.                                        T089: Registrar independencia real o limitación.  

  S090 / NF/G   Bloqueos: Error, causa, requisitos, fuentes, alternativas seguras, prototipos, pruebas, evidencia y continuidad.                                                                                 T090: Registro con próxima acción; no detener líneas independientes.  
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

S091–S100  

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  ID / tipo     Requisito obligatorio                                                                                                                                                                                                           Aceptación / evidencia  
  ------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- --------------------------------------------------------------------------------------  
  S091 / NF/G   Niveles: 0 código, 1 unitarias, 2 emulación, 3 integración, 4 hardware, 5 Android TV, 6 Smart funcional, 7 integral.                                                                                                            T091: Evidencia específica por nivel y modelo.  

  S092 / NF/G   Pruebas técnicas: Arranque, kernel, initramfs, particiones, Android, interfaz, CPU/RAM, multimedia, red, almacenamiento, remoto, apps, update, recovery, corrupción, firmas, incompatibles y corte de energía en laboratorio.   T092: Logs con plataforma, configuración, fecha, versión y resultado.  

  S093 / NF/G   Pruebas web: Playwright Chromium/Firefox/WebKit si disponibles; rutas, CTA, modelos, manifiestos, descargas, catálogo, demo, calculadora, móvil, accesibilidad y consola.                                                       T093: E2E y capturas; separar web de hardware.  

  S094 / NF/G   Indicadores: Ingeniería, investigación, emulación, físico, integral, distribución, seguridad, diseño y ambiente; sincronizar JSON centrales.                                                                                    T094: Cálculo desde evidencias; sin porcentajes inventados.  

  S095 / NF/G   Persistencia: Ruta local del proyecto; conservar código, imágenes, OCI, scripts, pruebas, logs, docs, perfiles, releases, respaldos, capturas, auditorías y decisiones.                                                         T095: Inventario y restauración; secretos protegidos.  

  S096 / NF/G   Líneas: Distribución, infraestructura, no Smart, Android, app, portal, Guardian, diseño, ambiente, apps complementarias, competencia y seguridad/calidad.                                                                       T096: 12 líneas con estado y siguiente acción; prioridad arranque USB.  

  S097 / NF/G   Continuidad: PROJECT_STATE, NEXT_ACTIONS, EVIDENCE, DELIVERABLES, DECISION y RISK; última tarea, archivos, comandos, resultados, bloqueos y reanudación.                                                                        T097: Nueva sesión recupera estado sin reiniciar.  

  S098 / NF/G   Informe ciclo: Requisitos, código, archivos, artefactos, comandos, pruebas, resultados, versiones, URLs, hashes, digests, evidencia, defectos, decisiones, alternativas, bloqueos, riesgos, costos y próxima tarea/script.      T098: Informe respaldado por archivos reales.  

  S099 / NF/G   Entregables: 58 entregables de la directiva; Alpha real de laboratorio y producto físico integral son cierres distintos.                                                                                                        T099: Inventario completo y aceptación física por modelo.  

  S100 / NF/G   Mandato: Ejecutar, investigar, construir, probar, corregir, publicar con permisos existentes, verificar y continuar sin confirmaciones ordinarias.                                                                              T100: No cerrar con trabajo ejecutable pendiente ni afirmar resultados inexistentes.  
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------  

2.1 Enmienda vinculante (E01–E20)  

E01 — Consolidar las 100 secciones sin contradicciones.  

E02 — Identidad: usbtv.win, app.usbtv.win, USBTV 1.0 Alpha, Android AOSP, USD 0.  

E03 — Migrar referencias activas, DNS/HTTPS, CTA, SEO, rutas, pruebas y configuraciones; preservar históricos y redirigir dominio anterior si viable.  

E04 — Conservar 0.1–0.4.1 como investigación; construir release real 1.0.0-alpha.1, no solo renombrar.  

E05 — Hoja de ruta 1.0–1.8 Alpha, 1.9 Beta, 2.0 Stable propuesta.  

E06 — Alcance, objetivos, restricciones y aceptación inmutables hasta proyecto LISTO.  

E07 — Autonomía para investigar, programar, compilar, instalar dependencias auditadas, probar, publicar con permisos y continuar.  

E08 — Decidir implementación con ADR, alternativas y evidencia; no pedir selección técnica innecesaria.  

E09 — No trasladar tareas ejecutables al propietario; comprobar herramientas, acceso, alternativas y automatización.  

E10 — Resolver bloqueos con causa raíz, alternativas seguras y continuidad.  

E11 — No costos, secretos expuestos, evasión, destrucción ni firmware persistente sin consentimiento específico.  

E12 — Ciclo continuo de implementación, pruebas, auditoría, publicación y siguiente tarea; persistir al límite de sesión.  

E13 — Estados reales: no iniciado, investigación, implementación, pruebas, corrección, integración, auditoría, bloqueado, aprobado, publicado, verificado.  

E14 — Auditar conservación de 100 secciones, 50 requisitos previos, 58 entregables, 12 líneas, 12 gates y 112 capturas previstas.  

E15 — Agregar R051–R062 y sus pruebas.  

E16 — Alpha con Android real, kernel, ramdisk, servicios, interfaz, multimedia, configuración, diagnóstico, Guardian, Update, Recovery, installer, firma, hash y descarga.  

E17 — Actualizar ambos portales con todas sus funciones; comprobar migración.  

E18 — Ejecutar auditoría, migración, build, distribución, diseño, benchmark, investigación y gates sin esperar OK ordinario.  

E19 — Cierre exige demostración física y totalidad de requisitos; Alpha no es cierre.  

E20 — Mandato autónomo: construir, integrar, probar, corregir, publicar, verificar y continuar.  

2.2 Registro de requisitos protegidos  

  --------------------------------------------------------------------------  
  ID                      Requisito                  Trazabilidad primaria  
  ----------------------- -------------------------- -----------------------  
  R001                    Pendrive convencional      S003 / T003  

  R002                    Conexión directa           S003 / T003  

  R003                    Android personalizado      S026 / T026  

  R004                    CPU original               S003 / T003  

  R005                    No Smart prioritario       S020 / T020  

  R006                    USB 1.0+                   S022 / T022  

  R007                    Configuración web          S035 / T035  

  R008                    Entry Launcher             S023 / T023  

  R009                    Sin HDMI externo           S004 / T004  

  R010                    Sin PC durante uso         S004 / T004  

  R011                    USD 0                      S006 / T006  

  R012                    Conservación               S007 / T007  

  R013                    Descargas reales           S053 / T053  

  R014                    Emulación separada         S091 / T091  

  R015                    Firmware protegido         S018 / T018  

  R016                    Recuperación               S040 / T040  

  R017                    Dos dominios               S056 / T056  

  R018                    Catálogo verificable       S032 / T032  

  R019                    Autenticidad               S050 / T050  

  R020                    Sin cambios unilaterales   S010 / T010  

  R021                    Sostenibilidad             S005 / T005  
  --------------------------------------------------------------------------  

  --------------------------------------------------------------------------  
  ID                      Requisito                  Trazabilidad primaria  
  ----------------------- -------------------------- -----------------------  
  R022                    Economía circular          S005 / T005  

  R023                    Inclusión                  S065 / T065  

  R024                    Portal educativo           S059 / T059  

  R025                    Diseño accesible           S071 / T071  

  R026                    UI UX Pro Max              S067 / T067  

  R027                    Avoid AI Design            S070 / T070  

  R028                    Infraestructura gratuita   S044 / T044  

  R029                    Evidencias                 S094 / T094  

  R030                    Líneas complementarias     S033 / T033  

  R031                    Privacidad                 S051 / T051  

  R032                    Contenidos legales         S043 / T043  

  R033                    Persistencia               S095 / T095  

  R034                    Pruebas reproducibles      S092 / T092  

  R035                    Sin ficción                S088 / T088  

  R036                    Benchmark                  S072 / T072  

  R037                    Capturas reales            S074 / T074  

  R038                    Siluetas                   S076 / T076  

  R039                    Simulador                  S062 / T062  

  R040                    Calculadora                S063 / T063  

  R041                    ADR                        S082 / T082  

  R042                    Regresión                  S085 / T085  
  --------------------------------------------------------------------------  

  ----------------------------------------------------------------------------  
  ID                      Requisito                    Trazabilidad primaria  
  ----------------------- ---------------------------- -----------------------  
  R043                    Control de parciales         S086 / T086  

  R044                    Auditoría independiente      S089 / T089  

  R045                    Trazabilidad                 S084 / T084  

  R046                    Control de cambios           S010 / T010  

  R047                    Continuidad                  S097 / T097  

  R048                    Bloqueos                     S090 / T090  

  R049                    Verificación producción      S093 / T093  

  R050                    Cierre objetivo              S099 / T099  

  R051                    app.usbtv.win                S056 / T056 / E03  

  R052                    USBTV 1.0 Alpha              S053 / T053 / E04  

  R053                    Alcance inmutable            S001 / T001 / E06  

  R054                    Autonomía ordinaria          S100 / T100 / E07  

  R055                    Sin OK innecesario           S100 / T100 / E07  

  R056                    Decisión técnica autónoma    S082 / T082 / E08  

  R057                    No trasladar tareas          S098 / T098 / E09  

  R058                    Continuidad sesiones         S097 / T097 / E12  

  R059                    Migración sin interrupción   S056 / T056 / E03  

  R060                    Históricos                   S046 / T046 / E04  

  R061                    Sin contradicciones          S084 / T084 / E14  

  R062                    Sin cierre incompleto        S099 / T099 / E19  
  ----------------------------------------------------------------------------  

3. Historias de usuario y criterios de aceptación  

HU01 · Visitante  

Como Visitante, quiero comprender la misión sin conocimientos técnicos para aprovechar USBTV de manera verificable.  

Aceptación: Las siete escenas, alternativa estática y CTA funcionan; demo identificada como conceptual. | Origen: S57–S65  

HU02 · Propietario de TV  

Como Propietario de TV, quiero consultar modelo y variante para aprovechar USBTV de manera verificable.  

Aceptación: Si perfil desconocido, mostrar investigación pendiente; nunca ofrecer instalación certificada. | Origen: S16–S17, S35  

HU03 · Usuario  

Como Usuario, quiero configurar usb por perfil para aprovechar USBTV de manera verificable.  

Aceptación: Manifiesto válido con versión, archivos, firma, hash y nivel de validación. | Origen: S34–S36  

HU04 · Usuario  

Como Usuario, quiero preparar usb sin perder otros discos para aprovechar USBTV de manera verificable.  

Aceptación: Unidad extraíble identificada; confirmación antes de borrar; internos protegidos. | Origen: S37–S38  

HU05 · Usuario de TV compatible  

Como Usuario de TV compatible, quiero iniciar android con control remoto para aprovechar USBTV de manera verificable.  

Aceptación: Evidencia física de Entry Launcher, kernel, Android, pantalla, remoto y multimedia. | Origen: S23–S31  

HU06 · Usuario  

Como Usuario, quiero recuperar funcionamiento anterior para aprovechar USBTV de manera verificable.  

Aceptación: Procedimiento por modelo probado; corrupción o firma inválida no produce instalación. | Origen: S39–S40  

HU07 · Usuario multimedia  

Como Usuario multimedia, quiero ver contenido autorizado para aprovechar USBTV de manera verificable.  

Aceptación: Reproducción sostenida y fuente con evidencia legal; sin canal no autorizado. | Origen: S29–S30, S41–S43  

HU08 · Docente  

Como Docente, quiero explicar reutilización y ahorro para aprovechar USBTV de manera verificable.  

Aceptación: Simulador accesible; cálculo reproducible y supuestos visibles. | Origen: S62–S65  

HU09 · Investigador  

Como Investigador, quiero registrar hardware y mecanismos para aprovechar USBTV de manera verificable.  

Aceptación: Fuentes, desconocidos y pruebas diferenciadas por plataforma. | Origen: S16–S22  

HU10 · Desarrollador  

Como Desarrollador, quiero publicar alpha verificable para aprovechar USBTV de manera verificable.  

Aceptación: Imagen real, firma, hash, SBOM, descarga y arranque de laboratorio. | Origen: S44–S55  

HU11 · Diseñador  

Como Diseñador, quiero comparar siluetas y mejorar portal para aprovechar USBTV de manera verificable.  

Aceptación: Capturas reales, tres propuestas, rúbrica y hasta cinco iteraciones. | Origen: S67–S81  

HU12 · Auditor  

Como Auditor, quiero impedir cierre falso para aprovechar USBTV de manera verificable.  

Aceptación: Gate crítico fallido bloquea cierre; evidencia y trazabilidad completas. | Origen: S82–S94  

HU13 · Agente  

Como Agente, quiero reanudar sin esperar ok para aprovechar USBTV de manera verificable.  

Aceptación: Lee estado, ejecuta siguiente tarea segura y conserva registros. | Origen: S95–S100, E07–E12  

HU14 · Administrador  

Como Administrador, quiero migrar plataforma funcional para aprovechar USBTV de manera verificable.  

Aceptación: CTA a app.usbtv.win, HTTPS, rutas y descargas verificadas; histórico preservado. | Origen: E03, E17  

4. Arquitectura de referencia  

Diseño objetivo, no inventario de componentes ya desplegados. El punto crítico es la ejecución inicial autorizada en firmware original. Si no existe, no se puede iniciar Android desde un pendrive pasivo por el mero hecho de reconocerlo.  

[]  

Figura 1. Arquitectura funcional y flujo de instalación. La flecha USB → Entry es una condición de viabilidad, no una capacidad universal.  

4.1 Despliegue y seguridad  

[]  

Figura 2. Infraestructura objetivo gratuita. GHCR almacena contenedores; no los ejecuta como servidor permanente.  

4.2 Contratos de integración  

  ------------------------------------------------------------------------------------------------------------------------  
  Interfaz                            Contrato  
  ----------------------------------- ------------------------------------------------------------------------------------  
  Builder → Core                      Consulta por fabricante/modelo/variante; respuesta con perfil, evidencia y estado.  

  Builder → Installer                 Manifiesto versionado, firmado; archivos y hashes; nivel de prueba.  

  Installer → USB                     Copia o grabación según perfil; confirmación destructiva y verificación posterior.  

  Entry → Boot → HAL                  ABI, perfil, memoria, kernel y controladores compatibles; fallo seguro.  

  OS → Guardian/Update                Listas y releases autorizados, autenticidad, compatibilidad y recuperación.  

  CI → portales                       JSON centrales, artefactos y resultados de gates; despliegue verificable.  
  ------------------------------------------------------------------------------------------------------------------------  

4.3 Secuencia y estados  

[]  

Figura 3. Secuencia de instalación con control de compatibilidad.  

Estados de hardware: sin investigar → investigación → identificado → mecanismo candidato → documentado → prototipo → emulación → ejecución física → kernel → Android → parcial → integral. Incompatibilidad demostrada y bloqueo son ramas con evidencia, no atajos. Estados de tarea: no iniciado → investigación → implementación → pruebas → corrección → integración → auditoría → aprobado → publicado → verificado; bloqueo documentado puede regresar a investigación.  

5. Modelo de datos  

[]  

Figura 4. Modelo conceptual; relaciones N:M se resuelven mediante tablas puente.  

Modelo físico propuesto: SQLite local para investigación y registros; exportaciones JSON estáticas versionadas para Pages. No exige base de datos de pago ni backend permanente. Identificadores TEXT estables, fechas ISO 8601 UTC, tamaños en bytes, SHA-256 hexadecimal de 64 caracteres. FK activas, índices en claves externas y restricciones UNIQUE por identidad de negocio.  

5.1 Diccionario lógico y físico propuesto  

  --------------------------------------------------------------------------------------------------------------------------------------------------------------------  
  Entidad                             Campos y restricciones  
  ----------------------------------- --------------------------------------------------------------------------------------------------------------------------------  
  manufacturer                        id PK, name UNIQUE  

  soc                                 id PK, vendor, model, arch, abi  

  board                               id PK, soc_id FK, revision, ram_bytes, storage_bytes  

  tv_model                            id PK, manufacturer_id FK, board_id FK nullable, model, variant, year, originally_smart; UNIQUE(manufacturer_id,model,variant)  

  hardware_profile                    id PK, tv_id FK, firmware, bootloader, usb_version, gpu, display, audio, remote, network, status, revision  

  boot_mechanism                      id PK, profile_id FK, type, authorization_basis, reversible, status  

  release                             id PK, version UNIQUE, channel, arch, date, status  

  artifact                            id PK, release_id FK, kind, url, bytes, sha256, signature_ref, sbom_ref  

  feature                             id PK, name, description, category  

  release_feature                     release_id FK, feature_id FK, profile_id FK nullable, status, level, limits; clave compuesta o ID estable  

  manifest                            id PK, profile_id FK, release_id FK, config_json, sha256, signature_ref  

  manifest_artifact                   manifest_id FK, artifact_id FK, path; PK compuesta  

  requirement                         id PK, source_section, type, statement, acceptance, status  

  test_run                            id PK, platform, arch, release_id FK, profile_id FK nullable, level, result, date, config_json  

  requirement_test                    requirement_id FK, test_id FK; PK compuesta  

  evidence                            id PK, test_id FK nullable, source_url, path, sha256, date, kind  

  mechanism_evidence                  mechanism_id FK, evidence_id FK; PK compuesta  

  channel                             id PK, title, url, owner, license, region, technical_status, legal_status, checked_at  

  capture                             id PK, source_url, final_url, viewport, browser, http_status, path, sha256, date, result  

  design_audit                        id PK, capture_id FK, iteration, criterion, score, evidence_id FK  

  environment_metric                  id PK, source, year, country, unit, method, value, classification, checked_at  

  decision                            id PK, problem, alternatives_json, rationale, risk, evidence_id FK  

  gate_result                         id PK, release_id FK, gate_code, result, evidence_id FK  

  task                                id PK, requirement_id FK, status, blocker, next_action, updated_at  
  --------------------------------------------------------------------------------------------------------------------------------------------------------------------  

Reglas: valores desconocidos = NULL, no cero inventado; no guardar credenciales; publicación solo desde registros validados; evidencia de laboratorio no cambia automáticamente estado físico. JSON: FEATURES.json, compatibility.json, indicators.json, updates.json, environmental-impact.json; validar esquemas y referencias antes de publicar.  

6. Indicadores y criterios de calidad  

Umbrales siguientes son criterios operativos propuestos para instrumentar las obligaciones existentes; no son resultados medidos. Los umbrales de rendimiento físico se fijan por perfil antes de la prueba, sin rebajarlos para aprobar.  

  -----------------------------------------------------------------------------------------------------------------------------------------------  
  Indicador                Medición                                                        Criterio  
  ------------------------ --------------------------------------------------------------- ------------------------------------------------------  
  Cobertura trazabilidad   Requisitos con prueba y evidencia / requisitos aplicables       100% al cierre  

  Regresión                Pruebas aprobadas / ejecutadas                                  100% críticas; no ocultar fallos  

  Descargas                Artefactos descargados con hash y firma válidos / publicados    100%  

  Seguridad                Vulnerabilidades críticas sin tratamiento; secretos expuestos   0  

  Costo                    Cargos adicionales efectivos                                    USD 0  

  Compatibilidad física    TV no Smart con evidencia nivel 7                               ≥1 para demostración inicial; certificar por modelo  

  Capturas                 Capturas válidas / 112 previstas                                112 objetivo; bloqueos explícitos, no éxito ficticio  

  Accesibilidad            Incumplimientos WCAG 2.2 AA aplicables                          0 al cierre; revisión manual y automática  

  Rendimiento web          Lighthouse por sitio y dispositivo                              Meta propuesta ≥95; registrar entorno  

  Multimedia               FPS, descartes, audio, duración, CPU/RAM                        Medir por perfil y formato; no inferir por un cuadro  

  Arranque                 Tiempo desde Entry hasta UI, éxito / intentos                   Registrar distribución y fallos por perfil  

  Guardian                 Canales publicados con autorización y prueba técnica / total    100%; cero si no hay fuentes válidas  

  Impacto ambiental        kg de equipos reutilizados con evidencia                        Separar potencial y verificado  

  Continuidad              Tareas bloqueadas con causa y siguiente acción / bloqueadas     100%  
  -----------------------------------------------------------------------------------------------------------------------------------------------  

6.1 Fórmulas ambientales  

Residuos potencialmente aplazados (kg) = cantidad × peso medio; vida útil acumulada = cantidad × años; ahorro bruto = cantidad × precio de reemplazo; ahorro neto = bruto − costos totales. No equivale a residuos eliminados. Emisiones solo con factores documentados.  

6.2 Puertas de calidad y pruebas de aceptación  

  ------------------------------------------------------------------------------------------  
  Gate                    Control                        Evidencia mínima  
  ----------------------- ------------------------------ -----------------------------------  
  G0                      Requisitos y trazabilidad      Matriz S/R/E completa  

  G1                      Arquitectura y ADR             ADR, diagramas, riesgos  

  G2                      Implementación y compilación   Código y build real  

  G3                      Pruebas unitarias              Logs de pruebas  

  G4                      Integración                    E2E por componente  

  G5                      Regresión                      Comparación con línea base  

  G6                      Seguridad y licencias          Escaneo, SBOM, permisos  

  G7                      UX y accesibilidad             Playwright, axe, revisión manual  

  G8                      Distribución y firmas          Descarga, hash, firma  

  G9                      Producción                     HTTPS, rutas y smoke tests  

  G10                     Hardware físico                Modelo, video/logs, recuperación  

  G11                     Entrega y persistencia         Inventario, documentación, estado  
  ------------------------------------------------------------------------------------------  

Casos negativos obligatorios: modelo desconocido, perfil incompatible, firma inválida, hash incorrecto, USB insuficiente, disco interno seleccionado, cancelación, archivo corrupto, actualización incompatible, pérdida de energía en laboratorio, fuente multimedia sin licencia, CTA roto y cambio no autorizado de requisitos. Cada prueba registra precondición, pasos, resultado esperado, observado, evidencia y estado. T001–T100 del catálogo son criterios de aceptación; convertirlos en scripts o protocolos manuales reproducibles.  

7. Entregables y cierre  

D01 Directiva maestra • D02 Contrato de requisitos  

D03 Arquitectura • D04 Auditoría inicial  

D05 USBTV 1.0 Alpha • D06 Imagen descargable  

D07 Installer • D08 Builder  

D09 Entry Launcher • D10 Boot Manager  

D11 HAL • D12 Perfiles  

D13 Core • D14 Guardian  

D15 Update • D16 Recovery  

D17 Contenedores • D18 Dockerfiles/Containerfiles  

D19 Workflows • D20 Releases  

D21 Manifiestos • D22 Firmas  

D23 SBOM • D24 Pruebas  

D25 Catálogo funcional • D26 Portal  

D27 Plataforma app • D28 Animaciones  

D29 Simulador • D30 Calculadora  

D31 Investigación ambiental • D32 Documentación  

D33 Capturas Playwright • D34 Auditorías visuales  

D35 Auditoría seguridad • D36 Informe costos  

D37 Registro cambios • D38 Inventario artefactos  

D39 Protocolo físico • D40 Evidencias reproducibles  

D41 Capturas competitivas • D42 Inventario capturas  

D43 Siluetas • D44 Mapas contraste  

D45 Panel comparativo • D46 Matriz competitiva  

D47 Evaluaciones • D48 Tres propuestas  

D49 Iteraciones • D50 Antes/después  

D51 Matriz trazabilidad • D52 Registro decisiones  

D53 Registro riesgos • D54 Quality Gates  

D55 Registro bloqueos • D56 Estado persistente  

D57 Continuidad • D58 Verificación producción  

Estado de todos los entregables: no auditado en esta especificación. Ruta local: [carpeta maestra USBTV del propietario]  

7.1 Referencias históricas de imágenes  

0.4.0: 505,23 MiB; SHA-256 d8088f86c129520e7557b453364d898b1ed891f744789b9b6cb430e4cd917392  
0.4.1: 504,41 MiB; SHA-256 5fe5805ee2c3dbf59b63a1e2df9a1daff17c673819ecd3b8248de3b608849448. Valores informados, no recalculados aquí.  

7.2 Cierre  

Alpha: imagen Android real, arranque reproducible, interfaz, funciones declaradas probadas, instalación, firma, hash, descarga, documentación y recuperación. Producto: televisor originalmente no Smart con USB pasivo, Entry Launcher, Boot Manager, kernel, Android, pantalla original, navegación, multimedia, recuperación y repetibilidad sin HDMI ni PC durante uso. Además, todos los requisitos y gates aplicables deben cumplirse. No declarar terminado ante bloqueos críticos.  

Orden de ejecución: proteger línea base, auditar, construir trazabilidad y gates, recuperar imágenes, migrar app, construir Alpha, investigar hardware, mantener líneas complementarias, implementar portal y benchmark, probar, publicar con permisos existentes, verificar y persistir. Continuar sin OK ordinario.  

### Instrucciones breves del propietario

- **B01** (2026-11-26T21:14Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qrBnJCmkAh4JsCoGwpLUkcth`): Agrega LG antiguo al ciclo 2
- **B02** (2026-11-26T21:36Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qrUU54UiXE8wRD5SrH1AnLfF`): No, lo cambie por usbtv.win
- **B03** (2026-11-27T12:49Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qr2tnzaEZpnaPMdcKebhQStJ`): No tengo como, prepara el ciclo 2 para equipos desde el 2010 en adelante, multi marca
- **B04** (2026-11-27T12:51Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qr2UnqwnbisFEWxmc5cCHY8N`): No tengo acceso al TV no continúes pidiendo datos
- **B05** (2026-11-27T13:27Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qrB425fvgZ8euHGWxfs73nGD`): No es smartTV por eso lo usaremos para el piloto
- **B06** (2026-11-28T14:18Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qrGhuhxH7YPgcsN9hyXgtNQV`): Otra funcionalidad que considero deberias agregar al proyecto es usar https://rufus.ie/es/ https://github.com/pbatard/rufus para que desde la pagina, cuando alguien quiera formatear el usb que tiene conectado, el sitio por si mismo, detecte el usb y haga la implementacion con un solo click
- **B07** (2026-11-30T12:47Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qrK3zbAiMErpL6DtXtGbhVjd`): usa el skill de diseño creado avoid-ai-design para el sitio como indique antes
- **B08** (2026-11-30T17:55Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qrQuMKPGrtNTwSimYjDwqJMw`): 1. ¿Puedo usar la clave privada de producción que está en tu carpeta para firmar el manifiesto de descargas? Se queda en local y nunca va a GitHub. . SI / 2. ¿Dónde alojamos la imagen de 530 MB? [...] Respuesta: De acuerdo usala
- **B09** (2026-12-03T23:51Z, `cmsg_01TFCoqdSSy3jW1PcswAP6qr2bRX1dLqY4FvqczgYMEewX`): No es necesario, reemplaza todo lo que esta local con lo productivo

## Parte 7. Registro de línea base

| Línea base | Fecha | Cambio | Fuente |
|---|---|---|---|
| LB-2026-12-04 | 2026-12-04 (reconfirmada 2026-12-05) | Enmienda constitucional E01 incorporada; consolidación de D01–D14 y B01–B09; R051–R062; smarTV.usbtv.win → app.usbtv.win; versión inicial USBTV 1.0 Alpha | `governance/fuentes/E01.txt` |
| LB-2026-12-05 | 2026-12-05 | Especificación integral O01 incorporada: S001–S100 con T001–T100, R001–R050, D01–D58, 12 Quality Gates, 12 líneas, 112 capturas previstas. Las anotaciones de E01 se conservan | `governance/fuentes/O01.txt` |
| LB-2026-12-05b | 2026-12-05 | Directiva oficial de 100 secciones O02 incorporada por declaración del propietario: procedimiento de ejecución en S001–S100, controles 121–135, R063–R075, D59–D65. Sin diferencias de contenido con O01 en S001–S100, R001–R062 ni D01–D58. E01 se conserva | `governance/fuentes/O02.md` |
| LB-2026-12-05c | 2026-12-05 | Directiva oficial ampliada O03 (reemplaza a O02 en prioridad; partes I–III idénticas): Parte IV con NotBrowser, RF001–RF150, HU015–HU164, RNF001–RNF072, KPI001–KPI024, KRI001–KRI022, R076–R085, D66–D72. **Directiva congelada hasta que todo esté en producción** (Parte 0, punto 8). E01 se conserva | `governance/fuentes/O03.md` |

Copia independiente bajo control del propietario: carpeta maestra USBTV del Mac (`USBTV_MASTER_DIRECTIVE.md` y `governance/`).
