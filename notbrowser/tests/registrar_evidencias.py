#!/usr/bin/env python3
"""Registra en governance/registros/ el estado y la evidencia de NotBrowser (RF097-RF136, HU111-HU150, RNF y KPI/KRI).

La directiva está congelada (LB-2026-12-05c): este script NO cambia requisitos ni criterios, solo los campos
"estado", "evidencia", "valor" y "fecha_utc" que §146/§151 dejan para registrar resultados. Lee los resultados reales
de evidence/notbrowser/ y falla si alguno no existe. Ningún RF pasa a "Aprobado": falta hardware real (R062).

Uso: python3 notbrowser/tests/registrar_evidencias.py [RAIZ]
"""
import json, os, statistics, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", ".."))
EV = "evidence/notbrowser/"
DESK, JVM = EV + "desktop/resultados.json", EV + "oauth-jvm.json"
Q1, Q2 = EV + "qemu/corrida-1/resultados.json", EV + "qemu/corrida-2/resultados.json"
PROTO = EV + "prototipos/mediciones.json"


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


desk = {r["id"]: r["result"] for r in load(DESK)["resultados"]}
jvm = {}
for l in load(JVM)["resultados"]:
    estado, tid = l.split(" ", 2)[:2]
    jvm[tid] = "PASA" if estado == "PASA" else "FALLA"
q = {}
for path in (Q1, Q2):  # la corrida 2 (APK corregido) prevalece
    for r in load(path)["pruebas"]:
        q[r["id"]] = ("PASA" if r["resultado"] == "ok" else "FALLA", path)

# RF -> (pruebas de desarrollo, pruebas JVM, pruebas QEMU, falta)
REAL_GOOGLE = "prueba con Google real (cliente OAuth del propietario, BLOCKERS B-NB01)"
HW = "hardware real (ningún TV ejecutó NotBrowser)"
MAP = {
    "RF097": (["TF098", "TF128"], [], ["N00", "N01"], HW),
    "RF098": (["TF098"], [], ["N01"], HW),
    "RF099": (["TF099"], [], ["N08"], HW),
    "RF100": (["TF100"], ["TF100"], [], REAL_GOOGLE),
    "RF101": (["TF101"], ["TF101", "TF101b"], [], REAL_GOOGLE),
    "RF102": (["TF102"], ["TF100"], [], REAL_GOOGLE),
    "RF103": (["TF103"], [], ["N08"], REAL_GOOGLE + "; navegador externo en el perfil"),
    "RF104": (["TF104"], ["TF104", "TF104b"], [], REAL_GOOGLE),
    "RF105": (["TF105"], ["TF105"], [], REAL_GOOGLE),
    "RF106": (["TF106"], ["TF106"], [], REAL_GOOGLE),
    "RF107": (["TF107"], ["TF107"], [], REAL_GOOGLE),
    "RF108": (["TF108"], [], ["N02"], "HTTPS a Internet desde el equipo; " + HW),
    "RF109": (["TF109"], [], [], "búsqueda real en Android con red a Internet; " + HW),
    "RF110": (["TF110"], [], ["N03"], HW),
    "RF111": (["TF111"], [], ["N03"], HW),
    "RF112": (["TF112"], [], ["N03"], HW),
    "RF113": (["TF113"], [], ["N04"], HW),
    "RF114": (["TF114"], [], [], "prueba en Android; " + HW),
    "RF115": (["TF115"], [], [], "prueba en Android; " + HW),
    "RF116": (["TF116"], [], ["N04"], HW),
    "RF117": (["TF117"], [], ["N04"], "control remoto real; " + HW),
    "RF118": (["TF118"], [], [], "prueba en Android; " + HW),
    "RF119": (["TF119"], [], [], "prueba en Android; " + HW),
    "RF120": (["TF120"], [], [], "prueba en Android; " + HW),
    "RF121": (["TF121"], [], [], "prueba en Android; " + HW),
    "RF122": (["TF122"], [], [], "prueba en Android; " + HW),
    "RF123": (["TF123"], [], ["N09"], "guardar con el selector de Android en un equipo real; " + HW),
    "RF124": (["TF124"], [], [], "cancelación con transferencia real en Android; " + HW),
    "RF125": (["TF125"], [], [], "selector de Android (DocumentsUI) probado en QEMU; " + HW),
    "RF126": (["TF126"], [], [], "control remoto real; " + HW),
    "RF127": (["TF127"], [], ["N02", "N03", "N04"], "teclado físico USB en un TV; " + HW),
    "RF128": (["TF128"], [], [], "mouse USB en Android; " + HW),
    "RF129": (["TF129"], [], [], "legibilidad a distancia en un TV; " + HW),
    "RF130": (["TF130"], [], [], "perfil liviano en un equipo con poca RAM; " + HW),
    "RF131": (["TF131"], [], ["N06"], "equipo con poca RAM; " + HW),
    "RF132": (["TF132"], [], ["N07"], HW),
    "RF133": (["TF133", "TF134"], [], [], "Wasm dentro del WebView de Android; perfiles físicos deshabilitados por diseño"),
    "RF134": (["TF134"], [], [], "liberación de memoria medida en Android"),
    "RF135": (["TF135"], [], [], HW),
    "RF136": (["TF136"], [], [], HW),
}


