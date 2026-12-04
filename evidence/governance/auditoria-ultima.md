# Auditoría de gobernanza — 2026-12-04T03:10:52Z

Commit: `c52a98f` · Línea base: LB-2026-12-04 · Resumen: {'PASA': 13, 'FALLA': 0, 'PENDIENTE': 2, 'NO_VERIFICABLE': 1}

| Id | Comprobación | Resultado | Detalle |
|---|---|---|---|
| G01 | Sin smarTV.usbtv.win fuera de contexto histórico (R051) | PASA | 0 apariciones fuera de contexto histórico |
| G02 | Botón Instalar USBTV apunta a https://app.usbtv.win (R051) | PENDIENTE | No hay botón 'Instalar USBTV' en esta rama; el portal nuevo está en la rama del hilo del portal |
| G03 | usbtv.win y app.usbtv.win responden 200 por HTTPS (R051, R059) | NO_VERIFICABLE | sin acceso de red a alguno de los dominios desde este entorno |
| G04 | La directiva declara USBTV 1.0 Alpha (1.0.0-alpha.1) y app.usbtv.win (R051, R052) | PASA | Parte 1 de la directiva |
| G05 | Existe la distribución 1.0.0-alpha.1 con manifiesto (R052) | PENDIENTE | releases/usbtv-os/1.0.0-alpha.1/manifest.json no está en esta rama (lo produce el hilo de la imagen) |
| G06 | El texto de reemplazo de E01§6 está en la directiva (R053) | PASA | búsqueda literal |
| G07 | La frase eliminada por E01§6 no rige en ningún documento (R053) | PASA | solo aparece citada dentro de la enmienda |
| G08 | AGENTS.md y CLAUDE.md contienen las reglas de E01 (R054, R056, R057) | PASA | completo |
| G09 | Toda cláusula anterior que pide autorización lleva anotación de E01 (R054, R061) | PASA | todas anotadas |
| G10 | Las expresiones prohibidas solo aparecen en su lista (R055) | PASA | ninguna fuera de la lista |
| G11 | BLOCKERS.json válido y completo (R057, R058) | PASA | 3 bloqueos registrados |
| G12 | PROJECT_STATE.json y TASK_QUEUE.json válidos (R058) | PASA | JSON válidos |
| G13 | Versiones históricas 0.1.0-0.4.1 conservadas (R060) | PASA | ReSmartUSB-0.1.0.zip ok; ReSmartUSB-0.2.0.zip ok; ReSmartUSB-0.3.0.zip ok; ReSmartUSB-0.4.0.zip ok; artifacts.json registra 0.4.1 |
| G14 | Directiva regenerada al día e invariantes de E01§14 presentes (R061) | PASA | directiva al día; 201 secciones; invariantes ausentes: ninguno; 6 puntos no verificables por falta del original |
| G15 | Ningún requisito aprobado con pruebas en rojo y R051-R062 completos (R062) | PASA | coherente |
| G16 | PROJECT_STATE no declara alcanzado el objetivo sin evidencia física (R062) | PASA | No alcanzado: ningun TV con mecanismo de ejecucion por USB verificado fisicamente |

## Verificación de integridad (E01§14)

| Punto | Resultado |
|---|---|
| Las 100 secciones originales se mantienen | NO_VERIFICABLE |
| Los 50 requisitos protegidos se conservan | NO_VERIFICABLE |
| Los 58 entregables anteriores permanecen vigentes | NO_VERIFICABLE |
| Las 12 líneas de desarrollo permanecen activas | NO_VERIFICABLE |
| Las 12 puertas de control de calidad | NO_VERIFICABLE |
| Las 112 capturas competitivas previstas | NO_VERIFICABLE |
| USB 1.0 como objetivo de investigación | PASA |
| Android personalizado | PASA |
| Pendrive convencional | PASA |
| Procesamiento mediante hardware original | PASA |
| Prioridad de televisores no Smart | PASA |
| Misión ambiental | PASA |
| UI UX Pro Max y Avoid AI Design | PASA |
| Guardian | PASA |
| Aplicaciones complementarias | PASA |
| Presupuesto adicional USD 0 | PASA |
| Dominio funcional oficial app.usbtv.win | PASA |
| Versión inicial oficial USBTV 1.0 Alpha | PASA |
