#!/usr/bin/env python3
"""Pruebas del motor y del servidor de la interfaz grafica de USBTV Installer.

Todo SIMULADO: los discos vienen de un JSON y la "grabacion" va a un archivo. USBTV_RAIZ (opcional): carpeta con compatibility/compat.json; por defecto la raiz del repositorio.
"""
import base64, http.client, json, os, sys, tempfile, time, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
GUI = os.path.join(HERE, "..", "..", "usb-creator", "installer_gui")
sys.path.insert(0, GUI)
import motor as M
import servidor as S

GB = 10**9


def disco(path, tran="usb", rm=True, size=16 * GB, hijos=(), model="SanDisk Cruzer"):
    return {"name": os.path.basename(path), "path": path, "type": "disk", "rm": rm, "hotplug": rm, "tran": tran,
            "size": size, "model": model, "mountpoint": None, "children": list(hijos)}


def simulacion(tmp, archivo_img=True):
    return {"discos": {"blockdevices": [
                disco("/dev/nvme0n1", tran="nvme", rm=False, size=512 * GB,
                      hijos=[{"path": "/dev/nvme0n1p2", "type": "part", "mountpoint": "/"}]),
                disco("/dev/sdb"),
                disco("/dev/sdc", size=2000 * GB, model="WD Elements"),
                disco("/dev/sde", hijos=[{"path": "/dev/sde1", "type": "part", "mountpoint": "/home"}])]},
            "archivos": {"/dev/sdb": os.path.join(tmp, "pendrive-sdb.img")} if archivo_img else {},
            "volumenes": [{"device": "/dev/sdf1", "disk": "/dev/sdf", "model": "Kingston", "size": 8 * GB, "fstype": "vfat",
                           "mountpoint": os.path.join(tmp, "PENDRIVE"), "label": "PENDRIVE"},
                          {"device": "/dev/sdg1", "disk": "/dev/sdg", "model": "Otro", "size": 8 * GB, "fstype": "ntfs",
                           "mountpoint": os.path.join(tmp, "NTFS"), "label": "NTFS"}]}


RAIZ_REAL = os.environ.get("USBTV_RAIZ") or os.path.abspath(os.path.join(HERE, "..", ".."))


