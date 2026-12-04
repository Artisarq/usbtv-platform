# DESIGN.md · Portal usbtv.win · "Renacimiento" v1.0

Contrato visual del portal comercial `https://usbtv.win`. Toda página del portal se construye con estos tokens y reglas; un valor que no esté aquí se agrega aquí primero. La plataforma funcional (`https://app.usbtv.win`) tiene su propio contrato en [`../platform/DESIGN.md`](../platform/DESIGN.md).

Fecha: 3 de diciembre de 2026. Fuentes del proceso: `design-office/` (propuestas, referentes, salidas de UI UX Pro Max, registro de auditorías).

## 1. Concepto creativo

**Un televisor que todavía funciona, visto de día en el living.** El portal muestra el objeto real del producto (un LCD de 2010-2015, bisel grueso, pie trapezoidal, LED de reposo) y el gesto del producto (un pendrive que entra por el costado). La pantalla no es una maqueta: es una captura real de USBTV OS 0.4.1 en emulación, rotulada como tal.

La narrativa es "renacimiento": el mismo equipo, otra vida. No es ciencia ficción ni laboratorio; es electrónica de consumo, diseño industrial y reparación.

## 2. Identidad visual y personalidad

- **Personalidad:** concreta, honesta, tranquila, con un punto de orgullo técnico. Habla como un técnico de confianza, no como una campaña.
- **Lo que no es:** ni panel de control (eso es la plataforma), ni landing de startup, ni manifiesto ecológico con hojas verdes.
- **Firma de marca compartida con app.usbtv.win:** la tira de barras de ajuste al 75 % en el borde superior, el logotipo del televisor de línea y el ámbar `#F4B740` de los botones. Todo lo demás puede variar entre las dos plataformas.

## 3. Referentes investigados (3-dic-2026)

Detalle y lo que se tomó o descartó de cada uno en `design-office/references/REFERENTES.md`: Fairphone (circularidad sin estética "verde" de stock), Framework (reparación y actualización como argumento de producto), Teenage Engineering (diseño industrial, rótulos como en un manual), y el propio material de USBTV (capturas reales de USBTV OS, el menú de fuentes de un TV convencional).

## 4. Propuestas evaluadas

| | A · Renacimiento tecnológico | B · Tecnología invisible | C · Evolución digital |
|---|---|---|---|
| Idea | TV antiguo + pendrive + pantalla real de USBTV OS | Pendrive gigante en página blanca editorial | Línea de tiempo tubo → LCD → Android sobre fondo noche |
| Comunica el producto en segundos | Sí: se ve el TV, el USB y el resultado | No: el pendrive solo no dice "televisor" | Parcial: buena historia, mensaje diluido |
| Originalidad (Avoid AI Design) | Media-alta: titular a la izquierda y TV a la derecha es un esquema conocido, compensado por el objeto real y la captura real | Baja: minimal editorial + serif + botón píldora negro = segundo orden (SD) | Baja: casi negro + brillo cian + mayúsculas espaciadas = segundo orden (SD2/SD4) |
| Accesibilidad (UI UX Pro Max) | Fondo claro, contraste alto, sin dependencia de animación | Buena | Riesgo: brillo y texto gris sobre negro |
| Rendimiento | Una imagen WebP/AVIF de 7-18 KB | Muy bueno | Sombra con blur sobre imagen grande |

Capturas reales de las tres en `design-office/proposals/*/captura-*.png`.

**Selección:** A, incorporando de C la comparación antes/después (sección "El mismo televisor, otra experiencia"). UI UX Pro Max recomendó azul confianza + CTA naranja + Outfit/Work Sans; Avoid AI Design lo rechazó como paleta y pareja tipográfica genéricas (primer orden), y se conservaron de UI UX Pro Max la estructura (hero + funcionalidades + CTA repetido), la lista previa a la entrega y las reglas de accesibilidad. Detalle en `design-office/proposals/PROPUESTAS.md`.

## 5. Tipografía

| Rol | Fuente | Pesos | Por qué |
|---|---|---|---|
| Titulares, cifras, logotipo | Barlow Condensed (OFL 1.1) | 700 | Rótulo industrial condensado; ya es la fuente de titulares de app.usbtv.win (coherencia de marca) |
| Texto, botones, formularios | Atkinson Hyperlegible (OFL 1.1, Braille Institute) | 400, 700 | Diseñada para baja visión: el público incluye personas mayores y pantallas de televisor de baja calidad |