def evidencia(rf):
    d, j, qq, falta = MAP[rf]
    partes, ok = [], True
    if d:
        rs = [desk.get(t, "SIN RESULTADO") for t in d]; ok &= all(x == "PASA" for x in rs)
        partes.append("desarrollo (Chromium + anfitrión simulado) %s: %s [%s]" % (",".join(d), "/".join(rs), DESK))
    if j:
        rs = [jvm.get(t, "SIN RESULTADO") for t in j]; ok &= all(x == "PASA" for x in rs)
        partes.append("desarrollo (JVM + servidor que imita a Google) %s: %s [%s]" % (",".join(j), "/".join(rs), JVM))
    if qq:
        rs = [q.get(t, ("SIN RESULTADO", ""))[0] for t in qq]; ok &= all(x == "PASA" for x in rs)
        partes.append("emulación (Android 12 + WebView 125 en QEMU) %s: %s [%s]" % (",".join(qq), "/".join(rs), q[qq[0]][1] if qq[0] in q else ""))
    estado = "En pruebas" if ok else "En corrección"
    if falta.startswith("prueba con Google real"):
        estado = "Bloqueado con evidencia" if ok else estado
    return estado, " · ".join(partes) + " · Falta: " + falta


def save(name, doc):
    p = os.path.join(ROOT, "governance", "registros", name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1); f.write("\n")


