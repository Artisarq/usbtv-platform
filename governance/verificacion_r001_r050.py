# Genera governance/REQUIREMENTS_TRACEABILITY_MATRIX.json y evidence/governance/verificacion-R001-R050-2026-12-05.md.
# Uso: python3 governance/verificacion_r001_r050.py .
import json, sys
repo = sys.argv[1]
esp = json.load(open(f"{repo}/governance/especificacion.json"))
C, P, N = "Cumplido", "Parcial", "Pendiente"
# (resultado, nivel, evidencia, falta)
V = {
"R001": (N, "hardware_real", "Pilotos y perfiles documentados (documentation/tv-piloto-UN28F4000AG.md, compatibility/seed.json).", "Ningún TV físico ha arrancado nada desde un pendrive. Falta demostración física por modelo."),
"R002": (N, "hardware_real", "Sin evidencia física.", "Demostración con el pendrive conectado directo al USB del TV."),
"R003": (P, "emulacion", "releases/usbtv-os/1.0.0-alpha.1/TEST-REPORT.md: Android 12 personalizado arranca desde pendrive USB emulado en QEMU x86_64, 19/20 pruebas OK.", "La base es una imagen redroid precompilada (userdebug, test-keys), no AOSP compilado desde fuente; solo x86_64; no hay imagen para el SoC de ningún TV (ARM/MediaTek)."),
"R004": (N, "hardware_real", "Solo QEMU (CPU emulada).", "Ejecución en el procesador original de un TV."),
"R005": (P, "investigacion", "compatibility/seed.json: 21 registros con fuentes; TV piloto no Smart Samsung UN28F4000AG.", "S020 pide 17 fabricantes con prioridad no Smart; los 21 registros son mayoritariamente familias Smart (Orsay, Tizen, webOS). La investigación de perfiles MT53xx/Sony 2015 está en el PR 5, sin fusionar."),
"R006": (N, "investigacion", "Kit de medición USB (core/research/probe_kit.py) solo en el PR 5, sin fusionar.", "Benchmark USB por plataforma (Low/Full/High Speed, latencia, alimentación)."),
"R007": (P, "web", "app.usbtv.win: compatibilidad con filtro por fabricante, descargas de la imagen 1.0.0-alpha.1 e instalador.", "No existe el asistente de S035 (fabricante, modelo, variante, año, idioma, resolución, apps) que consulte Core y elija una imagen precompilada; hoy hay una sola imagen x86_64."),
"R008": (P, "desarrollo", "launcher/src/hello.c: binario nativo de prueba (zig+musl, reproducible) validado en QEMU.", "Binario específico por arquitectura de TV que identifique dispositivo, perfil, integridad y recuperación, probado en el entorno declarado."),
"R009": (N, "hardware_real", "Nada usa HDMI externo, pero no hay montaje físico que inspeccionar.", "Inspección del montaje real."),
"R010": (N, "hardware_real", "En QEMU el sistema funciona sin PC adicional, pero eso es emulación.", "Prueba en TV real sin PC conectado."),
"R011": (P, "proceso", "No se registran cobros ni tarjetas; infraestructura gratuita (GitHub Actions público, Cloudflare Pages/D1).", "Falta INFRASTRUCTURE.md con cuotas y fecha, y la auditoría de facturación cero (S006, S044)."),
"R012": (P, "proceso", "Versiones 0.x conservadas; respaldos en /mnt/project-files y la copia maestra del Mac; regresión en CI.", "Los PR 5, 6 y 9 (Core, Guardian/Apps, Nano) siguen abiertos sin integrar. La copia del Mac no tiene la línea base LB-2026-12-05."),
"R013": (C, "laboratorio", "Release usbtv-os-1.0.0-alpha.1 publicada (prerelease, 14 archivos); SHA-256 verificado descargando; usbtv.win/descargas la enlaza.", "Solo edición de laboratorio x86_64; no certifica ningún TV."),
"R014": (C, "proceso", "TEST-REPORT dice 'Esto es emulación'; la plataforma separa indicadores de desarrollo, emulación, hardware e integral (estado.html).", ""),
"R015": (P, "investigacion", "No se ha modificado ningún firmware. firmware-registry/research/execution-methods.json.", "S018 pide prototipos o evidencia de arranque externo autorizado (RAM, chainload reversible, recuperación oficial). No hay prototipo."),
"R016": (P, "emulacion", "Ranuras A/B con vuelta automática probada en QEMU (tests/results/usbtv-os/prueba-rollback-qemu.txt); RECOVERY.md; documentation/manual-recuperacion.md.", "Recuperación por plataforma de TV real."),
"R017": (P, "web", "usbtv.win y app.usbtv.win con HTTPS; botón Instalar apunta a app (A02 PASA).", "La última corrida de 'Verificar producción' en main (05-dic 04:11 UTC) falla: el beacon de Cloudflare Web Analytics que Cloudflare inyecta lo bloquea la CSP y la prueba lo cuenta como error de JavaScript."),
"R018": (P, "web", "product/FEATURES.json central; website/build.py y portal_build.py lo leen.", "Verificar que cada entrada tenga todos los campos de S032 (arquitectura, plataforma, nivel, evidencia, límites, fecha)."),
"R019": (P, "desarrollo", "Firmas Ed25519 en listas, manifiestos y actualizaciones; el instalador verifica (usb-creator/installer_gui/motor.py, claves-publicas.json); workflow firma.yml.", "Sin SBOM, escaneo de vulnerabilidades ni de secretos en CI (S050: Syft/Grype/Trivy/Cosign a evaluar)."),
"R020": (P, "proceso", "Directiva generada desde fuentes literales con SHA-256; la auditoría falla si se cambia el alcance.", "La rama main no tiene protección (API: protected=false). No hay prueba controlada de rechazo de un cambio no autorizado (S010)."),
"R021": (C, "web", "El portal comunica reutilización y separa impacto potencial de real ('Hoy USBTV no funciona en ningún televisor verificado').", ""),
"R022": (C, "web", "Igual que R021: sección de sostenibilidad y calculadora con aviso de impacto potencial.", ""),
"R023": (P, "web", "Lenguaje sencillo en portal y guía.", "Faltan las pruebas de comprensión con público objetivo (S065)."),
"R024": (P, "web", "Portal en HTML/CSS/JS propio, sin Flash, recursos locales.", "No verifiqué una animación educativa funcional en Pages (S059)."),
"R025": (P, "web", "axe sin violaciones en 1440x900 y 390x844 (website/tests/results/portal/chromium); Lighthouse configurado.", "Revisión manual WCAG 2.2 AA y presupuesto de rendimiento documentado; axe solo cubre el portal en 2 tamaños."),
"R026": (C, "diseno", "UI UX Pro Max integrado (.claude/skills, design-office/ui-ux-pro-max) y usado en las propuestas de diseño.", ""),
"R027": (C, "diseno", "Avoid AI Design con hook y workflow (design-office/hooks, portal-calidad.yml).", ""),
"R028": (P, "proceso", "Solo servicios gratuitos en uso.", "INFRASTRUCTURE.md con condiciones oficiales, cuotas y fecha (S044)."),
"R029": (P, "proceso", "Evidencias por release y auditoría de gobernanza.", "PROJECT_STATE.json, TASK_QUEUE.json y BLOCKERS.json están desactualizados (28-nov); S094 pide sincronizarlos."),
"R030": (P, "desarrollo", "platform-adapters/ con Orsay, Tizen, webOS, Android TV y web-tv.", "La versión con pruebas y catálogo firmado está en el PR 6, sin fusionar; no hay indicadores separados por plataforma Smart."),
"R031": (P, "web", "Sin cookies ni formularios; CSP estricta; página de privacidad.", "Cloudflare Web Analytics está activado en la zona e inyecta un beacon (bloqueado por la CSP). Falta el inventario de licencias de redistribución de la imagen Android (redroid, kernel, firmware)."),
"R032": (P, "proceso", "Guardian sin fuentes de terceros; solo canales con autorización documentada; listas propias firmadas.", "Registro completo por fuente (titular, licencia, restricciones, fecha, resultado) de S043."),
"R033": (P, "proceso", "Copias en GitHub, /mnt/project-files y carpeta USBTV del Mac.", "La copia del Mac no tiene lo hecho desde el 04-dic; falta prueba de restauración (S095)."),
"R034": (C, "emulacion", "Registros con plataforma, configuración, fecha, versión y resultado en TEST-REPORT y tests/results.", "Cubre emulación; no hay registros de hardware real. El procedimiento de O02 (S092) además enumera pruebas de corrupción y corte de energía que la Alpha no incluye."),
"R035": (C, "proceso", "Pruebas fallidas y no disponibles se informan (T10); correcciones publicadas cuando hubo errores de informe.", ""),
"R036": (P, "web", "design-office/references/REFERENTES.md: 11 de 12 referentes capturados (Xiaomi 403 documentado).", "S072 pide inventario de 14 sitios (incluidos los dos propios) con URLs verificadas."),
"R037": (P, "web", "Capturas reales con Playwright: referentes en 1440x900 y 390x844 (artefacto de la corrida 47010548466), propuestas de diseño.", "S074 pide 4 tamaños (1920x1080, 1440x900, 768x1024, 390x844), viewport y página completa: 112 previstas. Hay unas 22 de referentes."),
"R038": (N, "web", "No hay derivados.", "Siluetas (gris, desenfoque, contraste, bordes, bloques, densidad) por captura válida (S076)."),
"R039": (N, "web", "Solo un 'antes/después' estático rotulado 'Simulación visual'.", "Simulador interactivo de S062 (elegir TV/USB, conectar, elegir launcher, arranque conceptual)."),
"R040": (P, "web", "Calculadora en el portal: peso y dos precios, sin factores inventados.", "Faltan cantidad, años, costos, residuos aplazados, años acumulados y ahorro bruto/neto (S063)."),
"R041": (P, "proceso", "DECISIONS.md con hechos y decisiones.", "No sigue el formato ADR de S082 (alternativas, costos, seguridad, reversibilidad, PoC)."),
"R042": (P, "proceso", "CI con pruebas y regresión en cada PR.", "No se aplican formalmente las 12 Quality Gates G0-G11 por entregable (S085)."),
"R043": (C, "proceso", "Estados honestos: la release se llama 'Edición de laboratorio'; la web marca la simulación; nada se presenta como terminado.", ""),
"R044": (N, "proceso", "Sin registro.", "Registrar la independencia real o la limitación, con segunda revisión explícita (S089)."),
"R045": (P, "proceso", "governance/TRAZABILIDAD.md y este archivo; A17 sin huérfanos.", "Completar implementación, prueba y responsable por requisito a medida que se cierren."),
"R046": (P, "proceso", "Igual que R020.", "Protección de rama y prueba controlada."),
"R047": (P, "proceso", "AGENTS.md y directiva describen cómo reanudar.", "Faltan NEXT_ACTIONS y RISK, y PROJECT_STATE al día (S097)."),
"R048": (P, "proceso", "BLOCKERS.json existe.", "Está desactualizado: B02 y B03 ya se resolvieron (DNS y sitio activos desde el 04-dic) y no figuran bloqueos actuales."),
"R049": (P, "web", "Workflow verificar-produccion.yml con Chromium, Firefox y WebKit en ambos dominios.", "La última corrida falla por el beacon de Cloudflare (ver R017)."),
"R050": (N, "integral", "Alpha de laboratorio publicada.", "Cierre real: TV no Smart físico arrancando Android desde pendrive, con aceptación por modelo, y los 58 entregables."),
"R063": (P, "proceso", "compatibility/seed.json registra URL, fecha y cita de cada fuente; design-office/references/REFERENTES.md.", "No hay un procedimiento uniforme de verificación de fuentes para todo el proyecto (S083)."),
"R064": (P, "proceso", "DECISIONS.md registra decisiones con su motivo.", "Falta evaluación de alternativas en formato ADR (S082)."),
"R065": (C, "emulacion", "operating-system/docs/diagnostico-reinicio-system-server.md: causa raíz del fallo T13 (freezer de Android 12 con kernel 6.8) confirmada y corregida antes de publicar.", "Cubre los defectos de emulación investigados; no hay defectos de hardware real aún."),
"R066": (P, "desarrollo", "package-lock.json en infrastructure/ y website/tests/portal; licencias en licenses/.", "Sin SBOM ni auditoría automática de dependencias (S050)."),
"R067": (P, "proceso", "No se registran cobros.", "Falta el control preventivo documentado (S052) y el informe de costos D36/D61."),
"R068": (P, "desarrollo", "documentation/auditoria-binario-nativo.md: el binario del launcher se compiló dos veces con SHA-256 iguales.", "La imagen del sistema se deriva de una base precompilada; no hay segunda compilación comparada (O02 §123)."),
"R069": (P, "emulacion", "TEST-REPORT 1.0.0-alpha.1: imagen grabada por USBTV Installer en un pendrive virtual y arrancada en QEMU (T01–T20).", "Integración extremo a extremo en un TV real; recorrido completo portal → app → Builder → Installer (S012)."),
"R070": (P, "proceso", "La web separa desarrollo, emulación, hardware e integral sin porcentajes globales.", "PROJECT_STATE.json y los indicadores centrales no están al día (S094)."),
"R071": (C, "proceso", "Igual que R043: la release se publica como 'Edición de laboratorio' y la web marca la simulación.", ""),
"R072": (P, "proceso", "Claves fuera del repositorio; secretos en GitHub Actions; las rutas locales se redactan en copias públicas.", "Sin escaneo automático de secretos en CI (S050)."),
"R073": (P, "laboratorio", "Release 1.0.0-alpha.1: SHA-256 verificado descargando desde GitHub; manifiesto firmado.", "O02 §128 pide además verificar la firma con clave independiente y ejecutar la instalación de laboratorio desde la descarga pública; no está registrado."),
"R074": (P, "proceso", "Regresión en CI; las versiones 0.x se conservan.", "Los PR 5, 6 y 9 con trabajo existente siguen sin integrar."),
"R075": (N, "hardware_real", "Ninguna evidencia física.", "Demostración física por modelo (S003, G10)."),
"R076": (P, "desarrollo", "notbrowser/android (APK win.usbtv.notbrowser 1.0.0-alpha.1) instalado en /system/app por rebuild_from_base.sh; abierto desde el launcher (T21) y por intent en QEMU (N00-N01, evidence/notbrowser/qemu/). Emulación, no hardware.", "Publicar una imagen que lo incluya y abrirlo en un TV no Smart real."),
"R077": (P, "desarrollo", "notbrowser/desktop: ventanas, barra de tareas, foco y teclado; 40/40 pruebas Playwright (evidence/notbrowser/desktop/resultados.json) y capturas QEMU.", "Prueba en hardware real."),
"R078": (P, "desarrollo", "Icono MI PC con estados (conectado, pendiente, sin configurar, error); modo enlace abierto en QEMU (N08); modo API Drive probado contra servidor simulado (evidence/notbrowser/oauth-jvm.json).", "Conexión con Google Drive real: requiere el cliente OAuth del propietario (BLOCKERS B-NB01)."),
"R079": (P, "desarrollo", "GoogleOAuth.java: flujo de dispositivo de Google y loopback con PKCE S256 + state; vector RFC 7636 y 20/20 pruebas JVM contra servidor simulado; notbrowser/research/OAUTH_SEGURIDAD.md.", "Cliente OAuth gratuito registrado por el propietario (B-NB01) y prueba con la interfaz oficial de Google."),
"R080": (P, "desarrollo", "Cada ventana es un WebView del sistema (com.android.webview 125) sin iframes; navegación, atrás/adelante/recargar en QEMU (N02-N04).", "Navegación a Internet desde un TV real."),
"R081": (P, "desarrollo", "WebView de contenido sin puente JS ni acceso a archivos, sin contenido mixto, tokens en bóveda AES-GCM del Android Keystore (TokenVault), registros redactados; N10 sin secretos en logcat.", "Revisión de seguridad externa y prueba en hardware real."),
"R082": (P, "desarrollo", "NBFocus (navegación espacial), teclas MENU/BACK/colores en NotBrowserActivity; pruebas D-pad en Chromium y teclas enviadas por QEMU.", "Control remoto IR de un TV real."),
"R083": (P, "desarrollo", "notbrowser/desktop/profiles.json con presupuestos por perfil; memoria medida en QEMU (N05) y suspensión ante memoria crítica (N06).", "Medición en equipos físicos de cada perfil."),
"R084": (P, "investigacion", "notbrowser/research/WASM_PROTOTIPOS.md y evidence/notbrowser/prototipos/mediciones.json: escritorio web, v86 (Wasm) e híbrido medidos en Chromium de laboratorio (N=5).", "Medición en Android/TV."),
"R085": (P, "proceso", "governance/registros/ RF/HU/RNF/KPI/KRI (A19); notbrowser/NOTBROWSER_ARCHITECTURE.md; RF097-RF136 con evidencia (notbrowser/tests/registrar_evidencias.py).", "Casos TF/TNF con evidencia para todo el catálogo e integración en G0-G11."),
}
assert sorted(V) == [f"R{i:03d}" for i in range(1, 76) if not 51 <= i <= 62] + [f"R{i:03d}" for i in range(76, 86)]
ofi = json.load(open(f"{repo}/governance/directiva_oficial.json"))
items = []
for rid, (res, nivel, ev, falta) in V.items():
    if rid in esp["requisitos"]:
        r = esp["requisitos"][rid]
        s = [x for x in r["trazabilidad"] if x.startswith("S")]
        sec = ofi["secciones"][s[0]] if s else {}
        nombre, traz, acept, fuente = r["requisito"], r["trazabilidad"], sec.get("aceptacion", ""), "O02 Parte II (idéntico a O01)"
    elif rid in ofi["requisitos_adicionales"]:
        nombre = ofi["requisitos_adicionales"][rid]
        nombre, traz, acept, fuente = nombre[0].upper() + nombre[1:], ["§121"], ofi["requisitos_adicionales_trazabilidad_declarada"], "O03 §121 (idéntico a O02)"
    else:
        nombre = ofi["requisitos_notbrowser"][rid]
        nombre, traz, acept, fuente = nombre[0].upper() + nombre[1:], ["§145", "§136–§144"], ofi["parte4"]["144"]["texto"], "O03 §145"
    items.append({"id": rid, "nombre": nombre, "trazabilidad": traz, "fuente": fuente,
                  "aceptacion": acept, "resultado": res, "nivel": nivel,
                  "evidencia": ev, "falta": falta})
