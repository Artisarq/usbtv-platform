#!/usr/bin/env python3
"""USBTV Installer con interfaz grafica.

Abre una ventana del navegador con el asistente. Todo corre en este computador: el servidor escucha solo en
127.0.0.1, en un puerto al azar, y exige un codigo de sesion de un solo uso que va en la direccion que se abre.
Asi ninguna pagina web externa puede pedirle que grabe un disco.

Uso:
  sudo python3 servidor.py                 # Linux / macOS (grabar un pendrive requiere administrador)
  python3 servidor.py --no-abrir           # no abre el navegador; muestra la direccion
  python3 servidor.py --simulacion discos.json   # discos simulados: nunca toca un disco real (pruebas)
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from motor import Motor, I, RC, aviso_uso  # noqa: E402

WEB = os.path.join(AQUI, "web")
TIPOS = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8"}


def crear_servidor(motor: Motor, puerto=0, token=None):
    token = token or secrets.token_urlsafe(24)

    class H(BaseHTTPRequestHandler):
        server_version = "USBTVInstaller"

        def log_message(self, *a):
            pass

        def _host_ok(self):
            # defensa contra "DNS rebinding": solo se acepta el host local exacto
            return self.headers.get("Host") in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

        def _json(self, code, obj):
            b = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def _estatico(self, ruta):
            nombre = "index.html" if ruta in ("/", "") else ruta.lstrip("/")
            f = os.path.normpath(os.path.join(WEB, nombre))
            if not f.startswith(WEB + os.sep) or not os.path.isfile(f):
                self.send_response(404); self.end_headers(); return
            b = open(f, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", TIPOS.get(os.path.splitext(f)[1], "application/octet-stream"))
            self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def _api(self, metodo):
            if self.headers.get("X-USBTV-Token") != token:
                return self._json(403, {"error": "codigo de sesion incorrecto"})
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            cuerpo = {}
            if metodo == "POST":
                n = int(self.headers.get("Content-Length") or 0)
                if n > 65536:
                    return self._json(413, {"error": "solicitud demasiado grande"})
                cuerpo = json.loads(self.rfile.read(n) or b"{}")
            r = u.path[len("/api/"):]
            try:
                if metodo == "GET" and r == "fabricantes":
                    return self._json(200, motor.fabricantes())
                if metodo == "GET" and r == "modelos":
                    return self._json(200, motor.modelos_de(q.get("fabricante", "")))
                if metodo == "GET" and r == "ficha":
                    return self._json(200, motor.ficha(q.get("id", "")))
                if metodo == "GET" and r == "firma":
                    return self._json(200, motor.verificar_manifiesto())
                if metodo == "GET" and r == "discos":
                    return self._json(200, motor.discos(q.get("id", "")))
                if metodo == "GET" and r == "progreso":
                    return self._json(200, motor.progreso())
                if metodo == "GET" and r == "instrucciones":
                    return self._json(200, {"texto": motor.instrucciones(q.get("id", ""))})
                if metodo == "GET" and r == "recuperacion":
                    return self._json(200, motor.recuperacion(q.get("id", "")))
                if metodo == "GET" and r == "politica":
                    return self._json(200, {"texto": aviso_uso.TEXTO_POLITICA, "url": aviso_uso.POLITICA_URL})
                if metodo == "GET" and r == "diagnostico":
                    return self._json(200, motor.diagnostico())
                if metodo == "POST" and r == "comprobar-descarga":
                    return self._json(200, motor.comprobar_descarga())
                if metodo == "POST" and r == "preparar":
                    # aceptar la politica de privacidad es condicion para instalar y autoriza el aviso anonimo
                    if cuerpo.get("acepto_privacidad") is not True:
                        return self._json(409, {"error": "hay que aceptar la política de privacidad para continuar"})
                    return self._json(200, motor.iniciar(cuerpo.get("id", ""), cuerpo.get("destino", ""),
                                                         cuerpo.get("confirmacion", ""), bool(cuerpo.get("acepto_experimental")),
                                                         avisar=True))
            except (I.Bloqueo, RC.CreatorError) as e:
                return self._json(409, {"error": str(e)})
            return self._json(404, {"error": "no existe"})

        def do_GET(self):
            if not self._host_ok():
                return self._json(403, {"error": "host no permitido"})
            if self.path.startswith("/api/"):
                return self._api("GET")
            u = urlparse(self.path)
            if u.path in ("/", "/index.html"):
                # el codigo de sesion llega una vez en la direccion y la pagina lo guarda en memoria
                if parse_qs(u.query).get("t", [""])[0] != token:
                    return self._json(403, {"error": "abra la direccion completa que mostro el instalador"})
            return self._estatico(u.path)

        def do_POST(self):
            if not self._host_ok():
                return self._json(403, {"error": "host no permitido"})
            if self.path.startswith("/api/"):
                return self._api("POST")
            self._json(404, {"error": "no existe"})

    srv = ThreadingHTTPServer(("127.0.0.1", puerto), H)
    srv.token = token
    return srv


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--puerto", type=int, default=0)
    ap.add_argument("--no-abrir", action="store_true")
    ap.add_argument("--simulacion", help="JSON con discos simulados (pruebas: nunca toca discos reales)")
    ap.add_argument("--raiz", help="carpeta del proyecto (donde estan compatibility/ y releases/)")
    a = ap.parse_args(argv)
    sim = json.load(open(a.simulacion, encoding="utf-8")) if a.simulacion else None
    srv = crear_servidor(Motor(raiz=a.raiz, simulacion=sim), a.puerto)
    url = f"http://127.0.0.1:{srv.server_port}/?t={srv.token}"
    print("USBTV Installer abierto en:", url)
    print("Cierre esta ventana (o Ctrl+C) para terminar.")
    if not a.no_abrir:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
