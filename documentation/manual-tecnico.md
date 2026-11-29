# Manual técnico y arquitectura (v0.1.0)

## Arquitectura
```
 PC (preparación)                         Televisor (ejecución)
 ┌──────────────────────┐   pendrive    ┌─────────────────────────────────┐
 │ USB Creator          │──────────────▶│ mecanismo autorizado del modelo │
 │  ├ compat.json       │  FAT32/exFAT  │  ├ app web (Tizen/Orsay)  [P]   │
 │  ├ payloads.json     │  + SHA256SUMS │  ├ APK Android TV         [P]   │
 │  └ listas M3U        │               │  └ binario Linux fb (resmart-   │
 │ Compatibility Engine │               │     hello)                [P]   │
 │ Channel Guardian ────┼─ lista funcional ─▶ IPTV Engine (portable)      │
 └──────────────────────┘               └─────────────────────────────────┘
```
[P] = sin mecanismo validado en un TV real.

- **Compatibility Engine** (`compatibility/engine.py`): el estado se calcula con `derive_state()`. Solo una evidencia `prueba_tv_real` con resultado `exito` produce `compatible_verificado`. Las pruebas emuladas nunca lo producen. Si el mecanismo choca con la sección 3, el estado es `incompatible_restricciones`.
- **IPTV Engine** (`iptv/resmart_iptv`): `m3u` (parser con límites), `classify` (reglas deterministas para Chile), `hls` (RFC 8216: variantes, calidad, DRM), `xmltv` (rechaza DOCTYPE/ENTITY), `net` (TLS verificado sin opción de desactivarlo, límites de tamaño, caché condicional ETag/Last-Modified y respaldo a caché), `library` (favoritos y persistencia atómica).
- **Channel Guardian**: DNS, luego HTTP, luego HLS, luego decodificación real con ffmpeg (cuenta fotogramas y tiempo de audio decodificado). Estados posibles: `funcional`, `solo_audio`, `solo_video`, `caido`, `error`, `no_reproduce`, `protegido_drm`, `responde_sin_verificar_reproduccion`. Mantiene `ultima_lista_funcional.m3u` y no la reemplaza por una con menos del 50 % de los canales.
- **USB Creator**: solo lista unidades `tran=usb` extraíbles y montadas que no contengan la raíz del sistema (Linux: lsblk; macOS: diskutil `external physical` + `BusProtocol=USB`; Windows: `Get-Disk BusType=USB` sin IsBoot/IsSystem). Copia, escribe `resmart/SHA256SUMS` y verifica. No formatea.
- **resmart-hello**: C99 sin dependencias, estático con musl. Lee `fb_var_screeninfo`, admite 16, 24 y 32 bpp con offsets arbitrarios, guarda y restaura el framebuffer, y escribe un log de evidencia junto al ejecutable. No abre `/dev/mtd*` ni `/dev/mmcblk*`.

## Compilación
`bash launcher/build.sh` (zig cc). Se eligió musl porque glibc moderno exige kernel ≥ 3.2 **[S: muchos TV usan 2.6.x, sin verificar por modelo]**. ARMv5 no compila con la libc de zig 0.17.1 (faltan atómicos `__sync_*`). Pendiente: probar `arm-linux-gnueabi-gcc` con una musl propia.

## Programación del Guardian
- Linux (cron): `0 */6 * * * python3 /ruta/channel-guardian/guardian.py run --config /ruta/guardian.json --out /ruta/out`
- Bucle propio: `guardian.py loop ... --every-minutes 360` (mínimo 30).
- Límites por defecto: 3 hilos (máximo 8), 1 s entre peticiones al mismo host, listas cacheadas durante 1 h.
