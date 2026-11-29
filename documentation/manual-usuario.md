# Manual de usuario (v0.3.0, experimental)

Todavía no existe un televisor verificado. Esta versión sirve para **probar** en un equipo propio.

1. Instala Python 3 en tu computador.
2. Mira la etiqueta trasera del televisor y anota la marca y el modelo exacto.
3. Busca tu modelo: `python3 compatibility/engine.py match <Marca> <Modelo>`
4. Si aparece `compatibilidad_experimental`, sigue `documentation/hello-world-validacion.md`.
5. Si aparece `pendiente_investigacion` o "sin registros", todavía no hay forma de usar ReSmart en ese televisor. Envía la marca, el modelo y una foto de la etiqueta para investigarlo.
6. Para preparar un pendrive: `python3 usb-creator/resmart_creator.py dispositivos` y luego `preparar --modelo-id <id> --destino <unidad>`.


### Atajos por tipo de televisor (todos sin probar en un TV real)
- **Samsung 2012 (modelos con E tras la pulgada, p. ej. UE40ES6800):** `preparar --modelo-id samsung-orsay-2012-e`. Copia la carpeta `ReSmartTV` a la raíz del pendrive. Conéctalo con el TV encendido y busca "ReSmart TV" en Smart Hub.
- **Samsung 2013-2014 (F o H):** igual, con `samsung-orsay-2013-2014-f-h`. Samsung dice que el USB solo funciona en 2012, así que puede no funcionar.
- **Android TV / Google TV:** `preparar --modelo-id android-tv-sideload`. Copia `ReSmartTV.apk`. Permite orígenes desconocidos y ábrelo con un gestor de archivos.
- **Roku, Panasonic Firefox OS, Philips NetTV, Hisense VIDAA:** todavía no se pueden preparar con pendrive. El motivo aparece al intentarlo.

ReSmart nunca te pedirá actualizar o reemplazar el firmware del televisor.
