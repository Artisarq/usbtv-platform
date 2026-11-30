#!/usr/bin/env python3
"""USBTV Guardian -> listas publicables de usbtv.win

Cruza dos fuentes y publica SOLO los canales que cumplen ambas condiciones:

  1. Disponibilidad: el informe del Channel Guardian (informe-*.json) marca el canal como
     "funcional" o "solo_audio" (decodificacion real con ffmpeg, imagen no negra/congelada o sonido
     no silencioso; ver channel-guardian/calidad.py), no es duplicado de otro canal y la revision
     no es antigua.
  2. Autorizacion: el canal figura en data_src/autorizaciones.json con una autorizacion
     documentada por una persona (tipo, descripcion, URL de evidencia, revisor y fecha).

Que un enlace funcione NO significa que se pueda redistribuir. Por eso un canal funcional sin
autorizacion registrada nunca se publica, y un canal autorizado que no responde tampoco.

Uso:
  python3 tools/guardian_to_listas.py --autorizaciones data_src/autorizaciones.json \
      [--informe guardian-out/informe-AAAAMMDD-HHMMSS.json] --out usbtv/listas [--max-dias 7]

Sin --informe se generan las listas vacias (cabecera y explicacion), que es el estado actual.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import re
import sys

LISTAS = {
    "chile": "Canales de Chile",
    "latinoamerica": "Canales de Latinoamérica (incluye Chile)",
    "internacional": "Canales fuera de Latinoamérica",
    "noticias": "Noticias",
    "cultura": "Cultura",
    "educacion": "Educación",
}
# ISO 3166-1 alfa-2 de paises de America Latina y el Caribe hispanohablante/lusohablante
LATAM = {"AR", "BO", "BR", "CL", "CO", "CR", "CU", "DO", "EC", "GT", "HN", "MX", "NI", "PA",
         "PE", "PR", "PY", "SV", "UY", "VE"}
CATEGORIAS_VALIDAS = {"noticias", "cultura", "educacion", "general", "regional", "institucional",
                      "infantil", "deportes", "musica", "radio"}
TIPOS_AUTORIZACION = {
    "licencia_explicita": "El titular publica una licencia que permite la redistribución",
    "permiso_escrito": "El titular dio permiso escrito a USBTV",
    "politica_publica_del_titular": "El titular declara públicamente que su señal puede reproducirse en apps de terceros",
}
ESTADOS_OK = {"funcional", "solo_audio"}
_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")


class ErrorDatos(ValueError):
    pass


def _texto(v) -> bool:
    return isinstance(v, str) and v.strip() != ""


def validar_autorizaciones(doc: dict) -> list[dict]:
    """Valida el registro de autorizaciones. Lanza ErrorDatos con todos los problemas juntos."""
    if not isinstance(doc, dict) or not isinstance(doc.get("canales"), list):
        raise ErrorDatos("autorizaciones.json debe ser un objeto con la lista 'canales'")
    errores, vistos, canales = [], set(), []
    for i, c in enumerate(doc["canales"]):
        p = f"canales[{i}]"
        if not isinstance(c, dict):
            errores.append(f"{p}: no es un objeto")
            continue
        cid = c.get("id")
        if not (isinstance(cid, str) and _ID.match(cid)):
            errores.append(f"{p}: id invalido (minusculas, numeros y guiones)")
        elif cid in vistos:
            errores.append(f"{p}: id duplicado {cid}")
        vistos.add(cid)
        if not _texto(c.get("nombre")):
            errores.append(f"{p}: falta nombre")
        url = c.get("url")
        if not (isinstance(url, str) and url.startswith("https://") and not any(ch in url for ch in " \r\n\"<>")):
            errores.append(f"{p}: url debe ser https:// y sin espacios")
        pais = c.get("pais")
        if not (isinstance(pais, str) and re.fullmatch(r"[A-Z]{2}", pais)):
            errores.append(f"{p}: pais debe ser un codigo ISO de 2 letras en mayusculas")
        cats = c.get("categorias")
        if not (isinstance(cats, list) and cats and all(x in CATEGORIAS_VALIDAS for x in cats)):
            errores.append(f"{p}: categorias debe ser una lista no vacia de {sorted(CATEGORIAS_VALIDAS)}")
        a = c.get("autorizacion")
        if not isinstance(a, dict):
            errores.append(f"{p}: falta el objeto autorizacion")
        else:
            if a.get("tipo") not in TIPOS_AUTORIZACION:
                errores.append(f"{p}: autorizacion.tipo debe ser uno de {sorted(TIPOS_AUTORIZACION)}")
            for k in ("descripcion", "revisado_por"):
                if not _texto(a.get(k)):
                    errores.append(f"{p}: falta autorizacion.{k}")
            ev = a.get("evidencia_url")
            if not (isinstance(ev, str) and ev.startswith("https://")):
                errores.append(f"{p}: autorizacion.evidencia_url debe ser https://")
            try:
                dt.date.fromisoformat(a.get("fecha") or "")
            except ValueError:
                errores.append(f"{p}: autorizacion.fecha debe ser AAAA-MM-DD")
        canales.append(c)
    if errores:
        raise ErrorDatos("\n".join(errores))
    return canales


def _parse_ts(s: str):
    try:
        t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def cruzar(canales: list[dict], informe: dict | None, ahora: dt.datetime, max_dias: float):
    """Devuelve (publicables, descartes). Cada descarte lleva el motivo."""
    por_url = {}
    if informe:
        for r in informe.get("canales", []):
            if isinstance(r, dict) and isinstance(r.get("url"), str):
                por_url[r["url"]] = r
    publicables, descartes, urls = [], [], set()
    for c in canales:
        r = por_url.get(c["url"])
        if r is None:
            descartes.append((c["id"], "sin revision del Guardian"))
            continue
        if r.get("status") not in ESTADOS_OK:
            descartes.append((c["id"], f"estado del Guardian: {r.get('status')}"))
            continue
        t = _parse_ts(r.get("checked", ""))
        if t is None or (ahora - t).total_seconds() > max_dias * 86400:
            descartes.append((c["id"], "revision del Guardian ausente o antigua"))
            continue
        if r.get("duplicado_de"):
            descartes.append((c["id"], f"duplicado ({r.get('duplicado_por', '?')}) de {r['duplicado_de']}"))
            continue
        clave = r.get("url_normalizada") or c["url"]
        if clave in urls:
            descartes.append((c["id"], "url duplicada"))
            continue
        urls.add(clave)
        v = ((r.get("medios") or {}).get("video") or {})
        publicables.append(dict(c, verificado=t.astimezone(dt.timezone.utc).isoformat(timespec="seconds"),
                                estado_guardian=r["status"], calidad=r.get("calidad") or "desconocida",
                                resolucion=f"{v['ancho']}x{v['alto']}" if v.get("ancho") else "",
                                avisos=list(r.get("avisos") or [])))
    return publicables, descartes


def _attr(v: str) -> str:
    return v.replace('"', "'").replace("\n", " ").replace("\r", " ")


def escribir_listas(publicables: list[dict], out: str, ahora: dt.datetime, informe_ts: str | None) -> dict:
    os.makedirs(out, exist_ok=True)
    stamp = ahora.astimezone(dt.timezone.utc).isoformat(timespec="seconds")
    indice = {"formato": 2, "serial": int(ahora.timestamp()), "generado": stamp, "ultima_verificacion_guardian": informe_ts,
              "regla": "Solo se publican canales con disponibilidad verificada por el Guardian Y autorizacion documentada.",
              "listas": []}
    for nombre, titulo in LISTAS.items():
        if nombre == "chile":
            sel = [c for c in publicables if c["pais"] == "CL"]
        elif nombre == "latinoamerica":
            sel = [c for c in publicables if c["pais"] in LATAM]
        elif nombre == "internacional":
            sel = [c for c in publicables if c["pais"] not in LATAM]
        else:
            sel = [c for c in publicables if nombre in c["categorias"]]
        sel.sort(key=lambda c: c["nombre"].lower())
        lines = ["#EXTM3U",
                 f"# USBTV Guardian - lista {nombre}: {titulo}",
                 f"# Generada: {stamp}",
                 f"# Canales: {len(sel)}"]
        if not sel:
            lines.append("# Todavia no hay canales con disponibilidad y autorizacion verificadas para esta lista.")
        for c in sel:
            extra = "".join(f' usbtv-{k}="{_attr(str(c[k]))}"' for k in ("calidad", "resolucion", "verificado")
                            if c.get(k))
            if c.get("avisos"):
                extra += f' usbtv-avisos="{_attr(",".join(c["avisos"]))}"'
            lines.append(f'#EXTINF:-1 tvg-id="{_attr(c["id"])}" tvg-country="{c["pais"]}" '
                         f'group-title="{_attr(c["categorias"][0])}"{extra},{_attr(c["nombre"])}')
            lines.append(c["url"])
        path = os.path.join(out, f"{nombre}.m3u")
        with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        os.replace(path + ".tmp", path)
        data = open(path, "rb").read()
        indice["listas"].append({"archivo": f"{nombre}.m3u", "titulo": titulo, "canales": len(sel),
                                 "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                                 "ultima_verificacion": max((c["verificado"] for c in sel), default=None)})
    indice["canales_publicados"] = len(publicables)
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, indent=1)
    return indice


def firmar_indice(out: str, clave: str) -> str:
    """Firma index.json con Ed25519 (index.json.sig = base64 de la firma de los bytes exactos).
    clave: archivo PEM PKCS#8 o base64 de los 32 bytes de la clave privada. Las apps rechazan un
    index.json sin firma valida y siguen usando la ultima lista valida que tengan en cache."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    raw = open(clave, "rb").read() if os.path.exists(clave) else clave.encode()
    if b"BEGIN" in raw:
        k = serialization.load_pem_private_key(raw, password=None)
    else:
        k = Ed25519PrivateKey.from_private_bytes(base64.b64decode(raw.strip()))
    idx = os.path.join(out, "index.json")
    sig = k.sign(open(idx, "rb").read())
    with open(idx + ".sig", "w") as f:
        f.write(base64.b64encode(sig).decode() + "\n")
    return idx + ".sig"