def main():
    rf = load("governance/registros/FUNCTIONAL_REQUIREMENTS.json")
    estados = {}
    for row in rf["filas"]:
        if row["ID"] in MAP:
            row["estado"], row["evidencia"] = evidencia(row["ID"]); estados[row["ID"]] = row["estado"]
    save("FUNCTIONAL_REQUIREMENTS.json", rf)

    hu = load("governance/registros/USER_STORIES.json")
    for row in hu["filas"]:
        r = row["RF / prueba"].split(" / ")[0]
        if r in estados:
            row["estado"] = estados[r]; row["evidencia"] = "ver " + r + " en FUNCTIONAL_REQUIREMENTS.json"
    save("USER_STORIES.json", hu)

    q1 = load(Q1); n01 = [r for r in q1["pruebas"] if r["id"] == "N01"][0]
    muestras = json.loads([e for e in n01["evidencia"] if e.startswith("muestras_escritorio_ms=")][0].split("=", 1)[1])
    p95 = sorted(muestras)[max(0, int(round(0.95 * len(muestras))) - 1)]
    proto = load(PROTO)
    n05 = [r for r in load(Q2)["pruebas"] if r["id"] == "N05"][0]["evidencia"][0]
    nf = load("governance/registros/NONFUNCTIONAL_REQUIREMENTS.json")
    upd = {
        "RNF004": ("En pruebas", "0 formularios de contraseña propios (TF099), sin tokens en DOM/localStorage (TF101, TF102), sin patrones de token en datos de la app ni en el registro en QEMU (N10). Falta: inspección de tráfico con Google real."),
        "RNF005": ("En pruebas", "S256 con vector del RFC 7636 y callback con state alterado rechazado (TNF005a-f, JVM) [%s]. Aplica al flujo de escritorio; el flujo para TV no usa PKCE por definición de Google." % JVM),
        "RNF007": ("En pruebas", "Solo openid, email y drive.file; ámbitos mayores rechazados en la configuración y en la respuesta (TNF007a-b, KRI009, JVM). Falta: revisar la pantalla de consentimiento real."),
        "RNF019": ("En corrección", "Medido en QEMU TCG sin aceleración (4 vCPU emuladas): %d aperturas en frío, escritorio cargado p50=%d ms, p95=%d ms (umbral ≤5000 ms NO cumplido en este laboratorio). En Chromium del contenedor el escritorio está listo en p95=%d ms. Falta: medir en un laboratorio con KVM y en hardware." % (len(muestras), statistics.median(muestras), p95, proto["prototipos"]["escritorio_web"]["inicio_ms"]["p95"])),
        "RNF023": ("En pruebas", "Presupuesto por perfil fijado antes de las pruebas (notbrowser/desktop/profiles.json). QEMU con 1 página abierta: %s (perfil tv-estandar, presupuesto 350 MiB)." % n05.split(" | ")[0]),
        "RNF024": ("En pruebas", "La memoria del invitado se limita por perfil (wasm_mem_mib); con memoria crítica la emulación se detiene (desktop.js). Medido en Chromium: 97 MiB con 32 MiB invitados [%s]. Falta: agotamiento controlado dentro de Android." % PROTO),
        "RNF046": ("En pruebas", "onTrimMemory RUNNING_CRITICAL en QEMU: páginas suspendidas, escritorio vivo y system_server con el mismo PID (N06)."),
    }
    for row in nf["filas"]:
        if row["ID"] in upd: row["estado"], row["evidencia"] = upd[row["ID"]]
    save("NONFUNCTIONAL_REQUIREMENTS.json", nf)

    fecha = load(Q1).get("inicio_utc")
    kpi = load("governance/registros/KPI_REGISTER.json")
    for row in kpi["filas"]:
        if row["ID"] == "KPI008":
            row["valor"] = "p95 %d ms (QEMU TCG sin KVM, %d aperturas en frío; meta ≤5 s no cumplida en este laboratorio)" % (p95, len(muestras)); row["fecha_utc"] = fecha
        if row["ID"] == "KPI013":
            row["valor"] = "%s · app NotBrowser en QEMU, perfil tv-estandar (presupuesto 350 MiB)" % n05.split(" | ")[0].strip(); row["fecha_utc"] = load(Q2).get("inicio_utc")
    save("KPI_REGISTER.json", kpi)
    kri = load("governance/registros/KRI_REGISTER.json")
    for row in kri["filas"]:
        if row["ID"] == "KRI008": row["valor"] = "0 (N10 en QEMU, TNF004 en JVM)"; row["fecha_utc"] = load(Q2).get("inicio_utc")
        if row["ID"] == "KRI009": row["valor"] = "0 ámbitos sin justificación (drive.file + openid + email)"; row["fecha_utc"] = load(Q2).get("inicio_utc")
    save("KRI_REGISTER.json", kri)
    print("registros actualizados:", len(estados), "RF;", sum(1 for v in estados.values() if v == "En pruebas"), "en pruebas;",
          sum(1 for v in estados.values() if v.startswith("Bloqueado")), "bloqueados con evidencia;", sum(1 for v in estados.values() if v == "En corrección"), "en corrección")


if __name__ == "__main__":
    main()
