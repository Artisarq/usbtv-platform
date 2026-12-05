#!/usr/bin/env python3
"""Auditoría de gobernanza USBTV (enmienda E01, puntos 3, 14 y 15).

Ejecuta las comprobaciones G01-G16 sobre el repositorio y escribe:
  evidence/governance/auditoria-ultima.json
  evidence/governance/auditoria-ultima.md

Resultados posibles por comprobación:
  PASA            se cumple
  FALLA           no se cumple (el script termina con código 1)
  PENDIENTE       depende de trabajo que aún no está en esta rama
  NO_VERIFICABLE  no se puede comprobar desde este entorno o falta la fuente

Uso: python3 scripts/audit_governance.py [--sin-red]
"""
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIRECTIVA = ROOT / "USBTV_MASTER_DIRECTIVE.md"
REQ = ROOT / "governance" / "requisitos_protegidos.json"
OUT = ROOT / "evidence" / "governance"

spec = importlib.util.spec_from_file_location("bd", ROOT / "governance" / "build_directive.py")
bd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bd)

SMARTV = re.compile(r"smartv\.usbtv\.win", re.I)
FRASE_ELIMINADA = "Solo el propietario del proyecto podrá autorizar modificaciones"
REEMPLAZO_P6 = ("El propietario del proyecto no autoriza ningún cambio de alcance, objetivos, "
                "restricciones, requerimientos ni criterios de aceptación durante el desarrollo.")
PROHIBIDAS = [
    "Estoy esperando tu OK",
    "¿Quieres que continúe?",
    "¿Autorizas que implemente esto?",
    "Puedo hacerlo si me lo solicitas",
    "Dejé esta funcionalidad pendiente de tu confirmación",
    "No avancé porque no me indicaste el siguiente paso",
    "Cuando me autorices, comenzaré",
]
EXCLUIR_DIRS = {".git", "node_modules", "secrets", "fuentes", "__pycache__"}
EXT_TEXTO = {".md", ".txt", ".json", ".html", ".js", ".css", ".py", ".sh", ".yml", ".yaml",
             ".xml", ".toml", ".java", ".c", ".h", ".m3u", ".xmltv", ".sql", ".ts"}
# Archivos que deben citar smarTV para explicar el cambio (contexto histórico).
SMARTV_PERMITIDO = {"AGENTS.md", "governance/requisitos_protegidos.json", "governance/TRAZABILIDAD.md",
                    "governance/secciones.json", "governance/build_directive.py",
                    "scripts/audit_governance.py", "tests/governance/test_governance.py",
                    "evidence/governance/auditoria-ultima.json", "evidence/governance/auditoria-ultima.md",
                    "evidence/governance/busqueda-directiva-original.md", "DECISIONS.md", "CHANGELOG.md",
                    # Informe de producción: registra que smartv.usbtv.win nunca existió en DNS.
                    "documentation/informes/portal/VERIFICACION-PRODUCCION-2026-12-04.md"}


def archivos_texto():
    for p in ROOT.rglob("*"):
        if p.is_file() and p.suffix.lower() in EXT_TEXTO and not (set(p.relative_to(ROOT).parts) & EXCLUIR_DIRS):
            if p.stat().st_size < 3_000_000:
                yield p


def partes_directiva():
    """Devuelve dict nombre_parte -> lista de (n_linea, texto)."""
    partes, actual = {}, "preambulo"
    for i, ln in enumerate(DIRECTIVA.read_text().split("\n"), 1):
        m = re.match(r"^## Parte (\d+[a-z]?)\.", ln)
        if m:
            actual = f"Parte {m.group(1)}"
        partes.setdefault(actual, []).append((i, ln))
    return partes


def r(id_, nombre, estado, detalle, **extra):
    return {"id": id_, "nombre": nombre, "resultado": estado, "detalle": detalle, **extra}


