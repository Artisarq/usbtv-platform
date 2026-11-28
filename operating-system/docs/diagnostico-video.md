# Diagnóstico y corrección del video en USBTV OS (x86_64, emulado)

Estado: **corregido en emulación (QEMU TCG)** desde la compilación 0.4.1. No probado en hardware real.
Leyenda: [H] comprobado con evidencia · [S] hipótesis.

## Síntoma en 0.4.0
Al elegir un canal, la pantalla quedaba negra y logcat mostraba `C2SoftAvcDec: graphic view map failed 14`.

## Causas encontradas (en orden)
1. **[H] gralloc.redroid no implementa `lock_ycbcr`.** Codec2 mapea los cuadros YV12 con IMapper 2.0 → `lockYCbCr`,
   el mapper responde UNSUPPORTED y el decodificador falla con C2_CORRUPTED (14).
   Corrección: `src/gralloc-shim/gralloc_usbtv.c` envuelve el módulo y agrega `lock_ycbcr`.
2. **[H] Stride de YV12 no alineado a 16.** gralloc.redroid usa `ALIGN(ancho, 2)`; `getLockedImageInfo` de Android
   aborta si el stride de YV12 no es múltiplo de 16. Corrección: el shim envuelve `alloc()` y alinea el ancho a 16.
3. **[H] La composición por GPU emulada (ANGLE/SwiftShader) no soporta YV12** (`Unknown pixelFormat: 842094169`).
   Corrección: `SoftVideoView` en el launcher convierte YV12 → RGB por CPU (BT.601) y dibuja el cuadro.
   Propiedad `persist.usbtv.video_render`: `soft`, `surface` o `auto` (auto = soft cuando `ro.hardware.egl=angle`).
4. **[H] El `VideoView` tenía fondo negro opaco** que tapaba la Surface. Se quitó.
5. **[H] Stride distinto según quién bloquea el buffer.** El handle de gralloc.redroid (private_handle_t de libhardware,
   magic 0x3141592) no guarda ancho ni stride. El decodificador bloquea 448×240 y ImageReader bloquea el recorte
   426×240; calcular el stride con el ancho bloqueado daba 448 a uno y 432 al otro (imagen cizallada).
   Corrección: `alloc()` anota stride y alto reales en bits altos del campo `flags` del handle
   (gralloc.redroid solo usa el bit 0) y `lock_ycbcr` los lee. Registro de diagnóstico: `lock_ycbcr ... ys=448 bh=240`
   para ambos clientes.
6. **[H] Planos U/V invertidos en el visor.** `android.media.Image` entrega Y, U, V también para YV12.
7. **[H] Conversión lenta.** Leer pixel a pixel desde ByteBuffer tomaba ~1,7 s por cuadro en QEMU; con copia en bloque
   baja a 11–70 ms por cuadro de 426×240 (medido con el registro `USBTV: conversion`).

Intento descartado: modo GPU "host" (mesa gbm) falla con `GRALLOC-GBM: failed to create gbm device` en vgem y bochs.

## Resultado medido (QEMU 8.2.2 TCG, sin KVM, 4 vCPU)
- Señal de prueba HLS local 426×240 a 25 fps: imagen, geometría y colores iguales al cuadro de referencia
  (capturas en `tests/results/usbtv-os/video-0.4.1/`).
- NuPlayer descarta por retraso una parte grande de los cuadros: 57 % a los ~10 s y 84 % a los ~20 s
  (`dumpsys media.player`, con 8 imágenes en ImageReader). Con 4 imágenes era 96–98 %.
- [S] La causa del descarte es la lentitud de la emulación por software (TCG). En hardware real o con KVM no está medido.

## Pendiente
- Medir en hardware equivalente (nivel 3) y en un TV (niveles 3–5).
- Composición YV12 por hardware en placas ARM: depende del gralloc/HWC de cada SoC.
