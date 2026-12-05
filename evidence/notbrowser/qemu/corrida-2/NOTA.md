# Corrida 2 de NotBrowser en QEMU (05-dic-2026, 17:59-18:09 UTC)

- Plataforma: QEMU q35 x86_64, TCG sin KVM, 4 vCPU, 4 GB, pendrive USB emulado. **Emulación, no hardware real.**
- Imagen derivada de 1.0.0-alpha.1 con NotBrowser (APK SHA-256 e7f22d8a…, imagen 613c51a0…). No es la imagen publicada.
- Resultado: 11/11 ok, 0 fallos fatales del launcher y del sistema.
- Corrige N08 de la corrida 1 (el enlace oficial de Drive no se abría por una recursión en el puente Java).
- RNF019 (escritorio ≤ 5 s) **no se cumple en este laboratorio**: escritorio cargado p50 9182 ms, p95 16874 ms (3 aperturas en frío) bajo TCG.
- Capturas: `nb-01` y `nb-02` salieron negras y `nb-07` muestra el modal antes de recibir el estado; bajo TCG la pantalla va atrasada respecto del registro. Las pruebas se juzgan por el registro (`resultados.json`), no por las capturas.
- N08 vuelve a abrir la app con `am force-stop`, por eso el PID cambia desde N08.