def g01():
    malos = []
    partes = partes_directiva()
    for p in archivos_texto():
        rel = p.relative_to(ROOT).as_posix()
        if rel in SMARTV_PERMITIDO or rel == DIRECTIVA.name:
            continue
        for i, ln in enumerate(p.read_text(errors="ignore").split("\n"), 1):
            # Una línea que nombra smarTV junto con app.usbtv.win documenta el cambio (contexto histórico).
            if SMARTV.search(ln) and "app.usbtv.win" not in ln:
                malos.append(f"{rel}:{i}")
    for parte, lineas in partes.items():
        if parte in ("Parte 0", "Parte 2", "Parte 7"):
            continue
        for i, ln in lineas:
            if SMARTV.search(ln) and "⟦" not in ln and not ln.startswith("### D14 "):
                malos.append(f"{DIRECTIVA.name}:{i}")
    return r("G01", "Sin smarTV.usbtv.win fuera de contexto histórico (R051)",
             "FALLA" if malos else "PASA",
             f"{len(malos)} apariciones no permitidas" if malos else "0 apariciones fuera de contexto histórico",
             apariciones=malos[:50])


def plantilla_app():
    """Valor de {{app}} en las plantillas del portal (website/portal_build.py)."""
    pb = ROOT / "website" / "portal_build.py"
    if pb.exists():
        m = re.search(r'^APP\s*=\s*"([^"]+)"', pb.read_text(), re.M)
        if m:
            return m.group(1)
    return None


def g02():
    app = plantilla_app()
    patron = re.compile(r"<a\b[^>]*>(?:(?!</a>).)*Instalar USBTV(?:(?!</a>).)*</a>", re.S | re.I)
    botones, malos = [], []
    # E01§3 rige el botón del portal institucional (website/portal). En la propia
    # plataforma (website/src, servida en app.usbtv.win) "Instalar USBTV" descarga el instalador.
    portal = ROOT / "website" / "portal"
    for p in portal.rglob("*.html") if portal.exists() else []:
        if "node_modules" in p.parts:
            continue
        for m in patron.finditer(p.read_text(errors="ignore")):
            href = re.search(r'href="([^"]*)"', m.group(0))
            if href and app:
                href = re.match(r"(.*)", href.group(1).replace("{{app}}", app))
            botones.append(p.relative_to(ROOT).as_posix())
            if not href or not re.match(r"^https://app\.usbtv\.win(/|$|\?)", href.group(1)):
                malos.append(f"{p.relative_to(ROOT).as_posix()}: {href.group(1) if href else 'sin href'}")
    if not botones:
        return r("G02", "Botón Instalar USBTV apunta a https://app.usbtv.win (R051)", "PENDIENTE",
                 "No hay botón 'Instalar USBTV' en website/portal")
    return r("G02", "Botón Instalar USBTV apunta a https://app.usbtv.win (R051)",
             "FALLA" if malos else "PASA", f"{len(botones)} botones, {len(malos)} con destino incorrecto", errores=malos)


def http(url):
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "usbtv-audit"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, url
    except Exception as e:  # red bloqueada, DNS, TLS
        return None, f"{type(e).__name__}: {e}"


def g03(sin_red):
    if sin_red:
        return r("G03", "usbtv.win y app.usbtv.win responden 200 por HTTPS (R051, R059)", "NO_VERIFICABLE", "ejecutado con --sin-red")
    res = {u: http(u) for u in ("https://usbtv.win/", "https://app.usbtv.win/")}
    det = {u: {"estado": s, "final": f} for u, (s, f) in res.items()}
    if any(s is None for s, _ in res.values()):
        return r("G03", "usbtv.win y app.usbtv.win responden 200 por HTTPS (R051, R059)", "NO_VERIFICABLE",
                 "sin acceso de red a alguno de los dominios desde este entorno", respuestas=det)
    ok = all(s == 200 for s, _ in res.values())
    return r("G03", "usbtv.win y app.usbtv.win responden 200 por HTTPS (R051, R059)", "PASA" if ok else "FALLA",
             "ambos 200" if ok else "algún dominio no responde 200", respuestas=det)


def g04():
    p1 = "\n".join(t for _, t in partes_directiva().get("Parte 1", []))
    ok = "USBTV 1.0 Alpha" in p1 and "1.0.0-alpha.1" in p1 and "https://app.usbtv.win" in p1
    return r("G04", "La directiva declara USBTV 1.0 Alpha (1.0.0-alpha.1) y app.usbtv.win (R051, R052)",
             "PASA" if ok else "FALLA", "Parte 1 de la directiva")


