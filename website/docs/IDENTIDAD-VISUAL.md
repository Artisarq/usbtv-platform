# Identidad visual USBTV

- **Marca:** USBTV. Eslogan principal «Tu televisor merece una segunda vida». Secundario «Un USB. Una nueva experiencia.»
- **Logotipo:** televisor con un pendrive cian conectado al costado y un botón de reproducción (`assets/icons/icons.svg#logo`, `favicon.svg`). Solo colores planos, sin degradados, para que funcione como icono pequeño.
- **Paleta:** fondo `#050912`, superficies `#0c1628` / `#0f1c33`, líneas `#1c2c48`, texto `#eef4ff`, texto secundario `#a3b3cf`, azul eléctrico `#2f7bff`, cian `#22d3ee`. Estados: verde `#34d399` (verificado), ámbar `#fbbf24` (parcial/aviso), azul claro `#7cc7ff` (en investigación), rojo `#f87171` (incompatible), gris `#7d8db0` (sin información).
- **Tipografía:** las fuentes del sistema (`system-ui`) para el texto y monoespaciada del sistema para etiquetas técnicas, en mayúsculas con espaciado amplio. No se descargan fuentes: cumple «sin recursos externos» y carga instantánea.
- **Efectos:** halos radiales suaves en el fondo, sombra luminosa azul/cian en tarjetas destacadas, barra degradada en los indicadores. Animaciones CSS livianas solo en el televisor del inicio (10 s en bucle), desactivadas con movimiento reducido.
- **Iconografía:** sprite SVG local de trazo (24 px, `currentColor`), 24 símbolos.
- **Visualización del objetivo:** televisor LCD «SIN SEÑAL» que recibe un pendrive y muestra un menú de apps. Siempre acompañada de la etiqueta «Visualización conceptual» y el texto «No existe todavía una implementación validada».
- **Imagen para redes:** `assets/images/og-usbtv.png` (1200×630), generada desde HTML/SVG local con `tools/render_images.js`.
- **Tono:** directo, honesto, sin promesas. Cada beneficio de USBTV lleva la marca «Proyectado» cuando no está comprobado.
