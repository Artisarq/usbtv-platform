# Accesibilidad del portal usbtv.win (3-dic-2026)

Objetivo: WCAG 2.2 AA. Herramientas: axe-core 4.11.0 dentro de Playwright 1.63.0, Lighthouse 12.8.2 y comprobaciones propias en `website/tests/portal/test_portal.js`.

## Resultados en GitHub Actions (sitio construido con la muestra de datos)

| Comprobación | Chromium | Firefox | WebKit |
|---|---|---|---|
| axe-core, reglas WCAG 2.0/2.1/2.2 A y AA (390×844 y 1440×900) | Sin infracciones | Sin infracciones | Sin infracciones |
| Lighthouse, accesibilidad (móvil y escritorio, mediana de 3) | 100 / 100 | — | — |
| Foco visible ámbar en el botón principal, por teclado | Sí | Sí | Sí |
| Menú móvil: abre, `aria-expanded`, cierra con Escape | Sí | Sí | Sí |
| Comparador antes/después operable con flechas del teclado | Sí | Sí | Sí |
| Movimiento reducido: sin animación | Sí | Sí | Sí |
| Sin JavaScript: contenido y fichas visibles | Sí | Sí | Sí |

Corrida de referencia: 47253672635 del workflow `portal-calidad.yml` (4-dic-2026): 118/118 comprobaciones en cada motor.

## Reglas de UI UX Pro Max convertidas en pruebas

Objetivos táctiles de 24 px o más (44 px en la acción principal), cursor de mano en todo lo pulsable, sin emojis como iconos, jerarquía de títulos sin saltos, viewport sin bloquear el zoom, texto de 16 px o más, texto alternativo en imágenes y una sola acción principal por vista.

## Contraste (tokens de `website/portal/DESIGN.md`)

Tinta sobre muro 15,43:1; tinta-2 sobre muro 7,71:1 y sobre muro-2 6,95:1; tinta sobre ámbar 10,04:1; texto claro sobre plástico 13,27:1 y el secundario 7,97:1 (calculados con la fórmula de luminancia de WCAG). Todos superan AA (4,5:1).

## Límites

- axe y Lighthouse detectan una parte de los problemas posibles. No reemplazan una prueba con lector de pantalla real (VoiceOver, NVDA), que no se hizo.
- Las cifras son del sitio construido con la muestra de datos. Se repiten con `FEATURES.json` y `channels.json` reales y otra vez sobre el sitio publicado.
