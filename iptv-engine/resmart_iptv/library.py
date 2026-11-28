"""Biblioteca de canales: importa fuentes, clasifica, deduplica, favoritos y persistencia en USB."""
from __future__ import annotations

import json
import os

from . import classify as _cls
from .m3u import Channel, dedupe, parse_m3u, to_m3u
from .net import ListCache


def _atomic_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


class Library:
    def __init__(self, data_dir: str):
        self.dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.cache = ListCache(os.path.join(data_dir, "cache"))
        self.channels: list[Channel] = []
        self.report: dict = {}
        self.fav_path = os.path.join(data_dir, "favoritos.json")
        self.favorites = self._load_favs()

    def _load_favs(self):
        try:
            with open(self.fav_path, encoding="utf-8") as f:
                v = json.load(f)
            return [str(x) for x in v][:500] if isinstance(v, list) else []
        except (OSError, ValueError):
            return []

    def import_sources(self, sources: list, min_age_s: float = 0):
        """sources: lista de {'name','url'} o {'name','file'}"""
        all_ch, report = [], {"fuentes": []}
        for s in sources:
            entry = {"nombre": s.get("name", ""), "origen": s.get("url") or s.get("file")}
            if s.get("file"):
                with open(s["file"], "rb") as f:
                    body = f.read()
                entry["estado"] = "archivo_local"
            else:
                r = self.cache.get(s["url"], min_age_s=min_age_s)
                entry.update(http=r.status, error=r.error, desde_cache=r.from_cache, ms=round(r.elapsed_ms))
                body = r.body
                if not body:
                    entry["estado"] = "sin_datos"
                    report["fuentes"].append(entry)
                    continue
                entry["estado"] = "ok" if not r.error else "cache_por_error"
            pr = parse_m3u(body, source=s.get("name", ""))
            entry.update(canales=len(pr.channels), rechazados=len(pr.rejected), avisos=pr.warnings)
            all_ch.extend(pr.channels)
            report["fuentes"].append(entry)
        uniq, dups = dedupe(all_ch)
        _cls.classify_all(uniq)
        report["duplicados_eliminados"] = len(dups)
        report["total"] = len(uniq)
        self.channels, self.report = uniq, report
        return report

    def by_category(self):
        out = {}
        for c in self.channels:
            out.setdefault(c.category, []).append(c)
        return out

    def search(self, q):
        return _cls.search(self.channels, q)

    def toggle_favorite(self, url: str) -> bool:
        if url in self.favorites:
            self.favorites.remove(url)
            on = False
        else:
            self.favorites.append(url)
            on = True
        _atomic_json(self.fav_path, self.favorites)
        return on

    def favorite_channels(self):
        idx = {c.url: c for c in self.channels}
        return [idx[u] for u in self.favorites if u in idx]

    def save(self, name="canales"):
        _atomic_json(os.path.join(self.dir, name + ".json"), [c.to_dict() for c in self.channels])
        with open(os.path.join(self.dir, name + ".m3u"), "w", encoding="utf-8") as f:
            f.write(to_m3u(self.channels))
