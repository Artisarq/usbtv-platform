# Informe del ciclo 2 ampliado, ReSmart USB (sección 28)

Fecha: 2026-11-27 · Versión generada: **0.3.0** · Paquete: `releases/ReSmartUSB-0.3.0.zip`
Alcance pedido por Manuel: televisores desde 2010 en adelante, varias marcas. Sin acceso al TV de prueba, así que no se piden más datos del equipo.

Leyenda: **[H]** hecho comprobado · **[S]** hipótesis técnica · **[P]** objetivo pendiente

## 0. Actualización 2026-11-27: TV del piloto Samsung UN28F4000AG
- [H] Etiqueta: modelo UN28F4000AG, Model Code UN28F4000AGXZS, versión LS02, fabricado en México. Manuel confirma que **no es Smart TV**, y por eso se eligió para el piloto.
- [H] **No encontré ninguna vía autorizada para ejecutar código desde USB en este modelo.** Su USB sirve para dos cosas:
  - reproducir archivos (ConnectShare Movie: video DivX, MP4, 3GP, AVI, ASF, MKV, MOV, FLV; audio MP3, AAC, WMA; foto JPG; según la ficha de la variante UA28F4000);
  - actualizar el firmware, que es una escritura permanente y queda fuera de la sección 3.
- [H] Ninguna fuente consultada indica Wi-Fi ni LAN. [S] Sin red integrada no hay IPTV en vivo posible solo con el TV.
- [S] El SoC es desconocido. El firmware T-MX13AUSC no permite deducirlo con certeza.
- Corrección: la hipótesis anterior ("Samsung 2012 Orsay") era incorrecta. La familia F/H del motor ya excluye la F4000.
- Lo que sí es posible dentro de las restricciones: un pendrive con contenido grabado y autorizado que el reproductor del TV abre. Eso no convierte el TV en Smart TV ni da canales en vivo.

## 1. Funcionalidades implementadas
- **Samsung Orsay (2010-2014).** La app ReSmart TV detecta el entorno Orsay. Usa `Common.API.Widget` (`sendReadyEvent`, `blockNavigation` para RETURN, `sendReturnEvent` para salir), los códigos de tecla de `TVKeyValue` y el plugin de video `SAMSUNG-INFOLINK-PLAYER` (`Play` con sufijo `|COMPONENT=HLS` para .m3u8, `Stop`, `SetDisplayArea`, eventos por nombre de función). El uso se tomó de código público citado en `player.js`. El `config.xml` sigue la plantilla oficial de Samsung (cordova-sectv-orsay, Apache-2.0). Se empaqueta como carpeta para la raíz del pendrive: `releases/samsung-orsay/ReSmartTV`.
- **Android TV / Google TV.** App WebView (`platforms/android-tv/src`) que carga la misma interfaz y traduce BACK, CH+/CH- y la tecla roja. `build_apk.py` arma el APK **sin el SDK de Google**, que está bloqueado en el laboratorio. Usa dos jar públicos de Maven Central verificados por SHA-1, un codificador propio del manifiesto binario y firma v1 con el JDK. Resultado: `releases/android-tv/ReSmartTV.apk` (17 KB).
- **Compatibility Engine** (19 registros):
  - Samsung separado por año: 2010 C (red), 2011 D (red, pendiente), 2012 E (USB, con evidencia oficial) y 2013-2014 F/H (USB, contradicho por la documentación oficial).
  - Plataformas nuevas: Roku, Panasonic Firefox OS, Hisense VIDAA y Philips NetTV.
  - Mecanismo nuevo: `navegador_web`.
- **USB Creator:** paquetes para Samsung 2012, Samsung 2013-2014 y Android TV. Para Roku, Panasonic Firefox OS, Philips NetTV e Hisense VIDAA se bloquea con el motivo.
- `scripts/build_releases.sh` genera los dos paquetes y `releases/SHA256SUMS-paquetes.txt`.

## 2. Funcionalidades verificadas
| Componente | Tipo de prueba | Resultado |
|---|---|---|
| App en modo Orsay | **simulada con mocks** de las APIs Samsung (Chromium) | [H] 11/11 |
| APK Android TV | **estructural**: jarsigner, androguard, cabecera DEX, contenido. No se ejecutó | [H] 12/12 |
| App Tizen y webOS | simulada (Chromium, video WebM) | [H] 18/18 cada una |
| Compatibility Engine | simulada | [H] 12/12 |
| USB Creator | simulada | [H] 11/11 |
| Launcher en QEMU, IPTV, Guardian, Hello World | emulada / simulada | [H] sin fallos |
| **Cualquier componente en un TV o dispositivo Android** | **TV real / hardware** | [P] **0 pruebas** |

Las pruebas Orsay comprueban que la app llama a las APIs como en el código de referencia: aviso de listo, área de video 960x540, teclas Samsung, sufijo HLS, reintento y paso a la fuente alternativa, RETURN dentro de la app, números y salida. **No prueban el firmware real.** Si el TV se comporta distinto, la prueba no lo detecta.
Registro: `tests/results/resultados-20261127T130720Z.txt` (9 bloques, 0 fallos).

