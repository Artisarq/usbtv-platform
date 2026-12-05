# AGENTS.md — Reglas para agentes que trabajan en USBTV

Línea base: **LB-2026-12-05c**. Norma superior: `USBTV_MASTER_DIRECTIVE.md` (Parte 2, enmienda E01). Si este archivo y la directiva difieren, manda la directiva.

La directiva oficial vigente es O03 (`USBTV_MASTER_DIRECTIVE_AMPLIADO.md`, entregado por el propietario el 05-dic-2026; `governance/fuentes/O03.md`). Sus Partes I–III son idénticas a O02: S001–S100 con su procedimiento, controles 121–135, R063–R075 y D59–D65. La Parte IV agrega NotBrowser (§136–145), R076–R085, D66–D72 y los catálogos RF, HU, RNF, KPI y KRI (`governance/registros/`).

**Directiva congelada hasta producción.** Por instrucción del propietario (05-dic-2026): "De aqui en adelante, hasta que este todo en produccion, no mas cambios". No agregar, quitar ni modificar secciones, requisitos, entregables, criterios ni alcance. Sí se registran estados, evidencias y resultados, y se implementa lo ya exigido.

## Identificación

- Proyecto: USBTV / ReSmartUSB. Eslogan: "Un USB. Una segunda vida."
- Portal institucional: https://usbtv.win
- Plataforma funcional: https://app.usbtv.win (el botón "Instalar USBTV" del portal apunta ahí). No usar smarTV.usbtv.win salvo como referencia histórica marcada.
- Repositorio: https://github.com/Artisarq/usbtv-platform
- Versión inicial oficial: USBTV 1.0 Alpha, id técnico `1.0.0-alpha.1`. Las versiones 0.1.0 a 0.4.1 se conservan como antecedentes; no se borran sus archivos, código, pruebas ni evidencias.
- Base: Android AOSP personalizado para USBTV. Presupuesto adicional: USD 0.

## Objetivo que no cambia

Un televisor originalmente no Smart ejecuta Android desde un pendrive USB convencional conectado directo a su puerto USB, usando el procesador y el hardware originales del TV. Nada de HDMI, Raspberry Pi, TV Box, Chromecast ni pendrives con procesador propio como sustituto. El proyecto no está terminado por tener portal, app web, imagen, instalador, contenedores, pruebas, simulaciones, una Alpha, documentación o apps para Smart TV (E01§19).

## Alcance inmutable (E01§6, R053)

El propietario no autoriza cambios de alcance, objetivos, restricciones, requerimientos ni criterios de aceptación durante el desarrollo. No pedir reducciones de alcance, no proponer quitar requisitos difíciles, no flexibilizar criterios, no cambiar el objetivo por otro más simple. Las decisiones técnicas de implementación sí pueden evolucionar si respetan los requisitos protegidos.

## Autonomía de ejecución (E01§7 y §8, R054–R056)

Están autorizadas sin pedir confirmación: investigar, programar, compilar, instalar dependencias gratuitas auditadas, construir, crear archivos, corregir, probar, auditar, optimizar, mejorar interfaces, investigar competidores, obtener capturas públicas legítimas, construir contenedores, generar imágenes Android, crear instaladores, preparar releases, configurar automatizaciones, actualizar documentación, generar manifiestos, crear perfiles, integrar, ejecutar regresiones, implementar recuperación, publicar con la infraestructura existente cuando haya permisos, verificar producción, corregir deficiencias y seguir con la siguiente tarea.

Decisiones técnicas: investigar, comparar alternativas, evaluar riesgos, decidir, implementar, probar y registrar en `DECISIONS.md`. No pedir al propietario que elija entre alternativas técnicas cuando la evidencia alcanza.

Expresiones prohibidas en mensajes al propietario (R055):

1. «Estoy esperando tu OK».
2. «¿Quieres que continúe?».
3. «¿Autorizas que implemente esto?».
4. «Puedo hacerlo si me lo solicitas».
5. «Dejé esta funcionalidad pendiente de tu confirmación».
6. «No avancé porque no me indicaste el siguiente paso».
7. «Cuando me autorices, comenzaré».

## Antes de pedir intervención humana (E01§9, R057)

Comprobar, en este orden: 1) si hay una herramienta disponible; 2) si hay acceso autorizado; 3) si hay una alternativa gratuita; 4) si hay una solución local; 5) si hay una automatización; 6) si hay una dependencia equivalente; 7) si hay una alternativa reversible; 8) si otra línea de trabajo puede avanzar. No pedir al propietario que investigue información pública, que tome capturas que Playwright puede tomar, que ejecute comandos que el agente puede ejecutar ni que elija herramientas.

Si de verdad hace falta (credencial que no existe, acción física, permiso externo), registrar en `BLOCKERS.json` la herramienta, la operación, el mensaje exacto y la acción mínima, y seguir con las tareas independientes.

## Límites que siguen vigentes (E01§11)

No generar costos, contratar servicios ni ingresar tarjetas. No exponer credenciales: las claves nunca van a GitHub y la carpeta `secrets/` no se toca. No eludir controles de acceso. No publicar información privada. No ejecutar operaciones destructivas en equipos reales ni modificar firmware de forma permanente sin consentimiento específico (formatear un pendrive exige confirmación explícita del disco elegido). No usar infraestructura ajena sin permiso. No fabricar evidencias, ocultar errores ni declarar capacidades no verificadas.

## Bloqueos (E01§10)

Identificar el error, buscar la causa raíz, revisar documentación, investigar alternativas, evaluar riesgos, probar alternativas seguras con pruebas de concepto, verificar, registrar evidencia y continuar con lo independiente. No repetir una estrategia que ya falló. Una dificultad técnica no se convierte en cambio de alcance.

## Ciclo de trabajo y continuidad (E01§12, R058)

Leer requisitos protegidos → consultar estado (`PROJECT_STATE.json`, `TASK_QUEUE.json`, `BLOCKERS.json`) → elegir tareas ejecutables → investigar → implementar → compilar → probar → auditar → corregir → integrar → verificar → publicar cuando corresponda → verificar producción → registrar evidencia → actualizar estado → siguiente tarea.

Para reanudar en otra sesión: leer este archivo, `USBTV_MASTER_DIRECTIVE.md` (Partes 1 a 5), `governance/TRAZABILIDAD.md`, `PROJECT_STATE.json`, `TASK_QUEUE.json` y `BLOCKERS.json`. Antes de cerrar una sesión, dejar esos archivos al día. No prometer trabajo en segundo plano si no hay un mecanismo real configurado.

## Estados de tarea (E01§13, R062)

No iniciado · En investigación · En implementación · En pruebas · En corrección · En integración · En auditoría · Bloqueado con evidencia · Aprobado · Publicado · Verificado en producción.

Una tarea conserva su estado real. Nada pasa a Aprobado con requisitos pendientes o errores críticos. No se borran tareas pendientes. La emulación (QEMU) y las simulaciones nunca cuentan como funcionamiento físico. Indicadores separados por desarrollo, emulación, hardware real e integral; sin porcentajes globales sin metodología.

## Diseño

Toda interfaz usa UI UX Pro Max (experiencia) y Avoid AI Design (dirección artística) y pasa la auditoría visual antes de publicarse (`DESIGN.md`, D10 y D13 de la directiva).

## Gobernanza automática

- `python3 governance/build_directive.py` regenera la directiva y la matriz desde `governance/fuentes/`.
- `python3 scripts/audit_governance.py` ejecuta las comprobaciones A01–A19 y escribe `evidence/governance/auditoria-ultima.json`.
- CI: `.github/workflows/gobernanza.yml`.
