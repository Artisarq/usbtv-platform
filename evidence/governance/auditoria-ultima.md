# Auditoría de gobernanza — 2026-12-05T18:11:53Z

Commit: `378c6ab` · Línea base: LB-2026-12-05c · Resumen: {'PASA': 18, 'FALLA': 0, 'PENDIENTE': 0, 'NO_VERIFICABLE': 1}

| Id | Comprobación | Resultado | Detalle |
|---|---|---|---|
| A01 | Sin smarTV.usbtv.win fuera de contexto histórico (R051) | PASA | 0 apariciones fuera de contexto histórico |
| A02 | Botón Instalar USBTV apunta a https://app.usbtv.win (R051) | PASA | 5 botones, 0 con destino incorrecto |
| A03 | usbtv.win y app.usbtv.win responden 200 por HTTPS (R051, R059) | NO_VERIFICABLE | sin acceso de red a alguno de los dominios desde este entorno |
| A04 | La directiva declara USBTV 1.0 Alpha (1.0.0-alpha.1) y app.usbtv.win (R051, R052) | PASA | Parte 1 de la directiva |
| A05 | Existe la distribución 1.0.0-alpha.1 con manifiesto (R052) | PASA | releases/usbtv-os/1.0.0-alpha.1/manifest.json |
| A06 | El texto de reemplazo de E01§6 está en la directiva (R053) | PASA | búsqueda literal |
| A07 | La frase eliminada por E01§6 no rige en ningún documento (R053) | PASA | solo aparece citada dentro de la enmienda |
| A08 | AGENTS.md y CLAUDE.md contienen las reglas de E01 (R054, R056, R057) | PASA | completo |
| A09 | Toda cláusula anterior que pide autorización lleva anotación de E01 (R054, R061) | PASA | todas anotadas |
| A10 | Las expresiones prohibidas solo aparecen en su lista (R055) | PASA | ninguna fuera de la lista |
| A11 | BLOCKERS.json válido y completo (R057, R058) | PASA | 4 bloqueos registrados |
| A12 | PROJECT_STATE.json y TASK_QUEUE.json válidos (R058) | PASA | JSON válidos |
| A13 | Versiones históricas 0.1.0-0.4.1 conservadas (R060) | PASA | ReSmartUSB-0.1.0.zip ok; ReSmartUSB-0.2.0.zip ok; ReSmartUSB-0.3.0.zip ok; ReSmartUSB-0.4.0.zip ok; artifacts.json registra 0.4.1 |
| A14 | Directiva regenerada al día e invariantes de E01§14 presentes (R061) | PASA | directiva al día; 208 secciones; invariantes ausentes: ninguno; 0 puntos no verificables |
| A15 | Ningún requisito aprobado con pruebas en rojo y R051-R062 completos (R062) | PASA | coherente |
| A16 | PROJECT_STATE no declara alcanzado el objetivo sin evidencia física (R062) | PASA | No alcanzado: ningun TV con mecanismo de ejecucion por USB verificado fisicamente |
| A17 | R001–R062 trazados a secciones S existentes, sin huérfanos (S009, S084) | PASA | 62 requisitos trazados |
| A18 | Directiva oficial (S001–S100 y 121–135) completa, incorporada y coherente con O01 y O02 (S001, S009, S084) | PASA | 100 secciones con procedimiento, 121–135, R063–R075, D59–D65; 0 diferencias con O01 |
| A19 | Parte IV de la directiva oficial (NotBrowser, RF/HU/RNF/KPI/KRI) completa, registrada (§151) y congelada | PASA | 136–151, 150 RF, 150 HU, 72 RNF, 24 KPI, 22 KRI, R076–R085, D66–D72; congelamiento registrado |

## Verificación de integridad (E01§14)

| Punto | Resultado |
|---|---|
| Las 100 secciones originales se mantienen (S001–S100 con T001–T100) | PASA |
| Los 50 requisitos protegidos se conservan (R001–R050) | PASA |
| Los 58 entregables anteriores permanecen vigentes (D01–D58) | PASA |
| Las 12 líneas de desarrollo permanecen activas (S096) | PASA |
| Las 12 puertas de control de calidad (S087, G0–G11) | PASA |
| Las 112 capturas competitivas previstas (S074) | PASA |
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