def g05():
    m = ROOT / "releases" / "usbtv-os" / "1.0.0-alpha.1" / "manifest.json"
    if not m.exists():
        return r("G05", "Existe la distribución 1.0.0-alpha.1 con manifiesto (R052)", "PENDIENTE",
                 "releases/usbtv-os/1.0.0-alpha.1/manifest.json no está en esta rama (lo produce el hilo de la imagen)")
    try:
        json.loads(m.read_text())
    except Exception as e:
        return r("G05", "Existe la distribución 1.0.0-alpha.1 con manifiesto (R052)", "FALLA", f"manifiesto inválido: {e}")
    return r("G05", "Existe la distribución 1.0.0-alpha.1 con manifiesto (R052)", "PASA", m.relative_to(ROOT).as_posix())


def g06():
    txt = DIRECTIVA.read_text()
    return r("G06", "El texto de reemplazo de E01§6 está en la directiva (R053)",
             "PASA" if REEMPLAZO_P6 in txt else "FALLA", "búsqueda literal")


def g07():
    malos = []
    for parte, lineas in partes_directiva().items():
        for i, ln in lineas:
            if FRASE_ELIMINADA in ln and parte != "Parte 2":
                malos.append(f"{DIRECTIVA.name}:{i}")
    for f in ("AGENTS.md", "CLAUDE.md"):
        if FRASE_ELIMINADA in (ROOT / f).read_text():
            malos.append(f)
    return r("G07", "La frase eliminada por E01§6 no rige en ningún documento (R053)",
             "FALLA" if malos else "PASA",
             "solo aparece citada dentro de la enmienda" if not malos else "aparece fuera de la enmienda", lugares=malos)


def g08():
    a = (ROOT / "AGENTS.md").read_text()
    c = (ROOT / "CLAUDE.md").read_text()
    req = ["https://app.usbtv.win", "1.0.0-alpha.1", "USD 0", "R053", "R054", "R055", "R056", "R057",
           "si hay una herramienta disponible", "si otra línea de trabajo puede avanzar", "DECISIONS.md",
           "Bloqueado con evidencia", "Verificado en producción", "secrets/"]
    falta = [x for x in req if x not in a]
    if "AGENTS.md" not in c:
        falta.append("CLAUDE.md no remite a AGENTS.md")
    return r("G08", "AGENTS.md y CLAUDE.md contienen las reglas de E01 (R054, R056, R057)",
             "FALLA" if falta else "PASA", "completo" if not falta else f"faltan: {falta}")


def g09():
    sin = []
    for i, ln in partes_directiva().get("Parte 6", []):
        for pat in bd.PATRONES_AUTORIZACION:
            if re.search(pat, ln, re.I) and "⟦E01" not in ln:
                sin.append(f"{DIRECTIVA.name}:{i}")
                break
    return r("G09", "Toda cláusula anterior que pide autorización lleva anotación de E01 (R054, R061)",
             "FALLA" if sin else "PASA", f"{len(sin)} cláusulas sin anotar" if sin else "todas anotadas", lugares=sin)


def g10():
    malos = []
    partes = partes_directiva()
    for p in archivos_texto():
        rel = p.relative_to(ROOT).as_posix()
        if rel in ("AGENTS.md", DIRECTIVA.name, "scripts/audit_governance.py", "tests/governance/test_governance.py"):
            continue
        t = p.read_text(errors="ignore")
        for e in PROHIBIDAS:
            if e in t:
                malos.append(f"{rel}: {e}")
    for parte, lineas in partes.items():
        if parte == "Parte 2":
            continue
        for i, ln in lineas:
            for e in PROHIBIDAS:
                if e in ln:
                    malos.append(f"{DIRECTIVA.name}:{i}: {e}")
    return r("G10", "Las expresiones prohibidas solo aparecen en su lista (R055)",
             "FALLA" if malos else "PASA", "ninguna fuera de la lista" if not malos else f"{len(malos)} apariciones", lugares=malos)


