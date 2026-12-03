#!/usr/bin/env python3
"""USBTV Update: catalogo firmado de componentes (OS, apps de TV, paquete del instalador).

Archivos publicados en usbtv.win/update/:
  catalogo.json      {"formato":1,"serial":N,"generado":"...","componentes":[{...}]}
  catalogo.json.sig  base64 de la firma Ed25519 de los bytes exactos de catalogo.json

Cada componente lleva: id, version, version_code, min_version_code, sha256 y bytes del paquete (o del
arbol de archivos de la app), plataformas (ids de USBTV Core), arquitecturas, versiones_revocadas y
plataformas_bloqueadas. Los datos de version y hash salen de archivos reales, nunca se escriben a mano.

Reglas del cliente (las mismas en Python, aqui, y en JavaScript, platform-adapters/web-tv/app/js/usbtv-update.js;
ambas se prueban con los mismos vectores, core/update/vectores.json):
  1. el catalogo solo se acepta con firma Ed25519 valida y serial >= al ultimo aceptado (anti-reproduccion)
  2. plataforma fuera de 'plataformas' o en 'plataformas_bloqueadas'   -> incompatible (no se ofrece nada)
  3. arquitectura fuera de 'arquitecturas'                             -> incompatible
  4. version instalada en 'versiones_revocadas'                        -> revocada (aviso fuerte; se ofrece la vigente)
  5. version instalada < min_version_code                              -> requiere_intermedia
  6. version del catalogo > instalada                                  -> actualizar
  7. igual -> al_dia; menor -> mas_nueva_que_catalogo (compilacion de desarrollo)

Comandos:
  catalogo.py generar   --raiz REPO --componentes core/update/componentes.json --out catalogo.json
  catalogo.py firmar    --clave CLAVE.pem catalogo.json            (o USBTV_SIGNING_KEY)
  catalogo.py verificar --pub PUB catalogo.json [--estado estado.json]
  catalogo.py evaluar   --pub PUB catalogo.json --componente ID --plataforma P --version-code N [--arquitectura A]
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sign"))
sys.path.insert(0, os.path.join(HERE, "..", "updater"))


class CatalogoInvalido(Exception):
    pass


def version_code(v: str) -> int:
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v.strip())
    if not m:
        raise ValueError(f"version no es X.Y.Z: {v!r}")
    a, b, c = (int(x) for x in m.groups())
    if b > 99 or c > 99:
        raise ValueError(f"version fuera de rango para version_code: {v}")
    return a * 10000 + b * 100 + c


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arbol_sha256(carpeta: str) -> tuple[str, int, int]:
    """Hash de un arbol: SHA-256 de las lineas 'sha256  ruta' ordenadas (formato sha256sum)."""
    lineas, total, n = [], 0, 0
    for base, _, files in os.walk(carpeta):
        for f in files:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, carpeta).replace(os.sep, "/")
            lineas.append(f"{_sha256(p)}  {rel}\n")
            total += os.path.getsize(p)
            n += 1
    lineas.sort(key=lambda l: l[66:])
    return hashlib.sha256("".join(lineas).encode()).hexdigest(), total, n


def _vk(v: str):
    return tuple(int(x) for x in v.split("."))


def _desde_origen(raiz: str, o: dict) -> dict:
    t = o["tipo"]
    if t == "artifacts":
        arts = json.load(open(os.path.join(raiz, o["archivo"]), encoding="utf-8"))["artefactos"]
        rx = re.compile(o["nombre_regex"])
        cand = [a for a in arts if rx.match(a["nombre"])]
        if not cand:
            raise CatalogoInvalido(f"ningun artefacto coincide con {o['nombre_regex']}")
        a = max(cand, key=lambda a: _vk(a["version"]))
        return {"version": a["version"], "paquete": {"nombre": a["nombre"], "sha256": a["sha256"], "bytes": a["bytes"],
                                                     "url": a.get("url"), "firma_artefacto": a.get("firma")},
                "validacion": a.get("validacion")}
    if t == "arbol":
        cfg = json.load(open(os.path.join(raiz, o["config"]), encoding="utf-8"))
        h, total, n = arbol_sha256(os.path.join(raiz, o["carpeta"]))
        return {"version": cfg["app_version"], "paquete": {"nombre": os.path.basename(o["carpeta"].rstrip("/")),
                                                           "arbol_sha256": h, "bytes": total, "archivos": n, "url": None},
                "validacion": "simulada"}
    if t == "zip":
        zs = glob.glob(os.path.join(raiz, o["patron"]))
        if not zs:
            raise CatalogoInvalido(f"no hay archivos {o['patron']}")
        vers = {re.search(r"(\d+\.\d+\.\d+)", os.path.basename(z)).group(1): z for z in zs}
        v = max(vers, key=_vk)
        z = vers[v]
        side = z + ".sha256"
        h = _sha256(z)
        if os.path.exists(side) and open(side).read().split()[0] != h:
            raise CatalogoInvalido(f"{os.path.basename(z)}: el SHA-256 publicado no coincide con el archivo")
        return {"version": v, "paquete": {"nombre": os.path.basename(z), "sha256": h, "bytes": os.path.getsize(z),
                                          "url": o.get("url_base", "") + os.path.basename(z) if o.get("url_base") else None},
                "validacion": "simulada"}
    raise CatalogoInvalido(f"origen desconocido: {t}")


def generar(raiz: str, componentes: str, ahora: dt.datetime | None = None) -> dict:
    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    decl = json.load(open(componentes, encoding="utf-8"))["componentes"]
    out = []
    for d in decl:
        info = _desde_origen(raiz, d["origen"])
        c = {"id": d["id"], "nombre": d["nombre"], "version": info["version"], "version_code": version_code(info["version"]),
             "min_version_code": int(d.get("min_version_code") or 0),
             "plataformas": d.get("plataformas"), "arquitecturas": d.get("arquitecturas"),
             "versiones_revocadas": sorted(int(x) for x in d.get("versiones_revocadas") or []),
             "plataformas_bloqueadas": d.get("plataformas_bloqueadas") or {},
             "paquete": info["paquete"], "validacion": info["validacion"],
             "distribucion": d.get("distribucion"), "nota": d.get("nota")}
        out.append(c)
    cat = {"formato": 1, "serial": int(ahora.timestamp()), "generado": ahora.isoformat(timespec="seconds"),
           "producto": "USBTV", "componentes": out}
    validar(cat)
    return cat


def validar(cat: dict) -> None:
    errores = []
    if cat.get("formato") != 1 or not isinstance(cat.get("serial"), int) or not isinstance(cat.get("componentes"), list):
        raise CatalogoInvalido("estructura de catalogo invalida")
    ids = set()
    for c in cat["componentes"]:
        cid = c.get("id")
        if cid in ids:
            errores.append(f"id duplicado {cid}")
        ids.add(cid)
        if not isinstance(c.get("version_code"), int) or c["version_code"] <= 0:
            errores.append(f"{cid}: version_code invalido")
        elif c["version_code"] in (c.get("versiones_revocadas") or []):
            errores.append(f"{cid}: la version vigente {c['version']} figura como revocada")
        if c.get("min_version_code", 0) > c.get("version_code", 0):
            errores.append(f"{cid}: min_version_code mayor que la version vigente")
        p = c.get("paquete") or {}
        if not (re.fullmatch(r"[0-9a-f]{64}", p.get("sha256") or "") or re.fullmatch(r"[0-9a-f]{64}", p.get("arbol_sha256") or "")):
            errores.append(f"{cid}: falta SHA-256 del paquete")
        for k in (c.get("plataformas_bloqueadas") or {}):
            if c.get("plataformas") and k not in c["plataformas"]:
                errores.append(f"{cid}: plataforma bloqueada {k} no esta en plataformas")
    if errores:
        raise CatalogoInvalido("; ".join(errores))


def _pub_bytes(pub: str) -> bytes:
    import usbtv_sign
    return usbtv_sign.leer_pub(pub)


def verificar_bytes(raw: bytes, sig_b64: str, pubs: list[bytes]) -> dict:
    import usbtv_sign
    if not sig_b64 or not sig_b64.strip():
        raise CatalogoInvalido("firma ausente")
    if not any(usbtv_sign.verificar_bytes(k, raw, sig_b64) for k in pubs):
        raise CatalogoInvalido("firma Ed25519 invalida: el catalogo fue modificado o no es de USBTV")
    cat = json.loads(raw)
    validar(cat)
    return cat


def aceptar(raw: bytes, sig_b64: str, pubs: list[bytes], estado: dict) -> dict:
    """Verifica firma y serial. 'estado' guarda el ultimo serial aceptado (se actualiza si se acepta)."""
    cat = verificar_bytes(raw, sig_b64, pubs)
    if cat["serial"] < int(estado.get("serial", -1)):
        raise CatalogoInvalido(f"catalogo mas antiguo (serial {cat['serial']}) que el ya aceptado ({estado['serial']}): rechazado")
    estado["serial"] = cat["serial"]
    return cat


def evaluar(cat: dict, componente: str, plataforma: str | None, instalada: int, arquitectura: str | None = None) -> dict:
    c = next((x for x in cat.get("componentes", []) if x.get("id") == componente), None)
    if c is None:
        return {"accion": "sin_datos", "motivo": f"el catalogo no incluye {componente}"}
    base = {"componente": componente, "vigente": c["version"], "vigente_code": c["version_code"]}
    if c.get("plataformas") and plataforma not in c["plataformas"]:
        return dict(base, accion="incompatible", motivo=f"plataforma {plataforma or 'desconocida'} no soportada por {componente}")
    bloq = (c.get("plataformas_bloqueadas") or {}).get(plataforma) if plataforma else None
    if bloq:
        return dict(base, accion="incompatible", motivo=f"plataforma {plataforma} bloqueada: {bloq}")
    if c.get("arquitecturas") and arquitectura and arquitectura not in c["arquitecturas"]:
        return dict(base, accion="incompatible", motivo=f"arquitectura {arquitectura} no soportada")
    if instalada in (c.get("versiones_revocadas") or []):
        return dict(base, accion="revocada", motivo="la version instalada fue retirada; instalar la vigente")
    if instalada < c.get("min_version_code", 0):
        return dict(base, accion="requiere_intermedia", motivo=f"hace falta al menos la version {c['min_version_code']} antes de esta")
    if c["version_code"] > instalada:
        return dict(base, accion="actualizar", motivo=f"version {c['version']} disponible")
    if c["version_code"] == instalada:
        return dict(base, accion="al_dia", motivo="version vigente")
    return dict(base, accion="mas_nueva_que_catalogo", motivo="la version instalada es mas nueva que la publicada (desarrollo)")


def firmar(clave: str | None, archivo: str) -> str:
    import usbtv_sign
    k = usbtv_sign._load_priv(clave)
    raw = open(archivo, "rb").read()
    with open(archivo + ".sig", "w") as f:
        f.write(usbtv_sign.firmar_bytes(k, raw) + "\n")
    return archivo + ".sig"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("generar"); g.add_argument("--raiz", default=os.path.join(HERE, "..", ".."))
    g.add_argument("--componentes", default=os.path.join(HERE, "componentes.json")); g.add_argument("--out", required=True)
    f = sp.add_parser("firmar"); f.add_argument("--clave"); f.add_argument("archivo")
    v = sp.add_parser("verificar"); v.add_argument("--pub", action="append", required=True); v.add_argument("archivo")
    v.add_argument("--estado")
    e = sp.add_parser("evaluar"); e.add_argument("--pub", action="append", required=True); e.add_argument("archivo")
    e.add_argument("--componente", required=True); e.add_argument("--plataforma"); e.add_argument("--version-code", type=int, required=True)
    e.add_argument("--arquitectura")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "generar":
            cat = generar(os.path.abspath(a.raiz), a.componentes)
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            with open(a.out, "w", encoding="utf-8") as fh:
                json.dump(cat, fh, ensure_ascii=False, indent=1)
            print(json.dumps({c["id"]: c["version"] for c in cat["componentes"]}, ensure_ascii=False))
        elif a.cmd == "firmar":
            print(firmar(a.clave, a.archivo))
        else:
            pubs = [_pub_bytes(p) for p in a.pub]
            raw = open(a.archivo, "rb").read()
            sig = open(a.archivo + ".sig").read() if os.path.exists(a.archivo + ".sig") else ""
            if a.cmd == "verificar":
                estado = json.load(open(a.estado)) if a.estado and os.path.exists(a.estado) else {}
                cat = aceptar(raw, sig, pubs, estado)
                if a.estado:
                    json.dump(estado, open(a.estado, "w"))
                print(f"OK: catalogo valido, serial {cat['serial']}, {len(cat['componentes'])} componentes")
            else:
                cat = verificar_bytes(raw, sig, pubs)
                print(json.dumps(evaluar(cat, a.componente, a.plataforma, a.version_code, a.arquitectura), ensure_ascii=False))
    except CatalogoInvalido as ex:
        print("RECHAZADO:", ex, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