def raiz_de_prueba():
    """Raiz con compat.json real y archivos de relleno para el paquete 'lab-linux-fb' (en el repositorio los
    binarios de launcher/build no se versionan). Solo sirve para probar la copia y la verificacion."""
    r = tempfile.mkdtemp()
    os.makedirs(os.path.join(r, "compatibility"))
    with open(os.path.join(RAIZ_REAL, "compatibility", "compat.json"), "rb") as f, \
         open(os.path.join(r, "compatibility", "compat.json"), "wb") as g:
        g.write(f.read())
    with open(os.path.join(HERE, "..", "..", "usb-creator", "payloads.json"), encoding="utf-8") as f:
        pl = json.load(f)["por_modelo"]["lab-linux-fb"]
    for it in pl["archivos"]:
        dst = os.path.join(r, it["origen"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(b"relleno de prueba " + it["origen"].encode())
    with open(os.path.join(r, "VERSION"), "w") as f:
        f.write("0.0.0-prueba\n")
    return r


class Motor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.raiz = raiz_de_prueba()
        cls.m = M.Motor(raiz=cls.raiz, simulacion=simulacion(cls.tmp))

    def test_01_fabricantes_y_modelos_salen_de_usbtv_core(self):
        fab = [f["nombre"] for f in self.m.fabricantes()]
        self.assertIn("Samsung", fab)
        ids = [x["id"] for x in self.m.modelos_de("Samsung")]
        self.assertIn("samsung-un28f4000-piloto", ids)

    def test_02_tv_piloto_no_se_presenta_como_instalable(self):
        p = self.m.plan("samsung-un28f4000-piloto")
        self.assertEqual(p["tipo"], "ninguno"); self.assertFalse(p["instalable"])

    def test_03_imagen_experimental_para_pc_lab(self):
        p = self.m.plan("usbtv-os-pc-x86_64-lab")
        self.assertEqual(p["tipo"], "imagen"); self.assertTrue(p["experimental"]); self.assertEqual(p["version"], "1.0.0")

    def test_04_paquete_con_archivos_faltantes_no_es_instalable(self):
        p = self.m.plan("samsung-tizen-j-to-t")
        self.assertFalse(p["instalable"]); self.assertTrue(p["faltantes"])

    def test_05_ficha_separa_datos_conocidos_de_desconocidos(self):
        f = self.m.ficha("samsung-un28f4000-piloto")
        self.assertIn("Procesador", f["desconocido"])
        self.assertNotIn("Procesador", f["hardware"])

    def test_06_discos_internos_y_grandes_excluidos(self):
        d = self.m.discos("usbtv-os-pc-x86_64-lab")
        self.assertEqual([x["ruta"] for x in d["aptos"]], ["/dev/sdb"])
        motivos = {x["ruta"]: x["motivo"] for x in d["excluidos"]}
        self.assertIn("USB", motivos["/dev/nvme0n1"]); self.assertIn("externo", motivos["/dev/sdc"])
        self.assertIn("sistema", motivos["/dev/sde"])

    def test_07_volumen_ntfs_excluido_en_modo_archivos(self):
        d = self.m.discos("lab-linux-fb")
        self.assertEqual([x["label"] for x in d["aptos"]], ["PENDRIVE"])

    def test_08_iniciar_rechaza_sin_confirmacion_o_sin_aceptar(self):
        with self.assertRaisesRegex(M.I.Bloqueo, "experimental"):
            self.m.iniciar("usbtv-os-pc-x86_64-lab", "/dev/sdb", "BORRAR sdb", acepto_experimental=False)
        with self.assertRaisesRegex(M.I.Bloqueo, "confirmacion"):
            self.m.iniciar("usbtv-os-pc-x86_64-lab", "/dev/sdb", "BORRAR sdc", acepto_experimental=True)
        with self.assertRaisesRegex(M.I.Bloqueo, "aptos"):
            self.m.iniciar("usbtv-os-pc-x86_64-lab", "/dev/nvme0n1", "BORRAR nvme0n1", acepto_experimental=True)
        with self.assertRaisesRegex(M.I.Bloqueo, "instalable"):
            self.m.iniciar("samsung-un28f4000-piloto", "/dev/sdb", "BORRAR sdb", acepto_experimental=True)

    def test_09_firma_valida_invalida_y_ausente(self):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        tmp = tempfile.mkdtemp()
        man = os.path.join(tmp, "preparar.json")
        raw = open(self.m.manifiesto_path, "rb").read(); open(man, "wb").write(raw)
        k = Ed25519PrivateKey.generate()
        pub = k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        m = M.Motor(raiz=self.raiz, simulacion=simulacion(tmp))
        m.manifiesto_path = man
        m.claves = [{"id": "lab-prueba", "uso": "laboratorio", "publica_b64": base64.b64encode(pub).decode()}]
        self.assertEqual(m.verificar_manifiesto()["firma"], "ausente")
        open(man + ".sig", "w").write(base64.b64encode(k.sign(raw)).decode())
        self.assertEqual(m.verificar_manifiesto()["firma"], "valida")
        open(man, "wb").write(raw.replace(b"1.0.0", b"1.0.9"))          # manifiesto alterado
        self.assertEqual(m.verificar_manifiesto()["firma"], "invalida")
        with self.assertRaisesRegex(M.I.Bloqueo, "firma invalida"):
            m.iniciar("lab-linux-fb", os.path.join(tmp, "PENDRIVE"), "COPIAR", acepto_experimental=True)

    def test_09b_manifiesto_publicado_firmado_con_la_clave_de_produccion(self):
        """Si alguien cambia preparar.json sin volver a firmarlo, esta prueba falla."""
        r = M.Motor(raiz=self.raiz, simulacion=simulacion(self.tmp)).verificar_manifiesto()
        self.assertEqual(r["firma"], "valida", r)
        self.assertEqual(r["clave"], "usbtv-prod-2026")

    def test_10_modo_archivos_copia_y_verifica(self):
        tmp = tempfile.mkdtemp()
        m = M.Motor(raiz=self.raiz, simulacion=simulacion(tmp))
        m.cache = os.path.join(tmp, "cache")
        dst = os.path.join(tmp, "PENDRIVE")
        m.iniciar("lab-linux-fb", dst, "COPIAR", acepto_experimental=True)
        for _ in range(200):
            if m.progreso()["estado"] != "trabajando":
                break
            time.sleep(0.05)
        t = m.progreso()
        self.assertEqual(t["estado"], "listo", t)
        self.assertTrue(os.path.exists(os.path.join(dst, "resmart", "SHA256SUMS")))
        self.assertTrue(os.path.exists(t["resultado"]["archivo_instrucciones"]))

    def test_11_recuperacion_e_instrucciones(self):
        r = self.m.recuperacion("usbtv-os-pc-x86_64-lab")["pasos"]
        self.assertTrue(any("retire el pendrive" in p for p in r))
        self.assertIn("PRUEBA EXPERIMENTAL", self.m.instrucciones("usbtv-os-pc-x86_64-lab"))

    def test_12_diagnostico(self):
        d = self.m.diagnostico()
        self.assertTrue(d["simulacion"]); self.assertIn("lsblk", d["herramientas"])


class Windows(unittest.TestCase):
    """Get-Disk simulado (la funcion de lectura real no se pudo probar en Windows)."""
    def test_19_get_disk_normalizado(self):
        I = M.I
        info = I.normalizar_windows([
            {"Number": 0, "FriendlyName": "NVMe SSD", "BusType": "NVMe", "Size": 512 * GB, "IsBoot": True, "IsSystem": True},
            {"Number": 1, "FriendlyName": "USB disco de arranque", "BusType": "USB", "Size": 32 * GB, "IsBoot": True, "IsSystem": False},
            {"Number": 2, "FriendlyName": "SanDisk Ultra", "BusType": 7, "Size": 16 * GB, "IsBoot": False, "IsSystem": False}])
        aptos, rech = M._clasificar(info, GB)
        self.assertEqual([d["path"] for d in aptos], ["\\\\.\\PhysicalDrive2"])
        self.assertEqual(len(rech), 2)
        with self.assertRaisesRegex(I.Bloqueo, "sistema"):
            I.revisar_disco(info, "\\\\.\\PhysicalDrive1", GB)


class Servidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import threading
        cls.srv = S.crear_servidor(M.Motor(raiz=raiz_de_prueba(), simulacion=simulacion(tempfile.mkdtemp())))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port = cls.srv.server_port

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def req(self, path, metodo="GET", token=None, host=None, cuerpo=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        h = {"Host": host or f"127.0.0.1:{self.port}"}
        if token:
            h["X-USBTV-Token"] = token
        if cuerpo is not None:
            h["Content-Type"] = "application/json"
        c.request(metodo, path, body=json.dumps(cuerpo) if cuerpo is not None else None, headers=h)
        r = c.getresponse(); b = r.read(); c.close()
        return r.status, b

    def test_13_api_sin_token_rechazada(self):
        self.assertEqual(self.req("/api/fabricantes")[0], 403)
        self.assertEqual(self.req("/api/preparar", "POST", cuerpo={"id": "x"})[0], 403)

    def test_14_host_distinto_rechazado(self):
        self.assertEqual(self.req("/api/fabricantes", token=self.srv.token, host="evil.example:80")[0], 403)

    def test_15_pagina_exige_token_en_la_direccion(self):
        self.assertEqual(self.req("/")[0], 403)
        st, b = self.req("/?t=" + self.srv.token)
        self.assertEqual(st, 200); self.assertIn(b"USBTV Installer", b)

    def test_16_api_con_token(self):
        st, b = self.req("/api/fabricantes", token=self.srv.token)
        self.assertEqual(st, 200); self.assertTrue(json.loads(b))

    def test_17_preparar_mal_confirmado_devuelve_409(self):
        st, b = self.req("/api/preparar", "POST", self.srv.token,
                         cuerpo={"id": "usbtv-os-pc-x86_64-lab", "destino": "/dev/sdb", "confirmacion": "si", "acepto_experimental": True,
                                 "acepto_privacidad": True})
        self.assertEqual(st, 409); self.assertIn("confirmacion", json.loads(b)["error"])

    def test_17b_sin_aceptar_la_politica_no_se_instala(self):
        st, b = self.req("/api/preparar", "POST", self.srv.token,
                         cuerpo={"id": "usbtv-os-pc-x86_64-lab", "destino": "/dev/sdb", "confirmacion": "BORRAR sdb", "acepto_experimental": True})
        self.assertEqual(st, 409); self.assertIn("privacidad", json.loads(b)["error"])
        st, b = self.req("/api/preparar", "POST", self.srv.token,
                         cuerpo={"id": "usbtv-os-pc-x86_64-lab", "destino": "/dev/sdb", "confirmacion": "BORRAR sdb", "acepto_privacidad": "si"})
        self.assertEqual(st, 409); self.assertIn("privacidad", json.loads(b)["error"])

    def test_17c_politica_disponible_y_completa(self):
        st, b = self.req("/api/politica", token=self.srv.token)
        p = json.loads(b)
        self.assertEqual(st, 200)
        for frase in ("No se envía tu nombre", "no guarda tu dirección IP", "Siguiente", "no continúa", "registro.json"):
            self.assertIn(frase, p["texto"])
        self.assertTrue(p["url"].startswith("https://app.usbtv.win/privacidad"))

    def test_18_no_sirve_archivos_fuera_de_web(self):
        self.assertEqual(self.req("/../motor.py")[0], 404)
        self.assertEqual(self.req("/%2e%2e/motor.py")[0], 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
