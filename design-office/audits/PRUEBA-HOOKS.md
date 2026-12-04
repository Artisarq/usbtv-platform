# Prueba controlada de los hooks (3-dic-2026)

Registro completo en `registro.jsonl` (una línea por ejecución, con fecha UTC, origen, archivos, código de salida y hallazgos).

| Fecha (UTC) | Mecanismo | Qué se hizo | Resultado |
|---|---|---|---|
| 01:05:35 | Manual (`auditar-frontend.sh`) | Escaneo de `portal/index.html` y `portal.css` | 0 hallazgos, salida 0 |
| 01:05:43 | Claude Code PostToolUse (`claude-post-edit.sh`) | Se le pasó la entrada JSON real del evento Write sobre `portal/prueba-hook-controlada.html`, un archivo con patrones prohibidos a propósito (degradado morado, Inter) | 2 P0 + 3 P1, **salida 2** (bloquea) y quedó registrado |
| 01:05:49 | Git pre-commit | Commit de prueba con ese mismo archivo | 2 P0 + 3 P1, **commit detenido** (salida 1 de git). El archivo de prueba se borró después |
| 01:08:28 y 01:08:41 | Git pre-commit | Commit real del portal | Detuvo el commit por K7 en parciales de la plataforma y M6 en `og-portal.html`. Se documentaron como excepciones justificadas (`avoid-ai-design-ignore-file`) y el commit pasó |
| 01:14:59 | Git pre-commit | Commit del script de captura de referentes | 0 hallazgos, salida 0 |

## Límite conocido

`.claude/settings.json` se creó durante la sesión del 3-dic-2026. Claude Code lee los hooks al iniciar la sesión, por eso en esa sesión el hook nativo no se disparó solo; su comando se verificó con la entrada real del evento (fila 01:05:43). A partir de la próxima sesión que abra el repositorio se ejecuta automáticamente.
