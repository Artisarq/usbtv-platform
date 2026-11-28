#!/usr/bin/env python3
"""Genera el sitio estatico de ReSmart USB para usbtv.win (Cloudflare Pages u otro hosting estatico).

  python3 site/build_site.py [--out build/site] [--lista guardian-out/ultima_lista_funcional.m3u]

Contenido generado:
  index.html            presentacion y estado real del proyecto
  descargas.html        ZIP de la ultima version con su SHA-256
  compatibilidad.html   tabla generada desde compatibility/compat.json (estado derivado de evidencia)
  guia.html             como preparar el pendrive y probar
  privacidad.html       que datos se recogen (ninguno)
  api/update.json       manifiesto de actualizaciones verificables (version, url, sha256)
  listas/CL.m3u         SOLO si se pasa --lista (lista funcional verificada por el Channel Guardian)
  releases/...          el ZIP y su .sha256
  _headers, robots.txt, 404.html

No usa servicios externos, ni analitica, ni fuentes web remotas.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "usbtv.win"
E = html.escape

STATE_LABEL = {
    "compatible_verificado": ("Verificado", "ok"),
    "compatible_parcial": ("Parcial", "part"),
    "compatibilidad_experimental": ("Experimental", "exp"),
    "pendiente_investigacion": ("En investigación", "pend"),
    "incompatible_restricciones": ("No compatible (restricciones)", "no"),
}

CSS = """
:root{--bg:#0b1220;--panel:#101828;--line:#1d2939;--text:#f2f4f7;--muted:#98a2b3;--acc:#2e90fa;--ok:#12b76a;--warn:#fdb022;--bad:#f04438}
@media (prefers-color-scheme: light){:root{--bg:#f8fafc;--panel:#fff;--line:#e4e7ec;--text:#101828;--muted:#475467;--acc:#1570ef}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header,main,footer{max-width:960px;margin:0 auto;padding:0 16px}
header{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding-top:20px;padding-bottom:12px;border-bottom:1px solid var(--line)}
.brand{font-weight:700;font-size:20px;color:var(--text);text-decoration:none}
nav a{color:var(--muted);text-decoration:none;margin-left:14px}nav a:first-child{margin-left:0}nav a[aria-current]{color:var(--text)}
h1{font-size:clamp(26px,5vw,40px);line-height:1.2;margin:32px 0 12px}h2{margin-top:36px}
.lead{font-size:18px;color:var(--muted);max-width:680px}
.note{border-left:4px solid var(--warn);background:var(--panel);padding:12px 16px;margin:20px 0}
.card{background:var(--panel);border:1px solid var(--line);padding:16px;margin:12px 0;border-radius:8px}
.btn{display:inline-block;background:var(--acc);color:#fff;padding:10px 18px;border-radius:6px;text-decoration:none;font-weight:600}
code,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:14px;word-break:break-all}
.table{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:560px}th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
.tag{display:inline-block;padding:2px 8px;border-radius:999px;font-size:13px;white-space:nowrap;border:1px solid var(--line)}
.tag.ok{color:var(--ok)}.tag.part,.tag.exp{color:var(--warn)}.tag.no{color:var(--bad)}.tag.pend{color:var(--muted)}
footer{color:var(--muted);font-size:14px;padding-top:24px;padding-bottom:32px;border-top:1px solid var(--line);margin-top:48px}
a{color:var(--acc)}
"""

NAV = [("index.html", "Inicio"), ("descargas.html", "Descargas"), ("compatibilidad.html", "Compatibilidad"),
       ("guia.html", "Guía"), ("privacidad.html", "Privacidad")]


def page(name, title, body, version):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == name else ""}>{E(t)}</a>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · ReSmart USB</title><meta name="description" content="ReSmart USB: software libre para usar un televisor como Smart TV con un pendrive. Proyecto experimental.">
<style>{CSS}</style></head><body>
<header><a class="brand" href="index.html">ReSmart USB</a><nav>{nav}</nav></header>
<main>{body}</main>
<footer>ReSmart USB {E(version)} · software libre (MIT) · {DOMAIN} · Sin publicidad, sin suscripciones, sin recolección de datos.</footer>
</body></html>
"""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build(out, lista=None, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    version = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip()
    zip_name = f"ReSmartUSB-{version}.zip"
    zip_src = os.path.join(ROOT, "releases", zip_name)
    if not os.path.exists(zip_src):
        raise SystemExit(f"falta {zip_src}: ejecute scripts/package.sh primero")
    with open(os.path.join(ROOT, "compatibility", "compat.json"), encoding="utf-8") as f:
        compat = json.load(f)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "releases"))
    os.makedirs(os.path.join(out, "api"))
    shutil.copy(zip_src, os.path.join(out, "releases", zip_name))
    digest = sha256(zip_src)
    size = os.path.getsize(zip_src)
    with open(os.path.join(out, "releases", zip_name + ".sha256"), "w") as f:
        f.write(f"{digest}  {zip_name}\n")

    models = compat["models"]
    verified = [m for m in models if m["state"] == "compatible_verificado"]
    w = {}

    w["index.html"] = page("index.html", "Inicio", f"""
<h1>Tu televisor, más inteligente, con un pendrive</h1>
<p class="lead">ReSmart USB es un proyecto de software libre para usar el procesador del propio televisor y ver
canales gratuitos por internet, sin cajas externas, sin suscripciones y sin modificar el firmware.</p>
<div class="note"><strong>Estado real ({E(version)}):</strong> proyecto experimental.
{"Hay " + str(len(verified)) + " modelo(s) verificado(s) en un televisor real." if verified else "Todavía <strong>no hay ningún televisor verificado</strong>. Las versiones actuales sirven para pruebas en equipos propios."}</div>
<h2>Cómo funciona</h2>
<div class="card">1. Revisas si tu modelo tiene un mecanismo compatible. 2. Preparas un pendrive con ReSmart USB Creator.
3. Lo conectas al televisor. 4. Navegas con el control remoto original.</div>
<h2>Qué no hace</h2>
<div class="card">No actualiza ni reemplaza el firmware, no desactiva protecciones, no evade DRM ni bloqueos geográficos y no distribuye señales sin autorización.</div>
<p><a class="btn" href="compatibilidad.html">Ver compatibilidad</a></p>
""", version)

    w["descargas.html"] = page("descargas.html", "Descargas", f"""
<h1>Descargas</h1>
<div class="card"><strong>ReSmart USB {E(version)}</strong> (experimental)<br>
<a class="btn" href="releases/{E(zip_name)}" download>Descargar ZIP ({size/1024:.0f} KB)</a>
<p>SHA-256: <span class="mono">{digest}</span><br><a href="releases/{E(zip_name)}.sha256">archivo .sha256</a></p></div>
<h2>Verificar la descarga</h2>
<div class="card"><p>Linux: <code>sha256sum {E(zip_name)}</code><br>macOS: <code>shasum -a 256 {E(zip_name)}</code><br>
Windows (PowerShell): <code>Get-FileHash {E(zip_name)} -Algorithm SHA256</code></p>
<p>El resultado debe ser idéntico al valor de arriba.</p></div>
<p>Incluye: código fuente, app ReSmart TV (Samsung Tizen y LG), USB Creator, Channel Guardian, base de compatibilidad, pruebas e informes de cada ciclo.</p>
""", version)

    rows = []
    for m in models:
        if m["manufacturer"] == "Laboratorio":
            continue
        label, cls = STATE_LABEL.get(m["state"], (m["state"], "pend"))
        years = ""
        if m.get("year_from"):
            years = str(m["year_from"]) + (f"–{m['year_to']}" if m.get("year_to") and m["year_to"] != m["year_from"] else "")
        srcs = [e["url"] for e in m["evidence"] if e.get("url")]
        links = " ".join(f'<a href="{E(u)}" rel="noopener nofollow">[{i + 1}]</a>' for i, u in enumerate(srcs)) or "—"
        rows.append(f"<tr><td>{E(m['manufacturer'])}</td><td>{E(m['model'])}</td><td>{E(years)}</td>"
                    f"<td><span class='tag {cls}'>{E(label)}</span></td><td>{E(m['state_reason'])}</td><td>{links}</td></tr>")
    w["compatibilidad.html"] = page("compatibilidad.html", "Compatibilidad", f"""
<h1>Compatibilidad</h1>
<p class="lead">Generada desde la base de datos del proyecto el {now:%Y-%m-%d}. El estado se calcula a partir de la evidencia:
solo una prueba en un televisor real permite marcar un modelo como verificado.</p>
<div class="table"><table><thead><tr><th>Marca</th><th>Modelo o familia</th><th>Años</th><th>Estado</th><th>Motivo</th><th>Fuentes</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p>¿Tu modelo no aparece? Anota la marca y el modelo de la etiqueta trasera para que se investigue.</p>
""", version)

    w["guia.html"] = page("guia.html", "Guía", """
<h1>Guía rápida</h1>
<div class="note">Haz pruebas solo en un televisor propio. Nunca aceptes actualizar firmware para usar ReSmart.</div>
<h2>1. Identifica tu televisor</h2><div class="card">Anota la marca y el modelo exacto de la etiqueta trasera y búscalo con
<code>python3 compatibility/engine.py match MARCA MODELO</code>.</div>
<h2>2. Prepara el pendrive</h2><div class="card">Usa un pendrive FAT32. <code>python3 usb-creator/resmart_creator.py dispositivos</code> y luego
<code>preparar --modelo-id ID --destino UNIDAD</code>. El programa solo escribe en unidades USB extraíbles y no formatea.</div>
<h2>3. Prueba y vuelve al estado original</h2><div class="card">Sigue <code>documentation/hello-world-validacion.md</code> dentro del ZIP.
Para volver atrás: desinstala la app si quedó instalada, retira el pendrive y reinicia.</div>
""", version)

    w["privacidad.html"] = page("privacidad.html", "Privacidad", """
<h1>Privacidad</h1>
<div class="card">Este sitio no usa cookies, analítica ni recursos de terceros. ReSmart USB no envía datos de uso: la app solo
descarga las listas de canales configuradas, y los favoritos se guardan en el propio televisor.</div>
<p>Nota: el proveedor de hosting puede registrar datos técnicos de acceso según sus propias políticas.</p>
""", version)

    w["404.html"] = page("404.html", "No encontrado", '<h1>Página no encontrada</h1><p><a href="index.html">Volver al inicio</a></p>', version)

    for name, content in w.items():
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(content)

    update = {"product": "ReSmart USB", "version": version, "published": now.isoformat(timespec="seconds"),
              "channel": "experimental", "url": f"https://{DOMAIN}/releases/{zip_name}", "sha256": digest, "size": size}
    with open(os.path.join(out, "api", "update.json"), "w", encoding="utf-8") as f:
        json.dump(update, f, ensure_ascii=False, indent=1)

    if lista:
        sys.path.insert(0, os.path.join(ROOT, "iptv"))
        from resmart_iptv.m3u import parse_m3u
        with open(lista, "rb") as f:
            data = f.read()
        pr = parse_m3u(data)
        if not pr.channels:
            raise SystemExit("la lista no tiene canales validos; no se publica")
        os.makedirs(os.path.join(out, "listas"))
        with open(os.path.join(out, "listas", "CL.m3u"), "wb") as f:
            f.write(data)
        with open(os.path.join(out, "listas", "CL.json"), "w", encoding="utf-8") as f:
            json.dump({"generated": now.isoformat(timespec="seconds"), "channels": len(pr.channels),
                       "sha256": hashlib.sha256(data).hexdigest(),
                       "note": "Lista verificada por ReSmart Channel Guardian. Disponibilidad no garantizada."}, f, ensure_ascii=False)

    with open(os.path.join(out, "_headers"), "w") as f:
        f.write("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  X-Frame-Options: DENY
  Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
/api/*
  Access-Control-Allow-Origin: *
  Cache-Control: no-cache
/listas/*
  Access-Control-Allow-Origin: *
  Cache-Control: max-age=3600
""")
    with open(os.path.join(out, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n")
    return {"version": version, "sha256": digest, "files": sorted(os.listdir(out))}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "site"))
    ap.add_argument("--lista")
    a = ap.parse_args(argv)
    r = build(a.out, a.lista)
    print(json.dumps(r, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