- Servidas desde `/assets/fonts/` (la CSP solo permite fuentes propias). `font-display: swap`. Precarga: Barlow 700 y Atkinson 400.
- Escala: h1 `clamp(3.4rem, 8.4vw, 7.4rem)` interlineado .86 · h2 `clamp(2.4rem, 5vw, 4rem)` .95 · cuerpo 18 px / 1.6 · entrada 1.2 rem · rótulos .9-.95 rem. Nunca menos de 16 px en texto corrido.
- Sin mayúsculas sostenidas ni monoespaciada decorativa. La monoespaciada solo para huellas SHA-256 y rutas.

## 6. Paleta cromática

| Token | Valor | Rol |
|---|---|---|
| `--muro` | `#ECEEE9` | Fondo dominante: la pared del living de día |
| `--muro-2` | `#E0E3DD` | Secciones alternas (sostenibilidad, preguntas) |
| `--tinta` | `#151714` | Texto, bordes de botón, foco sobre fondo claro |
| `--tinta-2` | `#474A44` | Texto secundario (7,71:1 sobre `--muro`, 6,95:1 sobre `--muro-2`) |
| `--linea` | `#B4B8B0` | Separadores de 1 px |
| `--plastico` | `#232522` | Carcasa del televisor, sección de transformación, cierre |
| `--sobre-plastico` / `-2` | `#EEEEE8` / `#B9BBB4` | Texto sobre plástico |
| `--senal` | `#F4B740` | Ámbar USBTV: botones (texto `--tinta` encima: 10,04:1), foco sobre fondo oscuro |
| `--led` | `#C7362B` | Solo el LED de reposo de la ilustración |
| `--pantalla` | `#0B1220` | Fondo real de la interfaz de USBTV OS |
| `--osd` | `#22468F` | Solo el menú de fuentes dibujado ("antes") |

Cada color tiene un trabajo. El ámbar no se usa como texto sobre fondo claro (no alcanza contraste).

## 7. Espaciado y retícula

- Escala de espaciado: 8 · 16 · 24 · 40 · 64 · 104 px (`--e1`..`--e6`). Secciones: 64 px en móvil, 104 px en escritorio.
- Ancho máximo 1240 px; márgenes laterales 16 px en móvil y 40 px desde 720 px.
- Columnas: una en móvil; desde 960 px, retícula asimétrica 5/6 o 4/7 según la sección. Puntos de quiebre: 600, 720, 760, 960, 1100 px.

## 8. Composición

- El ritmo alterna fondo claro, alterno y una sola banda oscura (transformación) antes del cierre oscuro: la página "se apaga y se enciende" como un televisor.
- Las listas de datos (funcionalidades, marcas, ficha de versión, preguntas) son **hojas de especificaciones** con filete superior de 3 px y separadores de 1 px, como el reverso de la caja de un televisor. No hay tarjetas con sombra.
- Una sola acción principal: "Instalar USBTV", siempre igual, repetida en menú, hero, cómo funciona, funcionalidades y cierre.

## 9. Iconografía, fotografía e ilustración

- Sin bibliotecas de iconos. El logotipo es el televisor de línea compartido con la plataforma.
- Los estados de las funcionalidades usan **formas** además del texto: círculo lleno (hardware real), medio círculo (laboratorio), círculo punteado (experimental), rayado (desarrollo), cuadrado (depende del televisor), anillo fino (futura). Nunca solo color.
- Fotografía: no hay fotos de televisores con USBTV porque no existe esa prueba. Las únicas imágenes son **capturas reales** de USBTV OS en emulación, rotuladas.
- Ilustración: televisor, pendrive y menú "antes" dibujados con HTML/CSS/SVG propios. Siempre con el rótulo "Concepto ilustrado" o "Simulación visual, no evidencia de compatibilidad".

## 10. Animación

