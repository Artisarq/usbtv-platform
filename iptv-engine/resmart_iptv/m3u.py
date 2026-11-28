"""Importacion robusta de listas M3U / M3U8 extendidas.

Protecciones (seccion 17):
- limite de tamano total, de lineas, de longitud de linea y de canales;
- solo esquemas http/https; el resto se registra como rechazado;
- tolerante a BOM, CRLF, atributos sin comillas y lineas basura;
- nunca lanza excepcion por contenido malformado: devuelve avisos.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field, asdict
from urllib.parse import urlsplit, urlunsplit

MAX_BYTES = 8 * 1024 * 1024
MAX_LINE = 8192
MAX_CHANNELS = 10000
ALLOWED_SCHEMES = ("http", "https")

_ATTR_RE = re.compile(r'([A-Za-z0-9_\-]+)=("([^"]*)"|\'([^\']*)\'|([^\s,]+))')


@dataclass
class Channel:
    name: str
    url: str
    group: str = ""
    tvg_id: str = ""
    tvg_name: str = ""
    tvg_logo: str = ""
    duration: str = "-1"
    attrs: dict = field(default_factory=dict)
    options: list = field(default_factory=list)   # #EXTVLCOPT (se conservan, no se aplican)
    category: str = ""                            # asignada por classify.py
    source: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParseResult:
    channels: list
    warnings: list
    rejected: list   # (linea, motivo)
    header_attrs: dict


def _parse_extinf(line: str):
    body = line[len("#EXTINF:"):]
    # el nombre va tras la ultima coma que no este dentro de comillas
    in_q, cut = None, -1
    for i, ch in enumerate(body):
        if ch in "\"'":
            in_q = None if in_q == ch else (ch if in_q is None else in_q)
        elif ch == "," and in_q is None:
            cut = i
            break
    if cut < 0:
        return body.strip(), {}, "-1"
    head, name = body[:cut], body[cut + 1:]
    parts = head.strip().split(None, 1)
    duration = parts[0] if parts else "-1"
    attrs = {}
    for m in _ATTR_RE.finditer(head):
        val = m.group(3) if m.group(3) is not None else (m.group(4) if m.group(4) is not None else m.group(5))
        attrs[m.group(1).lower()] = val.strip()
    return name.strip(), attrs, duration


def valid_stream_url(url: str) -> tuple[bool, str]:
    try:
        p = urlsplit(url)
    except ValueError:
        return False, "url_invalida"
    if p.scheme.lower() not in ALLOWED_SCHEMES:
        return False, f"esquema_no_permitido:{p.scheme or 'ninguno'}"
    if not p.hostname:
        return False, "sin_host"
    if any(c in url for c in "\r\n\t ") or len(url) > 2048:
        return False, "caracteres_o_longitud_invalidos"
    return True, ""


def parse_m3u(data, source: str = "") -> ParseResult:
    warnings, rejected = [], []
    if isinstance(data, (bytes, bytearray)):
        if len(data) > MAX_BYTES:
            warnings.append(f"lista truncada a {MAX_BYTES} bytes")
            data = data[:MAX_BYTES]
        text = data.decode("utf-8", errors="replace")
    else:
        text = data[:MAX_BYTES]
    text = text.lstrip("﻿")
    lines = text.splitlines()
    header = {}
    if not lines or not lines[0].strip().upper().startswith("#EXTM3U"):
        warnings.append("falta la cabecera #EXTM3U (se intenta continuar)")
    elif lines:
        _, header, _ = _parse_extinf("#EXTINF:" + lines[0].strip()[7:] + ",")
    channels = []
    pending = None
    pending_opts, pending_group = [], ""
    for n, raw in enumerate(lines, 1):
        if len(raw) > MAX_LINE:
            rejected.append((n, "linea_demasiado_larga"))
            pending = None
            continue
        line = raw.strip()
        if not line:
            continue
        if line.upper().startswith("#EXTINF:"):
            if pending is not None:
                rejected.append((n - 1, "extinf_sin_url"))
            pending = _parse_extinf(line)
            pending_opts, pending_group = [], ""
        elif line.upper().startswith("#EXTGRP:"):
            pending_group = line[8:].strip()
        elif line.upper().startswith("#EXTVLCOPT:"):
            pending_opts.append(line[11:].strip())
        elif line.startswith("#"):
            continue
        else:
            if pending is None:
                rejected.append((n, "url_sin_extinf"))
                continue
            ok, why = valid_stream_url(line)
            name, attrs, duration = pending
            pending = None
            if not ok:
                rejected.append((n, why))
                continue
            if len(channels) >= MAX_CHANNELS:
                warnings.append(f"limite de {MAX_CHANNELS} canales alcanzado")
                break
            channels.append(Channel(
                name=name[:200] or attrs.get("tvg-name", "")[:200] or "(sin nombre)",
                url=line,
                group=(attrs.get("group-title") or pending_group)[:100],
                tvg_id=attrs.get("tvg-id", "")[:200],
                tvg_name=attrs.get("tvg-name", "")[:200],
                tvg_logo=attrs.get("tvg-logo", "")[:1024],
                duration=duration,
                attrs=attrs,
                options=pending_opts,
                source=source,
            ))
    if pending is not None:
        rejected.append((len(lines), "extinf_sin_url"))
    return ParseResult(channels, warnings, rejected, header)


def normalize_url(url: str) -> str:
    p = urlsplit(url.strip())
    host = (p.hostname or "").lower()
    port = p.port
    default = {"http": 80, "https": 443}.get(p.scheme.lower())
    netloc = host if (port is None or port == default) else f"{host}:{port}"
    return urlunsplit((p.scheme.lower(), netloc, p.path or "/", p.query, ""))


def normalize_name(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(hd|sd|fhd|uhd|4k|720p|1080p|\(.*?\)|\[.*?\])\b", " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def dedupe(channels: list) -> tuple[list, list]:
    """Elimina duplicados por URL normalizada. Los canales con el mismo nombre y distinta URL
    NO se eliminan: se conservan como fuentes alternativas (campo attrs['alt_of'])."""
    seen_url, first_by_name, out, dups = {}, {}, [], []
    for ch in channels:
        key = normalize_url(ch.url)
        if key in seen_url:
            dups.append((ch, seen_url[key]))
            continue
        seen_url[key] = ch
        nk = normalize_name(ch.name)
        if nk and nk in first_by_name:
            ch.attrs = dict(ch.attrs, alt_of=first_by_name[nk].name)
        else:
            first_by_name[nk] = ch
        out.append(ch)
    return out, dups


def to_m3u(channels: list) -> str:
    def q(v: str) -> str:
        return v.replace('"', "'")
    lines = ["#EXTM3U"]
    for c in channels:
        attrs = []
        if c.tvg_id: attrs.append(f'tvg-id="{q(c.tvg_id)}"')
        if c.tvg_name: attrs.append(f'tvg-name="{q(c.tvg_name)}"')
        if c.tvg_logo: attrs.append(f'tvg-logo="{q(c.tvg_logo)}"')
        if c.group: attrs.append(f'group-title="{q(c.group)}"')
        name = c.name.replace("\n", " ").replace("\r", " ")
        lines.append(f"#EXTINF:{c.duration or -1}{(' ' + ' '.join(attrs)) if attrs else ''},{name}")
        lines.append(c.url)
    return "\n".join(lines) + "\n"
