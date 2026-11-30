# Auditoría del programa nativo de prueba (resmart-hello), 2026-11-30

Pedido: revisar el indicador "compilado para 0 arquitecturas y probado en QEMU para 4" y registrar qué se ejecutó.
Todo lo de abajo se ejecutó en la nube (Linux x86_64) el 2026-11-30. Es prueba **emulada**, no en televisor.

## Qué es
- Código fuente propio de USBTV: `launcher/src/hello.c`, `launcher/src/render.c`, `launcher/src/render.h`, `launcher/src/font16x32.h`
  (fuente DejaVu convertida con `launcher/tools/gen_font.py`). No hay binarios externos ni de referencia.
- Dibuja una pantalla de prueba (framebuffer o archivo PPM) y escribe un registro de evidencia.

## Compilación
- Compilador: zig 0.17.1 (`pip install ziglang==0.17.1`), `zig cc` con musl, estático.
- Comando: `bash launcher/build.sh`
- Opciones: `-Os -static -Wall -Wextra -Werror -std=c99 -D_DEFAULT_SOURCE -fno-pie -no-pie`, luego `objcopy --strip-all`.

| Arquitectura | Destino zig | CPU | Formato (file) | Bytes | SHA-256 |
|---|---|---|---|---|---|
| aarch64 | aarch64-linux-musl | generic | ELF 64-bit LSB executable, ARM aarch64 | 51464 | `1836d95fbfbfb0380ac7ec27fc17da5f33bd475730eb5546b1d2e73de11cf060` |
| armv6-softfloat | arm-linux-musleabi | arm1176jzf_s | ELF 32-bit LSB executable, ARM | 44496 | `bab6c75e986ff9f045e99ddf78137d5310050631f3f7cec52a49104b102c3b25` |
| armv7-hardfloat | arm-linux-musleabihf | cortex_a9 | ELF 32-bit LSB executable, ARM | 42512 | `6d48319be9eb4980c4b051a3dad5cb170c8f037ed8c72a9f189fed73e0333238` |
| mipsel-mips32r2 | mipsel-linux-musleabi | mips32r2 | ELF 32-bit LSB executable, MIPS | 87732 | `503f60cb8559dcc75e5d831f7c3e32cf3fc3d96178aa6f22c6075e384cd94ed1` |
| x86_64 | x86_64-linux-musl | x86_64 | ELF 64-bit LSB executable, x86-64 | 44448 | `bcf90899c59d815b24a338c5bf2d31878a41a7cc98e6788e24c3a6b3d430fcc2` |

**Reproducible:** los 5 SHA-256 coinciden con los de la compilación anterior guardada en la carpeta del proyecto
(`ReSmartUSB/launcher/build/SHA256SUMS`).

## Ejecución en QEMU
- QEMU: qemu-arm version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.18), modo usuario (`qemu-*-static`).
- Comando: `bash tests/launcher/test_launcher_qemu.sh launcher/build`
- CPU emuladas: armv6 `-cpu arm1176`, armv7 `-cpu cortex-a9`, mipsel `-cpu 24Kf`, aarch64 por defecto. x86_64 corre nativo y es la referencia.
- Qué verifica: cada binario dibuja 1280×720 en ARGB8888, RGB565 y RGB888; la imagen debe ser idéntica bit a bit a la de x86_64;
  el registro debe existir; entradas inválidas deben rechazarse.
- Resultado observado: `RESUMEN pass=18 fail=0` (12 imágenes idénticas, 4 registros, 2 rechazos).
- Límite: QEMU en modo usuario no tiene pantalla ni /dev/fb0. No prueba el framebuffer real ni un televisor.

## Por qué el sitio decía "0"
`launcher/build/` está en `.gitignore`, así que el despliegue no tenía los binarios y contaba 0, mientras que el resultado de QEMU
salía de un registro de texto guardado en `tests/results/`. Corrección: `.github/workflows/deploy.yml` ahora compila y prueba en QEMU
antes de construir el sitio, y `website/build.py` (`auditar_binario`) solo cuenta un binario si su SHA-256 coincide con
`SHA256SUMS`. La tabla se publica en usbtv.win/estado#auditoria.
