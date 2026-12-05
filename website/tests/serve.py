#!/usr/bin/env python3
"""Servidor local que imita a Cloudflare Pages para probar el sitio construido.

  python3 tests/serve.py usbtv 8788

Imita: cabeceras de _headers (patrones con * al final), URL sin .html (/descargas -> descargas.html,
y redirige /x.html -> /x con 308), alias de _redirects y 404.html para rutas inexistentes.
Imita tambien functions/index.js (Host app.usbtv.win en "/" -> plataforma.html).
Solo escucha en 127.0.0.1. No es un servidor de producción.
"""
import http.server
import os
import sys
import urllib.parse

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "usbtv")
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8788
# tercer argumento opcional: dominio que se imita cuando la peticion llega como 127.0.0.1 (p. ej. app.usbtv.win
# para probar la plataforma funcional con tests/test_site.js). Por defecto se imita usbtv.win (portal).
HOST_LOCAL = sys.argv[3].lower() if len(sys.argv) > 3 else "usbtv.win"


def load_headers():
    rules, cur = [], None
    path = os.path.join(ROOT, "_headers")
    if not os.path.exists(path):
        return rules
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            cur = (line.strip(), [])
            rules.append(cur)
        elif cur:
            k, _, v = line.strip().partition(":")
            cur[1].append((k.strip(), v.strip()))
    return rules


def load_redirects():
    out = {}
    path = os.path.join(ROOT, "_redirects")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            parts = line.split()
            if len(parts) >= 2 and not parts[0].startswith("#"):
                out[parts[0]] = (parts[1], int(parts[2]) if len(parts) > 2 else 302)
    return out


HEADERS, REDIRECTS = load_headers(), load_redirects()


def match(pattern, path):
    return path.startswith(pattern[:-1]) if pattern.endswith("*") else path == pattern


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        path = urllib.parse.urlsplit(self.path).path
        merged = {}
        for pat, hs in HEADERS:
            if match(pat, path):
                for k, v in hs:
                    merged[k] = v
        for k, v in merged.items():
            if k.lower() == "content-security-policy":
                # el servidor local es HTTP: WebKit aplica upgrade-insecure-requests tambien a 127.0.0.1 y pediria
                # https://127.0.0.1 (que no existe). En produccion (HTTPS) la directiva se mantiene tal cual.
                v = "; ".join(d for d in v.split("; ") if d.strip() != "upgrade-insecure-requests")
            self.send_header(k, v)
        super().end_headers()

    def _redirect(self, loc, code):
        self.send_response(code)
        self.send_header("Location", loc)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def send_head(self):
        u = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(u.path)
        # imita functions/index.js: en app.usbtv.win la raiz sirve el inicio de la plataforma
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        if host in ("127.0.0.1", "localhost", ""):
            host = HOST_LOCAL
        if path == "/" and host == "app.usbtv.win":
            self.path = "/plataforma.html" + ("?" + u.query if u.query else "")
            return super().send_head()
        if path == "/api/contadores":
            # imita la API de Pages Functions con una MUESTRA marcada (tests/fixtures); produccion lee D1
            b = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "contadores.muestra.json"), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            import io
            return io.BytesIO(b)
        if path in REDIRECTS:
            loc, code = REDIRECTS[path]
            return self._redirect(loc, code)
        if path.endswith(".html") and path not in ("/index.html", "/404.html"):
            return self._redirect(path[:-5] + (("?" + u.query) if u.query else ""), 308)
        if path == "/index.html":
            return self._redirect("/", 308)
        fs = os.path.join(ROOT, path.lstrip("/"))
        if path != "/" and not os.path.exists(fs) and os.path.exists(fs + ".html"):
            self.path = path + ".html" + (("?" + u.query) if u.query else "")
        elif path != "/" and not os.path.exists(fs):
            self.path = "/404.html"
            f = open(os.path.join(ROOT, "404.html"), "rb")
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(os.fstat(f.fileno()).st_size))
            self.end_headers()
            return f
        elif os.path.isdir(fs) and not os.path.exists(os.path.join(fs, "index.html")) and path != "/":
            self.path = "/404.html"
        return super().send_head()


H.extensions_map.update({".json": "application/json", ".m3u": "audio/x-mpegurl", ".svg": "image/svg+xml",
                         ".js": "text/javascript", ".webmanifest": "application/manifest+json"})

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
