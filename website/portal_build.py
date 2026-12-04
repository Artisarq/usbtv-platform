"""Portal comercial de usbtv.win: genera index.html, creditos.html y seguridad.html desde datos reales.

Fuentes (nada se escribe a mano en los estados ni en las cifras):
  <raiz>/product/FEATURES.json   -> funcionalidades y su estado (fuente unica, la mantiene USBTV OS)
  <raiz>/releases/channels.json  -> version vigente del canal alpha (base Android, fecha, arquitecturas, validacion)
  data/compatibility.json        -> fabricantes y registros (lo calcula build.py)
La plataforma funcional (app.usbtv.win) muestra el detalle tecnico de las mismas fuentes.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = "https://app.usbtv.win"
PORTAL = "https://usbtv.win"
E = html.escape

# orden en que Manuel pidio presentar los fabricantes; el resto va despues, alfabetico
ORDEN_MARCAS = ["Samsung", "LG", "Sony", "Philips", "Panasonic", "Toshiba", "Sharp", "TCL", "Hisense"]
NO_MARCA = {"Generico", "Genérico", "Varios", "USBTV", "Laboratorio"}

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]


def fecha_es(iso: str | None) -> str:
    if not iso:
        return "sin dato"
    d = dt.date.fromisoformat(str(iso)[:10])
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def leer_json(ruta: str, que: str) -> dict:
    if not os.path.exists(ruta):
        sys.exit(f"portal: falta {que} en {ruta}. El portal no se construye sin datos reales.")
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _inc(tpl: str) -> str:
    def inc(m):
        with open(os.path.join(HERE, "portal", "partials", m.group(1) + ".html"), encoding="utf-8") as f:
            return f.read()
    return re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", inc, tpl)


def _rep(tpl: str, ctx: dict, src: str) -> str:
    def rep(m):
        k = m.group(1)
        if k not in ctx:
            sys.exit(f"portal/{src}: variable sin valor {{{{{k}}}}}")
        return str(ctx[k])
    return re.sub(r"\{\{\s*([\w.]+)\s*\}\}", rep, tpl)


def _en_version(fv: str | None, vigente: str | None) -> bool:
    """La funcionalidad ya esta en la version publicada si su version es anterior a la vigente o igual a ella.
    Una version posterior (p. ej. 0.4.1-alpha.2 o 1.0.0-alpha.1 frente a la 0.4.1 publicada) todavia no lo esta."""
    if not fv or not vigente:
        return True
    base = lambda v: tuple(int(x) for x in re.findall(r"\d+", v.split("-")[0])[:3])
    return fv == vigente or base(fv) < base(vigente)


def items_portal(feat: dict, vigente: str | None = None) -> list[dict]:
    """Los 15 grupos del portal con su estado y resumen DERIVADOS del catalogo (nada a mano).

    Estado del grupo = el de la funcionalidad principal (misma id que el grupo); si no existe, el menos avanzado
    de sus funcionalidades (orden de 'estados'). Resumen = 'beneficio' (o 'descripcion') de la principal.
    Se informa ademas cuantas de sus funcionalidades estan en cada estado."""
    estados = feat.get("estados") or {}
    orden = list(estados)
    # lo que llega en una version posterior a la publicada se muestra "En desarrollo" (si el catalogo tiene ese estado)
    tardio = "desarrollo" if "desarrollo" in estados else None
    implementado = {"verificada", "emulacion", "sin_validar"}
    por_id = {f["id"]: (f if (_en_version(f.get("version"), vigente) or not tardio or f.get("estado") not in implementado)
                        else {**f, "estado": tardio})
              for f in feat.get("funcionalidades") or []}
    out = []
    for p in feat.get("portal") or []:
        subs = [por_id[i] for i in p.get("funcionalidades") or [] if i in por_id]
        faltan = [i for i in p.get("funcionalidades") or [] if i not in por_id]
        if faltan:
            sys.exit(f"portal: '{p['id']}' nombra funcionalidades que no estan en el catalogo: {faltan}")
        principal = por_id.get(p["id"])
        est = p.get("estado") or (principal or {}).get("estado") or \
            (max((f["estado"] for f in subs), key=lambda e: orden.index(e) if e in orden else len(orden)) if subs else None)
        if est not in estados:
            sys.exit(f"portal: estado '{est}' de '{p['id']}' no esta en 'estados' de FEATURES.json")
        fuente = principal or (subs[0] if subs else {})
        resumen = p.get("resumen") or fuente.get("beneficio") or fuente.get("descripcion") or ""
        detalle: dict[str, int] = {}
        for f in subs:
            detalle[f["estado"]] = detalle.get(f["estado"], 0) + 1
        out.append({"id": p["id"], "nombre": p["nombre"], "estado": est, "resumen": resumen,
                    "detalle": [(estados.get(k, k), n) for k, n in sorted(detalle.items(), key=lambda kv: orden.index(kv[0]) if kv[0] in orden else 99)]})
    return out


def bloque_funciones(feat: dict, vigente: str | None = None) -> tuple[str, str, int, dict]:
    estados = feat.get("estados") or {}
    portal = items_portal(feat, vigente)
    if not portal:
        sys.exit("portal: FEATURES.json no tiene la lista 'portal'")
    cuenta: dict[str, int] = {}
    items = []
    for p in portal:
        est = p["estado"]
        if est not in estados:
            sys.exit(f"portal: estado '{est}' de '{p['id']}' no esta en 'estados' de FEATURES.json")
        cuenta[est] = cuenta.get(est, 0) + 1
        items.append(
            f'<li class="funcion" data-estado="{E(est)}" id="f-{E(p["id"])}"><h3>{E(p["nombre"])}</h3>'
            f'<span class="estado estado-{E(est)}">{E(estados[est])}</span>'
            f'<p>{E(p.get("resumen") or "")}</p>'
            + (f'<p class="funcion-detalle">{(lambda t: f"{t} función" if t == 1 else f"{t} funciones")(sum(n for _, n in p["detalle"]))} en el catálogo: '
               + E("; ".join(f"{n} {t.lower()}" for t, n in p["detalle"])) + '</p>' if p["detalle"] else "")
            + '</li>')
    # filtros solo para los estados que aparecen, en el orden de 'estados'
    filtros = "".join(
        f'<button type="button" class="filtro" aria-pressed="false" data-filtro="{E(k)}">'
        f'<span class="estado estado-{E(k)}">{E(v)}</span> <span class="cuenta">{cuenta[k]}</span></button>'
        for k, v in estados.items() if cuenta.get(k))
    return "\n      ".join(items), filtros, len(portal), cuenta


def bloque_marcas(compat: dict) -> tuple[str, int, int]:
    por: dict[str, list] = {}
    for m in compat["modelos"]:
        por.setdefault(m["fabricante"], []).append(m)
    def generica(f: str) -> bool:
        return f in NO_MARCA or f.split(" ")[0] in ("Generico", "Genérico")
    nombradas = [f for f in por if not generica(f)]
    orden = [f for f in ORDEN_MARCAS if f in por] + sorted(f for f in nombradas if f not in ORDEN_MARCAS)
    out = []
    for f in orden:
        regs = por[f]
        ver = sum(r["categoria"] == "compatible_verificado" for r in regs)
        out.append(f'<li><span class="marca-nombre">{E(f)}</span><span class="marca-dato">{len(regs)} '
                   f'{"registro" if len(regs) == 1 else "registros"}, {ver} '
                   f'{"verificado" if ver == 1 else "verificados"}</span></li>')
    otros = sum(len(v) for k, v in por.items() if generica(k))
    if otros:
        out.append(f'<li><span class="marca-nombre">Otros fabricantes</span><span class="marca-dato">{otros} '
                   f'{"registro" if otros == 1 else "registros"} genéricos o de laboratorio</span></li>')
    total = len(compat["modelos"])
    verificados = compat["resumen"].get("compatible_verificado", 0)
    return "\n      ".join(out), total, verificados


VALIDACION = {"emulacion": "Laboratorio: emulación (QEMU)", "emulada": "Laboratorio: emulación (QEMU)", "simulada": "Simulada", "hardware_equivalente":
              "Hardware equivalente", "tv_real": "Televisor real"}


def canal_vigente(raiz: str, chan: dict | None, n_verificados: int) -> dict:
    """Version vigente del canal alpha.

    1) releases/channels.json (formato de scripts/release_os.py: lista 'canales' con 'vigente'; tambien el formato
       de diccionario de la muestra de pruebas).
    2) Si no hay version vigente en un canal: la imagen PUBLICADA que descarga USBTV Installer (manifiesto firmado
       usb-creator/preparar.json) con su registro en releases/artifacts.json. Ambos son datos del repositorio."""
    cs = (chan or {}).get("canales")
    if isinstance(cs, dict) and cs.get("alpha"):
        return cs["alpha"]
    if isinstance(cs, list):
        for c in cs:
            if c.get("id") == "alpha" and c.get("vigente"):
                return {"canal": "alpha", **c["vigente"]}
    man = leer_json(os.path.join(raiz, "usb-creator", "preparar.json"), "usb-creator/preparar.json")
    img = man.get("imagen") or {}
    arte = leer_json(os.path.join(raiz, "releases", "artifacts.json"), "releases/artifacts.json").get("artefactos", [])
    reg = next((a for a in arte if a.get("sha256") == img.get("sha256_comprimida")), None)
    if not reg:
        sys.exit("portal: la imagen de usb-creator/preparar.json no esta registrada en releases/artifacts.json")
    return {"canal": "alpha", "version": man["version"], "release": man["version"],
            "fecha": (reg.get("creado") or "")[:10], "base_android": "Android AOSP" if "AOSP" in (reg.get("licencia") or "") else None,
            "arquitecturas": [reg["arquitectura"]] if reg.get("arquitectura") else [],
            "plataformas_validadas": [reg["plataforma"]] if reg.get("plataforma") else [],
            "validacion": reg.get("validacion"), "televisores_verificados": n_verificados,
            "bytes": img.get("bytes_comprimida"), "sha256_comprimida": img.get("sha256_comprimida"),
            "url_descarga": img.get("url"), "estado_publicacion": "publicada"}


def bloque_version(canal: dict, feat: dict, artefactos: dict | None) -> tuple[str, str, dict]:
    if not canal:
        sys.exit("portal: no hay version vigente del canal 'alpha'")
    v = canal.get("release") or canal.get("version")
    pub = canal.get("estado_publicacion")
    tvs = canal.get("televisores_verificados")
    arqs = canal.get("arquitecturas") or []
    plat = canal.get("plataformas_validadas") or []
    val = VALIDACION.get(canal.get("validacion"), canal.get("validacion") or "sin dato")
    nombre = canal.get("nombre_publico") or feat.get("nombre_publico")
    n_func = len(feat.get("portal") or [])
    estados = feat.get("estados") or {}
    cuenta: dict[str, int] = {}
    for p in items_portal(feat, v):
        cuenta[p["estado"]] = cuenta.get(p["estado"], 0) + 1
    resumen_func = ", ".join(f"{n} {estados.get(k, k).lower()}" for k, n in cuenta.items())
    if pub == "publicada":
        disp = f'Descarga en <a href="{APP}/descargas">app.usbtv.win/descargas</a>, con SHA-256 y firma.'
    else:
        disp = "Pendiente de publicación. La imagen está construida y validada en laboratorio; el enlace de descarga se activa cuando se publique."
    filas = [
        ("Versión", (f"{E(nombre)} · versión técnica {E(str(v))}" if nombre else f"USBTV OS {E(str(v))}")
         + f" (canal {E(canal.get('canal', 'alpha'))})"),
        ("Base Android", E(str(canal.get("base_android") or "sin dato"))),
        ("Fecha", E(fecha_es(canal.get("fecha")))),
        ("Estado", "Versión experimental de laboratorio" if canal.get("canal", "alpha") == "alpha" else E(str(canal.get("canal")))),
        ("Funcionalidades", f'{n_func} en el catálogo: {E(resumen_func)}. <a href="#funcionalidades">Ver detalle</a>.'),
        ("Arquitecturas", E(", ".join(arqs) or "sin dato")),
        ("Nivel de validación", f"{E(val)}" + (f" en {E(', '.join(plat))}" if plat else "") +
         f". Televisores verificados: {E(str(tvs if tvs is not None else 'sin dato'))}."),
        ("Disponibilidad", disp),
    ] + ([("Limitaciones conocidas", "<ul>" + "".join(f"<li>{E(x)}</li>" for x in canal["limitaciones"]) + "</ul>")]
         if canal.get("limitaciones") else [])
    ficha = "\n      ".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in filas)
    intro = (f"{E(nombre) if nombre else 'USBTV OS ' + E(str(v))} es la versión vigente. Arranca y funciona en un laboratorio de emulación; "
             f"todavía no se ha probado en un televisor físico.")
    return ficha, intro, {"version": v, "nombre": nombre, "publicada": pub == "publicada", "base_android": canal.get("base_android"),
                          "licencia": (canal.get("licencia") or (artefactos or {}).get("licencia"))}


def faq(datos: dict) -> list[tuple[str, str]]:
    v = E(str(datos["version"]))
    return [
        ("¿Qué es USBTV?",
         f"<p>Un proyecto de software libre que desarrolla USBTV OS, un sistema basado en Android "
         f"({E(str(datos['base_android'] or 'AOSP'))}) pensado para arrancar desde un pendrive conectado al televisor y "
         f"darle funciones de Smart TV. La versión {v} funciona en un laboratorio de emulación. El paso que falta es "
         f"que arranque en el procesador de un televisor real.</p>"),
        ("¿Necesito comprar otro televisor?",
         "<p>No. La idea es justamente seguir usando el que tienes. Como hoy ningún televisor está verificado, no "
         "compres nada pensando en USBTV.</p>"),
        ("¿Necesito un TV Box?",
         "<p>No. USBTV no usa TV Box, Chromecast, Raspberry Pi ni un equipo conectado por HDMI: busca que el propio "
         "procesador del televisor ejecute el sistema desde el pendrive.</p>"),
        ("¿Qué tipo de pendrive necesito?",
         f"<p>Un pendrive USB convencional. USBTV Installer indica el tamaño mínimo para la imagen vigente y "
         f"rechaza los que no alcanzan. Detalle en <a href=\"{APP}/guia\">la guía</a>.</p>"),
        ("¿Funciona con USB 1.0?",
         "<p>No lo sabemos: no se ha probado. Un puerto USB 1.x transfiere como máximo 12 Mbit/s, así que cargar un "
         "sistema de cientos de megabytes sería lento. Cuando haya pruebas en televisores, el resultado se publicará "
         "en la matriz de compatibilidad.</p>"),
        ("¿Es compatible con cualquier televisor?",
         f"<p>No. Hoy hay {datos['n_verificados']} televisores verificados. Tener un puerto USB no basta: el televisor "
         "tiene que permitir arrancar o ejecutar software desde él, y eso depende de cada fabricante y familia. "
         f"En televisores LCD no smart todavía no se ha encontrado una vía autorizada; es la principal línea de "
         f"investigación. Revisa tu modelo en <a href=\"{APP}/compatibilidad\">la matriz de compatibilidad</a>.</p>"),
        ("¿Necesito conexión a Internet?",
         "<p>Para la televisión por Internet, las listas de canales y las actualizaciones, sí. Ten en cuenta que muchos "
         "televisores no smart no tienen Wi-Fi ni puerto de red.</p>"),
        ("¿Puedo utilizar aplicaciones Android?",
         "<p>Es un objetivo de USBTV OS. Su estado real está en <a href=\"/#funcionalidades\">Funcionalidades</a>: "
         "ninguna aplicación se ha probado todavía en un televisor.</p>"),
        ("¿Puedo ver televisión por Internet?",
         f"<p>USBTV OS incluye un reproductor que usa las listas de usbtv.win. Esas listas solo publican canales con "
         f"disponibilidad verificada y autorización documentada; hoy tienen {datos['canales']} "
         f"{'canal' if datos['canales'] == 1 else 'canales'}. USBTV no distribuye canales sin autorización.</p>"),
        ("¿Se modifica el firmware original?",
         "<p>No. Es una regla del proyecto: no se graba el firmware del televisor ni se altera su arranque. USBTV OS "
         "vive en el pendrive.</p>"),
        ("¿Cómo recupero mi televisor?",
         f"<p>Como USBTV no escribe en la memoria del televisor, basta con apagarlo, retirar el pendrive y volver a "
         f"encenderlo. Esto se deduce del diseño y todavía no se ha comprobado en un televisor real. Procedimiento "
         f"completo en <a href=\"{APP}/guia#recuperar\">la guía de recuperación</a>.</p>"),
        ("¿Es gratuito?",
         "<p>Sí. Es software libre, sin pagos, suscripciones, cuentas ni publicidad.</p>"),
        ("¿Cómo puedo participar en las pruebas?",
         "<p>Todavía no hay un programa de pruebas abierto. Mientras tanto puedes seguir el desarrollo y comentar en "
         "<a href=\"https://github.com/Artisarq/usbtv-platform/issues\">GitHub</a>. Cuando existan pruebas en "
         "televisores, se anunciarán en esta página.</p>"),
    ]


def construir(raiz: str, out: str, compat: dict, canales_publicados: int, hoy: str,
              features: str | None = None, canales: str | None = None) -> dict:
    feat = leer_json(features or os.path.join(raiz, "product", "FEATURES.json"), "FEATURES.json")
    ruta_chan = canales or os.path.join(raiz, "releases", "channels.json")
    chan = leer_json(ruta_chan, "channels.json") if os.path.exists(ruta_chan) else None
    marcas, n_reg, n_ver = bloque_marcas(compat)
    canal = canal_vigente(raiz, chan, n_ver)
    funciones, filtros, n_func, cuenta = bloque_funciones(feat, canal.get("release") or canal.get("version"))
    ficha, intro, datos = bloque_version(canal, feat, None)
    datos.update(n_verificados=n_ver, canales=canales_publicados)
    preguntas = faq(datos)
    faq_html = "\n      ".join(f"<details><summary>{q}</summary><div>{a}</div></details>" for q, a in preguntas)
    descripcion = ("USBTV desarrolla un sistema Android para convertir televisores LCD y LED antiguos en Smart TV con "
                   "un pendrive USB, sin TV Box. Versión experimental en laboratorio: todavía sin televisores verificados.")
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": "USBTV", "url": PORTAL + "/", "inLanguage": "es", "description": descripcion},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
            for q, a in preguntas]},
    ]}, ensure_ascii=False).replace("</", "<\\/")

    def huella(rel: str) -> str:
        with open(os.path.join(HERE, "src", "static", rel), "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()[:12]

    comp = leer_json(os.path.join(HERE, "data_src", "competencia.json"), "data_src/competencia.json")
    comp_cols = "".join(f'<th scope="col">{E(c)}</th>' for c in comp["columnas"])
    comp_filas = "\n          ".join(
        f'<tr{" class=\"fila-objetivo\"" if f.get("objetivo") else ""}><th scope="row">{E(f["proyecto"])}</th>'
        + "".join(f"<td>{E(v)}</td>" for v in f["valores"]) + "</tr>" for f in comp["filas"])
    comp_nota = (f"Comparación preparada el {fecha_es(comp['fecha'])} a partir de los sitios oficiales de cada proyecto. "
                 "La fila de USBTV es el objetivo del proyecto, no un resultado verificado. No identificamos otro "
                 "proyecto con las cuatro características, pero eso no demuestra que USBTV funcione en todos los televisores.")
    fecha_cat = feat.get("generado") or hoy
    ctx = {
        "app": APP, "v_pcss": huella("assets/portal/portal.css"), "v_pjs": huella("assets/portal/portal.js"),
        "build_fecha": fecha_es(hoy), "p_descripcion": E(descripcion), "p_jsonld": jsonld,
        "p_aviso_hero": (f"{E(datos['nombre']) if datos.get('nombre') else 'USBTV OS ' + E(str(datos['version']))} funciona hoy en laboratorio (emulación). "
                         f"Televisores verificados: {n_ver}."),
        "p_nota_recorrido": ("Así será el recorrido en un televisor compatible. Hoy los pasos 1 a 3 ya existen en la "
                             "plataforma de instalación; el arranque en un televisor real todavía no se ha logrado."),
        "p_version": E(str(datos["version"])), "p_catalogo_fecha": E(fecha_es(fecha_cat)),
        "p_n_funciones": n_func, "p_filtros": filtros, "p_funciones": funciones,
        "p_n_registros": n_reg, "p_n_verificados": n_ver, "p_marcas": marcas,
        "p_version_intro": intro, "p_version_ficha": ficha, "p_faq": faq_html,
        "p_catalogo_nota": (" Catálogo provisional: lo que llega en una versión posterior a la publicada figura En desarrollo hasta que esa versión se publique." if feat.get("borrador") else ""),
        "p_comp_columnas": comp_cols, "p_comp_filas": comp_filas, "p_comp_nota": E(comp_nota),
        "p_licencia_os": E(datos.get("licencia") or "Apache-2.0 (AOSP) y GPL-2.0 (Linux), más los componentes de USBTV"),
    }
    paginas = [("index", "index.html", "/"), ("creditos", "creditos.html", "/creditos"),
               ("seguridad", "seguridad.html", "/seguridad")]
    urls = []
    for nombre, archivo, ruta in paginas:
        with open(os.path.join(HERE, "portal", nombre + ".html"), encoding="utf-8") as f:
            tpl = f.read()
        with open(os.path.join(out, archivo), "w", encoding="utf-8") as f:
            f.write(_rep(_inc(tpl), ctx, nombre))
        urls.append(PORTAL + ruta)
    return {"urls": urls, "funciones": n_func, "estados": cuenta, "version": datos["version"],
            "publicada": datos["publicada"], "registros": n_reg, "verificados": n_ver}