- **Conexión del pendrive (hero, una vez):** el pendrive entra (transform, 0,7 s), el LED de reposo se apaga, el menú de fuentes desaparece y aparece USBTV OS (opacity, 0,5 s). Cuenta el producto en dos segundos.
- **Cable del recorrido:** la línea que une los cinco pasos se dibuja al entrar en pantalla (transform scaleX/Y, 1,1 s).
- **Comparador antes/después:** responde al arrastre y a las flechas del teclado, sin animación propia.
- Microinteracciones: color de fondo del botón (0,15 s) y desplazamiento de 1 px al presionar.
- Solo `transform` y `opacity`. Con `prefers-reduced-motion: reduce` no hay animaciones ni desplazamiento suave y se ve el estado final.

## 11. Componentes y estados interactivos

| Componente | Estados |
|---|---|
| `.boton` (ámbar, borde 2 px tinta, mín. 52 px de alto) | hover `#FFC95C` · activo desplazado 1 px · foco contorno 3 px tinta (ámbar en fondo oscuro) |
| `.menu-boton` (móvil, < 1100 px) | cerrado / abierto (`aria-expanded`, fondo tinta) · Escape cierra y devuelve el foco |
| Enlaces del menú | subrayado ámbar al pasar · subrayado tinta en la sección visible (`aria-current`) |
| `.filtro` | `aria-pressed` verdadero = relleno tinta |
| Preguntas (`details`) | `+` cerrado, `−` abierto; mín. 60 px de alto |
| Comparador | `input type=range` real, etiqueta visible, `aria-valuetext` |

## 12. Accesibilidad

WCAG 2.2 AA: contraste ≥ 4,5:1 en todo el texto, foco visible, "Saltar al contenido", un solo h1 y títulos sin saltos, objetivos táctiles ≥ 24 px (principales ≥ 44 px), funciona sin JavaScript (menú visible, todas las funcionalidades listadas), respeta movimiento reducido, imágenes con texto alternativo, idioma `es`. Comprobado con axe-core en cada corrida de `tests/portal/test_portal.js`.

## 13. Responsive

Probado en 360×800, 390×844, 768×1024, 1024×768, 1280×800, 1440×900 y 1920×1080, sin desborde horizontal ni textos cortados o encimados (comprobación automática). Menú en panel desplegable bajo 1100 px.

## 14. Reglas de diseño

1. Nada se presenta como disponible si el catálogo (`product/FEATURES.json`) no lo respalda. Los estados vienen del catálogo con su etiqueta original.
2. Toda ilustración que sugiera un televisor funcionando lleva su rótulo de concepto.
3. Ninguna cifra de impacto (ahorro, carbono, residuos) sin medición real.
4. Sin recursos externos, sin cookies, sin analítica.
5. Un cambio de tipografía, color o composición pasa por la auditoría (hooks de `design-office/hooks/`).

## 15. Patrones prohibidos

Degradados morados o azules por defecto; Inter, Outfit o Work Sans como texto principal; tarjetas con sombra en rejilla de tres; glassmorphism; bordes muy redondeados; iconos en cuadrados redondeados; titular con una palabra de otro color; numeración decorativa 01/02/03 (los números del recorrido son pasos reales); fotos de stock; brillos de neón; aspecto de panel administrativo en el portal; textos como "Lleva tu experiencia al siguiente nivel".

## 16. Resultados de auditorías

Ver `reports/portal/` (accesibilidad, rendimiento, seguridad, auditoría visual) e `ITERACIONES.md`. Resumen al 3-dic-2026, servidor local: Avoid AI Design 0 hallazgos P0/P1/P2 en las fuentes; axe-core sin infracciones; Lighthouse móvil 99/100/100/100 y escritorio 100/100/100/100.

## 17. Historial de decisiones

| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-12-03 | Portal nuevo en usbtv.win; la plataforma pasa a app.usbtv.win | Pedido de Manuel (primero smarTV.usbtv.win, cambiado a app.usbtv.win el mismo día) |
| 2026-12-03 | Dirección A "Renacimiento" + comparador de C | Mejor comunicación del producto y menor parecido a plantillas |
| 2026-12-03 | Fondo claro en el portal (la plataforma sigue oscura) | Diferenciar lo comercial de lo operativo sin romper la marca |
| 2026-12-03 | Atkinson Hyperlegible para el texto | Legibilidad para el público objetivo |
| 2026-12-03 | Estados con formas además de texto | No depender del color |
