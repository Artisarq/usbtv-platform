# USBTV 1.0 Alpha — Edición de laboratorio (1.0.0-alpha.1)

Primera version oficial de USBTV: Android personalizado con interfaz Smart TV completa, construido sobre todo el trabajo de las versiones experimentales 0.1.0 a 0.4.1 (que se conservan como antecedentes de investigacion). **Solo para laboratorio:** arranca en un PC x86_64 con BIOS/CSM y en la maquina virtual QEMU. **No arranca en televisores** y ningun televisor esta verificado.

- Base: Android 12 (AOSP, binarios del proyecto redroid) + Linux 6.8.
- Arquitectura: x86_64. Plataforma validada: QEMU q35 (emulacion).
- Imagen: `usbtv-os-1.0.0-alpha.1-x86_64.img` (2.27 GB), comprimida `usbtv-os-1.0.0-alpha.1-x86_64.img.zst` (537 MB).
- SHA-256 imagen: `71c878b2c2c101e6ef07ee9d011caf05ab4df314712b213615f3723bcd5ebb00`
- SHA-256 comprimida: `15da20032cbbbfff2b62e71f01b68237ce1a8e17491f2485565818f2f0ae24fd`

## Novedades respecto de la imagen experimental 0.4.1 (publicada el 2-12-2026)

