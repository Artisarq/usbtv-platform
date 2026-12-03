# Matriz inicial de compatibilidad de USBTV

Generada desde `data/compatibility.json` (2026-12-03T00:59:11+00:00), que a su vez viene de `ReSmartUSB/compatibility/compat.json` (2026-11-27T15:51:46+00:00).

Estado derivado de la evidencia. Ningún registro tiene pruebas en un televisor real. Los registros son familias o grupos de modelos, no modelos exactos. Un campo null significa 'sin dato', nunca 'no aplica'.

## Resumen

| Resultado | Registros |
|---|---|
| Compatible verificado | 0 |
| Parcialmente compatible | 0 |
| En investigación | 16 |
| Incompatible verificado | 0 |
| Sin información suficiente | 4 |

## Registros

| Fabricante | Modelo / familia | Años | Procesador | Arquitectura | RAM | Firmware | USB | Arranque externo | Mecanismo | Pruebas en TV real | Resultado | Estado del motor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Generico | TV LCD no smart con SoC MStar (multiples marcas OEM) | 2008–2020 | Sin dato | MIPS o ARM segun generacion (el documento de MBoot menciona ambas y un 8051 para gestion de energia) | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | No se conoce un mecanismo autorizado. | 0 | En investigación | Pendiente de investigación |
| Generico (no es TV) | PC x86_64 con BIOS/CSM o maquina virtual QEMU q35 | Sin dato | Sin dato | x86_64 | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | arranque_usb_bios | 0 | En investigación | Pendiente de investigación |
| Hisense | VIDAA OS (tambien Sharp/Toshiba con VIDAA) | Sin dato | Sin dato | Sin dato | Sin dato | VIDAA | Sin dato | Sin evidencia de arranque desde USB | Instalación por red en modo desarrollador. No es por USB. | 0 | En investigación | Descartado por las reglas del proyecto |
| LG | Plataformas con lxboot o U-Boot MStar (openlgtv/bootSdk) | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | Encadenar código desde el bootloader. Modifica el arranque: descartado por las reglas del proyecto. | 0 | En investigación | Descartado por las reglas del proyecto |
| LG | Smart TV NetCast 2012-2013 (con mas de un puerto USB) | 2012–2013 | Sin dato | Sin dato | Sin dato | NetCast 2.0 (2011), 3.0 (2012), 4.0/4.5 | Sin dato | Sin evidencia de arranque desde USB | Carga de una app desde USB. No es arranque de un sistema operativo. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| LG | webOS (todas las versiones con Developer Mode app) | Sin dato | Sin dato | Sin dato | Sin dato | webOS | Sin dato | Sin evidencia de arranque desde USB | Instalación por red en modo desarrollador. No es por USB. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Panasonic | Viera con Firefox OS | Sin dato | Sin dato | Sin dato | Sin dato | Firefox OS | Sin dato | Sin evidencia de arranque desde USB | Instalación por red en modo desarrollador. No es por USB. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Philips | NetTV no Android (tambien Sharp, B&O, Loewe) | Sin dato | Sin dato | Sin dato | Sin dato | Firmware con navegador Opera | Sin dato | Sin evidencia de arranque desde USB | navegador_web | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Samsung | Internet@TV 2010 | 2010 | Sin dato | Sin dato | Sin dato | Firmware Samsung con motor web: Gecko (2010-2011) y WebKit (2012-2014) segun la pagina oficial legacy | Sin dato | Sin evidencia de arranque desde USB | Instalación por red en modo desarrollador. No es por USB. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Samsung | Series J, K, M, N, Q, R, T (Tizen) | 2015–2020 | Sin dato | Sin dato | Sin dato | Tizen | Sin dato | Sin evidencia de arranque desde USB | Carga de una app desde USB. No es arranque de un sistema operativo. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Samsung | Smart TV 2011, serie D (Orsay, Gecko) | 2011 | Sin dato | Sin dato | Sin dato | Firmware Samsung con motor web: Gecko (2010-2011) y WebKit (2012-2014) segun la pagina oficial legacy | Sin dato | Sin evidencia de arranque desde USB | Instalación por red en modo desarrollador. No es por USB. | 0 | En investigación | Pendiente de investigación |
| Samsung | Smart TV 2012, serie E/ES/EH (Orsay, WebKit) | 2012 | Sin dato | Sin dato | Sin dato | Firmware Samsung con motor web: Gecko (2010-2011) y WebKit (2012-2014) segun la pagina oficial legacy | Sin dato | Sin evidencia de arranque desde USB | Carga de una app desde USB. No es arranque de un sistema operativo. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Samsung | Smart TV 2013-2014, series F y H (Orsay, WebKit) | 2013–2014 | Sin dato | Sin dato | Sin dato | Firmware Samsung con motor web: Gecko (2010-2011) y WebKit (2012-2014) segun la pagina oficial legacy | Sin dato | Sin evidencia de arranque desde USB | Carga de una app desde USB. No es arranque de un sistema operativo. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Samsung | UN28F4000AG | 2013 | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | No se conoce un mecanismo autorizado. | 0 | En investigación | Pendiente de investigación |
| Varios | Televisores Android TV (TCL, Sony, Philips, Hisense y otros) | Sin dato | Sin dato | Sin dato | Sin dato | Android TV | Sin dato | Sin evidencia de arranque desde USB | Carga de una app desde USB. No es arranque de un sistema operativo. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Varios | Televisores con Roku TV (TCL, Hisense, Sharp y otros) | Sin dato | Sin dato | Sin dato | Sin dato | Roku OS | Sin dato | Sin evidencia de arranque desde USB | Instalación por red en modo desarrollador. No es por USB. | 0 | En investigación | Experimental (documentado, sin prueba en TV) |
| Panasonic | Viera sin Firefox OS (2010-2014 y otros) | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | No se conoce un mecanismo autorizado. | 0 | Sin información suficiente | Pendiente de investigación |
| Sony | Bravia no Android (2008-2015) | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | No se conoce un mecanismo autorizado. | 0 | Sin información suficiente | Pendiente de investigación |
| TCL | No Android | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | No se conoce un mecanismo autorizado. | 0 | Sin información suficiente | Pendiente de investigación |
| Varios | Toshiba, Sharp, AOC, JVC, RCA, Haier, Sanyo | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin dato | Sin evidencia de arranque desde USB | No se conoce un mecanismo autorizado. | 0 | Sin información suficiente | Pendiente de investigación |

El laboratorio (`lab-linux-fb`, equipo Linux con framebuffer) se excluye porque no es un televisor.
