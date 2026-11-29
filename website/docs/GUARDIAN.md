# Integración con USBTV Guardian

## Regla
Un canal se publica en `/listas/` solo si cumple **las dos** condiciones:
1. **Disponibilidad:** el Channel Guardian lo marcó `funcional` o `solo_audio` (decodificación real con ffmpeg) en una revisión de hace 7 días o menos. Caídos, errores, `protegido_drm` y `responde_sin_verificar_reproduccion` se descartan.
2. **Autorización:** figura en `data_src/autorizaciones.json` con tipo (`licencia_explicita`, `permiso_escrito` o `politica_publica_del_titular`), descripción, URL de evidencia, quién lo revisó y fecha.

Que un enlace funcione no autoriza a redistribuirlo. La herramienta no decide sobre autorizaciones: solo exige que una persona las haya documentado. Si la autorización de un canal es dudosa, no se registra.

## Listas
| Archivo | Criterio |
|---|---|
| `chile.m3u` | país `CL` |
| `latinoamerica.m3u` | países de América Latina (incluye Chile) |
| `internacional.m3u` | países fuera de América Latina |
| `noticias.m3u`, `cultura.m3u`, `educacion.m3u` | categoría del canal |
`listas/index.json` resume los canales por lista y la fecha de la última verificación. Las URL duplicadas se publican una sola vez; nombres con comillas o saltos de línea se neutralizan para que no inyecten entradas.

## Ciclo de operación
```
python3 ../ReSmartUSB/channel-guardian/guardian.py run --m3u <fuente-candidata>.m3u --out guardian-out
python3 build.py --informe-guardian guardian-out/informe-AAAAMMDD-HHMMSS.json
python3 tools/verify_site.py usbtv      # y desplegar
```
Los televisores deben consumir `https://usbtv.win/listas/*.m3u`, nunca m3u.cl directamente.

## Estado actual
- 0 canales publicados: el registro de autorizaciones está vacío y no hay informe del Guardian con canales reales (m3u.cl estuvo bloqueado en el laboratorio).
- **Pendiente en la app de TV:** `ReSmartUSB/platforms/web-tv/app/config.json` todavía apunta a `https://m3u.cl/lista/CL.m3u`. Debe cambiarse a `https://usbtv.win/listas/chile.m3u` cuando el sitio esté publicado. No lo cambié en este hilo porque pertenece al paquete del producto.