def generar(autorizaciones: str, informe: str | None, out: str, max_dias: float = 7.0, ahora=None) -> dict:
    ahora = ahora or dt.datetime.now(dt.timezone.utc)
    with open(autorizaciones, encoding="utf-8") as f:
        canales = validar_autorizaciones(json.load(f))
    rep = None
    if informe:
        with open(informe, encoding="utf-8") as f:
            rep = json.load(f)
    pub, desc = cruzar(canales, rep, ahora, max_dias)
    idx = escribir_listas(pub, out, ahora, rep.get("ejecucion") if rep else None)
    idx["descartes"] = [{"id": i, "motivo": m} for i, m in desc]
    return idx


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--autorizaciones", required=True)
    ap.add_argument("--informe")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-dias", type=float, default=7.0)
    ap.add_argument("--clave-privada", default=os.environ.get("USBTV_LISTAS_CLAVE"),
                    help="clave Ed25519 para firmar index.json (archivo PEM o base64; tambien USBTV_LISTAS_CLAVE)")
    a = ap.parse_args(argv)
    try:
        idx = generar(a.autorizaciones, a.informe, a.out, a.max_dias)
    except ErrorDatos as e:
        print("ERROR en autorizaciones.json:\n" + str(e), file=sys.stderr)
        return 2
    firmado = None
    if a.clave_privada:
        firmado = firmar_indice(a.out, a.clave_privada)
    print(json.dumps({"canales_publicados": idx["canales_publicados"], "descartes": idx["descartes"],
                      "firma": firmado or "sin firma (las apps conservaran su ultima lista valida)"},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
