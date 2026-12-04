# Iteraciones del portal usbtv.win (3-dic-2026)

Cada iteración: capturas de Playwright en 7 resoluciones → revisión visual de las capturas → corrección → nueva corrida. Máximo 5.

| # | Problema encontrado | Cómo se detectó | Corrección |
|---|---|---|---|
| 1 | Titular del hero partido en una palabra por línea en 1024 y 1280 px; el pendrive se veía separado del televisor | Revisión visual de capturas | Rejilla del hero `minmax(0,1fr) minmax(0,1.08fr)`, titular con `clamp(3.4rem, 8.4vw, 7.4rem)`, ajuste de capas y ancho del pendrive |
| 2 | "Genérico (no es TV)" aparecía como marca en Compatibilidad | Revisión visual | Filtro de nombres genéricos; se agrupan como "Otros fabricantes" |
| 3 | En móvil el nombre de una funcionalidad se montaba sobre su etiqueta de estado. La prueba no lo detectaba | Revisión visual de 360×800 | Se agregó la comprobación "texto que se sale de su caja", se verificó que detecta la regresión a propósito, y se cambió a tarjeta apilada |
| 4 | Primera corrida en CI: Chromium bien; Firefox falló 2 comprobaciones de foco; WebKit no cargaba estilos | GitHub Actions (corrida 47009090628) | Firefox: el foco de la prueba se da con teclado (Tab), como lo usa una persona. WebKit: el servidor local de pruebas quita `upgrade-insecure-requests` (WebKit lo aplicaba a `http://127.0.0.1`); en producción la cabecera no cambia |

| 5 | WebKit seguía con avisos de CSP; titular del hero muy pegado a la bajada en 1440 px; /descargas decía que no había imagen aunque la 0.4.1 está publicada | Diagnóstico por paso en CI (exactamente un aviso por captura: lo inserta Playwright al fotografiar); revisión visual; captura de Manuel | Los avisos de captura se cuentan aparte solo durante la captura, cualquier otro error sigue fallando; enlaces con cursor explícito; margen del titular de 16 a 24 px; tarjeta de USBTV OS generada desde `usb-creator/preparar.json` y `releases/artifacts.json` |

Resultado de la iteración 5 (corrida 47253672635, 4-dic-2026): Chromium, Firefox y WebKit 118/118 cada uno; Lighthouse y auditoría de diseño en verde.
