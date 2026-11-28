#!/usr/bin/env bash
# Prueba EMULADA (QEMU modo usuario) de resmart-hello en todas las arquitecturas compiladas.
# Verifica: (1) el binario arranca en la CPU emulada, (2) el renderizado produce exactamente
# la misma imagen que en x86_64 para cada formato de pixel, (3) se escribe el log de evidencia.
# NO prueba el framebuffer real ni un televisor: QEMU modo usuario no expone /dev/fb0.
set -uo pipefail
BUILD="${1:?ruta a launcher/build}"
WORK="${2:-$(mktemp -d)}"
mkdir -p "$WORK"; cp "$BUILD"/resmart-hello-* "$WORK"/; cd "$WORK"; chmod +x resmart-hello-*
declare -A Q=([armv6-softfloat]="qemu-arm-static -cpu arm1176" [armv7-hardfloat]="qemu-arm-static -cpu cortex-a9"
              [mipsel-mips32r2]="qemu-mipsel-static -cpu 24Kf" [aarch64]="qemu-aarch64-static" [x86_64]="")
fail=0; pass=0
for f in argb8888 rgb565 rgb888; do
  ./resmart-hello-x86_64 --ppm ref-$f.ppm 1280 720 --fmt $f --info LAB --log ev-x86_64.log >/dev/null
  ref=$(sha256sum ref-$f.ppm | cut -d' ' -f1)
  for a in armv6-softfloat armv7-hardfloat mipsel-mips32r2 aarch64; do
    t0=$(date +%s.%N)
    if ${Q[$a]} ./resmart-hello-$a --ppm out-$a-$f.ppm 1280 720 --fmt $f --info LAB --log ev-$a.log >/dev/null 2>err-$a.txt; then
      t1=$(date +%s.%N); h=$(sha256sum out-$a-$f.ppm | cut -d' ' -f1)
      if [ "$h" = "$ref" ]; then echo "PASS emulada $a $f identica a x86_64 ($(echo "$t1-$t0"|bc)s)"; pass=$((pass+1));
      else echo "FAIL emulada $a $f imagen distinta"; fail=$((fail+1)); fi
    else echo "FAIL emulada $a $f no ejecuto: $(cat err-$a.txt)"; fail=$((fail+1)); fi
  done
done
for a in armv6-softfloat armv7-hardfloat mipsel-mips32r2 aarch64; do
  if grep -q "uname: Linux" ev-$a.log && grep -q "directorio_ejecutable: $WORK" ev-$a.log; then echo "PASS evidencia $a"; pass=$((pass+1));
  else echo "FAIL evidencia $a"; fail=$((fail+1)); fi
done
# entradas invalidas
if ./resmart-hello-x86_64 --ppm x.ppm 10 10 >/dev/null 2>&1; then echo "FAIL rechaza resolucion invalida"; fail=$((fail+1)); else echo "PASS rechaza resolucion invalida"; pass=$((pass+1)); fi
if ./resmart-hello-x86_64 --fb /nonexistent >/dev/null 2>&1; then echo "FAIL framebuffer inexistente"; fail=$((fail+1)); else echo "PASS framebuffer inexistente devuelve error"; pass=$((pass+1)); fi
echo "RESUMEN pass=$pass fail=$fail dir=$WORK"
[ $fail -eq 0 ]
