#!/usr/bin/env python3
"""Arma la app ReSmart TV (platform-adapters/web-tv/app) para Samsung Tizen, Samsung Orsay (2010-2014) y LG webOS/NetCast, sin firmar.

  python3 scripts/build_tv_apps.py --m3u guardian-out/ultima_lista_funcional.m3u [--target tizen|webos|all] [--out build/apps]

Resultado por plataforma:
  build/apps/tizen/ReSmartTV/   proyecto para importar en Tizen Studio (firmar y generar .wgt)
  build/apps/webos/ReSmartTV/   carpeta para 'ares-package' (genera el .ipk)
  build/apps/orsay/ReSmartTV/   carpeta que se copia tal cual a la raiz del pendrive (Samsung 2012)
  y un .zip sin firmar de cada carpeta.
"""
import argparse, json, os, re, shutil, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "iptv-engine"))
from resmart_iptv.m3u import parse_m3u, dedupe  # noqa: E402

APP = os.path.join(ROOT, "platform-adapters", "web-tv", "app")

def build(target, chans, sources, out):
    dst = os.path.join(out, target, "ReSmartTV")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(APP, dst)
    with open(os.path.join(dst, "channels.json"), "w", encoding="utf-8") as fh:
        json.dump([{"name": c.name, "url": c.url, "group": c.group, "logo": c.tvg_logo} for c in chans], fh, ensure_ascii=False)
    if sources is not None:
        with open(os.path.join(dst, "config.json"), "w", encoding="utf-8") as fh:
            json.dump({"sources": sources, "refresh_hours": 6}, fh)
    idx = os.path.join(dst, "index.html")
    with open(idx, encoding="utf-8") as fh:
        html = fh.read()
    if target == "orsay":
        html = re.sub(r'\s*<script src="\$WEBAPIS/webapis/webapis.js"></script>', "", html)
        head = ('<script src="$MANAGER_WIDGET/Common/API/Plugin.js" type="text/javascript"></script>\n'
                '<script src="$MANAGER_WIDGET/Common/API/Widget.js" type="text/javascript"></script>\n'
                '<script src="$MANAGER_WIDGET/Common/API/TVKeyValue.js" type="text/javascript"></script>\n')
        html = html.replace("</head>", head + "</head>", 1)
        objs = ('<div id="plugins" style="position:absolute;left:0;top:0;width:0;height:0">'
                '<object id="pluginPlayer" border="0" classid="clsid:SAMSUNG-INFOLINK-PLAYER"></object>'
                '<object id="pluginAudio" border="0" classid="clsid:SAMSUNG-INFOLINK-AUDIO"></object>'
                '<object id="pluginObjectTVMW" border="0" classid="clsid:SAMSUNG-INFOLINK-TVMW"></object></div>\n')
        html = html.replace("<body>", "<body>\n" + objs, 1)
        shutil.copy(os.path.join(ROOT, "platform-adapters", "samsung-orsay", "config.xml"), dst)
        shutil.copytree(os.path.join(ROOT, "platform-adapters", "samsung-orsay", "icon"), os.path.join(dst, "icon"))
    elif target == "tizen":
        shutil.copy(os.path.join(ROOT, "platform-adapters", "samsung-tizen", "config.xml"), dst)
        shutil.copy(os.path.join(ROOT, "platform-adapters", "lg-webos", "largeIcon.png"), os.path.join(dst, "icon.png"))
    else:
        html = re.sub(r'\s*<script src="\$WEBAPIS/webapis/webapis.js"></script>', "", html)
        for f in ("appinfo.json", "icon.png", "largeIcon.png"):
            shutil.copy(os.path.join(ROOT, "platform-adapters", "lg-webos", f), dst)
    with open(idx, "w", encoding="utf-8") as fh:
        fh.write(html)
    z = os.path.join(out, target, "ReSmartTV-%s-sin-firmar.zip" % target)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for d, _, files in os.walk(dst):
            for n in files:
                p = os.path.join(d, n)
                zf.write(p, os.path.relpath(p, dst))
    return dst, z

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--m3u", action="append", default=[])
    ap.add_argument("--source", action="append", default=None)
    ap.add_argument("--target", choices=["tizen", "webos", "orsay", "all"], default="all")
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "apps"))
    a = ap.parse_args(argv)
    chans = []
    for f in a.m3u:
        with open(f, "rb") as fh:
            chans += parse_m3u(fh.read(), source=os.path.basename(f)).channels
    chans, _ = dedupe(chans)
    for t in (["tizen", "webos", "orsay"] if a.target == "all" else [a.target]):
        d, z = build(t, chans, a.source, a.out)
        print(f"{t}: {d} ({len(chans)} canales empaquetados) -> {z}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
