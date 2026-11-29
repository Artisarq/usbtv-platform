#!/usr/bin/env python3
"""Servidor HTTP de laboratorio equivalente a https://usbtv.win (rutas /listas/ y /hls/). Registra cada peticion."""
import http.server, sys, os, functools
root, port = sys.argv[1], int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, f, *a):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), f % a)); sys.stderr.flush()
http.server.ThreadingHTTPServer(("0.0.0.0", port), functools.partial(H, directory=root)).serve_forever()
