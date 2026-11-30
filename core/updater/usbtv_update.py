#!/usr/bin/env python3
"""USBTV Update: gestor de actualizaciones firmadas de USBTV OS.

Formato de una actualizacion (carpeta o servidor):
  manifest.json      {"producto":"usbtv-os","version":"0.4.1","version_code":401,"arquitectura":"x86_64",
                      "min_version_code":400,"fecha":"...","archivos":[{"nombre":"system.img","sha256":"...","bytes":N}]}
  manifest.json.sig  base64 de la firma Ed25519 de los bytes exactos de manifest.json
  system.img         imagen del sistema (squashfs) que va a una ranura del pendrive

Reglas que aplica (cada una tiene prueba en tests/updater):
  - firma Ed25519 valida con alguna de las claves publicas de confianza
  - SHA-256 y tamano de cada archivo iguales al manifiesto
  - arquitectura igual a la del pendrive
  - version_code mayor que la instalada (no se instala una version anterior: anti-reversion)
  - version instalada >= min_version_code
  - se escribe en la ranura INACTIVA, se vuelve a leer y comparar, y solo entonces se cambia la ranura activa
  - si el sistema nuevo no termina de arrancar 3 veces, el initramfs vuelve solo a la ranura anterior
  - con --catalogo (catalogo firmado de usbtv.win/update, core/update/catalogo.py): se rechaza instalar una
    version revocada o en un perfil de pendrive (boot/device.json "perfil") no soportado o bloqueado, y la
    vuelta manual se niega si la version anterior fue revocada
  - si el manifiesto trae "perfiles", el perfil del pendrive debe estar en esa lista
  - todo queda en boot/update.log

Comandos:
  usbtv_update.py firmar    --clave PRIV.pem --dir CARPETA --version V --code N --arch A [--min N]
  usbtv_update.py verificar --pub CLAVE.pub --dir CARPETA --usb RAIZ_PARTICION_USBTV [--catalogo catalogo.json]
  usbtv_update.py instalar  --pub CLAVE.pub --dir CARPETA --usb RAIZ_PARTICION_USBTV [--catalogo catalogo.json]
  usbtv_update.py volver    --usb RAIZ_PARTICION_USBTV [--pub CLAVE.pub --catalogo catalogo.json]  (vuelta manual)
  usbtv_update.py estado    --usb RAIZ_PARTICION_USBTV
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


class RechazoActualizacion(Exception):
    pass


def _verify(pub: bytes, msg: bytes, sig: bytes) -> bool:
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        from cryptography.exceptions import InvalidSignature
        try:
            Ed25519PublicKey.from_public_bytes(pub).verify(sig, msg)
            return True
        except InvalidSignature:
            return False
    except ImportError:
        import ed25519_puro
        return ed25519_puro.verify(pub, msg, sig)


def leer_pubs(paths: list[str]) -> list[bytes]:
    out = []
    for p in paths:
        raw = open(p, "rb").read().strip()
        if b"BEGIN PUBLIC KEY" in raw:
            der = base64.b64decode(b"".join(l for l in raw.splitlines() if not l.startswith(b"-----")))
            out.append(der[-32:])
        else:
            out.append(base64.b64decode(raw))
    return out


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def log(usb: str, msg: str) -> None:
    os.makedirs(os.path.join(usb, "boot"), exist_ok=True)
    with open(os.path.join(usb, "boot", "update.log"), "a") as f:
        f.write(f"{_now()} {msg}\n")


def leer_slot(usb: str) -> dict:
    env = {"ACTIVE": "a", "PREVIOUS": ""}
    p = os.path.join(usb, "boot", "slot.env")
    if os.path.exists(p):
        for l in open(p):
            if "=" in l:
                k, v = l.strip().split("=", 1)
                env[k] = v
    return env


def escribir_slot(usb: str, active: str, previous: str) -> None:
    p = os.path.join(usb, "boot", "slot.env")
    with open(p + ".tmp", "w") as f:
        f.write(f"ACTIVE={active}\nPREVIOUS={previous}\n")
        f.flush(); os.fsync(f.fileno())
    os.replace(p + ".tmp", p)


def instalado(usb: str) -> dict:
    s = leer_slot(usb)["ACTIVE"]
    m = os.path.join(usb, "slots", s, "manifest.json")
    if os.path.exists(m):
        return json.load(open(m))
    info = json.load(open(os.path.join(usb, "boot", "device.json"))) if os.path.exists(os.path.join(usb, "boot", "device.json")) else {}
    return {"version": info.get("version", "?"), "version_code": info.get("version_code", 0), "arquitectura": info.get("arquitectura")}


def arquitectura(usb: str) -> str | None:
    p = os.path.join(usb, "boot", "device.json")
    return json.load(open(p)).get("arquitectura") if os.path.exists(p) else None


def perfil(usb: str) -> str | None:
    p = os.path.join(usb, "boot", "device.json")
    return json.load(open(p)).get("perfil") if os.path.exists(p) else None


def leer_catalogo(path: str, pubs: list[bytes]) -> dict:
    """Catalogo firmado de componentes (core/update/catalogo.py). Se exige firma valida."""
    sys.path.insert(0, os.path.join(HERE, "..", "update"))
    import catalogo
    raw = open(path, "rb").read()
    sig = open(path + ".sig").read() if os.path.exists(path + ".sig") else ""
    try:
        return catalogo.verificar_bytes(raw, sig, pubs)
    except catalogo.CatalogoInvalido as e:
        raise RechazoActualizacion(f"catalogo: {e}")


def _comp_os(cat: dict | None) -> dict | None:
    if not cat:
        return None
    return next((c for c in cat.get("componentes", []) if c.get("id") == "usbtv-os"), None)


def bloqueos_catalogo(cat: dict | None, code: int, perfil_usb: str | None) -> str | None:
    """Motivo de bloqueo segun el catalogo, o None si se permite."""
    c = _comp_os(cat)
    if not c:
        return None
    if int(code) in (c.get("versiones_revocadas") or []):
        return f"la version {code} fue revocada en el catalogo de USBTV"
    if perfil_usb:
        if c.get("plataformas") and perfil_usb not in c["plataformas"]:
            return f"perfil {perfil_usb} no soportado por usbtv-os segun el catalogo"
        motivo = (c.get("plataformas_bloqueadas") or {}).get(perfil_usb)
        if motivo:
            return f"perfil {perfil_usb} bloqueado: {motivo}"
    return None


def verificar(dir_: str, pubs: list[bytes], usb: str | None = None, cat: dict | None = None) -> dict:
    mf = os.path.join(dir_, "manifest.json")
    raw = open(mf, "rb").read()
    try:
        sig = base64.b64decode(open(mf + ".sig", "rb").read().strip(), validate=True)
    except Exception:
        raise RechazoActualizacion("firma ausente o ilegible")
    if not any(_verify(k, raw, sig) for k in pubs):
        raise RechazoActualizacion("firma Ed25519 invalida: el manifiesto fue modificado o no es de USBTV")
    m = json.loads(raw)
    if m.get("producto") != "usbtv-os":
        raise RechazoActualizacion("el manifiesto no es de usbtv-os")
    for a in m["archivos"]:
        nombre = os.path.basename(a["nombre"])
        p = os.path.join(dir_, nombre)
        if not os.path.exists(p):
            raise RechazoActualizacion(f"falta {nombre}")
        if os.path.getsize(p) != a["bytes"]:
            raise RechazoActualizacion(f"{nombre}: tamano distinto al del manifiesto")
        if sha256_file(p) != a["sha256"]:
            raise RechazoActualizacion(f"{nombre}: SHA-256 distinto: archivo manipulado o danado")
    if usb:
        arch = arquitectura(usb)
        if arch and m["arquitectura"] != arch:
            raise RechazoActualizacion(f"arquitectura incompatible: la actualizacion es {m['arquitectura']} y el pendrive {arch}")
        cur = instalado(usb)
        if int(m["version_code"]) <= int(cur.get("version_code", 0)):
            raise RechazoActualizacion(f"version {m['version']} ({m['version_code']}) no es mas nueva que la instalada "
                                       f"{cur.get('version')} ({cur.get('version_code')}): reversion bloqueada")
        if int(cur.get("version_code", 0)) < int(m.get("min_version_code", 0)):
            raise RechazoActualizacion(f"hace falta tener al menos la version {m['min_version_code']} antes de esta")
        pf = perfil(usb)
        if pf and m.get("perfiles") and pf not in m["perfiles"]:
            raise RechazoActualizacion(f"perfil incompatible: la actualizacion es para {m['perfiles']} y el pendrive es {pf}")
        motivo = bloqueos_catalogo(cat, m["version_code"], pf)
        if motivo:
            raise RechazoActualizacion(motivo)
    elif cat:
        motivo = bloqueos_catalogo(cat, m["version_code"], None)
        if motivo:
            raise RechazoActualizacion(motivo)
    return m


def instalar(dir_: str, pubs: list[bytes], usb: str, cat: dict | None = None) -> dict:
    try:
        m = verificar(dir_, pubs, usb, cat)
    except RechazoActualizacion as e:
        log(usb, f"RECHAZADA {dir_}: {e}")
        raise
    slot = leer_slot(usb)
    act = slot["ACTIVE"]; dst = "b" if act == "a" else "a"
    d = os.path.join(usb, "slots", dst)
    os.makedirs(d, exist_ok=True)
    for a in m["archivos"]:
        nombre = os.path.basename(a["nombre"])
        tmp = os.path.join(d, nombre + ".nuevo")
        shutil.copyfile(os.path.join(dir_, nombre), tmp)
        with open(tmp, "rb") as f:
            os.fsync(f.fileno())
        if sha256_file(tmp) != a["sha256"]:
            os.remove(tmp)
            log(usb, f"ERROR escritura {nombre} en ranura {dst}: la copia no coincide; se mantiene {act}")
            raise RechazoActualizacion("la copia escrita en el pendrive no coincide (pendrive defectuoso?)")
        os.replace(tmp, os.path.join(d, nombre))
    shutil.copyfile(os.path.join(dir_, "manifest.json"), os.path.join(d, "manifest.json"))
    shutil.copyfile(os.path.join(dir_, "manifest.json.sig"), os.path.join(d, "manifest.json.sig"))
    with open(os.path.join(d, "VERSION"), "w") as f:
        f.write(m["version"] + "\n")
    with open(os.path.join(usb, "boot", f"tries_{dst}"), "w") as f:
        f.write("0\n")
    escribir_slot(usb, dst, act)
    log(usb, f"instalada {m['version']} ({m['version_code']}) en ranura {dst}; anterior {act} queda de respaldo")
    return {"ranura": dst, "anterior": act, "version": m["version"]}


def volver(usb: str, cat: dict | None = None) -> dict:
    s = leer_slot(usb)
    if not s.get("PREVIOUS") or not os.path.exists(os.path.join(usb, "slots", s["PREVIOUS"], "system.img")):
        raise RechazoActualizacion("no hay version anterior guardada")
    mp = os.path.join(usb, "slots", s["PREVIOUS"], "manifest.json")
    if cat and os.path.exists(mp):
        motivo = bloqueos_catalogo(cat, json.load(open(mp)).get("version_code", 0), None)
        if motivo:
            log(usb, f"vuelta manual RECHAZADA: {motivo}")
            raise RechazoActualizacion(f"no se vuelve a la version anterior: {motivo}")
    escribir_slot(usb, s["PREVIOUS"], s["ACTIVE"])
    with open(os.path.join(usb, "boot", f"tries_{s['PREVIOUS']}"), "w") as f:
        f.write("0\n")
    log(usb, f"vuelta manual {s['ACTIVE']} -> {s['PREVIOUS']}")
    return {"ranura": s["PREVIOUS"]}


def firmar(clave: str, dir_: str, version: str, code: int, arch: str, minimo: int = 0, perfiles: list[str] | None = None) -> str:
    from cryptography.hazmat.primitives import serialization
    k = serialization.load_pem_private_key(open(clave, "rb").read(), password=None)
    arch_files = [f for f in sorted(os.listdir(dir_)) if not f.startswith("manifest.json")]
    m = {"producto": "usbtv-os", "version": version, "version_code": code, "arquitectura": arch,
         "min_version_code": minimo, "fecha": _now(),
         "archivos": [{"nombre": f, "sha256": sha256_file(os.path.join(dir_, f)),
                       "bytes": os.path.getsize(os.path.join(dir_, f))} for f in arch_files]}
    if perfiles:
        m["perfiles"] = sorted(perfiles)
    raw = json.dumps(m, indent=1).encode()
    open(os.path.join(dir_, "manifest.json"), "wb").write(raw)
    open(os.path.join(dir_, "manifest.json.sig"), "w").write(base64.b64encode(k.sign(raw)).decode() + "\n")
    return os.path.join(dir_, "manifest.json")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["firmar", "verificar", "instalar", "volver", "estado"])
    ap.add_argument("--clave"); ap.add_argument("--pub", action="append", default=[])
    ap.add_argument("--dir"); ap.add_argument("--usb")
    ap.add_argument("--version"); ap.add_argument("--code", type=int); ap.add_argument("--arch"); ap.add_argument("--min", type=int, default=0)
    ap.add_argument("--perfil", action="append", default=[], help="firmar: perfil del instalador al que va dirigida")
    ap.add_argument("--catalogo", help="catalogo.json firmado (con catalogo.json.sig al lado) de usbtv.win/update")
    a = ap.parse_args(argv)
    try:
        cat = leer_catalogo(a.catalogo, leer_pubs(a.pub)) if a.catalogo else None
        if a.comando == "firmar":
            print(firmar(a.clave, a.dir, a.version, a.code, a.arch, a.min, a.perfil))
        elif a.comando == "verificar":
            print(json.dumps(verificar(a.dir, leer_pubs(a.pub), a.usb, cat), indent=1, ensure_ascii=False))
            print("OK: actualizacion valida")
        elif a.comando == "instalar":
            print(json.dumps(instalar(a.dir, leer_pubs(a.pub), a.usb, cat), ensure_ascii=False))
        elif a.comando == "volver":
            print(json.dumps(volver(a.usb, cat), ensure_ascii=False))
        else:
            s = leer_slot(a.usb)
            print(json.dumps({"slot": s, "instalado": instalado(a.usb)}, indent=1, ensure_ascii=False))
    except RechazoActualizacion as e:
        print("RECHAZADA:", e, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
