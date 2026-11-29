#!/usr/bin/env python3
"""Servidor local que imita a Cloudflare Pages para probar el sitio construido.

  python3 tests/serve.py usbtv 8788

Imita: cabeceras de _headers (patrones con * al final), URL sin .html (/descargas -> descargas.html,
y redirige /x.html -> /x con 308), alias de _redirects y 404.html para rutas inexistentes.
Solo escucha en 127.0.0.1. No es un servidor de producción.
"""
import http.server
import os
import sys
import urllib.parse

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "usbtv")
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8788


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
