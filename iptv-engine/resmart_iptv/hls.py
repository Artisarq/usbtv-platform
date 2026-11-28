"""Analisis de listas HLS (M3U8) segun RFC 8216, sin reproducir.

Sirve para: seleccionar calidad (variantes), detectar listas en vivo, resolver URIs relativas y
detectar cifrado. Si una variante usa EXT-X-KEY con METHOD distinto de NONE o AES-128 con clave
accesible (por ejemplo SAMPLE-AES o KEYFORMAT de DRM), se marca como protegida: ReSmart no intenta
evadir DRM (seccion 12).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urljoin

_ATTR = re.compile(r'([A-Z0-9\-]+)=("[^"]*"|[^,]*)')


def _attrs(s: str) -> dict:
    return {k: v.strip('"') for k, v in _ATTR.findall(s)}


@dataclass
class Variant:
    uri: str
    bandwidth: int = 0
    resolution: str = ""
    codecs: str = ""
    height: int = 0


@dataclass
class HlsInfo:
    kind: str                      # master | media | invalido
    variants: list = field(default_factory=list)
    segments: list = field(default_factory=list)
    target_duration: float = 0.0
    live: bool = True
    encryption: str = "NONE"
    drm: bool = False
    errors: list = field(default_factory=list)


def parse(text: str, base_url: str) -> HlsInfo:
    lines = [l.strip() for l in text.lstrip("﻿").splitlines() if l.strip()]
    if not lines or not lines[0].startswith("#EXTM3U"):
        return HlsInfo("invalido", errors=["falta #EXTM3U"])
    if any(l.startswith("#EXT-X-STREAM-INF") for l in lines):
        info = HlsInfo("master")
        pending = None
        for l in lines[1:]:
            if l.startswith("#EXT-X-STREAM-INF:"):
                pending = _attrs(l.split(":", 1)[1])
            elif l.startswith("#EXT-X-SESSION-KEY:"):
                a = _attrs(l.split(":", 1)[1])
                _mark_key(info, a)
            elif not l.startswith("#") and pending is not None:
                res = pending.get("RESOLUTION", "")
                h = int(res.split("x")[1]) if re.fullmatch(r"\d+x\d+", res) else 0
                try:
                    bw = int(pending.get("BANDWIDTH", "0") or 0)
                except ValueError:
                    bw = 0
                info.variants.append(Variant(urljoin(base_url, l), bw, res, pending.get("CODECS", ""), h))
                pending = None
        info.variants.sort(key=lambda v: (v.height, v.bandwidth))
        if not info.variants:
            info.errors.append("master sin variantes")
        return info
    info = HlsInfo("media")
    for l in lines[1:]:
        if l.startswith("#EXT-X-TARGETDURATION:"):
            try:
                info.target_duration = float(l.split(":", 1)[1])
            except ValueError:
                info.errors.append("TARGETDURATION invalido")
        elif l.startswith("#EXT-X-ENDLIST"):
            info.live = False
        elif l.startswith("#EXT-X-KEY:"):
            _mark_key(info, _attrs(l.split(":", 1)[1]))
        elif not l.startswith("#"):
            info.segments.append(urljoin(base_url, l))
    if not info.segments:
        info.errors.append("lista de medios sin segmentos")
    return info


def _mark_key(info: HlsInfo, a: dict):
    method = a.get("METHOD", "NONE")
    if method != "NONE":
        info.encryption = method
    fmt = a.get("KEYFORMAT", "identity")
    if method not in ("NONE", "AES-128") or fmt != "identity":
        info.drm = True


def pick_variant(info: HlsInfo, max_height: int = 1080) -> Variant | None:
    """La mejor variante que no supere max_height; si ninguna informa resolucion, la de menor ancho de banda
    (mas probable de reproducir en hardware antiguo)."""
    if not info.variants:
        return None
    with_h = [v for v in info.variants if v.height]
    if with_h:
        ok = [v for v in with_h if v.height <= max_height]
        return ok[-1] if ok else with_h[0]
    return min(info.variants, key=lambda v: v.bandwidth or 1 << 62)