- Identificación de versión: ro.usbtv.name=USBTV 1.0 Alpha — Edición de laboratorio, ro.usbtv.version=1.0.0, ro.usbtv.release=1.0.0-alpha.1, canal alpha y fecha de compilación visibles en la interfaz y en device.json. (implementada y probada en emulación)
- Menú principal: Diez secciones: TV en vivo, Multimedia, Aplicaciones, Listas, Configuración, Almacenamiento, Información, Diagnóstico, Actualizaciones y Acerca de. (implementada y probada en emulación)
- Acceso rápido a aplicaciones: Sección Aplicaciones con todas las apps instaladas que tienen pantalla de inicio. (implementada y probada en emulación)
- Diseño adaptable a resoluciones: Diseño con proporciones relativas; solo se probó a 1280x720. (implementada sin validación)
- Indicador de conectividad: 'En línea' o 'Sin red' arriba a la derecha y estado de red en la barra; aviso al perder o recuperar la red. (implementada y probada en emulación)
- Fecha y hora: Fecha en español y hora local (zona America/Santiago por defecto). (implementada y probada en emulación)
- Información de versión: Versión, canal y compilación en la cabecera, Actualizaciones y Acerca de. (implementada y probada en emulación)
- Notificaciones del sistema: Avisos en pantalla del launcher (listas actualizadas, red, favoritos, errores). No hay centro de notificaciones de Android. (implementada y probada en emulación)
- Clasificación por país: Filtro por lista y por tvg-country. (implementada y probada en emulación)
- Clasificación por categoría: Filtro por group-title. (implementada y probada en emulación)
- Buscador de canales: Escribir letras filtra los canales por nombre. (implementada y probada en emulación)
- Canales favoritos: Tecla F (o amarilla) marca o quita favoritos; se guardan entre reinicios. (implementada y probada en emulación)
- Historial de reproducción: Filtro 'Recientes' con los últimos 30 canales vistos. (implementada y probada en emulación)
- Reconexión automática: Dos reintentos a los 3 s antes de marcar el canal como no disponible. (implementada y probada en emulación)
- Video MP4: H.264 + AAC desde el pendrive. (implementada y probada en emulación)
- Video MKV: Matroska con H.264 + AAC. (implementada y probada en emulación)
- Video AVI: Android 12 de esta base no incluye extractor AVI: el archivo se rechaza con un aviso. (no disponible)
- Audio MP3: Reproducción desde el pendrive. (implementada y probada en emulación)
- Audio AAC / M4A: AAC (ADTS) y M4A. (implementada y probada en emulación)
- Fotografías JPEG: Visor con anterior/siguiente. (implementada y probada en emulación)
- Fotografías PNG: Visor con anterior/siguiente. (implementada y probada en emulación)
- Subtítulos: SRT con el mismo nombre del video (video.srt, video.es.srt). Tecla S activa o desactiva. (implementada y probada en emulación)
- Reproducción desde almacenamiento USB: Archivos en la carpeta media/ del propio pendrive USBTV. (implementada y probada en emulación)
- Unidades USB adicionales: El explorador lista /storage y /mnt/media_rw, pero no se probó un segundo pendrive. (implementada sin validación)
- Explorador de archivos: Carpetas y archivos del pendrive, del almacenamiento interno y de otras unidades, con tipo y tamaño. (implementada y probada en emulación)
- Listas de reproducción: Los archivos del mismo tipo en la carpeta forman una lista; pasa solo al siguiente y CH+/CH- salta. (implementada y probada en emulación)
- Pausa y reanudación: OK o Play/Pausa. (implementada y probada en emulación)
- Control de volumen: Teclas de volumen, + y -, o en Configuración. (implementada y probada en emulación)
- Selección de pistas de audio: Tecla T (o verde) cambia de pista (idioma). (implementada y probada en emulación)
- Ajuste de relación de aspecto: Tecla A (o roja): Ajustar, Rellenar, Estirar, 16:9, 4:3. (implementada y probada en emulación)
- Avance y retroceso: Izquierda/derecha saltan 10 s. (implementada sin validación)
- Lanzador de aplicaciones: Lista de apps con pantalla de inicio; OK abre. (implementada y probada en emulación)
- Instalación de APK compatibles: Desde el explorador: OK sobre un .apk abre el instalador de Android, que pide confirmación. (implementada sin validación)
- Desinstalación de aplicaciones: Tecla U o Menú sobre una app instalada por el usuario. (implementada sin validación)
- Gestión de almacenamiento y permisos de apps: Mediante los ajustes de Android (Configuración > Todos los ajustes). (implementada sin validación)
- Aplicaciones Android compatibles: Apps Android 12 x86_64 sin servicios de Google, instaladas desde APK. (implementada sin validación)
- Diagnóstico de conectividad: Prueba DNS + HTTP contra el servidor de listas con tiempo de respuesta. (implementada y probada en emulación)
- Accesos rápidos: F favoritos, G filtro, T pista, A aspecto, S subtítulos, I información; también teclas de color. (implementada y probada en emulación)
- Idioma español: es-CL por defecto en la imagen. (implementada y probada en emulación)
- Selección de idioma: Abre los ajustes de idioma de Android. (implementada y probada en emulación)
- Fecha, hora y zona horaria: America/Santiago por defecto; se cambia en los ajustes de fecha de Android. (implementada y probada en emulación)
- Configuración de pantalla y resolución: Muestra resolución y densidad; abre los ajustes de pantalla. Cambiar la resolución de salida depende del hardware. (implementada y probada en emulación)
- Configuración de audio: Volumen en Configuración y ajustes de sonido de Android. (implementada y probada en emulación)
- Configuración de red: Abre los ajustes de red de Android. (implementada sin validación)
- Información y gestión de almacenamiento: Uso de cada unidad, contenido multimedia, caché de listas, temporales y registro de errores, con limpieza. (implementada y probada en emulación)
- Información del dispositivo: Versión, Android, fabricante/modelo, arquitectura, ABI, procesador, memoria, kernel, pantalla, idioma, red, ranura. (implementada y probada en emulación)
- Restablecimiento de configuraciones: Borra favoritos, historial y preferencias de USBTV (confirmación con doble OK). (implementada sin validación)
- Diagnóstico del sistema: Errores recientes, último evento, red, listas, recursos, video, ranura y registro de arranque. (implementada y probada en emulación)
- Monitoreo de recursos: Memoria disponible y carga del sistema en Diagnóstico. (implementada y probada en emulación)
- Registro de errores: errores.log persistente del launcher (50 últimos) visible en Diagnóstico. (implementada y probada en emulación)
- Canales Alpha, Beta y Stable: releases/channels.json define los tres canales y sus reglas; USBTV 1.0 Alpha (1.0.0-alpha.1) está en Alpha. (implementada sin validación)
- Documentación de ejecución: INSTALLATION, RECOVERY, BUILD-REPORT, TEST-REPORT y COMPATIBILITY de la versión, con el procedimiento de laboratorio que se ejecutó para las pruebas. (implementada y probada en emulación)
- Imagen descargable real: usbtv-os-1.0.0-alpha.1-x86_64.img.zst con SHA-256 publicado; el instalador la grabó y esa grabación arrancó en QEMU. (implementada y probada en emulación)

## Limitaciones demostradas

- AVI no se reproduce: la base Android 12 no trae extractor AVI.
- Defecto abierto: en emulacion el sistema Android puede reiniciarse solo al abrir apps del sistema (instalador de paquetes, Archivos); en la prueba final eso impidio completar la instalacion de un APK (T13). Ver TEST-REPORT.md.
- En emulacion sin aceleracion el video pierde muchos cuadros (composicion por software) y la pantalla se actualiza cada pocos segundos (espejo de framebuffer).
- Sin Wi-Fi, sin navegador web, sin UEFI, sin ARM. Las listas oficiales de usbtv.win publican hoy 0 canales.
- La conexion TLS real a usbtv.win desde el equipo emulado no se pudo probar en este laboratorio (el laboratorio intercepta TLS); las listas se probaron con un servidor local equivalente firmado con la misma clave.

Ver TEST-REPORT.md, INSTALLATION.md y RECOVERY.md.
