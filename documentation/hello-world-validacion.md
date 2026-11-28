# Hito 1: procedimiento de validación física del Hello World

**Estado: NO completado.** No hubo acceso a un televisor físico. Este documento describe cómo hacer la prueba y qué evidencia registrar.

## Requisitos para cualquier prueba
- El televisor debe ser propio o estar expresamente autorizado (sección 17).
- Antes de empezar, anota la versión de firmware (Menú > Soporte > Información del producto o equivalente) y saca una foto de la etiqueta trasera con el modelo exacto.
- No aceptes actualizaciones de firmware durante la prueba.
- Usa un pendrive FAT32 sin datos importantes.

## Ruta A: Samsung Tizen (series J, K, M, N, Q, R, T; 2015-2020)
Riesgo estimado: bajo **[S]**. La app se instala en el almacenamiento de apps, no en el firmware, y se puede desinstalar.

1. En el PC: instala Tizen Studio (gratuito) con la extensión TV. Crea un perfil de certificado Samsung (requiere una cuenta Samsung gratuita).
2. Importa `platforms/samsung-tizen/hello-world/` como proyecto web Tizen, empaquétalo y fírmalo. Resultado: `ReSmartHello.wgt`.
3. Copia el `.wgt` a `releases/samsung-tizen/ReSmartHello.wgt` y ejecuta:
   `python3 usb-creator/resmart_creator.py preparar --modelo-id samsung-tizen-j-to-t --destino <PUNTO_DE_MONTAJE>`
4. Con el TV encendido, conecta el pendrive y observa si aparece un aviso de instalación (según la fuente secundaria).
5. **Si no aparece nada** (posible, porque Samsung dice que la vía USB ya no está soportada): usa la vía oficial del modo desarrollador por red, descrita en https://developer.samsung.com/tv/develop/getting-started/using-sdk/tv-device. Esa vía no cumple "desde USB". Registra el resultado como `parcial` o `fallo` para el mecanismo USB.
6. Abre "ReSmart Hello". Esperado: pantalla azul oscuro con "ReSmart USB — Hello World", el agente de usuario y "Tecla: ..." al pulsar flechas, OK y números. VOLVER cierra la app.
7. Retorno al estado original: desinstala la app, retira el pendrive, reinicia y comprueba que el TV funciona igual que antes.

## Ruta B: binario nativo `resmart-hello` (Linux con framebuffer)
Solo aplica si existe un mecanismo **autorizado** para lanzar un programa en el TV. En el ciclo 1 no se identificó ninguno para TV no smart. Los binarios están listos para cuando aparezca:
- `launcher/build/resmart-hello-{armv6-softfloat,armv7-hardfloat,mipsel-mips32r2,aarch64}` (estáticos con musl, compatibles con kernels 2.6 según la documentación de musl **[S]**)
- `launcher/run-hello.sh` elige el binario según `uname -m`, dibuja en `/dev/fb0` durante 20 s, restaura la imagen y escribe `resmart_hello.log` en el pendrive (CPU, memoria, kernel y montajes).

## Formulario de evidencia (rellenar y guardar en `tests/results/tv-real/`)
```
fecha:
persona que prueba:
fabricante / modelo exacto (etiqueta):
version de firmware antes:
ruta (A/B):
pendrive (marca, capacidad, FAT32):
1. ejecucion de codigo propio (si/no, foto o video):
2. lectura desde USB (si/no):
3. uso del procesador del TV (log o agente de usuario):
4. texto en pantalla (foto):
5. control remoto (teclas que funcionaron):
6. firmware conservado (version despues = antes):
7. retorno al estado original tras reiniciar sin pendrive (si/no):
observaciones:
```
Para registrarlo en la base:
`python3 compatibility/engine.py add-evidence <id> prueba_tv_real exito|parcial|fallo "descripcion" --url <ruta-a-foto-o-video>`

## Ruta C: LG NetCast 2012-2013 (desde USB, sin instalar)
1. Arma la app: `python3 scripts/build_tv_apps.py --m3u <lista> --target webos`. Usa el zip `ReSmartTV-webos-sin-firmar.zip`; NetCast no necesita appinfo.json, pero no estorba **[S]**.
2. Sube el zip a "App Test" en el portal LG Developer (requiere cuenta gratuita). **Si el servicio ya no existe, esta ruta queda bloqueada.** Regístralo así en la base.
3. Descomprime el paquete descargado en `releases/lg-netcast/` (debe quedar `releases/lg-netcast/lgapps/installed/<id>/`).
4. `python3 usb-creator/resmart_creator.py preparar --modelo-id lg-netcast-usb-test --destino <PUNTO_DE_MONTAJE>`
5. En el TV: inicia sesión con la misma cuenta, conecta el pendrive y abre MyApps, luego el icono USB.
6. Esperado: la app ReSmart TV aparece y responde a las flechas. Prueba si el video se reproduce: es la parte con más incertidumbre.
7. Retira el pendrive, reinicia y comprueba que la app desapareció y que el TV funciona igual.

## Ruta D: LG webOS (2014 en adelante, por red, no USB)
Sirve como diagnóstico de la app, aunque no cumple "desde USB": instala Developer Mode, ejecuta `ares-package build/apps/webos/ReSmartTV` y luego `ares-install <archivo>.ipk`. Las apps se borran cuando expira el límite de 1000 horas.

## App ReSmart TV completa en Samsung Tizen
Igual que la Ruta A, pero importando `build/apps/tizen/ReSmartTV` (generado con `scripts/build_tv_apps.py --target tizen`). Prueba con un canal de la lista funcional del Guardian.

## Ruta E: Samsung Orsay 2012 (serie E), desde USB, sin instalar
Es la ruta con mejor evidencia oficial para un TV de 2010 en adelante. La página oficial del Legacy Platform de Samsung dice que copiar la app a un pendrive y ejecutarla en el TV "works only on 2012 platform". Ninguna de las dos cosas se ha probado aquí.
1. `bash scripts/build_releases.sh` (genera `releases/samsung-orsay/ReSmartTV`).
2. `python3 usb-creator/resmart_creator.py preparar --modelo-id samsung-orsay-2012-e --destino <PUNTO_DE_MONTAJE>`. Debe quedar `ReSmartTV/index.html` y `ReSmartTV/config.xml` en la raíz del pendrive (FAT32).
3. Con el TV encendido y en red, conecta el pendrive y abre Smart Hub.
4. Esperado: aparece "ReSmart TV". Las flechas mueven el menú, OK reproduce y RETURN vuelve atrás (en el menú principal, RETURN sale).
5. Si no aparece: anota "no aparece" en el formulario. La causa probable es el archivo `.sig` ligado al DUID que menciona la FAQ legacy, pero eso es una hipótesis.
6. Retira el pendrive y comprueba que el TV funciona igual. No se escribe nada en el firmware.
Para 2013-2014 (F/H) el procedimiento es el mismo con `samsung-orsay-2013-2014-f-h`, pero la documentación oficial lo contradice.

## Ruta F: Android TV / Google TV (instala el APK; se puede desinstalar)
1. `bash scripts/build_releases.sh` y luego `preparar --modelo-id android-tv-sideload --destino <PUNTO_DE_MONTAJE>`.
2. En el TV, permite orígenes desconocidos para el gestor de archivos (el nombre del menú cambia por marca). Abre `ReSmartTV.apk` desde el pendrive.
3. Esperado: la app abre la misma interfaz. BACK vuelve atrás, CH+/CH- cambian de canal. Si no aparece en el inicio, búscala en Ajustes > Aplicaciones (no tiene banner).
4. Para revertir: desinstálala.
