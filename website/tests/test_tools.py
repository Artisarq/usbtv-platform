"""Pruebas de las herramientas: Guardian -> listas, verificación del sitio y firma de updates.json.
   python3 -m unittest tests/test_tools.py -v
"""
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import guardian_to_listas as g  # noqa: E402
import verify_site  # noqa: E402

AHORA = dt.datetime(2026, 11, 26, 12, 0, tzinfo=dt.timezone.utc)


def canal(cid, url, pais="CL", cats=("noticias",), **kw):
    c = {"id": cid, "nombre": cid.upper(), "url": url, "pais": pais, "categorias": list(cats),
         "autorizacion": {"tipo": "permiso_escrito", "descripcion": "prueba", "evidencia_url": "https://e.example/",
                          "revisado_por": "test", "fecha": "2026-11-01"}}
    c.update(kw)
    return c


class TestGuardianListas(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def _run(self, canales, informe):
        a = os.path.join(self.d, "aut.json")
        json.dump({"canales": canales}, open(a, "w"))
        i = None
        if informe is not None:
            i = os.path.join(self.d, "inf.json")
            json.dump(informe, open(i, "w"))
        return g.generar(a, i, os.path.join(self.d, "listas"), ahora=AHORA)

    def test_sin_informe_listas_vacias(self):
        idx = self._run([canal("ca", "https://a.example/s.m3u8")], None)
        self.assertEqual(idx["canales_publicados"], 0)
        for n in g.LISTAS:
            txt = open(os.path.join(self.d, "listas", n + ".m3u")).read()
            self.assertTrue(txt.startswith("#EXTM3U\n"))
            self.assertNotIn("https://", txt)

    def test_solo_funcional_y_autorizado(self):
        ok = "2026-11-26T10:00:00+00:00"
        inf = {"ejecucion": ok, "canales": [
            {"url": "https://a.example/s.m3u8", "status": "funcional", "checked": ok},
            {"url": "https://b.example/s.m3u8", "status": "caido", "checked": ok},
            {"url": "https://c.example/s.m3u8", "status": "protegido_drm", "checked": ok},
            {"url": "https://noaut.example/s.m3u8", "status": "funcional", "checked": ok},
            {"url": "https://viejo.example/s.m3u8", "status": "funcional", "checked": "2026-10-01T00:00:00+00:00"},
            {"url": "https://ar.example/s.m3u8", "status": "solo_audio", "checked": ok},
            {"url": "https://fr.example/s.m3u8", "status": "funcional", "checked": ok},
        ]}
        canales = [canal("ca", "https://a.example/s.m3u8"), canal("cb", "https://b.example/s.m3u8"),
                   canal("cc", "https://c.example/s.m3u8"), canal("viejo", "https://viejo.example/s.m3u8"),
                   canal("dup", "https://a.example/s.m3u8"),
                   canal("ar", "https://ar.example/s.m3u8", pais="AR", cats=("cultura",)),
                   canal("fr", "https://fr.example/s.m3u8", pais="FR", cats=("educacion",))]
        idx = self._run(canales, inf)
        self.assertEqual(idx["canales_publicados"], 3)
        motivos = {d["id"]: d["motivo"] for d in idx["descartes"]}
        self.assertIn("caido", motivos["cb"]); self.assertIn("protegido_drm", motivos["cc"])
        self.assertIn("antigua", motivos["viejo"]); self.assertIn("duplicada", motivos["dup"])
        leer = lambda n: open(os.path.join(self.d, "listas", n + ".m3u")).read()
        self.assertIn("https://a.example", leer("chile")); self.assertNotIn("noaut", leer("chile"))
        self.assertIn("https://ar.example", leer("latinoamerica")); self.assertNotIn("ar.example", leer("chile"))
        self.assertIn("https://fr.example", leer("internacional")); self.assertIn("fr.example", leer("educacion"))
        self.assertIn("ar.example", leer("cultura"))

    def test_autorizacion_incompleta_rechazada(self):
        c = canal("ca", "https://a.example/s.m3u8"); c["autorizacion"]["evidencia_url"] = ""
        with self.assertRaises(g.ErrorDatos):
            self._run([c], None)

    def test_url_no_https_rechazada(self):
        with self.assertRaises(g.ErrorDatos):
            self._run([canal("ca", "http://a.example/s.m3u8")], None)

    def test_inyeccion_en_nombre(self):
        ok = "2026-11-26T10:00:00+00:00"
        c = canal("ca", "https://a.example/s.m3u8"); c["nombre"] = 'X"\n#EXTINF:-1,malo\nhttps://evil.example'
        self._run([c], {"canales": [{"url": c["url"], "status": "funcional", "checked": ok}]})
        txt = open(os.path.join(self.d, "listas", "chile.m3u")).read()
        self.assertEqual(sum(1 for l in txt.splitlines() if l.startswith("#EXTINF")), 1)
        self.assertFalse(any(l.startswith("https://evil") for l in txt.splitlines()))


class TestVerifySite(unittest.TestCase):
    def test_sitio_construido(self):
        site = os.path.join(HERE, "..", "usbtv")
        self.assertEqual(verify_site.verificar(site), [])

    def test_detecta_hash_alterado(self):
        site = os.path.join(HERE, "..", "usbtv")
        d = tempfile.mkdtemp()
        try:
            shutil.copytree(site, os.path.join(d, "s"))
            u = json.load(open(os.path.join(d, "s", "updates.json")))
            with open(os.path.join(d, "s", u["releases"][0]["path"].lstrip("/")), "ab") as f:
                f.write(b"x")
            errs = verify_site.verificar(os.path.join(d, "s"))
            self.assertTrue(any("SHA-256 NO coincide" in e for e in errs))
            open(os.path.join(d, "s", "assets", "x.js"), "w").write("-----BEGIN PRIVATE KEY-----")
            self.assertTrue(any("clave privada" in e for e in verify_site.verificar(os.path.join(d, "s"))))
        finally:
            shutil.rmtree(d)


class TestVersionesOS(unittest.TestCase):
    """/versiones y updates.json muestran la version vigente de USBTV OS, y los enlaces a releases de GitHub apuntan
    a una etiqueta que sale de una URL de descarga real (antes se armaba usbtv-os-1.0.0, que no existe)."""
    def test_vigente_y_etiquetas(self):
        import glob
        import re
        site = os.path.join(HERE, "..", "usbtv")
        u = json.load(open(os.path.join(site, "updates.json"), encoding="utf-8"))
        vig = u["usbtv_os"]["latest"]["alpha"]
        self.assertTrue(vig)
        self.assertEqual(u["latest"]["usbtv_os_alpha"], vig)
        self.assertIn(vig, u["message"])
        self.assertIn(vig, open(os.path.join(site, "versiones.html"), encoding="utf-8").read())
        etiquetas = {r["url"].split("/download/")[1].split("/")[0] for r in u["usbtv_os"]["releases"]}
        enlaces = set()
        for f in glob.glob(os.path.join(site, "*.html")):
            enlaces |= set(re.findall(r'github\.com/Artisarq/usbtv-platform/releases/tag/([^"#?]+)', open(f, encoding="utf-8").read()))
        self.assertTrue(enlaces)
        self.assertLessEqual(enlaces, etiquetas, enlaces - etiquetas)


class TestFirma(unittest.TestCase):
    def test_firma_y_alteracion(self):
        try:
            import cryptography  # noqa: F401
        except ImportError:
            self.skipTest("cryptography no instalado")
        import sign_updates as s
        d = tempfile.mkdtemp()
        try:
            f = os.path.join(d, "updates.json"); open(f, "w").write('{"a":1}')
            s.keygen(os.path.join(d, "k", "priv.key"), os.path.join(d, "pub"))
            s.sign(os.path.join(d, "k", "priv.key"), f)
            self.assertTrue(s.verify(os.path.join(d, "pub"), f))
            open(f, "w").write('{"a":2}')
            self.assertFalse(s.verify(os.path.join(d, "pub"), f))
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