def cargar(f):
    try:
        return json.loads((ROOT / f).read_text()), None
    except Exception as e:
        return None, f"{f}: {e}"


def g11():
    d, err = cargar("BLOCKERS.json")
    if err:
        return r("G11", "BLOCKERS.json válido y completo (R057, R058)", "FALLA", err)
    faltan = [b.get("id", "?") for b in d.get("bloqueos", [])
              if not all(b.get(k) for k in ("herramienta", "operacion", "mensaje", "accion", "estado"))]
    return r("G11", "BLOCKERS.json válido y completo (R057, R058)", "FALLA" if faltan else "PASA",
             f"{len(d.get('bloqueos', []))} bloqueos registrados" + (f"; incompletos: {faltan}" if faltan else ""))


def g12():
    errs = [e for _, e in (cargar("PROJECT_STATE.json"), cargar("TASK_QUEUE.json")) if e]
    return r("G12", "PROJECT_STATE.json y TASK_QUEUE.json válidos (R058)", "FALLA" if errs else "PASA",
             "; ".join(errs) if errs else "JSON válidos")


def g13():
    errs, ok = [], []
    for v in ("0.1.0", "0.2.0", "0.3.0", "0.4.0"):
        z = ROOT / "releases" / f"ReSmartUSB-{v}.zip"
        s = ROOT / "releases" / f"ReSmartUSB-{v}.zip.sha256"
        if not z.exists() or not s.exists():
            errs.append(f"falta {z.name} o su .sha256")
            continue
        esperado = s.read_text().split()[0].lower()
        real = hashlib.sha256(z.read_bytes()).hexdigest()
        (ok if real == esperado else errs).append(f"{z.name} {'ok' if real == esperado else 'hash distinto'}")
    art = ROOT / "releases" / "artifacts.json"
    if not art.exists() or "0.4.1" not in art.read_text():
        errs.append("releases/artifacts.json no registra la 0.4.1")
    else:
        ok.append("artifacts.json registra 0.4.1")
    return r("G13", "Versiones históricas 0.1.0-0.4.1 conservadas (R060)", "FALLA" if errs else "PASA",
             "; ".join(errs or ok))


INTEGRIDAD_14 = [
    ("Las 100 secciones originales se mantienen", None),
    ("Los 50 requisitos protegidos se conservan", None),
    ("Los 58 entregables anteriores permanecen vigentes", None),
    ("Las 12 líneas de desarrollo permanecen activas", None),
    ("Las 12 puertas de control de calidad", None),
    ("Las 112 capturas competitivas previstas", None),
    ("USB 1.0 como objetivo de investigación", r"USB 1\.0"),
    ("Android personalizado", r"Android AOSP personalizado"),
    ("Pendrive convencional", r"pendrive (USB )?convencional"),
    ("Procesamiento mediante hardware original", r"hardware original|procesador original"),
    ("Prioridad de televisores no Smart", r"originalmente no Smart"),
    ("Misión ambiental", r"residuos electr[oó]nicos|[Mm]isi[oó]n ambiental"),
    ("UI UX Pro Max y Avoid AI Design", r"UI UX Pro Max[\s\S]*Avoid AI Design"),
    ("Guardian", r"USBTV Guardian"),
    ("Aplicaciones complementarias", r"[Aa]plicaciones complementarias"),
    ("Presupuesto adicional USD 0", r"USD 0"),
    ("Dominio funcional oficial app.usbtv.win", r"Plataforma funcional \| https://app\.usbtv\.win"),
    ("Versión inicial oficial USBTV 1.0 Alpha", r"Versión inicial oficial del sistema operativo \| USBTV 1\.0 Alpha"),
]


