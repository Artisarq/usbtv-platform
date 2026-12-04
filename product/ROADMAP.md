# Hoja de ruta de USBTV (1.0 Alpha → 2.0 Stable)

Hoja de ruta oficial fijada por la enmienda del 4 de diciembre de 2026. Cada versión tiene un objetivo. **No son fechas
ni resultados prometidos**: una versión se da por cumplida solo con evidencia (prueba automatizada, captura, registro o
informe en hardware real). El número de versión nunca reemplaza la evidencia técnica. El estado de cada funcionalidad
vive en `product/FEATURES.json`.

El objetivo de fondo no cambia: un pendrive USB convencional conectado directamente a un televisor originalmente no
Smart, con el procesador original del televisor ejecutando Android. Ningún TV Box, Chromecast, Raspberry Pi ni
dispositivo HDMI sustituye ese objetivo. Las versiones 0.1.0 a 0.4.1 se conservan como antecedentes experimentales.

| Versión | Identificador | Objetivo | Punto de partida en 1.0 Alpha (según FEATURES.json) |
|---|---|---|---|
| **USBTV 1.0 Alpha** | 1.0.0-alpha.N | Primera distribución oficial de Android personalizado. | Edición de laboratorio: imagen x86_64 probada en QEMU con las pruebas T01–T20. |
| USBTV 1.1 Alpha | 1.1.0-alpha.N | Optimización y estabilidad. | Perfiles para hardware limitado (en desarrollo). Pérdida de cuadros en emulación sin aceleración. |
| USBTV 1.2 Alpha | 1.2.0-alpha.N | Adaptación de arquitecturas y hardware. | UEFI (no disponible) y ARM/arm64 (en desarrollo). |
| USBTV 1.3 Alpha | 1.3.0-alpha.N | Lanzadores y mecanismos de arranque candidatos. | Investigación de vías de ejecución desde USB por familia de SoC (Core / Research). |
| USBTV 1.4 Alpha | 1.4.0-alpha.N | Objetivo de primera ejecución física desde USB. | Ningún televisor verificado. Primer objetivo: un PC x86_64 físico y luego un televisor. |
| USBTV 1.5 Alpha | 1.5.0-alpha.N | Controladores y multimedia. | Receptor IR original (depende del hardware), AVI (no disponible en la base Android 12). |
| USBTV 1.6 Alpha | 1.6.0-alpha.N | Aplicaciones y conectividad. | Wi-Fi (depende del hardware), navegador (no disponible), repositorio de apps (en desarrollo). |
| USBTV 1.7 Alpha | 1.7.0-alpha.N | Instalación y recuperación. | USBTV Installer graba y verifica el pendrive; ranuras A/B con vuelta atrás probadas en emulación. |
| USBTV 1.8 Alpha | 1.8.0-alpha.N | Integración y optimización general. | Pipeline de release automático (`.github/workflows/usbtv-os-alpha.yml`). |
| USBTV 1.9 Beta | 1.9.0-beta.N | Validación integral de hardware compatible. | Requiere hardware físico verificado. |
| **USBTV 2.0 Stable** | 2.0.0 | Primera distribución estable certificada. | Requiere al menos un televisor no Smart físico ejecutando USBTV desde pendrive con su procesador original. |

## Reglas de avance de canal

- **Alpha → Beta**: todas las pruebas críticas OK en emulación y al menos una plataforma física verificada.
- **Beta → Stable**: al menos un televisor físico verificado, sin errores críticos abiertos y con vuelta atrás OTA probada.
- Una prueba crítica fallida impide aprobar la versión. Las pruebas no se modifican para que pasen.
- La denominación "Edición de laboratorio" indica la plataforma validada, no reduce el alcance del producto final.
