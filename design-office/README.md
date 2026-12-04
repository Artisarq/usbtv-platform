# design-office · Oficina de diseño de USBTV

Proceso permanente de diseño frontend para `usbtv.win` (portal) y `app.usbtv.win` (plataforma). Todo gratuito y de código abierto.

## Componentes instalados (versiones en `VERSIONS.json`)

| Componente | Dónde | Cómo se usa de verdad |
|---|---|---|
| **UI UX Pro Max** 2.15.0 (MIT) | `.claude/skills/ui-ux-pro-max/` | Skill de Claude Code instalada con su CLI oficial (`npx ui-ux-pro-max-cli init --ai claude`). Su motor es `scripts/search.py` (Python, sin red): genera un sistema de diseño (`--design-system`), lo guarda (`--persist`) y responde búsquedas por dominio (`--domain ux`, `typography`...). Salidas en `ui-ux-pro-max/`. |
| **Avoid AI Design** 0.5.0, commit 60f5853 (MIT) | `.claude/skills/avoid-ai-design/` | Skill de Claude Code (SKILL.md + catálogo de patrones). Su escáner `scripts/detect.mjs` (Node 18+, sin dependencias) sale con 2 si hay hallazgos P0/P1. |

Las dos aparecen como skills disponibles en Claude Code al abrir este repositorio (comprobado en la sesión del 3-dic-2026, donde Claude Code las listó como `ui-ux-pro-max` y `avoid-ai-design`).

### Lo que UI UX Pro Max no trae y cómo se adaptó

UI UX Pro Max **no tiene un auditor de páginas ni hooks**: es una base de conocimiento consultable. Su "Pre-Delivery Checklist" y sus reglas (contraste, objetivos táctiles, foco, movimiento reducido, jerarquía de títulos, viewport, emojis como iconos, una acción principal) se convirtieron en comprobaciones automáticas dentro de `website/tests/portal/test_portal.js` (bloque "UI UX Pro Max"), que se ejecutan con Playwright en cada prueba. Es una **adaptación local**: aplica sus reglas, pero no es una herramienta del repositorio original.

## Jerarquía de responsabilidades

1. **UI UX Pro Max · experiencia de usuario:** estructura, accesibilidad, navegación, responsive, conversión. Su sistema recomendado se toma como punto de partida de estructura.
2. **Avoid AI Design · dirección artística:** puede rechazar la estética propuesta por UI UX Pro Max (lo hizo: azul + naranja + Outfit/Work Sans) siempre que no empeore accesibilidad, usabilidad, rendimiento ni funcionalidad.
3. **Arquitectura:** `website/build.py`, `website/portal_build.py`, `functions/index.js`, seguridad (CSP), pruebas y despliegue.
4. **Producto:** nada se presenta como disponible si `product/FEATURES.json` no lo respalda; ninguna compatibilidad sin prueba real.

## Protocolo (por página o rediseño importante)

Referentes (`references/`) → tres propuestas reales renderizadas (`proposals/`) → evaluación UI UX Pro Max + auditoría Avoid AI Design → selección → `DESIGN.md` de la plataforma → implementación → pruebas Playwright → auditoría visual de capturas → correcciones → hasta 5 iteraciones (`audits/ITERACIONES.md`).

## Hooks y automatización (`hooks/`)

| Mecanismo | Archivo | Cuándo corre | Evidencia |
|---|---|---|---|
| Script común | `hooks/auditar-frontend.sh` | Lo llaman los tres mecanismos; corre `detect.mjs`, anota en `audits/registro.jsonl` y falla con P0/P1 | `audits/registro.jsonl` |
| Claude Code PostToolUse | `.claude/settings.json` → `hooks/claude-post-edit.sh` | Después de cada Edit/Write de HTML, CSS, JS o SVG | Prueba con la entrada real del evento: salió con 2 y lo registró (`audits/PRUEBA-HOOKS.md`) |
| Git pre-commit | `hooks/git/pre-commit` (activar con `bash design-office/hooks/instalar.sh`) | En cada commit con archivos de interfaz | Detuvo un commit de prueba y también un commit real con 4 hallazgos (`audits/PRUEBA-HOOKS.md`) |
| GitHub Actions | `.github/workflows/portal-calidad.yml` | En cada push a ramas `claude/**` y en PR que toquen el sitio | Corridas en la pestaña Actions |

## Carpetas

- `references/` referentes investigados · `proposals/` las tres propuestas con capturas · `ui-ux-pro-max/` salidas del motor (sistema persistido en `design-system/usbtv-portal/MASTER.md`) · `audits/` registro y pruebas de hooks, iteraciones · `hooks/` scripts.