def g14():
    check = subprocess.run([sys.executable, str(ROOT / "governance" / "build_directive.py"), "--check"],
                           capture_output=True, text=True)
    txt = DIRECTIVA.read_text()
    items = []
    for nombre, pat in INTEGRIDAD_14:
        if pat is None:
            items.append({"punto": nombre, "resultado": "NO_VERIFICABLE",
                          "detalle": "el documento original de 100 secciones no se localizó; ver evidence/governance/busqueda-directiva-original.md"})
        else:
            items.append({"punto": nombre, "resultado": "PASA" if re.search(pat, txt) else "FALLA"})
    fallan = [i["punto"] for i in items if i["resultado"] == "FALLA"]
    secs = len(json.loads((ROOT / "governance" / "secciones.json").read_text()))
    estado = "FALLA" if (check.returncode or fallan) else "PASA"
    return r("G14", "Directiva regenerada al día e invariantes de E01§14 presentes (R061)", estado,
             f"{check.stdout.strip()}; {secs} secciones; invariantes ausentes: {fallan or 'ninguno'}; "
             f"{sum(i['resultado'] == 'NO_VERIFICABLE' for i in items)} puntos no verificables por falta del original",
             integridad=items, secciones=secs)


def g16():
    d, err = cargar("PROJECT_STATE.json")
    if err:
        return r("G16", "PROJECT_STATE no declara alcanzado el objetivo sin evidencia física (R062)", "FALLA", err)
    estado = str(d.get("estado_objetivo_principal", ""))
    malo = re.match(r"\s*(alcanzado|cumplido|terminado|completado)", estado, re.I)
    return r("G16", "PROJECT_STATE no declara alcanzado el objetivo sin evidencia física (R062)",
             "FALLA" if malo else "PASA", estado[:160])


def g15(resultados):
    req = json.loads(REQ.read_text())
    por_id = {x["id"]: x["resultado"] for x in resultados}
    exigentes = set(req["estados_que_exigen_pruebas_en_verde"])
    malos = []
    for q in req["requisitos"]:
        if q["estado"] not in req["estados_validos"]:
            malos.append(f"{q['id']}: estado '{q['estado']}' no válido")
        if q["estado"] in exigentes and any(por_id.get(t) != "PASA" for t in q["pruebas"]):
            malos.append(f"{q['id']}: {q['estado']} con pruebas no aprobadas")
    ids = [q["id"] for q in req["requisitos"]]
    if ids != [f"R{n:03d}" for n in range(51, 63)]:
        malos.append(f"R051-R062 incompletos: {ids}")
    return r("G15", "Ningún requisito aprobado con pruebas en rojo y R051-R062 completos (R062)",
             "FALLA" if malos else "PASA", "; ".join(malos) or "coherente")


def main():
    sin_red = "--sin-red" in sys.argv
    res = [g01(), g02(), g03(sin_red), g04(), g05(), g06(), g07(), g08(), g09(), g10(),
           g11(), g12(), g13(), g14(), g16()]
    res.insert(14, g15(res))
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    informe = {
        "fecha_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commit": commit or None,
        "linea_base": bd.LINEA_BASE,
        "resumen": {k: sum(x["resultado"] == k for x in res) for k in ("PASA", "FALLA", "PENDIENTE", "NO_VERIFICABLE")},
        "comprobaciones": res,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "auditoria-ultima.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1) + "\n")
    md = [f"# Auditoría de gobernanza — {informe['fecha_utc']}", "",
          f"Commit: `{informe['commit']}` · Línea base: {informe['linea_base']} · Resumen: {informe['resumen']}", "",
          "| Id | Comprobación | Resultado | Detalle |", "|---|---|---|---|"]
    md += [f"| {x['id']} | {x['nombre']} | {x['resultado']} | {x['detalle']} |" for x in res]
    g14r = next(x for x in res if x["id"] == "G14")
    md += ["", "## Verificación de integridad (E01§14)", "", "| Punto | Resultado |", "|---|---|"]
    md += [f"| {i['punto']} | {i['resultado']} |" for i in g14r["integridad"]]
    (OUT / "auditoria-ultima.md").write_text("\n".join(md) + "\n")
    for x in res:
        print(f"{x['id']} {x['resultado']:14} {x['nombre']} — {x['detalle']}")
    print("Resumen:", informe["resumen"])
    sys.exit(1 if informe["resumen"]["FALLA"] else 0)


if __name__ == "__main__":
    main()
