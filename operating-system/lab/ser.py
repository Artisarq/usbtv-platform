#!/usr/bin/env python3
"""Ejecuta un comando en la consola serie de USBTV OS (QEMU) y devuelve su salida."""
import socket,sys,time
cmd=sys.argv[1]; tmo=float(sys.argv[2]) if len(sys.argv)>2 else 30
sock=sys.argv[3] if len(sys.argv)>3 else "/tmp/qser.sock"
s=socket.socket(socket.AF_UNIX); s.connect(sock); s.settimeout(0.5)
try:
    while s.recv(65536): pass
except Exception: pass
s.send(("echo X$((40+2))BEGIN; "+cmd+"; echo X$((40+2))END\n").encode())
buf=b""; t=time.time()
while time.time()-t<tmo:
    try: buf+=s.recv(65536)
    except socket.timeout: pass
    if b"X42END" in buf: break
o=buf.decode(errors="replace"); a=o.find("X42BEGIN"); b=o.find("X42END")
print(o[a+9:b].rstrip() if a>=0 else o)
