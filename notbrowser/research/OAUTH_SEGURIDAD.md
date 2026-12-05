# D68 · Informe OAuth y seguridad de NotBrowser (R079, R081)

Fecha: 2026-12-05. Secciones 139, 140, 141 y 143. Leyenda: **[H]** hecho comprobado · **[S]** hipótesis · **[P]** pendiente.

## 1. Restricciones que impone Google (fuentes oficiales, consultadas el 05-dic-2026)

| Regla | Fuente |
|---|---|
| Google bloquea la autorización dentro de vistas web incrustadas (error `disallowed_useragent`) | developers.google.com/identity/protocols/oauth2/native-app |
| Para clientes Android ya no se admiten esquemas URI propios, y la redirección por IP de bucle local está obsoleta | misma página |
| Para clientes de escritorio la redirección por bucle local (127.0.0.1) es la recomendada y PKCE es obligatorio (S256 recomendado; verifier de 43-128 caracteres) | misma página |
| Flujo para "TV y dispositivos de entrada limitada": endpoint `https://oauth2.googleapis.com/device/code`, sondeo con `grant_type=urn:ietf:params:oauth:grant-type:device_code`; ámbitos de Drive admitidos: solo `drive.file` y `drive.appdata` | developers.google.com/identity/protocols/oauth2/limited-input-device |

[H] La imagen USBTV OS 1.0 Alpha **no trae ningún navegador** (se quitaron 23 apps, entre ellas el navegador; `operating-system/README.md`). Trae el WebView de AOSP y el selector de documentos (DocumentsUI), comprobado al desempaquetar `system.img` el 05-dic-2026.

## 2. Diseño elegido (D-NB-03 en DECISIONS.md)

1. **Modo API, flujo para TV (predeterminado).** MI PC pide un código a Google y muestra en pantalla `https://www.google.com/device` y el código. La persona autoriza en su teléfono o computador, en la página oficial de Google. El televisor nunca muestra un formulario de credenciales. Es el flujo que Google ofrece para televisores sin navegador.
2. **Modo API, código de autorización + PKCE S256 + state (cliente de escritorio).** Solo si el perfil tiene un navegador externo instalado: NotBrowser abre la página de Google en ese navegador (nunca en su WebView) y recibe la respuesta en `http://127.0.0.1:<puerto aleatorio>`. Valida `state` en tiempo constante y envía el `code_verifier`.
3. **Modo enlace oficial.** Sin cliente OAuth configurado, MI PC lo dice y ofrece `https://drive.google.com/` en un navegador externo; si no hay ninguno, explica que debe abrirse en otro dispositivo. No simula una conexión API.

Ámbitos pedidos: `openid email https://www.googleapis.com/auth/drive.file`. La configuración rechaza cualquier otro ámbito de Drive (`OAuthConfig.ALLOWED`), y la sesión se rechaza si Google concede uno no pedido (KRI009).

Consecuencia honesta de `drive.file` [H por documentación]: MI PC solo ve archivos creados o abiertos con NotBrowser, no todo el Drive. Ver todo exigiría `drive.readonly`, que Google no admite en el flujo para TV y que requiere verificación de la app. Se informa en pantalla.

## 3. Secretos y almacenamiento

| Dato | Dónde vive | Comprobación |
|---|---|---|
| client_id y client_secret | Archivo `notbrowser-oauth.json` importado en el equipo (selector de Android) o en `/usbtv/config/`. **Ni en el APK ni en GitHub.** Google entrega `client_secret` también a clientes TV/escritorio y declara que en apps instaladas no es confidencial; igual no se empaqueta. | `build_notbrowser.py` aborta si encuentra un client id, `GOCSPX-…`, `ya29.…` o `1//…` en el APK [H] |
| access/refresh token | `TokenVault`: AES-256-GCM con clave del Android Keystore; SharedPreferences privadas. Si el Keystore falla, solo en memoria y se avisa. | El escritorio nunca recibe tokens (TF102 en Chromium: sin `ya29.` en el DOM ni en localStorage) [H] |
| Correo de la cuenta | `oauth_connection.account_label`, local | Exportaciones públicas no lo incluyen (`NBStore.exportPublic`) [H] |
| Registros | `Redact.apply` oculta tokens, códigos, `client_secret`, JWT y correos | TNF004 en la JVM [H] |
| Contraseñas | No existen en NotBrowser | No hay formularios de contraseña propios (TF099) [H] |

## 4. Aislamiento del contenido web (R081)

- El escritorio local es la única página con el puente `NotBrowserNative`; su WebView no puede salir del origen `https://appassets.androidplatform.net/notbrowser/`.
- Cada ventana de navegación es otro WebView **sin puente**, sin acceso a archivos ni a `content://`, sin contenido mixto, cookies de terceros bloqueadas, sin ventanas emergentes automáticas, Safe Browsing activado si la versión lo permite.
- Errores de certificado: siempre `cancel()`; NotBrowser no ofrece "continuar de todos modos".
- Solo se abren `http:` y `https:`. `javascript:`, `file:`, `intent:`, `content:` y otros se bloquean (TF108).
- Descargas: consentimiento explícito, límite por perfil, destino elegido con el selector de Android; nunca se abren ni ejecutan solas; un archivo parcial se borra al cancelar.
- Limitación conocida [H por diseño de Android]: el WebView comparte cookies entre todas las ventanas. La ventana privada no guarda historial ni caché y, al cerrar la última, NotBrowser borra cookies y almacenamiento de **todas** las ventanas.
- Limitación conocida [S]: el puente también es visible para el marco del Laboratorio Wasm, que es contenido local propio (no sitios externos).

## 5. Pruebas y lo que acreditan

| Prueba | Tipo | Resultado | Acredita |
|---|---|---|---|
| `notbrowser/android/test/OAuthTest.java` | JVM + servidor local que imita a Google | 20/20 [H] | PKCE (vector RFC 7636), state alterado rechazado, flujo para TV con pendiente/slow_down/cancelación/rechazo, renovación, revocación, ámbitos, Drive (lista, búsqueda con escape, contenido, 401), redacción |
| `notbrowser/tests/test_desktop.js` | Chromium + anfitrión simulado | ver `evidence/notbrowser/desktop/` | Modal MI PC, código, cancelación, cuenta sin token, modo enlace |
| `notbrowser/tests/test_notbrowser_qemu.py` | Android 12 en QEMU | ver `evidence/notbrowser/qemu/` | MI PC en modo enlace dentro de Android real; ausencia de secretos en datos y registros |
| Conexión real con Google | — | **[P] no ejecutada** | Requiere que el propietario cree el proyecto y el cliente OAuth gratuito (tipo "TV y dispositivos de entrada limitada") y una cuenta de prueba. Registrado en `BLOCKERS.json`. |

**Conclusión:** el adaptador está implementado y probado contra un servidor simulado. R079 no se declara cumplido: falta la prueba con Google real (sección 139: "No declarar integración completa hasta probarla").
