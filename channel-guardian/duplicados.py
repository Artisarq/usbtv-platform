"""USBTV Guardian - deteccion de canales duplicados.

Dos niveles, ambos deterministas:
  1. URL: la misma direccion escrita de otra forma (mayusculas en el host, puerto por defecto,
     parametros en otro orden, parametros de seguimiento utm_*, barra final, fragmento #).
  2. Contenido: el mismo programa servido desde URLs distintas (espejos, CDN). Se compara la
     huella dHash de un fotograma (calidad.huella). Solo cuenta si ninguna imagen es plana
     (negra o de un color, que daria huellas iguales sin ser el mismo canal), la distancia de
     Hamming es <= UMBRAL_HAMMING y la relacion de aspecto coincide.

En cada grupo se elige un canal canonico (mejor estado, mayor resolucion, menor latencia) y los
demas quedan con 'duplicado_de' apuntando a el. Las listas publicadas solo incluyen el canonico.
"""
from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from calidad import hamming

UMBRAL_HAMMING = 4
_DEFAULT_PORT = {"http": 80, "https": 443}
_SEGUIMIENTO = ("utm_", "fbclid", "gclid")


def normalizar_url(url: str) -> str:
    s = urlsplit(url.strip())
    esquema = s.scheme.lower()
    host = (s.hostname or "").lower()
    puerto = s.port
    netloc = host if puerto in (None, _DEFAULT_PORT.get(esquema)) else f"{host}:{puerto}"
    if s.username:
        netloc = f"{s.username}{':' + s.password if s.password else ''}@{netloc}"
    ruta = s.path or "/"
    if len(ruta) > 1 and ruta.endswith("/"):
        ruta = ruta.rstrip("/")
    q = sorted((k, v) for k, v in parse_qsl(s.query, keep_blank_values=True)
               if not k.lower().startswith(_SEGUIMIENTO))
    return urlunsplit((esquema, netloc, ruta, urlencode(q), ""))


_RANGO = {"funcional": 0, "solo_audio": 1, "solo_video": 2, "sin_contenido": 3, "no_reproduce": 4}


def _clave_preferencia(r: dict):
    alto = ((r.get("medios") or {}).get("video") or {}).get("alto") or 0
    # la latencia se agrupa en tramos de 1 s para que el ruido de red no decida; luego manda el orden de la fuente
    lat = (r.get("connect_ms") or 10 ** 6) // 1000
    return (_RANGO.get(r.get("status"), 9), len(r.get("avisos") or []), -alto, lat, r.get("orden", 10 ** 6), r.get("name", ""))


def _aspecto(r: dict):
    v = (r.get("medios") or {}).get("video") or {}
    if v.get("ancho") and v.get("alto"):
        return round(v["ancho"] / v["alto"], 2)
    return None


def marcar(resultados: list[dict]) -> list[dict]:
    """Agrupa duplicados y escribe en cada resultado: url_normalizada, y si no es el canonico,
    duplicado_de (url del canonico) y duplicado_por ('url' o 'contenido'). Devuelve los grupos."""
    n = len(resultados)
    padre = list(range(n))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    def unir(i, j):
        a, b = raiz(i), raiz(j)
        if a != b:
            padre[b] = a

    por_url = {}
    for i, r in enumerate(resultados):
        r["url_normalizada"] = normalizar_url(r["url"])
        if r["url_normalizada"] in por_url:
            unir(por_url[r["url_normalizada"]], i)
        else:
            por_url[r["url_normalizada"]] = i
    con_huella = [i for i, r in enumerate(resultados)
                  if (r.get("huella") or {}).get("dhash") and not r["huella"].get("plano")]
    for x in range(len(con_huella)):
        for y in range(x + 1, len(con_huella)):
            i, j = con_huella[x], con_huella[y]
            ri, rj = resultados[i], resultados[j]
            if _aspecto(ri) != _aspecto(rj):
                continue
            d = hamming(ri["huella"]["dhash"], rj["huella"]["dhash"])
            if d <= UMBRAL_HAMMING:
                unir(i, j)
    grupos = {}
    for i in range(n):
        grupos.setdefault(raiz(i), []).append(i)
    salida = []
    for miembros in grupos.values():
        if len(miembros) < 2:
            continue
        orden = sorted(miembros, key=lambda k: _clave_preferencia(resultados[k]))
        canon = resultados[orden[0]]
        por = "url" if all(resultados[k]["url_normalizada"] == canon["url_normalizada"] for k in miembros) else "contenido"
        for k in orden[1:]:
            resultados[k]["duplicado_de"] = canon["url"]
            resultados[k]["duplicado_por"] = "url" if resultados[k]["url_normalizada"] == canon["url_normalizada"] else "contenido"
        salida.append({"canonico": canon["url"], "duplicados": [resultados[k]["url"] for k in orden[1:]], "por": por})
    return salida
