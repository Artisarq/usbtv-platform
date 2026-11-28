"""Lectura segura de guias XMLTV.

xml.etree de la biblioteca estandar no resuelve entidades externas, pero si expande entidades
internas (riesgo de 'billion laughs'). Por eso se rechaza cualquier documento con DOCTYPE o ENTITY
antes de analizarlo, y se limita el tamano.
"""
from __future__ import annotations

import datetime as dt
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass

MAX_BYTES = 32 * 1024 * 1024


@dataclass
class Programme:
    channel: str
    start: dt.datetime
    stop: dt.datetime | None
    title: str
    desc: str = ""


def _ts(s: str):
    m = re.match(r"(\d{14})\s*([+-]\d{4})?", s or "")
    if not m:
        return None
    t = dt.datetime.strptime(m.group(1), "%Y%m%d%H%M%S")
    if m.group(2):
        sign = 1 if m.group(2)[0] == "+" else -1
        off = dt.timedelta(hours=int(m.group(2)[1:3]), minutes=int(m.group(2)[3:5])) * sign
        t = t.replace(tzinfo=dt.timezone(off))
    else:
        t = t.replace(tzinfo=dt.timezone.utc)
    return t


def parse(data: bytes):
    if len(data) > MAX_BYTES:
        raise ValueError("XMLTV demasiado grande")
    head = data[:4096].upper()
    if b"<!DOCTYPE" in head or b"<!ENTITY" in data.upper():
        raise ValueError("XMLTV con DOCTYPE/ENTITY rechazado por seguridad")
    root = ET.fromstring(data)
    channels = {}
    for c in root.findall("channel"):
        cid = c.get("id", "")
        dn = c.findtext("display-name", default="")
        icon = c.find("icon")
        channels[cid] = {"name": dn, "icon": icon.get("src", "") if icon is not None else ""}
    progs = []
    for p in root.findall("programme"):
        start = _ts(p.get("start", ""))
        if not start:
            continue
        progs.append(Programme(p.get("channel", ""), start, _ts(p.get("stop", "")),
                               p.findtext("title", default="")[:300], p.findtext("desc", default="")[:2000]))
    progs.sort(key=lambda x: (x.channel, x.start))
    return channels, progs


def now_next(progs, channel_id: str, now: dt.datetime | None = None):
    now = now or dt.datetime.now(dt.timezone.utc)
    cur = nxt = None
    for p in progs:
        if p.channel != channel_id:
            continue
        if p.start <= now and (p.stop is None or now < p.stop):
            cur = p
        elif p.start > now and nxt is None:
            nxt = p
    return cur, nxt
