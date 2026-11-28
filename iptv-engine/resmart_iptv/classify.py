"""Clasificacion determinista de canales con prioridad para Chile (seccion 12).

Las reglas se basan en el nombre y el group-title. No afirman nada sobre la disponibilidad
ni la legalidad de una senal: eso lo verifica el Channel Guardian y la revision de fuentes.
"""
from __future__ import annotations

from .m3u import normalize_name

# Nombres normalizados (ver normalize_name) -> categoria. Lista inicial; ampliable.
KNOWN = {
    # nacionales de senal abierta
    "tvn": "nacional", "tvnchile": "nacional", "mega": "nacional", "megatv": "nacional",
    "chilevision": "nacional", "chv": "nacional", "canal13": "nacional", "13": "nacional", "t13": "nacional",
    "lared": "nacional", "tvplus": "nacional",
    # institucionales
    "tvsenado": "institucional", "senadotv": "institucional", "camaratv": "institucional",
    "canaldelacamara": "institucional", "cdtv": "institucional",
    # educativos / culturales / universitarios
    "ntv": "educativo", "uctv": "educativo", "ucvtv": "educativo", "ucv": "educativo",
    "ntvchile": "educativo", "tvneducativa": "educativo", "uchiletv": "educativo",
    # noticias nacionales
    "24horas": "noticias", "canal24horas": "noticias", "cnnchile": "noticias",
}

GROUP_RULES = [
    ("radio", ("radio", "fm", "am ")),
    ("regional", ("regional", "region", "local")),
    ("educativo", ("educa", "cultur", "universit", "infantil")),
    ("institucional", ("institucional", "gobierno", "senado", "camara")),
    ("noticias", ("noticia", "news")),
    ("nacional", ("nacional", "abierta", "chile")),
    ("internacional", ("internacional", "international", "mundo", "world")),
]

ORDER = ["nacional", "regional", "educativo", "institucional", "noticias", "internacional", "radio", "otros"]


def classify(ch) -> str:
    key = normalize_name(ch.name)
    if key in KNOWN:
        return KNOWN[key]
    g = (ch.group or "").lower()
    for cat, words in GROUP_RULES:
        if any(w in g for w in words):
            return cat
    n = ch.name.lower()
    if "radio" in n:
        return "radio"
    return "otros"


def classify_all(channels):
    for c in channels:
        c.category = classify(c)
    channels.sort(key=lambda c: (ORDER.index(c.category) if c.category in ORDER else 99, c.name.lower()))
    return channels


def search(channels, query: str):
    q = normalize_name(query)
    if not q:
        return list(channels)
    return [c for c in channels if q in normalize_name(c.name) or q in normalize_name(c.group)]