## 3. Plataformas investigadas (2010 en adelante)
| Plataforma | Mecanismo | ¿Desde USB? | Evidencia |
|---|---|---|---|
| Samsung 2012 (E) | Carpeta de la app en el pendrive; corre sin instalar | **Sí** | [H] Página oficial legacy: "This method works only on 2012 platform and is not recommended." También un proyecto IPTV público (comunidad) |
| Samsung 2013-2014 (F/H) | El mismo | Discutido | [H] La documentación oficial lo contradice. Xataka y SamyGO dicen que funciona |
| Samsung 2010-2011 (C/D) | App Sync por red con usuario "develop" | No | [H] Guía oficial de 2010. Para 2011 solo hay comunidad con dudas |
| Samsung Tizen 2015+ | `userwidget` en USB o Developer Mode por red | Discutido | Sin cambios desde el ciclo 1 |
| LG NetCast 2012-2013 | `lgapps` en USB con paquete de LG App Test | Sí | Sin cambios desde el ciclo 2 |
| LG webOS 2014+ | Developer Mode por red | No | Sin cambios |
| Android TV / Google TV | Instalar el APK desde el pendrive | Sí (se instala) | [H] Comunidad de Sony y fuentes secundarias |
| Roku TV | Developer Mode oficial por red, BrightScript | No | [H] Página oficial de Roku. [S] Que aplique igual a los Roku TV de otras marcas |
| Panasonic Firefox OS | WebIDE por IP, solo apps hosted | No | [H] Fuente secundaria (2016) |
| Philips NetTV | Navegador Opera apuntando a un servidor web | No | [H] Comunidad (Plex, 2012) |
| Hisense VIDAA | DNS y consola de terceros | No | [H] Comunidad. **Viola la sección 3** (servidores no autorizados) |
| Fire TV, Sony no Android, Panasonic sin Firefox OS, TCL no Android, otras marcas | — | — | [P] No investigado |

TV de prueba: ver sección 0 (UN28F4000AG, no Smart). La hipótesis Orsay de la versión anterior de este informe era incorrecta.

## 4. Modelos compatibles comprobados
**Ninguno.** [H]

## 5. Modelos pendientes (experimentales, por orden de interés)
1. **Samsung 2012 serie E:** pendrive y sin instalar, con respaldo oficial. Riesgo: el `.sig` de la FAQ.
2. LG NetCast 2012-2013: pendrive y sin instalar; depende de LG App Test.
3. Android TV / Google TV: se instala desde el pendrive y se puede desinstalar.
4. Samsung 2013-2014 F/H: el mismo paquete que 2012, contradicho por Samsung.
5. Samsung Tizen J–T: necesita el `.wgt` firmado.
6. Por red (diagnóstico, no cumplen "desde USB"): LG webOS, Samsung 2010-2011, Roku, Panasonic Firefox OS.

## 6. Errores encontrados y correcciones
1. `javac -bootclasspath android-all.jar` fallaba: el jar no contiene `java.lang`. Ahora se compila con `--release 8` y el framework en el classpath.
2. La prueba Orsay tenía una comprobación siempre verdadera (`|| true`). Se eliminó y la prueba quedó en 11/11 sin trampa.
3. La prueba de salida Orsay necesitaba un tercer RETURN (reproductor → grilla → menú → salir). Se ajustó a ese flujo real de la app.

## 7. Decisiones tomadas sin instrucciones explícitas
1. Generar el APK sin el SDK de Google: el laboratorio no tiene acceso a dl.google.com. Consecuencia: sin icono ni banner, y firma solo v1 (válida con targetSdk 25).
2. Paquetes de release **sin canales empaquetados**: la app descarga al iniciar la lista configurada (m3u.cl). Así no se distribuye una lista no verificada.
3. La clave de firma del APK está en `/mnt/project-files/ReSmartUSB-claves/` (keystore y contraseña), **fuera del ZIP**. Es necesaria para publicar actualizaciones con la misma firma. Si prefieres otra clave, se cambia con `RESMART_KEYSTORE`.
4. Hisense VIDAA queda como `incompatible_restricciones` porque el único método conocido depende de servidores de terceros.
5. Samsung 2013-2014 tiene paquete en el USB Creator a pesar de la contradicción oficial, con una advertencia explícita. Probarlo no tiene riesgo: no escribe el firmware y se revierte retirando el pendrive.

## 8. Dependencias pendientes
- Una prueba en un TV real. No se pide nada ahora: queda para cuando haya acceso a un equipo.
- Samsung Orsay: saber si el TV exige el `.sig` ligado al DUID. Si lo exige, no hay vía autorizada conocida.
- Sitio usbtv.win: sigue sin publicar, a la espera de tu aprobación. Varias rutas (Panasonic, Philips) dependen de tener la app alojada.

## 9. Próximas acciones concretas
1. Con un TV disponible: `python3 compatibility/engine.py match <Marca> <Modelo>` y la ruta que corresponda de `documentation/hello-world-validacion.md` (E para Samsung 2012, F para Android TV).
2. Versión alojada de la app para los TV que solo abren URL (Philips NetTV, Panasonic Firefox OS). Depende del sitio.
3. Investigar Fire TV, Sony Bravia no Android y TCL no Android.
4. Integrar XMLTV en la app.

## 10. Ubicación
- Repositorio: `/mnt/project-files/ReSmartUSB/`
- ZIP: `/mnt/project-files/ReSmartUSB/releases/ReSmartUSB-0.3.0.zip` (+ `.sha256`)
- Paquetes para el pendrive: `releases/samsung-orsay/ReSmartTV/`, `releases/android-tv/ReSmartTV.apk`
