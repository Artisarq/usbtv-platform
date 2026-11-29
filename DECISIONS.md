# Decisiones técnicas

| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-11-28 | Monorepo `usbtv-platform` en vez de 10 repositorios | Pedido explícito de Manuel; un solo CI y pruebas cruzadas del protocolo de listas/firma entre componentes |
| 2026-11-28 | Imagen grande en partes de 64 MB | La copia de 530 MB en un solo archivo no persistió en la carpeta compartida; GitHub Releases admite archivos de hasta 2 GiB, pero las partes también sirven allí |
| 2026-11-28 | Ed25519 para todas las firmas (listas, updates, manifiestos, artefactos) | Ya implementado en Java, JS y Python; una sola clave productiva con rotación documentada (`core/keys/ROTACION.md`) |
| 2026-11-28 | La clave de laboratorio deja de ser confiable en la app | Su privada está en la carpeta compartida; solo para pruebas |
| 2026-11-28 | `build_releases.sh` ya no crea un keystore nuevo si falta | Crear uno nuevo cambia la identidad del APK sin aviso |
| 2026-11-28 | Un archivo .sha256 no cuenta como artefacto | El Artifact Manager exige copia persistente verificada |

## 2026-11-28: los ZIP de ReSmart USB se versionan en git; los Releases se crean desde Actions
- Hecho: el proxy de esta sesión rechaza crear releases ("Creating, editing, or deleting releases is not permitted for this session type", HTTP 403).
- Hecho: website/build.py exige los ZIP en releases/ y en CI no estaban (estaban en .gitignore).
- Decisión: se versionan releases/ReSmartUSB-*.zip y sus .sha256 (4,2 MB en total, revisados sin claves privadas).
  La imagen de USBTV OS (530 MB comprimida) no se versiona: queda en /mnt/project-files/USBTV-entrega con SHA-256 por parte.
- .github/workflows/release.yml crea el Release al empujar la etiqueta vX.Y.Z, verifica el SHA-256 y no reemplaza un release existente.
