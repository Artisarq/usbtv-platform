"""CLI: python3 -m resmart_iptv importar --url URL | --file RUTA [--datos DIR] [--buscar TEXTO]"""
import argparse, json, sys
from .library import Library

def main(argv=None):
    ap = argparse.ArgumentParser(prog="resmart_iptv")
    ap.add_argument("accion", choices=["importar"])
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--file", action="append", default=[])
    ap.add_argument("--datos", default="resmart-datos")
    ap.add_argument("--buscar")
    a = ap.parse_args(argv)
    lib = Library(a.datos)
    src = [{"name": u, "url": u} for u in a.url] + [{"name": f, "file": f} for f in a.file]
    rep = lib.import_sources(src)
    lib.save()
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    for cat, chs in lib.by_category().items():
        print(f"{cat}: {len(chs)}")
    if a.buscar:
        for c in lib.search(a.buscar):
            print(f"  {c.category:<13} {c.name}  {c.url}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