from collections import Counter
out = {"formato": "usbtv-rtm/1", "fecha": "2026-12-05", "linea_base": "LB-2026-12-05c", "alcance": "R001–R050, R063–R075 y R076–R085 (R051–R062 se siguen en governance/requisitos_protegidos.json)",
       "metodo": "Criterios de aceptación de la directiva oficial O03 (idénticos a O01 y O02 para R001–R075). RF, HU y RNF de la Parte IV quedan en governance/registros/ con estado inicial no auditado, sin verificación individual todavía. Revisión del repositorio (rama main al 05-dic + PR 21), resultados de pruebas versionados, corridas de GitHub Actions y la release publicada. Cumplido = criterio de aceptación de la especificación satisfecho con evidencia; Parcial = hay implementación pero falta parte del criterio; Pendiente = no hay implementación o falta la prueba física. Emulación no cuenta como hardware real.",
       "resumen": dict(Counter(i["resultado"] for i in items)),
       "resumen_hardware_real": "0 requisitos verificados en un TV físico",
       "requisitos": items}
json.dump(out, open(f"{repo}/governance/REQUIREMENTS_TRACEABILITY_MATRIX.json", "w"), ensure_ascii=False, indent=1)
# markdown
L = ["# Verificación de R001–R050, R063–R075 y R076–R085 (05-dic-2026)", "", out["metodo"], "",
     f"Resumen: {out['resumen']}. Hardware real: {out['resumen_hardware_real']}.", "",
     "| Req | Nombre | Resultado | Nivel | Evidencia | Falta |", "|---|---|---|---|---|---|"]
for i in items:
    L.append(f"| {i['id']} | {i['nombre']} | {i['resultado']} | {i['nivel']} | {i['evidencia']} | {i['falta']} |")
open(f"{repo}/evidence/governance/verificacion-R001-R050-2026-12-05.md", "w").write("\n".join(L) + "\n")
print(out["resumen"])
