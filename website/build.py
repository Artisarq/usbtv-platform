#!/usr/bin/env python3
"""Construye el sitio estatico de USBTV (usbtv.win) a partir de datos reales.

  python3 build.py [--resmart ../ReSmartUSB] [--out usbtv] [--informe-guardian guardian-out/informe-*.json]

Fuentes (nada se escribe a mano en las cifras):
  <resmart>/releases/*.zip y *.sha256     -> descargas, tamanos, SHA-256 (se recalcula y se compara)
  <resmart>/CHANGELOG.md                  -> fechas e historial de versiones
  <resmart>/compatibility/compat.json     -> matriz de compatibilidad (estado derivado de evidencia)
  <resmart>/launcher/build/               -> arquitecturas para las que se compilo el binario de prueba
  <resmart>/tests/results/resultados-*.txt -> arquitecturas que pasaron la prueba EMULADA (QEMU)
  data_src/autorizaciones.json + informe del Guardian -> /listas/*.m3u (hoy vacias)

La salida en --out es una carpeta lista para Cloudflare Pages (o cualquier hosting estatico).
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))
import guardian_to_listas  # noqa: E402
import catalogo  # noqa: E402  (product/FEATURES.json, releases/channels.json)

DOMAIN = "usbtv.win"
BASE = f"https://{DOMAIN}"
APP_BASE = "https://app.usbtv.win"  # plataforma funcional (desde el 3-dic-2026); usbtv.win es el portal comercial
E = html.escape

# ---------------------------------------------------------------- categorias de compatibilidad
CATEGORIAS = [
    {"id": "compatible_verificado", "nombre": "Compatible verificado", "clase": "ok",
     "regla": "Al menos una prueba en un televisor real con resultado exitoso y sin violar las reglas del proyecto."},
    {"id": "parcialmente_compatible", "nombre": "Parcialmente compatible", "clase": "part",
     "regla": "Prueba en un televisor real con resultado parcial."},
    {"id": "en_investigacion", "nombre": "En investigación", "clase": "inv",
     "regla": "Hay documentación o fuentes sobre un mecanismo, pero ninguna prueba en un televisor real."},
    {"id": "incompatible_verificado", "nombre": "Incompatible verificado", "clase": "no",
     "regla": "Prueba en un televisor real con resultado fallido y ninguna prueba exitosa."},
    {"id": "sin_informacion", "nombre": "Sin información suficiente", "clase": "none",
     "regla": "Registro abierto sin evidencia todavía."},
]
ESTADO_MOTOR = {
    "compatible_verificado": "Compatible verificado",
    "compatible_parcial": "Compatible parcial",
    "compatibilidad_experimental": "Experimental (documentado, sin prueba en TV)",
    "pendiente_investigacion": "Pendiente de investigación",
    "incompatible_restricciones": "Descartado por las reglas del proyecto",
}
MECANISMO = {
    "usb_app_loader": "Carga de una app desde USB. No es arranque de un sistema operativo.",
    "usb_boot": "Arranque desde USB.",
    "recovery_boot": "Arranque de recuperación.",
    "chainload": "Encadenar código desde el bootloader. Modifica el arranque: descartado por las reglas del proyecto.",
    "network_devmode": "Instalación por red en modo desarrollador. No es por USB.",
    "ninguno": "No se conoce un mecanismo autorizado.",
}
TIPO_EVIDENCIA = {
    "documentacion_oficial": "Documentación oficial", "fuente_secundaria": "Fuente secundaria",
    "comunidad": "Comunidad", "prueba_simulada": "Prueba simulada", "prueba_emulada": "Prueba emulada",
    "prueba_hardware_equivalente": "Prueba en hardware equivalente", "prueba_tv_real": "Prueba en TV real",
}
RESULTADO_EVIDENCIA = {"apoya": "apoya", "contradice": "contradice", "informativo": "informativo",
                       "exito": "éxito", "parcial": "parcial", "fallo": "fallo"}
NO_TV = {"lab-linux-fb"}  # equipos de laboratorio: no son televisores


def categoria(m: dict) -> str:
    real = [e for e in m["evidence"] if e["kind"] == "prueba_tv_real"]
    st = m["state"]
    if st == "compatible_verificado":
        return "compatible_verificado"
    if st == "compatible_parcial":
        return "parcialmente_compatible"
    if real and any(e["result"] == "fallo" for e in real) and not any(e["result"] == "exito" for e in real):
        return "incompatible_verificado"
    if st in ("compatibilidad_experimental", "incompatible_restricciones"):
        return "en_investigacion"
    return "en_investigacion" if m["evidence"] else "sin_informacion"


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def tam(n: int) -> str:
    if n >= 1024 * 1024:
        return f"{n / 1024 / 1024:.2f} MiB".replace(".", ",")
    return f"{n / 1024:.1f} KiB".replace(".", ",")


def fecha_es(iso: str) -> str:
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
             "octubre", "noviembre", "diciembre"]
    d = dt.date.fromisoformat(iso[:10])
    return f"{d.day} de {meses[d.month - 1]} de {d.year}"


# ---------------------------------------------------------------- lectura de datos reales
def leer_changelog(path: str) -> dict:
    out, cur = {}, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^## (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\),?\s*(.*)$", line.strip())
            if m:
                cur = {"version": m.group(1), "fecha": m.group(2), "titulo": m.group(3), "cambios": []}
                out[cur["version"]] = cur
            elif cur and line.startswith("- "):
                cur["cambios"].append(line[2:].strip())
    return out


def _vkey(v: str):
    return tuple(int(x) for x in v.split("."))


def leer_releases(rs: str, changelog: dict) -> list[dict]:
    rels = []
    for z in glob.glob(os.path.join(rs, "releases", "ReSmartUSB-*.zip")):
        v = re.search(r"ReSmartUSB-(\d+\.\d+\.\d+)\.zip$", z).group(1)
        h = sha256(z)
        side = z + ".sha256"
        if not os.path.exists(side):
            sys.exit(f"Falta {side}: no publico un archivo sin su SHA-256 de origen")
        with open(side) as f:
            declarado = f.read().split()[0]
        if declarado != h:
            sys.exit(f"SHA-256 de {z} no coincide con {side}: {h} != {declarado}")
        if v not in changelog:
            sys.exit(f"La version {v} no figura en CHANGELOG.md")
        with zipfile.ZipFile(z) as zf:
            arqs_zip = sorted({os.path.basename(n)[len("resmart-hello-"):] for n in zf.namelist()
                               if re.search(r"launcher/build/resmart-hello-[^/]+$", n)})
        rels.append({"version": v, "archivo": os.path.basename(z), "origen": z, "sha256": h,
                     "bytes": os.path.getsize(z), "fecha": changelog[v]["fecha"],
                     "titulo": changelog[v]["titulo"], "cambios": changelog[v]["cambios"],
                     "arquitecturas": arqs_zip})
    rels.sort(key=lambda r: _vkey(r["version"]), reverse=True)
    if not rels:
        sys.exit("No hay paquetes en releases/. Los ZIP no se versionan en git: se publican en GitHub Releases.\n"
                 "Descargarlos con: gh release download --repo Artisarq/usbtv-platform "
                 "--pattern 'ReSmartUSB-*.zip' --pattern 'ReSmartUSB-*.zip.sha256' --dir releases")
    return rels


def leer_arquitecturas(rs: str) -> tuple[list[str], list[str]]:
    a = auditar_binario(rs)
    return [b["arquitectura"] for b in a["binarios"] if b["sha256_ok"]], a["emuladas"]


def auditar_binario(rs: str) -> dict:
    """Auditoria del programa nativo de prueba (resmart-hello): que se compilo, con que, y que paso en QEMU.

    Solo cuenta un binario si existe en launcher/build/ y su SHA-256 coincide con launcher/build/SHA256SUMS.
    Resultados de QEMU: launcher/build/qemu-resultados.txt (lo genera el despliegue en CI) o, si no existe,
    el ultimo tests/results/resultados-*.txt (registro historico, se informa como tal).
    """
    lb = os.path.join(rs, "launcher")
    sums = {}
    p_sums = os.path.join(lb, "build", "SHA256SUMS")
    if os.path.exists(p_sums):
        for linea in open(p_sums, encoding="utf-8"):
            if linea.strip():
                h, n = linea.split()
                sums[n] = h
    objetivos = {}
    try:
        txt = open(os.path.join(lb, "build.sh"), encoding="utf-8").read()
        for n, t, c in re.findall(r'^\s*"([\w-]+)\s+([\w-]+)\s+(\w+)"', txt, re.M):
            objetivos[n] = (t, c)
    except OSError:
        pass
    qemu_cpu = {}
    try:
        txt = open(os.path.join(rs, "tests", "launcher", "test_launcher_qemu.sh"), encoding="utf-8").read()
        qemu_cpu = dict(re.findall(r'\[([\w-]+)\]="([^"]*)"', txt))
    except OSError:
        pass
    p_ci = os.path.join(lb, "build", "qemu-resultados.txt")
    if os.path.exists(p_ci):
        fuente_qemu, p_q = "despliegue", p_ci
    else:
        hist = sorted(glob.glob(os.path.join(rs, "tests", "results", "resultados-*.txt")))
        fuente_qemu, p_q = ("historico", hist[-1]) if hist else ("ninguna", None)
    txt_q = open(p_q, encoding="utf-8").read() if p_q else ""
    fails = set(re.findall(r"^FAIL emulada (\S+)", txt_q, re.M))
    pasa = set(re.findall(r"^PASS emulada (\S+)", txt_q, re.M))
    binarios = []
    for nombre in sorted(objetivos) or sorted(n[len("resmart-hello-"):] for n in sums):
        f = os.path.join(lb, "build", "resmart-hello-" + nombre)
        real = hashlib.sha256(open(f, "rb").read()).hexdigest() if os.path.exists(f) else None
        tgt, cpu = objetivos.get(nombre, (None, None))
        binarios.append({"arquitectura": nombre, "target": tgt, "cpu": cpu, "archivo": f"launcher/build/resmart-hello-{nombre}",
                         "bytes": os.path.getsize(f) if real else None, "sha256": real,
                         "sha256_ok": bool(real) and sums.get("resmart-hello-" + nombre) == real,
                         "qemu": (qemu_cpu.get(nombre) or "nativo (sin QEMU)") if nombre in qemu_cpu else None,
                         "emulacion": "aprobada" if nombre in pasa - fails else ("fallida" if nombre in fails else "no ejecutada")})
    zig = None
    m = re.search(r"^zig: (\S+)", txt_q, re.M)
    if m:
        zig = m.group(1)
    return {"binarios": binarios, "emuladas": sorted(pasa - fails), "fuente_qemu": fuente_qemu,
            "archivo_qemu": os.path.relpath(p_q, rs) if p_q else None, "zig": zig,
            "resumen_qemu": (re.findall(r"^RESUMEN .*", txt_q, re.M) or [None])[-1]}


def leer_compat(rs: str) -> dict:
    with open(os.path.join(rs, "compatibility", "compat.json"), encoding="utf-8") as f:
        return json.load(f)


def modelos_sitio(compat: dict) -> list[dict]:
    plats = {p["id"]: p for p in compat["platforms"]}
    out = []
    for m in compat["models"]:
        if m["id"] in NO_TV:
            continue
        real = [e for e in m["evidence"] if e["kind"] == "prueba_tv_real"]
        p = plats.get(m.get("platform_id") or "", {})
        notas = m.get("notes") or ""
        notas = re.sub(r"patron:\S+;?\s*", "", notas).strip() or None
        anios = None
        if m.get("year_from") and m.get("year_to"):
            anios = f"{m['year_from']}–{m['year_to']}" if m["year_from"] != m["year_to"] else str(m["year_from"])
        elif m.get("year_from"):
            anios = f"desde {m['year_from']}"
        out.append({
            "id": m["id"],
            "fabricante": m["manufacturer"],
            "modelo": m["model"],
            "es_familia": bool(m["is_family"]),
            "anios": anios,
            "procesador": m.get("processor") or p.get("cpu"),
            "arquitectura": m.get("architecture") or p.get("architecture"),
            "ram_mb": m.get("memory_mb") or p.get("ram_mb"),
            "firmware": m.get("firmware") or p.get("os"),
            "version_usb": None,  # la base de datos aun no registra la version USB por modelo
            "arranque_externo": "Sin evidencia de arranque desde USB",
            "mecanismo": MECANISMO.get(m.get("exec_mechanism") or "ninguno", m.get("exec_mechanism")),
            "conectividad": m.get("connectivity"),
            "riesgo": m.get("risk_level"),
            "pruebas_tv_real": {"total": len(real),
                                "exito": sum(e["result"] == "exito" for e in real),
                                "parcial": sum(e["result"] == "parcial" for e in real),
                                "fallo": sum(e["result"] == "fallo" for e in real)},
            "categoria": categoria(m),
            "estado_motor": ESTADO_MOTOR.get(m["state"], m["state"]),
            "motivo": m["state_reason"],
            "notas": notas,
            "evidencias": [{"tipo": TIPO_EVIDENCIA.get(e["kind"], e["kind"]),
                            "resultado": RESULTADO_EVIDENCIA.get(e["result"], e["result"]),
                            "afirmacion": e["claim"],
                            "url": e["url"] if (e.get("url") or "").startswith(("https://", "http://"))
                            and not re.search(r"vulnerabilidad|inyeccion|exploit", e["claim"], re.I) else None,
                            "fecha": e["retrieved"]} for e in m["evidence"]],
            "revision": m["last_review"],
            "anio_desde": m.get("year_from"), "anio_hasta": m.get("year_to"),
        })
    orden = {c["id"]: i for i, c in enumerate(CATEGORIAS)}
    out.sort(key=lambda x: (orden[x["categoria"]], x["fabricante"], x["modelo"]))
    return out


# ---------------------------------------------------------------- bloques HTML generados
def dato(v, sufijo="") -> str:
    if v is None or v == "":
        return '<span class="unk">Sin dato</span>'
    return E(f"{v}{sufijo}")


def tarjeta_modelo(m: dict, cats: dict) -> str:
    c = cats[m["categoria"]]
    pr = m["pruebas_tv_real"]
    pruebas = ("Sin pruebas en un TV real" if pr["total"] == 0 else
               f"{pr['total']} prueba(s) en TV real: {pr['exito']} con éxito, {pr['parcial']} parcial(es), {pr['fallo']} fallida(s)")
    filas = [
        ("Fabricante", dato(m["fabricante"])),
        ("Modelo", dato(m["modelo"]) + (' <span class="tag tag-mini">familia, no modelo exacto</span>' if m["es_familia"] else "")),
        ("Año de fabricación", dato(m["anios"])),
        ("Procesador", dato(m["procesador"])),
        ("Arquitectura", dato(m["arquitectura"])),
        ("Memoria RAM", dato(m["ram_mb"], " MB")),
        ("Firmware / sistema", dato(m["firmware"])),
        ("Versión USB", dato(m["version_usb"])),
        ("Arranque externo", dato(m["arranque_externo"])),
        ("Mecanismo conocido", dato(m["mecanismo"])),
        ("Resultado de las pruebas", E(pruebas)),
    ]
    evid = ""
    if m["evidencias"]:
        items = []
        for e in m["evidencias"]:
            fuente = (f' <a href="{E(e["url"])}" rel="noopener noreferrer nofollow" target="_blank">fuente</a>'
                      if e["url"] else "")
            items.append(f'<li><span class="mono">{E(e["tipo"])} · {E(e["resultado"])} · {E(e["fecha"])}</span><br>'
                         f'{E(e["afirmacion"])}{fuente}</li>')
        evid = (f'<details class="evid"><summary>Evidencia registrada ({len(m["evidencias"])})</summary>'
                f'<ul>{"".join(items)}</ul></details>')
    else:
        evid = '<p class="small muted">Sin evidencia registrada todavía.</p>'
    notas = f'<p class="small">{E(m["notas"])}</p>' if m["notas"] else ""
    dl = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in filas)
    texto = " ".join(str(x) for x in (m["fabricante"], m["modelo"], m["anios"], m["procesador"], m["arquitectura"],
                                      m["firmware"], m["mecanismo"], m["notas"]) if x).lower()
    y1 = m.get("anio_desde") or ""
    y2 = m.get("anio_hasta") or ""
    return (f'<article class="model" id="m-{E(m["id"])}" data-id="{E(m["id"])}" data-fab="{E(m["fabricante"])}" '
            f'data-cat="{m["categoria"]}" data-y1="{y1}" data-y2="{y2}" data-texto="{E(texto)}">'
            f'<header><h3>{E(m["fabricante"])} · {E(m["modelo"])}</h3>'
            f'<span class="tag tag-{c["clase"]}">{E(c["nombre"])}</span></header>'
            f'<p class="small muted">Motor de compatibilidad: {E(m["estado_motor"])}. {E(m["motivo"])[:1].upper()}{E(m["motivo"])[1:]}.</p>'
            f'<dl class="specs">{dl}</dl>{notas}{evid}'
            f'<p class="small muted">Última revisión: {E(m["revision"])}</p></article>')


def serie_commits(raiz: str) -> list:
    """Commits acumulados del repositorio, en orden de fecha. Dato real de git; vacío si no hay historial."""
    try:
        r = subprocess.run(["git", "-C", raiz, "log", "--format=%cI"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return []
    if r.returncode != 0:
        return []
    fechas = sorted(dt.datetime.fromisoformat(x.strip()) for x in r.stdout.splitlines() if x.strip())
    if len(fechas) < 2 or os.path.exists(os.path.join(raiz, ".git", "shallow")):
        return []  # clon superficial: la serie sería falsa
    return [(f, i + 1) for i, f in enumerate(fechas)]


def bloque_actividad(serie: list, ahora) -> str:
    """Tarjeta grande del panel: commits acumulados con su línea. Sin historial no se dibuja nada inventado."""
    if not serie:
        return ('<div class="cifra cifra-grande"><p class="cifra-et">Actividad del repositorio</p>'
                '<p class="cifra-v cifra-sin">Sin dato</p><p class="cifra-nota">Esta compilación no tenía el historial de git.</p></div>')
    t0, t1 = serie[0][0].timestamp(), serie[-1][0].timestamp()
    ancho, alto, m = 600, 150, 6
    total = serie[-1][1]
    pts = " ".join(f"{m + (f.timestamp() - t0) / max(t1 - t0, 1) * (ancho - 2 * m):.1f},"
                   f"{alto - m - (n - 1) / max(total - 1, 1) * (alto - 2 * m):.1f}" for f, n in serie)
    dia = sum(1 for f, _ in serie if (ahora - f).total_seconds() <= 86400)
    ini, fin = (fecha_es(x[0].date().isoformat()).rsplit(" de ", 1)[0] for x in (serie[0], serie[-1]))
    return (f'<div class="cifra cifra-grande"><p class="cifra-et">Cambios registrados en el repositorio</p>'
            f'<p class="cifra-v num">{total}</p>'
            f'<p class="cifra-nota"><span class="sube">+{dia} en las últimas 24 horas</span> · mide trabajo de desarrollo, no compatibilidad</p>'
            f'<svg class="linea" viewBox="0 0 {ancho} {alto}" preserveAspectRatio="none" role="img" '
            f'aria-label="Commits acumulados del {E(ini)} al {E(fin)}: de 1 a {total}">'
            f'<title>Commits acumulados del {E(ini)} al {E(fin)}: de 1 a {total}</title>'
            f'<line class="linea-base" x1="0" y1="{alto - m}" x2="{ancho}" y2="{alto - m}"/>'
            f'<polyline class="linea-dato" points="{pts}"/></svg>'
            f'<p class="linea-ejes"><span>{E(ini)}</span><span>{E(fin)}</span></p></div>')


def bloque_par(ind: dict) -> str:
    t = {x["id"]: x for x in ind["tarjetas"]}
    out = []
    cero = t["compatibles_verificados"]["valor"] == 0
    for k, nota in (("compatibles_verificados", ("baja", "Falta la primera prueba en un TV real") if cero
                     else ("sube", "Con prueba en un TV real")),
                    ("tv_analizados", ("", "Familias o grupos con evidencia documentada"))):
        x = t[k]
        out.append(f'<div class="cifra"><p class="cifra-et">{E(x["etiqueta"])}</p><p class="cifra-v num">{E(str(x["valor"]))}</p>'
                   f'<p class="cifra-nota{" " + nota[0] if nota[0] else ""}">{E(nota[1])}</p></div>')
    return "".join(out)


def bloque_indicadores(ind: dict) -> str:
    filas = []
    for t in ind["tarjetas"]:
        v = t["valor"]
        clase = "valor" if isinstance(v, int) else "valor valor-texto"
        if v == 0 and isinstance(v, int):
            clase += " cero"
        filas.append(f'<div class="fila"><dt>{E(t["etiqueta"])}</dt><dd class="{clase}">{E(str(v))}</dd>'
                     f'<dd class="detalle">{E(t["detalle"])}</dd></div>')
    return "".join(filas)


def versiones_os(rs: str) -> list[dict]:
    """Versiones de USBTV OS publicadas o vigentes segun releases/channels.json (la vigente de cada canal y el historial).
    Las imagenes viven en GitHub Releases, no en downloads/: por eso van aparte de los paquetes de investigacion."""
    chans = _leer_json(os.path.join(rs, "releases", "channels.json")) or {}
    out = []
    for c in chans.get("canales", []):
        v = c.get("vigente")
        if v:
            out.append(dict(v, canal=c["id"], canal_nombre=c["nombre"], vigente=True))
    for h in chans.get("historial", []):
        out.append(dict(h, canal=None, canal_nombre=None, vigente=False))
    return out


def bloque_versiones_os(vos: list[dict]) -> str:
    if not vos:
        return '<p class="muted">Todavía no hay versiones de USBTV OS registradas.</p>'
    out = []
    for v in vos:
        nombre = v.get("nombre_publico") or f'USBTV OS {v.get("release")}'
        estado = (f'{v["canal_nombre"]} · vigente' if v["vigente"] else "Antecedente experimental · reemplazada")
        tv = v.get("televisores_verificados", 0)
        filas = [f'<div><dt>Identificador</dt><dd>{E(v.get("release", ""))}</dd></div>',
                 f'<div><dt>Validación</dt><dd>{E({"emulacion": "emulación", "hardware": "hardware real"}.get(v.get("validacion"), v.get("validacion") or "sin dato"))}; televisores verificados: {E(str(tv))}</dd></div>']
        if v.get("tam_comprimida"):
            filas.append(f'<div><dt>Tamaño</dt><dd>{E(v["tam_comprimida"])} (imagen descomprimida {E(v.get("tam_img", "sin dato"))})</dd></div>')
        if v.get("arquitecturas"):
            filas.append(f'<div><dt>Arquitecturas</dt><dd>{E(", ".join(v["arquitecturas"]))}</dd></div>')
        filas.append(f'<div class="wide"><dt>SHA-256 (.img.zst)</dt><dd><code class="hash">{E(v.get("sha256_comprimida", ""))}</code></dd></div>')
        enlaces = f'<a href="{E(v["url_descarga"])}">Descargar imagen</a>'
        if v.get("url_sha256"):
            enlaces += f' · <a href="{E(v["url_sha256"])}">archivo .sha256</a>'
        tag = v["url_descarga"].rsplit("/download/", 1)
        if len(tag) == 2:
            enlaces += f' · <a href="{E(tag[0] + "/tag/" + tag[1].split("/")[0])}">release en GitHub</a>'
        notas = "".join(f"<li>{E(x)}</li>" for x in v.get("limitaciones", [])) or (f'<li>{E(v["nota"])}</li>' if v.get("nota") else "")
        out.append(
            f'<article class="card release" id="os-{E(v.get("release", ""))}">'
            f'<header><h3>{E(nombre)}</h3><span class="tag tag-{"inv" if v["vigente"] else "none"}">{E(estado)}</span></header>'
            f'<p class="small muted">{E(fecha_es(v["fecha"]))} · {enlaces}</p>'
            f'<dl class="specs specs-2">{"".join(filas)}</dl>'
            + (f'<details><summary>Limitaciones</summary><ul>{notas}</ul></details>' if notas else "") + '</article>')
    return "".join(out)


def bloque_historial(rels: list[dict]) -> str:
    out = []
    for i, r in enumerate(rels):
        estado = "Paquete de investigación · último" if i == 0 else "Paquete de investigación · reemplazado"
        cambios = "".join(f"<li>{E(c)}</li>" for c in r["cambios"])
        out.append(
            f'<article class="card release" id="v{E(r["version"])}">'
            f'<header><h3>Versión {E(r["version"])}</h3><span class="tag tag-{"inv" if i == 0 else "none"}">{estado}</span></header>'
            f'<p class="small muted">{E(fecha_es(r["fecha"]))} · {E(r["titulo"])}</p>'
            f'<dl class="specs specs-2">'
            f'<div><dt>Archivo</dt><dd><a href="downloads/{E(r["archivo"])}" download>{E(r["archivo"])}</a></dd></div>'
            f'<div><dt>Tamaño</dt><dd>{E(tam(r["bytes"]))} ({r["bytes"]:,} bytes)</dd></div>'.replace(",", ".") +
            f'<div class="wide"><dt>SHA-256</dt><dd><code class="hash">{r["sha256"]}</code> · '
            f'<a href="downloads/{E(r["archivo"])}.sha256">archivo .sha256</a></dd></div></dl>'
            f'<details><summary>Registro de cambios</summary><ul>{cambios}</ul></details></article>')
    return "".join(out)


# ---------------------------------------------------------------- plantillas
def render(tpl: str, ctx: dict, src: str) -> str:
    def inc(m):
        with open(os.path.join(HERE, "src", "partials", m.group(1) + ".html"), encoding="utf-8") as f:
            return f.read()
    for _ in range(3):
        tpl = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", inc, tpl)

    def rep(m):
        k = m.group(1)
        if k not in ctx:
            sys.exit(f"{src}: variable sin valor {{{{{k}}}}}")
        return str(ctx[k])
    return re.sub(r"\{\{\s*([\w.]+)\s*\}\}", rep, tpl)


PAGINAS = [
    # archivo, ruta canonica, titulo, descripcion, prioridad sitemap
    ("index", "/", "USBTV: convierte tu televisor antiguo en Smart TV con un pendrive",
     "USBTV investiga cómo convertir televisores LCD y LED antiguos en Smart TV desde un pendrive USB, sin TV Box. "
     "Proyecto en desarrollo: todavía ningún televisor está verificado.", "1.0"),
    ("descargas", "/descargas", "Descargas de USBTV: versiones, SHA-256 e instalación",
     "Paquetes de investigación de USBTV con tamaño real, fecha y SHA-256. USBTV OS para televisores todavía está "
     "en desarrollo.", "0.8"),
    ("compatibilidad", "/compatibilidad", "Compatibilidad de USBTV con televisores antiguos: Samsung, LG, Sony y más",
     "Busca tu televisor por fabricante, modelo y año. Matriz basada en evidencia: hoy ningún televisor está "
     "verificado como compatible.", "0.9"),
    ("guia", "/guia", "Guía de USBTV: modelo del TV, puerto USB, pendrive y recuperación",
     "Cómo identificar el modelo y el puerto USB de tu televisor, preparar un pendrive, verificar la descarga y "
     "volver al estado original. Guía para personas sin conocimientos técnicos.", "0.8"),
    ("privacidad", "/privacidad", "Privacidad en USBTV: sin cookies, sin analítica, sin rastreo",
     "USBTV no usa cookies, analítica ni recursos externos. Qué conexiones hace el sistema y por qué.", "0.5"),
    ("estado", "/estado", "Estado del desarrollo de USBTV: hitos e indicadores verificables",
     "Hitos de USBTV OS y su evidencia, indicadores separados por desarrollo, emulación, hardware real y funcionamiento "
     "integral, y la auditoría del programa nativo compilado.", "0.9"),
    ("investigacion", "/investigacion", "Resultados de investigación de USBTV: mecanismos, televisores y USBTV OS",
     "Qué mecanismos de ejecución se conocen por familia de televisores, qué se probó en emulación y la documentación "
     "técnica del proyecto.", "0.8"),
    ("versiones", "/versiones", "Historial de versiones y actualizaciones de USBTV",
     "Versiones publicadas de USBTV con fecha, tamaño y SHA-256, y cómo funcionan las actualizaciones firmadas.", "0.6"),
    ("listas", "/listas", "Listas de canales verificadas de USBTV",
     "Listas M3U administradas por usbtv.win: solo canales con disponibilidad verificada y autorización documentada.", "0.6"),
    ("faq", "/faq", "Preguntas frecuentes sobre USBTV",
     "Qué funciona hoy, qué es USBTV OS, si puede dañar tu televisor y cómo se calculan los indicadores.", "0.6"),
    ("sostenibilidad", "/sostenibilidad", "Sostenibilidad y reutilización de televisores con USBTV",
     "Por qué USBTV busca reutilizar televisores que ya existen y qué se puede afirmar hoy sobre su impacto.", "0.5"),
    ("funcionalidades", "/funcionalidades", "Funcionalidades de USBTV OS y su estado real",
     "Catálogo de funcionalidades de USBTV OS por módulo, con versión, estado, dependencias, plataforma validada y evidencia.", "0.8"),
    ("panel", "/panel", "Panel de avance de USBTV OS",
     "Indicadores del producto calculados desde el catálogo y las pruebas, separando software y compatibilidad física.", "0.7"),
    ("404", None, "Página no encontrada · USBTV", "La página que buscas no existe en usbtv.win. Vuelve al inicio o busca tu televisor en la matriz de compatibilidad.", None),
]
NAV = [("index", "Inicio"), ("estado", "Estado"), ("funcionalidades", "Funcionalidades"), ("compatibilidad", "Compatibilidad"), ("descargas", "Descargas"),
       ("guia", "Guía"), ("investigacion", "Investigación")]


def nav_html(actual: str) -> str:
    out = []
    for n, t in NAV:
        href = "/" if n == "index" else f"{n}.html"  # "/" en app.usbtv.win es el inicio de la plataforma
        cur = ' aria-current="page"' if n == actual else ""
        out.append(f'<a href="{href}"{cur}>{t}</a>')
    return "".join(out)


MEC_CORTO = {"usb_app_loader": "app cargada desde USB", "network_devmode": "modo desarrollador por red",
             "chainload": "encadenar desde el bootloader (descartado por las reglas)", "navegador_web": "navegador web",
             "usb_boot": "arranque desde USB", "recovery_boot": "arranque de recuperación"}

GRUPOS = [
    ("desarrollo", "Desarrollo", "Lo construido y probado en computadores: código, compilaciones, pruebas automatizadas."),
    ("emulacion", "Emulación", "Lo que funcionó en un procesador o un equipo emulado con QEMU. No es un televisor."),
    ("hardware", "Hardware real", "Pruebas en un televisor físico."),
    ("integral", "Funcionamiento integral", "El recorrido completo en un televisor: pendrive, USBTV OS, interfaz, video y red."),
]


def _leer_json(p: str):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def indicadores_por_grupo(rs, compat, modelos, rels, listas, compiladas, emuladas) -> list[dict]:
    tv = [m for m in compat["models"] if m["id"] not in NO_TV and not m["id"].startswith("usbtv-os-pc")]
    tv_sitio = [m for m in modelos if m["id"] in {x["id"] for x in tv}]
    con_ev = [m for m in tv_sitio if m["evidencias"]]
    fabs = sorted({m["fabricante"] for m in con_ev if m["fabricante"] not in ("Generico", "Varios")})
    familias = sorted({m["platform_id"] for m in tv if m.get("platform_id")})
    mecs = sorted({m["exec_mechanism"] for m in tv if m.get("exec_mechanism") not in (None, "ninguno")})
    reales = [e for m in tv for e in m["evidence"] if e.get("kind") == "prueba_tv_real"]
    reales_ok = [e for e in reales if e.get("result") == "exito"]
    arte = (_leer_json(os.path.join(rs, "releases", "artifacts.json")) or {}).get("artefactos", [])
    imgs = [a for a in arte if a.get("tipo") == "img.zst"]
    imgs_emu = [a for a in imgs if a.get("validacion") == "emulada"]
    kern = []
    try:
        kern = [l.split()[0] for l in open(os.path.join(rs, "tests", "results", "usbtv-os", "SHA256SUMS-build.txt"))
                if l.strip().endswith("vmlinuz")]
    except OSError:
        pass
    apps = sorted(d for d in os.listdir(os.path.join(rs, "platform-adapters"))
                  if d != "web-tv" and os.path.isdir(os.path.join(rs, "platform-adapters", d))) \
        if os.path.isdir(os.path.join(rs, "platform-adapters")) else []
    sitio = _leer_json(os.path.join(HERE, "tests", "results", "resultado-pruebas-sitio.json")) or {}
    tr = (_leer_json(os.path.join(rs, "TEST_RESULTS.json")) or {}).get("resultados", [])
    suites_sim = [t for t in tr if t.get("tipo") == "simulada"]
    q = auditar_binario(rs)
    q_pass = re.search(r"pass=(\d+) fail=(\d+)", q["resumen_qemu"] or "")
    origen_q = "en este despliegue" if q["fuente_qemu"] == "despliegue" else "en el último registro guardado"
    I = lambda g, i, et, v, d: {"grupo": g, "id": i, "etiqueta": et, "valor": v, "detalle": d}
    filas = [
        I("desarrollo", "fabricantes", "Fabricantes investigados", len(fabs), "Con evidencia documentada: " + (", ".join(fabs) or "ninguno") + "."),
        I("desarrollo", "modelos", "Registros de televisores", len(tv_sitio),
          f"Familias o grupos de modelos. Con evidencia: {len(con_ev)}. Modelos exactos: {sum(not m['es_familia'] for m in tv_sitio)}."),
        I("desarrollo", "familias", "Familias de hardware identificadas", len(familias), ", ".join(familias) + "."),
        I("desarrollo", "mecanismos", "Mecanismos de ejecución identificados", len(mecs),
          "Según documentación o fuentes; ninguno probado en un TV: " + ", ".join(MEC_CORTO.get(x, x) for x in mecs) + "."),
        I("desarrollo", "arquitecturas", "Arquitecturas compiladas", len(compiladas),
          "Programa de prueba propio (launcher/src) compilado con zig cc y musl: " + (", ".join(compiladas) or "ninguna") + "."),
        I("desarrollo", "imagenes", "Imágenes USBTV OS generadas", len(imgs),
          "Android 12 para PC x86_64 (laboratorio), versiones " + ", ".join(a["version"] for a in imgs) + ". No hay imagen para un televisor."),
        I("desarrollo", "apps", "Apps complementarias", len(apps),
          ", ".join(apps) + ". Con pruebas simuladas o estructurales; no transforman un TV no Smart."),
        I("desarrollo", "pruebas", "Pruebas automatizadas del sitio", sitio.get("pass", 0),
          f"Aprobadas de {sitio.get('total', 0)} en Chromium (última ejecución guardada). Además {len(suites_sim)} suites de componentes (simuladas)."),
        I("desarrollo", "versiones", "Versiones publicadas", len(rels), f"Paquetes de investigación hasta {rels[0]['version']}."),
        I("desarrollo", "descargas", "Descargas disponibles", len(rels), "Paquetes ZIP con su SHA-256 en esta web."),
        I("emulacion", "binarios", "Binarios ejecutados en QEMU", len(emuladas),
          f"{', '.join(emuladas) or 'ninguno'}; imagen idéntica a la referencia x86_64 ({origen_q}"
          + (f", {q_pass.group(1)} comprobaciones aprobadas, {q_pass.group(2)} fallidas" if q_pass else "") + ")."),
        I("emulacion", "kernels", "Kernels arrancados", len(kern), "Linux x86_64 de USBTV OS en QEMU (PC emulado)."),
        I("emulacion", "android", "Imágenes Android arrancadas", len(imgs_emu),
          "Android llega al launcher de USBTV en QEMU. En 0.4.1 el video se ve, pero la emulación descarta muchos cuadros."),
        I("hardware", "tv_probados", "Televisores probados físicamente", len(reales), "Pruebas registradas en un televisor real."),
        I("hardware", "mec_verificados", "Mecanismos de arranque verificados", len({m["exec_mechanism"] for m in tv if any(e.get("kind") == "prueba_tv_real" and e.get("result") == "exito" for e in m["evidence"])}),
          "Requiere una prueba exitosa en un televisor real."),
        I("hardware", "arq_tv", "Arquitecturas verificadas en TV", len({m["arquitectura"] for m in modelos if m["pruebas_tv_real"]["exito"] and m["arquitectura"]}),
          "Un binario propio ejecutado en el procesador de un televisor."),
        I("integral", "transformados", "Televisores no Smart transformados", 0 if not reales_ok else len(reales_ok),
          "USBTV OS iniciado desde un pendrive en un TV no Smart, con interfaz y video."),
        I("integral", "canales", "Canales autorizados y verificados", listas["canales_publicados"],
          "Disponibilidad verificada por el Guardian y autorización documentada."),
    ]
    out = []
    for gid, nombre, desc in GRUPOS:
        out.append({"id": gid, "nombre": nombre, "descripcion": desc, "indicadores": [f for f in filas if f["grupo"] == gid]})
    return out


def bloque_grupos(grupos: list[dict]) -> str:
    h = []
    for g in grupos:
        filas = "".join(f'<div class="fila"><dt>{E(i["etiqueta"])}</dt>'
                        f'<dd class="valor{" cero" if i["valor"] == 0 else ""}">{i["valor"]}</dd>'
                        f'<dd class="detalle">{E(i["detalle"])}</dd></div>' for i in g["indicadores"])
        h.append(f'<section class="ficha grupo" id="g-{g["id"]}" aria-labelledby="h-g-{g["id"]}">'
                 f'<div class="ficha-titulo"><h3 id="h-g-{g["id"]}">{E(g["nombre"])}</h3></div>'
                 f'<p class="ficha-pie ficha-desc">{E(g["descripcion"])}</p><dl>{filas}</dl></section>')
    return "".join(h)


def tam_b(n) -> str:
    return f"{n:,}".replace(",", ".") if n else ""


def bloque_auditoria(a: dict) -> str:
    filas = []
    for b in a["binarios"]:
        if b["qemu"] == "nativo (sin QEMU)":
            est = '<span class="tag tag-none">Referencia nativa</span>'
        else:
            est = {"aprobada": '<span class="tag tag-inv">Aprobada en QEMU</span>',
                   "fallida": '<span class="tag tag-no">Falló en QEMU</span>'}.get(b["emulacion"], '<span class="tag tag-none">No ejecutada</span>')
        sha = f'<code class="hash">{b["sha256"]}</code>' if b["sha256"] else '<span class="unk">No compilado en este despliegue</span>'
        filas.append(f'<tr><th scope="row">{E(b["arquitectura"])}</th><td><code>{E(b["target"] or "")}</code><br>'
                     f'<span class="small muted">cpu {E(b["cpu"] or "")}</span></td><td>{E(b["qemu"] or "")}</td>'
                     f'<td class="num">{tam_b(b["bytes"])}</td>'
                     f'<td>{sha}</td><td>{est}</td></tr>')
    return "".join(filas)

REPO = "https://github.com/Artisarq/usbtv-platform/blob/main/"


def bloque_mecanismos(compat: dict, modelos: list[dict]) -> str:
    por = {}
    sit = {m["id"]: m for m in modelos}
    for m in compat["models"]:
        if m["id"] in NO_TV or m["id"].startswith("usbtv-os-pc"):
            continue
        por.setdefault(m.get("exec_mechanism") or "ninguno", []).append(m)
    filas = []
    for mec in sorted(por, key=lambda k: (k == "ninguno", k)):
        ms = por[mec]
        nombres = ", ".join(f'{E(sit[x["id"]]["fabricante"])} {E(sit[x["id"]]["modelo"] or "")}'.strip() for x in ms if x["id"] in sit)
        estados = sorted({sit[x["id"]]["estado_motor"] for x in ms if x["id"] in sit})
        filas.append(f'<tr><th scope="row">{E(MECANISMO.get(mec, mec))}</th><td>{nombres}</td>'
                     f'<td>{E("; ".join(estados))}</td><td class="num">{len(ms)}</td></tr>')
    return "".join(filas)


def bloque_imagenes(rs: str) -> str:
    arte = (_leer_json(os.path.join(rs, "releases", "artifacts.json")) or {}).get("artefactos", [])
    filas = []
    for a in arte:
        if a.get("tipo") != "img.zst":
            continue
        filas.append(f'<tr><th scope="row">{E(a["version"])}</th><td>{E(a.get("arquitectura") or "")} · {E(a.get("plataforma") or "")}</td>'
                     f'<td class="num">{tam(a["bytes"])}</td><td><span class="tag tag-inv">{E(a.get("validacion") or "")}</span></td>'
                     f'<td><code class="hash">{E(a["sha256"])}</code></td></tr>')
    return "".join(filas)


def bloque_docs(rs: str) -> str:
    docs = sorted(glob.glob(os.path.join(rs, "documentation", "*.md"))) + \
        sorted(glob.glob(os.path.join(rs, "documentation", "informes", "*.md"))) + \
        sorted(glob.glob(os.path.join(rs, "operating-system", "docs", "*.md")))
    out = []
    for d in docs:
        rel = os.path.relpath(d, rs).replace(os.sep, "/")
        titulo = rel
        try:
            for linea in open(d, encoding="utf-8"):
                if linea.startswith("# "):
                    titulo = linea[2:].strip()
                    break
        except OSError:
            pass
        out.append(f'<li><a href="{REPO}{E(rel)}">{E(titulo)}</a> <span class="small muted">{E(rel)}</span></li>')
    return "".join(out)

# ---------------------------------------------------------------- construccion
def construir(rs: str, out: str, informe_guardian: str | None, features: str | None = None,
              canales: str | None = None) -> dict:
    ahora = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    hoy = ahora.date().isoformat()
    changelog = leer_changelog(os.path.join(rs, "CHANGELOG.md"))
    compiladas, emuladas = leer_arquitecturas(rs)
    rels = leer_releases(rs, changelog)
    compat = leer_compat(rs)
    modelos = modelos_sitio(compat)
    cats = {c["id"]: c for c in CATEGORIAS}

    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(os.path.join(HERE, "src", "static"), out)

    # descargas
    os.makedirs(os.path.join(out, "downloads"), exist_ok=True)
    for r in rels:
        shutil.copy2(r["origen"], os.path.join(out, "downloads", r["archivo"]))
        with open(os.path.join(out, "downloads", r["archivo"] + ".sha256"), "w") as f:
            f.write(f"{r['sha256']}  {r['archivo']}\n")

    # USBTV Installer: un ZIP por sistema (interfaz grafica + asistentes). Se arma aqui para que el SHA-256 y el
    # tamano que muestra la pagina correspondan siempre a los archivos publicados.
    sys.path.insert(0, os.path.join(rs, "usb-creator"))
    import empaquetar_preparar
    vars_instalador = empaquetar_preparar.empaquetar(os.path.join(out, "downloads"), os.path.join(rs, "LICENSE"),
                                                     os.path.join(rs, "compatibility", "compat.json"))
    os.remove(os.path.join(out, "downloads", "preparar-usb.vars.json"))
    # USBTV Instalador (.dmg / .exe): si deploy.yml bajo la version publicada a releases/instalador/, la pagina
    # ofrece la app; si no, siguen los ZIP. sitio_instalador comprueba cada archivo con su SHA256SUMS.txt.
    sys.path.insert(0, os.path.join(rs, "usb-creator", "app"))
    import sitio_instalador
    sitio_instalador.aplicar(vars_instalador, os.path.join(rs, "releases", "instalador"), os.path.join(out, "downloads"))

    # USBTV OS publicado: la tarjeta de /descargas sale del manifiesto firmado del instalador (usb-creator/preparar.json,
    # la misma imagen que descarga USBTV Installer) y de su registro en releases/artifacts.json. Nada escrito a mano.
    man = _leer_json(os.path.join(rs, "usb-creator", "preparar.json")) or {}
    img = man.get("imagen") or {}
    reg = next((a for a in (_leer_json(os.path.join(rs, "releases", "artifacts.json")) or {}).get("artefactos", [])
                if a.get("sha256") == img.get("sha256_comprimida")), {})
    if not img or not reg:
        sys.exit("ERROR: usb-creator/preparar.json no coincide con ninguna imagen de releases/artifacts.json")
    vars_os = {"os_version": man["version"], "os_archivo": img["archivo"], "os_url": img["url"],
               "os_bytes": f"{img['bytes_comprimida']:,}".replace(",", "."), "os_tam": tam(img["bytes_comprimida"]),
               "os_sha256": img["sha256_comprimida"], "os_plataforma": reg.get("plataforma", ""),
               "os_arquitectura": reg.get("arquitectura", ""), "os_validacion": reg.get("validacion", ""),
               "os_url_sha256": img["url"] + ".sha256", "os_release_url": img["url"].rsplit("/download/", 1)[0] + "/tag/"
               + img["url"].rsplit("/download/", 1)[1].split("/")[0]}
    # nombre publico (p. ej. "USBTV 1.0 Alpha"): del canal vigente de releases/channels.json con la misma version
    canal = next((c.get("vigente") or {} for c in (_leer_json(os.path.join(rs, "releases", "channels.json")) or {}).get("canales", [])
                  if (c.get("vigente") or {}).get("version") == man["version"]), {})
    vars_os["os_nombre"] = canal.get("nombre_publico") or f"USBTV OS {man['version']}"
    vars_os["os_tam_img"] = tam(img.get("bytes_img") or 0)
    vars_os["os_publicada"] = "si" if canal.get("estado_publicacion") == "publicada" else "no"

    # listas del Guardian
    listas = guardian_to_listas.generar(os.path.join(HERE, "data_src", "autorizaciones.json"),
                                        informe_guardian, os.path.join(out, "listas"), ahora=ahora)
    # index.json se reescribe siempre: una firma vieja ya no corresponde. Se firma solo si hay clave.
    sig = os.path.join(out, "listas", "index.json.sig")
    if os.path.exists(sig):
        os.remove(sig)
    if os.environ.get("USBTV_LISTAS_CLAVE"):
        guardian_to_listas.firmar_indice(os.path.join(out, "listas"), os.environ["USBTV_LISTAS_CLAVE"])

    # compatibilidad
    resumen = {c["id"]: sum(m["categoria"] == c["id"] for m in modelos) for c in CATEGORIAS}
    fabricantes = sorted({m["fabricante"] for m in modelos})
    arqs = sorted({m["arquitectura"] for m in modelos if m["arquitectura"]})
    os.makedirs(os.path.join(out, "data"), exist_ok=True)
    compat_out = {
        "generado": ahora.isoformat(), "fuente": "ReSmartUSB/compatibility/compat.json",
        "fuente_generada": compat.get("generated"),
        "nota": "Estado derivado de la evidencia. Ningún registro tiene pruebas en un televisor real. "
                "Los registros son familias o grupos de modelos, no modelos exactos. Un campo null significa "
                "'sin dato', nunca 'no aplica'.",
        "categorias": CATEGORIAS, "resumen": resumen, "fabricantes": fabricantes, "modelos": modelos,
    }
    with open(os.path.join(out, "data", "compatibility.json"), "w", encoding="utf-8") as f:
        json.dump(compat_out, f, ensure_ascii=False, indent=1)

    # indicadores (solo datos verificables)
    solo_tv = [m for m in modelos if m["id"] not in NO_TV and not m["id"].startswith("usbtv-os-pc")]
    con_evidencia = sorted({m["fabricante"] for m in solo_tv if m["evidencias"]
                            and m["fabricante"] not in ("Generico", "Varios")})
    nombrados = sorted({m["fabricante"] for m in solo_tv if m["fabricante"] not in ("Generico", "Varios")})
    pruebas_reales = sum(m["pruebas_tv_real"]["total"] for m in modelos)
    exactos = sum(not m["es_familia"] for m in modelos)
    verificados = resumen["compatible_verificado"]
    con_ev = sum(bool(m["evidencias"]) for m in solo_tv)
    ind = {
        "generado": ahora.isoformat(),
        "fuentes": ["data/compatibility.json", "updates.json", "listas/index.json",
                    "ReSmartUSB/tests/results (pruebas emuladas)"],
        "tarjetas": [
            {"id": "tv_analizados", "etiqueta": "Televisores analizados", "valor": con_ev,
             "detalle": f"Familias o grupos de modelos con evidencia documentada. Otros {len(solo_tv) - con_ev} "
                        f"registros siguen abiertos sin evidencia. Modelos exactos: {exactos}. "
                        f"Pruebas en un TV real: {pruebas_reales}."},
            {"id": "compatibles_verificados", "etiqueta": "Compatibles verificados", "valor": verificados,
             "detalle": "Requiere una prueba exitosa en un televisor real." if verificados == 0 else "Con prueba en TV real."},
            {"id": "fabricantes", "etiqueta": "Fabricantes investigados", "valor": len(con_evidencia),
             "detalle": f"Con evidencia documentada: {', '.join(con_evidencia) or 'ninguno'}. "
                        f"Registrados sin evidencia aún: {len(nombrados) - len(con_evidencia)} más un grupo de otras marcas."},
            {"id": "arquitecturas", "etiqueta": "Arquitecturas verificadas en TV",
             "valor": len({m["arquitectura"] for m in modelos if m["pruebas_tv_real"]["exito"] and m["arquitectura"]}),
             "detalle": f"Binario de prueba compilado para {len(compiladas)} y probado solo en emulación QEMU para "
                        f"{len(emuladas)} ({', '.join(emuladas)})."},
            {"id": "versiones", "etiqueta": "Versiones publicadas", "valor": len(rels),
             "detalle": f"Paquetes de investigación (hasta {rels[0]['version']}). USBTV OS: "
                        f"{sum(a.get('tipo') == 'img.zst' for a in (_leer_json(os.path.join(rs, 'releases', 'artifacts.json')) or {}).get('artefactos', []))} "
                        f"imágenes de laboratorio para PC x86_64, ninguna para televisor."},
            {"id": "canales", "etiqueta": "Canales autorizados y operativos", "valor": listas["canales_publicados"],
             "detalle": "Se publican solo con disponibilidad verificada y autorización documentada."},
            {"id": "actualizacion", "etiqueta": "Última actualización", "valor": fecha_es(hoy),
             "detalle": f"Datos de compatibilidad generados el {fecha_es(compat.get('generated') or hoy)}."},
            {"id": "estado", "etiqueta": "Estado general", "valor": "En desarrollo",
             "detalle": "Investigación y prototipos. Ningún componente se ha probado en un televisor."},
        ],
    }
    ind["grupos"] = indicadores_por_grupo(rs, compat, modelos, rels, listas, compiladas, emuladas)
    ind["metodologia"] = ("Cada cifra se cuenta a partir de un archivo del repositorio o de una prueba ejecutada al "
                          "publicar. No hay porcentajes globales: no existe una metodologia verificable para ellos.")
    with open(os.path.join(out, "data", "indicators.json"), "w", encoding="utf-8") as f:
        json.dump(ind, f, ensure_ascii=False, indent=1)

    # updates.json
    vos = versiones_os(rs)
    os_vig = next((v for v in vos if v["vigente"] and v["canal"] == "alpha"), None)
    updates = {
        "schema_version": 1,
        "product": "USBTV OS",
        "generated": ahora.isoformat(),
        "status": "en_desarrollo",
        "message": ((f"Versión vigente de USBTV OS: {os_vig.get('nombre_publico')} ({os_vig['release']}), solo laboratorio: "
                     "arranca en un PC x86_64 emulado y no en televisores. " if os_vig else
                     "USBTV OS todavía no tiene una versión publicada. ")
                    + "Ninguna versión se ha probado en un televisor. 'usbtv_os' lista las imágenes de USBTV OS; "
                    "'releases' lista los paquetes de investigación (nombre anterior: ReSmart USB)."),
        "latest": {"stable": None, "experimental": rels[0]["version"],
                   "usbtv_os_alpha": os_vig["release"] if os_vig else None},
        "usbtv_os": {
            "latest": {c: next((v["release"] for v in vos if v["vigente"] and v["canal"] == c), None)
                       for c in ("alpha", "beta", "stable")},
            "releases": [{
                "version": v.get("version") or v.get("release"),
                "release": v.get("release"),
                "name": v.get("nombre_publico") or f"USBTV OS {v.get('release')}",
                "channel": v["canal"],
                "release_date": (v.get("fecha") or "")[:10],
                "url": v.get("url_descarga"),
                "sha256_url": v.get("url_sha256"),
                "sha256": v.get("sha256_comprimida"),
                "size_bytes": v.get("bytes"),
                "architectures": v.get("arquitecturas"),
                "validation": v.get("validacion"),
                "tv_tested": False,
                "tv_verified": v.get("televisores_verificados", 0),
                "publication_status": (v.get("estado_publicacion") if v["vigente"] else "reemplazada"),
                "notes_url": v.get("url_notas"),
                "limitations": v.get("limitaciones") or ([v["nota"]] if v.get("nota") else []),
            } for v in vos],
        },
        "releases": [{
            "version": r["version"],
            "name": "ReSmart USB (paquete de investigación de USBTV)",
            "release_date": r["fecha"],
            "url": f"{BASE}/downloads/{r['archivo']}",
            "path": f"/downloads/{r['archivo']}",
            "sha256": r["sha256"],
            "size_bytes": r["bytes"],
            "architectures": r["arquitecturas"] + ["web (app para Samsung Tizen y LG webOS, sin firmar)"]
            if _vkey(r["version"]) >= (0, 2, 0) else r["arquitecturas"],
            "architectures_note": "Arquitecturas para las que se compiló el binario de prueba resmart-hello. "
                                  "Ninguna se ha probado en un televisor.",
            "min_compatible_version": None,
            "min_compatible_note": "No aplica: no existe una instalación en televisores que actualizar.",
            "changelog": r["cambios"],
            "publication_status": "experimental" if i == 0 else "reemplazada",
            "tv_tested": False,
        } for i, r in enumerate(rels)],
        "integrity": {
            "hash_algorithm": "sha256",
            "how_to_verify": "Descargar el archivo, calcular su SHA-256 y compararlo con 'sha256'. Si no coincide, descartarlo.",
            "signature": {"algorithm": "ed25519", "status": "sin_firmar", "signature_file": "/updates.json.sig",
                          "public_key_file": "/keys/updates.pub",
                          "note": "Soporte preparado (tools/sign_updates.py). Falta que el responsable genere y custodie la clave."},
        },
    }
    with open(os.path.join(out, "updates.json"), "w", encoding="utf-8") as f:
        json.dump(updates, f, ensure_ascii=False, indent=1)

    # paginas
    ultima = rels[0]
    def huella(rel: str) -> str:  # cambia la URL del recurso cuando cambia su contenido (cache de 1 dia en /assets/*)
        with open(os.path.join(HERE, "src", "static", rel), "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()[:12]
    ctx_base = {
        "v_css": huella("assets/css/style.css"), "v_js": huella("assets/js/main.js"),
        "build_fecha": fecha_es(hoy), "build_iso": hoy, "dominio": DOMAIN, "base": BASE,
        "ultima_version": ultima["version"], "ultima_fecha": fecha_es(ultima["fecha"]),
        "ultima_archivo": ultima["archivo"], "ultima_sha256": ultima["sha256"],
        "ultima_tam": tam(ultima["bytes"]), "ultima_bytes": f"{ultima['bytes']:,}".replace(",", "."),
        "ultima_titulo": E(ultima["titulo"]),
        **{k: E(str(v)) for k, v in vars_instalador.items()},
        **{k: E(str(v)) for k, v in vars_os.items()},
        "arqs_compiladas": ", ".join(compiladas), "arqs_emuladas": ", ".join(emuladas),
        "n_compiladas": len(compiladas), "n_emuladas": len(emuladas),
        "indicadores": bloque_indicadores(ind),
        "panel_actividad": bloque_actividad(serie_commits(os.path.dirname(HERE)), ahora),
        "panel_par": bloque_par(ind),
        "indicadores_grupos": bloque_grupos(ind["grupos"]),
        "tabla_mecanismos": bloque_mecanismos(compat, modelos),
        "firma_listas": ('<a href="listas/index.json.sig">index.json.sig</a>' if os.path.exists(os.path.join(out, "listas", "index.json.sig"))
                         else "index.json.sig (esta compilación no tenía la clave: sin firma)"),
        "tabla_imagenes": bloque_imagenes(rs),
        "lista_docs": bloque_docs(rs),
        "piloto_motivo": E(next((m["motivo"] for m in modelos if m["id"] == "samsung-un28f4000-piloto"), "sin dato")),
        "piloto_estado": E(next((m["estado_motor"] for m in modelos if m["id"] == "samsung-un28f4000-piloto"), "sin dato")),
        "listas_generado": E(fecha_es(listas.get("generado", hoy)[:10]) if isinstance(listas.get("generado"), str) else fecha_es(hoy)),
        "auditoria_binario": bloque_auditoria(auditar_binario(rs)),
        "fuente_qemu": {"despliegue": "Compilado y probado en QEMU en este mismo despliegue.",
                        "historico": "Resultado tomado del último registro guardado: el despliegue no compiló los binarios.",
                        "ninguna": "No hay resultados de QEMU."}[auditar_binario(rs)["fuente_qemu"]],
        "zig": E(auditar_binario(rs)["zig"] or "sin dato"),
        "historial": bloque_historial(rels),
        "historial_os": bloque_versiones_os(vos),
        "os_vigente_texto": (E(f"{os_vig.get('nombre_publico')} ({os_vig['release']})") + " del " + fecha_es(os_vig["fecha"])
                             if os_vig else "ninguna"),
        "n_modelos": len(modelos), "n_verificados": verificados,
        "modelos_html": "".join(tarjeta_modelo(m, cats) for m in modelos),
        "opciones_fabricante": "".join(f'<option value="{E(x)}">{E(x)}</option>' for x in fabricantes),
        "opciones_categoria": "".join(f'<option value="{c["id"]}">{E(c["nombre"])} ({resumen[c["id"]]})</option>'
                                      for c in CATEGORIAS),
        "tabla_categorias": "".join(f'<tr><td><span class="tag tag-{c["clase"]}">{E(c["nombre"])}</span></td>'
                                    f'<td>{E(c["regla"])}</td><td class="num">{resumen[c["id"]]}</td></tr>'
                                    for c in CATEGORIAS),
        "n_arqs_registradas": len(arqs),
        "lista_listas": "".join(f'<tr><td><a href="listas/{E(l["archivo"])}">{E(l["archivo"])}</a></td>'
                                f'<td>{E(l["titulo"])}</td><td class="num">{l["canales"]}</td></tr>'
                                for l in listas["listas"]),
        "canales_publicados": listas["canales_publicados"],
        **catalogo.ctx(rs),
    }
    urls = []
    for nombre, ruta, titulo, desc, prio in PAGINAS:
        with open(os.path.join(HERE, "src", "pages", nombre + ".html"), encoding="utf-8") as f:
            tpl = f.read()
        ctx = dict(ctx_base, titulo=E(titulo), descripcion=E(desc), nav=nav_html(nombre),
                   canonical=f"{APP_BASE}{ruta}" if ruta else f"{APP_BASE}/", pagina=nombre,
                   robots="noindex" if ruta is None else "index,follow",
                   base_tag='<base href="/">' if ruta is None else "")
        html_out = render(tpl, ctx, nombre)
        # el inicio de la plataforma se sirve en app.usbtv.win/ (functions/index.js) desde /plataforma
        archivo = "plataforma" if nombre == "index" else nombre
        with open(os.path.join(out, archivo + ".html"), "w", encoding="utf-8") as f:
            f.write(html_out)
        if ruta:
            urls.append((f"{APP_BASE}{ruta}", prio))

    # portal comercial: index.html, creditos.html, seguridad.html (usbtv.win)
    import portal_build
    portal = portal_build.construir(rs, out, compat_out, listas["canales_publicados"], hoy, features, canales)
    with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, p in zip(portal["urls"], ("1.0", "0.3", "0.3")):
            f.write(f"  <url><loc>{u}</loc><lastmod>{hoy}</lastmod><priority>{p}</priority></url>\n")
        f.write("</urlset>\n")

    with open(os.path.join(out, "sitemap-app.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, p in urls:
            f.write(f"  <url><loc>{u}</loc><lastmod>{hoy}</lastmod><priority>{p}</priority></url>\n")
        f.write("</urlset>\n")

    os.makedirs(os.path.join(out, "keys"), exist_ok=True)
    shutil.copy2(os.path.join(rs, "core", "keys", "usbtv-prod-ed25519.pub.b64"), os.path.join(out, "keys", "usbtv-prod-ed25519.pub.b64"))
    for doc in ("README.md", "DEPLOY.md"):
        shutil.copy2(os.path.join(HERE, "docs", "site", doc), os.path.join(out, doc))

    return {"releases": [(r["version"], r["sha256"], r["bytes"]) for r in rels], "modelos": len(modelos),
            "resumen": resumen, "canales": listas["canales_publicados"], "portal": portal}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--resmart", default=os.path.join(HERE, "..", "ReSmartUSB"))
    ap.add_argument("--out", default=os.path.join(HERE, "usbtv"))
    ap.add_argument("--informe-guardian")
    ap.add_argument("--features", help="FEATURES.json (por defecto <resmart>/product/FEATURES.json)")
    ap.add_argument("--canales", help="channels.json (por defecto <resmart>/releases/channels.json)")
    a = ap.parse_args(argv)
    info = construir(os.path.abspath(a.resmart), os.path.abspath(a.out), a.informe_guardian, a.features, a.canales)
    print(json.dumps(info, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
