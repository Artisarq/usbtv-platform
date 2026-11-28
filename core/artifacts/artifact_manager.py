#!/usr/bin/env python3
"""USBTV Artifact Manager: registro unico de los artefactos del proyecto (imagenes, APK, ZIP, adaptadores...).

Regla: un artefacto solo queda 'almacenado' cuando su copia persistente existe y su SHA-256 coincide;
un archivo .sha256 no prueba que el artefacto exista.

  artifact_manager.py registrar ARCHIVO --version V --tipo img|img.zst|apk|zip|bin|adaptador|manifiesto
          [--arquitectura A] [--plataforma P] [--licencia L] [--validacion simulada|emulada|hardware|tv_real|ninguna]
          [--fuente RUTA] [--partes 64M] [--destino DIR_PERSISTENTE] [--url URL] [--firmar]
  artifact_manager.py verificar [--id ID]     # comprueba existencia + SHA-256 de cada ubicacion registrada
  artifact_manager.py listar

Manifiesto: releases/artifacts.json (en el repositorio; solo metadatos, nunca binarios ni claves)."""
import argparse, datetime as dt, glob, hashlib, json, os, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MANIFEST = os.environ.get("USBTV_ARTIFACTS", os.path.join(ROOT, "releases", "artifacts.json"))
sys.path.insert(0, os.path.join(ROOT, "core", "sign"))


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_partes(paths: list[str]) -> str:
    h = hashlib.sha256()
    for p in paths:
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
    return h.hexdigest()


def load(path: str = None) -> dict:
    path = path or MANIFEST
    if os.path.exists(path):
        return json.load(open(path))
    return {"formato": 1, "artefactos": []}


def save(m: dict, path: str = None) -> None:
    path = path or MANIFEST
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def _split(src: str, dest: str, size: int) -> list[str]:
    base = os.path.join(dest, os.path.basename(src))
    out = []
    with open(src, "rb") as f:
        i = 0
        while True:
            chunk = f.read(size)
            if not chunk:
                break
            p = f"{base}.part{i:02d}"
            with open(p, "wb") as o:
                o.write(chunk)
                o.flush(); os.fsync(o.fileno())
            out.append(p); i += 1
    return out


def _size(s: str) -> int:
    s = s.upper()
    mult = {"K": 1 << 10, "M": 1 << 20, "G": 1 << 30}
    return int(float(s[:-1]) * mult[s[-1]]) if s[-1] in mult else int(s)


def verificar_ubicacion(art: dict, ub: dict) -> dict:
    if ub["tipo"] == "archivo":
        if not os.path.exists(ub["ruta"]):
            return {"ok": False, "motivo": "no existe"}
        h = sha256(ub["ruta"])
    elif ub["tipo"] == "partes":
        partes = [os.path.join(ub["ruta"], p["archivo"]) for p in ub["partes"]]
        faltan = [p for p in partes if not os.path.exists(p)]
        if faltan:
            return {"ok": False, "motivo": "faltan partes: " + ", ".join(os.path.basename(p) for p in faltan)}
        for p, meta in zip(partes, ub["partes"]):
            if sha256(p) != meta["sha256"]:
                return {"ok": False, "motivo": f"parte alterada: {meta['archivo']}"}
        h = sha256_partes(partes)
    else:  # url: se verifica en el Integrity Guardian (red)
        return {"ok": None, "motivo": "url: verificar con integrity_guardian"}
    return {"ok": h == art["sha256"], "motivo": "OK" if h == art["sha256"] else f"SHA-256 distinto ({h[:12]}...)"}


