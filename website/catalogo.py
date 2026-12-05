"""Bloques HTML del sitio generados desde product/FEATURES.json, releases/channels.json y los resultados de pruebas.
Una sola fuente: el sitio no guarda copias del catalogo."""
import html
import json
import os
import sys

E = lambda s: html.escape(str(s), quote=True)
REPO = "https://github.com/Artisarq/usbtv-platform/blob/main/"
TAG = {"verificada": "tag-ok", "emulacion": "tag-inv", "sin_validar": "tag-part", "desarrollo": "tag-none",
       "hardware": "tag-none", "no_disponible": "tag-no"}


def _json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def cargar(rs):
    feats = _json(os.path.join(rs, "product", "FEATURES.json"))
    if feats is None:
        sys.exit("Falta product/FEATURES.json: el catalogo funcional es obligatorio para publicar el sitio")
    chans = _json(os.path.join(rs, "releases", "channels.json")) or {"canales": []}
    res = _json(os.path.join(rs, "tests", "results", "usbtv-os", feats["version_actual"], "resultados.json"))
    return feats, chans, res


def _tag(estado, feats):
    return f'<span class="tag {TAG.get(estado, "tag-none")}">{E(feats["estados"].get(estado, estado))}</span>'


def _evid(f):
    out = []
    for e in f.get("evidencia", []):
        ruta = e["ruta"]
        etiqueta = e.get("prueba", "evidencia")
        out.append(f'<a href="{REPO}{E(ruta)}">{E(etiqueta)}</a>')
    return ", ".join(out) or "sin evidencia"


def bloque_funcionalidades(rs):
    feats, _, _ = cargar(rs)
    partes = []
    for m in feats["modulos"]:
        fs = [f for f in feats["funcionalidades"] if f["modulo"] == m["id"]]
        if not fs:
            continue
        filas = []
        for f in fs:
            deps = "; ".join(f["dependencias"]) or "ninguna"
            plat = "; ".join(f["plataforma_validada"]) or "ninguna"
            nota = f'<br><span class="small muted">{E(f["nota"])}</span>' if f.get("nota") else ""
            filas.append(
                f'<tr id="f-{E(f["id"])}"><th scope="row">{E(f["nombre"])}</th>'
                f'<td>{E(f["descripcion"])}{nota}</td><td>{E(f["beneficio"])}</td>'
                f'<td class="num">{E(f["version"])}</td><td>{_tag(f["estado"], feats)}</td>'
                f'<td class="small">{E(deps)}</td><td class="small">{E(plat)}</td><td class="small">{_evid(f)}</td></tr>')
        partes.append(
            f'<section class="section" id="m-{E(m["id"])}" aria-labelledby="h-{E(m["id"])}"><div class="wrap">'
            f'<h2 id="h-{E(m["id"])}">{E(m["nombre"])}</h2><div class="table-wrap"><table>'
            '<thead><tr><th scope="col">Funcionalidad</th><th scope="col">Descripción</th><th scope="col">Beneficio</th>'
            '<th scope="col">Versión</th><th scope="col">Estado</th><th scope="col">Dependencias</th>'
            '<th scope="col">Plataforma validada</th><th scope="col">Evidencia</th></tr></thead>'
            f'<tbody>{"".join(filas)}</tbody></table></div></div></section>')
    return "".join(partes)


def leyenda_estados(rs):
    feats, _, _ = cargar(rs)
    n = {e: sum(f["estado"] == e for f in feats["funcionalidades"]) for e in feats["estados"]}
    return "".join(f'<li>{_tag(e, feats)} <span class="num">{n[e]}</span></li>' for e in feats["estados"])


def _fila(dt_, valor, detalle, cero=False):
    cls = "valor cero" if cero else "valor"
    return f'<div class="fila"><dt>{E(dt_)}</dt><dd class="{cls}">{E(valor)}</dd><dd class="detalle">{E(detalle)}</dd></div>'


def panel(rs):
    sys.path.insert(0, os.path.join(rs, "product"))
    import features as F
    feats, chans, res = cargar(rs)
    resid = {r["id"]: r for r in (res or {}).get("pruebas", [])}
    return F.panel(feats, resid if res else None), feats, chans, res


