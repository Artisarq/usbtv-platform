#!/usr/bin/env python3
"""Pruebas de usb-creator/aviso_uso.py (aviso anonimo de pendrive preparado). [SIMULADA]
El "sitio" es un servidor HTTP local; el "pendrive" es una carpeta temporal llamada USBTV_BOOT."""
import http.server, json, os, sys, tempfile, threading, time, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "usb-creator"))
import aviso_uso as A

RECIBIDOS = []


class Falso(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        RECIBIDOS.append({"cuerpo": json.loads(self.rfile.read(int(self.headers["Content-Length"]))), "headers": dict(self.headers)})
        self.send_response(201); self.end_headers(); self.wfile.write(b'{"ok":true}')


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Falso)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}/api/avisos/preparado"

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()

    def setUp(self): RECIBIDOS.clear()

    def test_01_registro_aleatorio(self):
        a, b = A.nuevo_registro("m", "1"), A.nuevo_registro("m", "1")
        self.assertRegex(a["id"], r"^[0-9a-f]{32}$"); self.assertRegex(a["token"], r"^[0-9a-f]{64}$")
        self.assertNotEqual(a["id"], b["id"])

    def test_02_solo_viajan_campos_anonimos(self):
        reg = A.nuevo_registro("samsung-un28f4000-piloto", "1.0.0-alpha.1")
        r = A.enviar_preparado(reg, "macos", url=self.url)
        self.assertTrue(r["enviado"])
        c = RECIBIDOS[0]["cuerpo"]
        self.assertEqual(sorted(c), ["consentimiento", "id", "modelo", "origen", "so", "token", "version_instalador", "version_os"])
        self.assertNotIn(os.path.expanduser("~"), json.dumps(c))  # ninguna ruta local
        self.assertEqual(RECIBIDOS[0]["headers"].get("user-agent") or RECIBIDOS[0]["headers"].get("User-Agent"), "USBTV-Installer")

    def test_03_sin_consentimiento_no_envia_ni_escribe(self):
        d = tempfile.mkdtemp()
        r = A.enviar("m", "1", consentimiento=False, punto_montaje=d)
        self.assertFalse(r["enviado"]); self.assertEqual(RECIBIDOS, []); self.assertEqual(os.listdir(d), [])
        self.assertFalse(A.enviar_preparado(A.nuevo_registro("m", "1", consentimiento=False), url=self.url)["enviado"])
        self.assertEqual(RECIBIDOS, [])

    def test_04_sin_red_no_lanza_y_no_bloquea(self):
        t = time.monotonic()
        r = A.enviar_preparado(A.nuevo_registro("m", "1"), url="http://127.0.0.1:9/nada", timeout=2)
        self.assertFalse(r["enviado"]); self.assertLess(time.monotonic() - t, 5)

    def test_05_escribe_registro_en_pendrive(self):
        boot = os.path.join(tempfile.mkdtemp(), "USBTV_BOOT"); os.makedirs(boot)
        with mock.patch.object(A, "URL", self.url):
            r = A.enviar("lg-x", "1.0.0-alpha.1", punto_montaje=boot)
        self.assertTrue(r["enviado"])
        reg = json.load(open(os.path.join(boot, "usbtv", "registro.json")))
        self.assertEqual(reg["id"], r["id"]); self.assertTrue(reg["consentimiento"])
        self.assertEqual(RECIBIDOS[0]["cuerpo"]["token"], reg["token"])

    def test_06_no_marca_un_pendrive_anterior(self):
        boot = os.path.join(tempfile.mkdtemp(), "USBTV_BOOT"); os.makedirs(os.path.join(boot, "usbtv"))
        open(os.path.join(boot, "usbtv", "registro.json"), "w").write("{}")
        with mock.patch.object(A, "buscar_volumen_boot", return_value=boot):
            self.assertIsNone(A.esperar_y_marcar(A.nuevo_registro("m", "1"), espera=0))

    def test_07_rufus_avisa_solo_si_aparece_el_pendrive(self):
        with mock.patch.object(A, "buscar_volumen_boot", return_value=None), mock.patch.object(A, "URL", self.url):
            r = A.marcar_y_avisar(A.nuevo_registro("m", "1"), espera=0)
        self.assertFalse(r["enviado"]); self.assertEqual(RECIBIDOS, [])

    def test_08_motor_no_avisa_en_simulacion(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "usb-creator", "installer_gui"))
        import motor as M
        m = M.Motor.__new__(M.Motor); m.simulacion = {"discos": {}}; m.trabajo = {"avisar": True, "resultado": {}, "pasos": []}
        m._avisar("x", "/dev/sdb")
        self.assertFalse(m.trabajo["resultado"]["aviso"]["enviado"]); self.assertEqual(RECIBIDOS, [])


if __name__ == "__main__":
    unittest.main()