def registrar(a) -> dict:
    src = os.path.abspath(a.archivo)
    if not os.path.isfile(src):
        raise SystemExit(f"no existe {src}")
    h = sha256(src)
    m = load()
    aid = f"{a.nombre or os.path.basename(src)}@{a.version}"
    art = next((x for x in m["artefactos"] if x["id"] == aid), None)
    if art and art["sha256"] != h:
        raise SystemExit(f"{aid} ya esta registrado con otro SHA-256 ({art['sha256'][:12]}...). "
                         "Una reconstruccion distinta debe registrarse con otra version o nombre; no se reemplaza en silencio.")
    art = art or {"id": aid, "nombre": a.nombre or os.path.basename(src), "version": a.version, "tipo": a.tipo,
                  "arquitectura": a.arquitectura, "plataforma": a.plataforma, "bytes": os.path.getsize(src), "sha256": h,
                  "creado": dt.datetime.fromtimestamp(os.path.getmtime(src), dt.timezone.utc).isoformat(timespec="seconds"),
                  "registrado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                  "fuente": a.fuente, "commit": git_commit(), "licencia": a.licencia, "validacion": a.validacion,
                  "pruebas": a.pruebas, "firma": None, "ubicaciones": []}
    if not any(x is art for x in m["artefactos"]):
        m["artefactos"].append(art)
    if a.firmar:
        import usbtv_sign
        art["firma"] = {"algoritmo": "ed25519", "sig": usbtv_sign.firmar_bytes(usbtv_sign._load_priv(a.clave), bytes.fromhex(h)),
                        "sobre": "sha256 (32 bytes binarios)", "clave_publica": a.clave_publica}
    if a.destino:
        os.makedirs(a.destino, exist_ok=True)
        if a.partes:
            partes = _split(src, a.destino, _size(a.partes))
            ub = {"tipo": "partes", "ruta": os.path.abspath(a.destino),
                  "partes": [{"archivo": os.path.basename(p), "bytes": os.path.getsize(p), "sha256": sha256(p)} for p in partes]}
            with open(os.path.join(a.destino, os.path.basename(src) + ".partes.sha256"), "w") as f:
                f.writelines(f"{p['sha256']}  {p['archivo']}\n" for p in ub["partes"])
        else:
            dst = os.path.join(a.destino, os.path.basename(src))
            if os.path.abspath(dst) != src:
                shutil.copy2(src, dst)
            ub = {"tipo": "archivo", "ruta": os.path.abspath(dst)}
        with open(os.path.join(a.destino, os.path.basename(src) + ".sha256"), "w") as f:
            f.write(f"{h}  {os.path.basename(src)}\n")
        r = verificar_ubicacion(art, ub)
        if not r["ok"]:
            raise SystemExit(f"la copia persistente no verifica: {r['motivo']}")
        ub["verificado"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        art["ubicaciones"] = [u for u in art["ubicaciones"] if u.get("ruta") != ub["ruta"]] + [ub]
    if a.url:
        art["ubicaciones"] = [u for u in art["ubicaciones"] if u.get("url") != a.url] + [{"tipo": "url", "url": a.url}]
    save(m)
    return art


def verificar(aid: str | None = None) -> list[dict]:
    m = load()
    res = []
    for art in m["artefactos"]:
        if aid and art["id"] != aid:
            continue
        locs = [dict(ubicacion=u.get("ruta") or u.get("url"), **verificar_ubicacion(art, u)) for u in art["ubicaciones"]]
        persist = [l for l in locs if l["ok"] is not None]
        estado = "almacenado" if any(l["ok"] for l in persist) else ("sin_copia_persistente" if not persist else "perdido_o_alterado")
        res.append({"id": art["id"], "sha256": art["sha256"], "estado": estado, "ubicaciones": locs})
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("registrar")
    r.add_argument("archivo"); r.add_argument("--version", required=True); r.add_argument("--tipo", required=True)
    r.add_argument("--nombre"); r.add_argument("--arquitectura"); r.add_argument("--plataforma"); r.add_argument("--licencia")
    r.add_argument("--validacion", default="ninguna", choices=["ninguna", "simulada", "emulada", "hardware", "tv_real"])
    r.add_argument("--pruebas"); r.add_argument("--fuente"); r.add_argument("--destino"); r.add_argument("--partes")
    r.add_argument("--url"); r.add_argument("--firmar", action="store_true"); r.add_argument("--clave")
    r.add_argument("--clave-publica", default="1nJWQYKbB62ppYZcyVYodBBnJDBrplOsUoNthFU64OM=")
    v = sp.add_parser("verificar"); v.add_argument("--id")
    sp.add_parser("listar")
    a = ap.parse_args(argv)
    if a.cmd == "registrar":
        art = registrar(a); print(json.dumps({k: art[k] for k in ("id", "sha256", "bytes")}, ensure_ascii=False)); return 0
    if a.cmd == "verificar":
        res = verificar(a.id); print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0 if all(x["estado"] == "almacenado" for x in res) else 4
    for x in load()["artefactos"]:
        print(f"{x['id']:50} {x['bytes']:>12} {x['sha256'][:16]} {x['validacion']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
