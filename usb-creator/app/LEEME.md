# USBTV Instalador (app de un clic)

Ventana única para macOS (.dmg) y Windows (.exe): detecta el pendrive, pide confirmar cuál borrar, descarga USBTV OS,
comprueba la firma del manifiesto y el SHA-256, graba, relee todo y (en macOS) expulsa el pendrive.

| Archivo | Qué hace |
|---|---|
| `usbtv_app.py` | Ventana Tk y modos sin ventana (`--escribir`, `--autoprueba`, `--autoprueba-gui`). |
| `grabador.py` | Manifiesto firmado, descarga, filtros de disco (reusa `usbtv_installer.py`), grabación y verificación. |
| `sitio_instalador.py` | Variables del bloque "Preparar un pendrive" del sitio (.dmg/.exe si están publicados; si no, ZIP). |
| `distribucion.py` | Trazabilidad, validación previa a publicar, SHA-256, verificación minisign e informe de calidad. |
| `prueba_ci.py` | Imagen de prueba y relectura para las pruebas de CI. No va dentro de la app. |

Se construye en `.github/workflows/instalador-app.yml` (PyInstaller, Python 3.14). Pruebas locales: `python3 -m unittest tests/installer/test_app_grabador.py`.

Estado de verificación:
- Probado en Linux (simulado): grabación en archivo, filtros de disco, firma, descarga, variables del sitio.
- Probado en CI (GitHub Actions, macOS y Windows): el ejecutable arranca, trae Tk/zstd/certificados, abre la ventana y graba un disco virtual; rechaza el disco del sistema y los discos virtuales fuera del modo de prueba.
- Sin probar: un pendrive físico en un Mac o PC real.

Firma: ad hoc en macOS (rcodesign, no es de Apple), ninguna reconocida en Windows, minisign + SHA-256 en todo. Detalle en `documentation/firma-de-codigo.md`. Por eso la primera vez macOS (Privacidad y seguridad › Abrir igualmente) y SmartScreen (Más información › Ejecutar de todas formas) avisan.
