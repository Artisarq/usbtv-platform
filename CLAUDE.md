# CLAUDE.md — USBTV

Lee primero `AGENTS.md`: tiene las reglas de trabajo vigentes (línea base LB-2026-12-05c). La norma superior es `USBTV_MASTER_DIRECTIVE.md`.

Resumen operativo:

- Plataforma funcional: https://app.usbtv.win. Portal: https://usbtv.win. Versión inicial: USBTV 1.0 Alpha (`1.0.0-alpha.1`). Presupuesto adicional: USD 0.
- Directiva congelada hasta que todo esté en producción (instrucción del propietario del 05-dic-2026): no se cambian secciones, requisitos ni criterios; solo se registran estados y evidencias. El alcance no cambia durante el desarrollo (R053). Las tareas ordinarias se ejecutan sin pedir confirmación (R054, R055); las decisiones técnicas se investigan, comparan, deciden y registran en `DECISIONS.md` (R056).
- Antes de pedir algo al propietario, aplica la comprobación de 8 pasos de `AGENTS.md` (R057).
- Límites: sin costos, sin claves en GitHub, sin tocar `secrets/`, sin operaciones destructivas o de firmware en equipos reales sin consentimiento específico, sin evidencias fabricadas.
- Emulación no es hardware real. No declarar terminado nada incompleto (R062).
- Antes de afirmar que algo terminó, ejecuta las pruebas relevantes y `python3 scripts/audit_governance.py`.