def bloque_panel(rs):
    p, feats, chans, res = panel(rs)
    s, h = p["software"], p["hardware_real"]
    alpha = next((c for c in chans.get("canales", []) if c["id"] == "alpha"), {})
    v = alpha.get("vigente") or {}
    pr = s["pruebas_funcionales"]
    soft = "".join([
        _fila("Versión actual", v.get("release", feats["version_actual"]), "canal Alpha"),
        _fila("Última compilación", v.get("compilacion", "sin dato"), (v.get("fecha") or "")[:10]),
        _fila("Funcionalidades definidas", s["funcionalidades_definidas"], "en product/FEATURES.json"),
        _fila("Implementadas", s["implementadas"], "probadas en emulación + implementadas sin validar"),
        _fila("Probadas en emulación", s["probadas_en_emulacion"], f'{s["pct_probadas_en_emulacion"]} % de las definidas'),
        _fila("Implementadas sin validar", s["implementadas_sin_validar"], "código presente, falta prueba"),
        _fila("En desarrollo", s["en_desarrollo"], "todavía no implementadas"),
        _fila("Requisitos mínimos del mandato", f'{s["requisitos_minimos_0_4_1"]["con_prueba_ok"]} de 18', "con prueba OK en emulación"),
        _fila("Pruebas ejecutadas", pr["ejecutadas"], (res or {}).get("plataforma", "sin resultados")),
        _fila("Pruebas satisfactorias", pr["ok"], f'no disponible: {pr["no_disponible"]}'),
        _fila("Pruebas fallidas", pr["fallidas"], "una prueba crítica fallida impide aprobar la versión", cero=pr["fallidas"] > 0),
        _fila("Imágenes generadas", len(v.get("artefactos_imagen", [])) or 1, "usbtv-os " + v.get("release", "")),
        _fila("Arquitecturas compiladas", ", ".join(v.get("arquitecturas", [])) or "ninguna", "imagen USBTV OS"),
        _fila("Arquitecturas emuladas", ", ".join(v.get("arquitecturas", [])) or "ninguna", "QEMU q35"),
        _fila("Descargas disponibles", 1 if v.get("estado_publicacion") == "publicada" else 0,
              "GitHub Releases" if v.get("estado_publicacion") == "publicada" else "pendiente de publicar", cero=v.get("estado_publicacion") != "publicada"),
        _fila("Errores críticos abiertos", pr["fallidas"], "en el alcance de la versión", cero=pr["fallidas"] > 0),
    ])
    hw = "".join([
        _fila("Televisores físicamente verificados", h["televisores_verificados"], "ninguno ejecuta USBTV hoy", cero=True),
        _fila("PC físicos verificados", h["pcs_fisicos_verificados"], "el perfil x86_64 solo se probó en QEMU", cero=True),
        _fila("Funcionalidades verificadas en hardware", h["funcionalidades_verificadas"], f'{h["pct_funcionalidades_verificadas"]} % de las definidas', cero=True),
        _fila("Dependen del hardware", s["dependientes_del_hardware"], "Wi-Fi, IR, USB 1.x, TV piloto"),
    ])
    return soft, hw, p


def ctx(rs):
    """Variables de plantilla para las paginas."""
    feats, chans, res = cargar(rs)
    soft, hw, p = bloque_panel(rs)
    alpha = next((c for c in chans.get("canales", []) if c["id"] == "alpha"), {})
    v = alpha.get("vigente") or {}
    publicada = v.get("estado_publicacion") == "publicada"
    boton = (f'<a class="btn btn-primary" href="{E(v["url_descarga"])}">Descargar imagen ({E(v.get("tam_comprimida", ""))})</a>'
             f'<a class="btn btn-ghost" href="{E(v.get("url_sha256", ""))}">Archivo .sha256</a>') if publicada else \
        '<p class="small muted">La imagen se habilita aquí cuando su release esté publicada y verificada en GitHub Releases.</p>'
    canales = "".join(
        f'<tr><th scope="row">{E(c["nombre"])}</th><td>{E(c["regla"])}</td>'
        f'<td>{E((c.get("vigente") or {}).get("release") or "ninguna")}</td></tr>' for c in chans.get("canales", []))
    return {
        "catalogo_funcionalidades": bloque_funcionalidades(rs),
        "leyenda_estados": leyenda_estados(rs),
        "n_funcionalidades": len(feats["funcionalidades"]),
        "panel_software": soft, "panel_hardware": hw,
        "os_nombre": E(v.get("nombre_publico") or feats.get("nombre_publico") or ("USBTV OS " + v.get("release", ""))),
        "os_release": E(v.get("release", "")), "os_version": E(v.get("version", "")),
        "os_base": E(v.get("base_android", "")), "os_arqs": E(", ".join(v.get("arquitecturas", []))),
        "os_plataformas": E("; ".join(v.get("plataformas_validadas", []))),
        "os_tam": E(v.get("tam_comprimida", "")), "os_tam_img": E(v.get("tam_img", "")),
        "os_fecha": E((v.get("fecha") or "")[:10]), "os_sha256": E(v.get("sha256_comprimida", "")),
        "os_sha256_img": E(v.get("sha256_img", "")), "os_tv": E(v.get("televisores_verificados", 0)),
        "os_boton": boton, "os_notas": E(v.get("url_notas", "")),
        "os_limitaciones": "".join(f"<li>{E(x)}</li>" for x in v.get("limitaciones", [])),
        "os_funcs": "".join(f'<li>{E(f["nombre"])} {_tag(f["estado"], feats)}</li>' for f in feats["funcionalidades"]
                            if f.get("minimo_0_4_1") and f["estado"] == "emulacion")[:20000],
        "tabla_canales": canales,
        "os_historial": "".join(
            f'<li>USBTV OS {E(h.get("release"))} (antecedente experimental, {E(h.get("fecha"))}, {E(h.get("estado_publicacion"))}): '
            f'<a href="{E(h.get("url_descarga"))}">descarga</a>, SHA-256 <code class="hash">{E(h.get("sha256_comprimida"))}</code>'
            + (f'. {E(h["nota"])}' if h.get("nota") else "") + '</li>'
            for h in chans.get("historial", [])) or "<li>ninguna</li>",
    }
