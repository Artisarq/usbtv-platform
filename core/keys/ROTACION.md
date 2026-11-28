# Claves de firma de USBTV

| Clave | Uso | Pública (base64, 32 bytes) | Estado |
|---|---|---|---|
| usbtv-prod-ed25519 (2026-11-28) | listas (`index.json.sig`), `updates.json`, manifiestos de actualización y de versiones | `1nJWQYKbB62ppYZcyVYodBBnJDBrplOsUoNthFU64OM=` | activa |
| usbtv-lab-ed25519 (2026-11-27) | solo pruebas de laboratorio | `cFHGJhXyRwbZdaiWOig0u2JJcZtL5F3K4rogXXWECJY=` | **no confiable en producción** |

## Dónde está la clave privada
- Nunca en este repositorio, en el sitio, en los ZIP, en registros ni en el chat.
- Copia maestra: carpeta de claves del proyecto, fuera de los repositorios (`ReSmartUSB-claves/prod/`).
- En CI: secreto de GitHub `USBTV_SIGNING_KEY` (PEM PKCS#8). Los workflows la escriben en un archivo temporal con permisos 600 y la borran al terminar.

## Firmar y verificar
```
openssl pkeyutl -sign -inkey usbtv-prod-ed25519.pem -rawin -in index.json | base64 -w0 > index.json.sig
python3 core/sign/usbtv_sign.py verificar --pub core/keys/usbtv-prod-ed25519.pub.b64 index.json index.json.sig
```

## Rotación (sin cortar a los equipos ya instalados)
1. Generar la clave nueva (`openssl genpkey -algorithm ed25519`).
2. Publicar una versión cuyas apps confíen en **ambas** claves (`pubkeys` admite varias), firmada con la clave vieja.
3. Cuando esa versión esté distribuida, firmar con la nueva y quitar la vieja en la versión siguiente.

## Revocación (si la privada se filtra)
1. Generar clave nueva y reemplazar el secreto `USBTV_SIGNING_KEY`.
2. Publicar en `https://usbtv.win/claves/revocadas.json` la clave pública comprometida.
3. Los equipos que confían solo en la clave filtrada necesitan una reinstalación desde el pendrive (USB Creator), porque una actualización firmada con la clave nueva no la aceptarían.

## Recuperación (si se pierde la privada)
No se puede recuperar: se trata como una revocación, pero sin publicar la clave como comprometida.
Por eso existen dos copias (carpeta de claves del proyecto y secreto de GitHub).
