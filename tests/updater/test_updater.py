#!/usr/bin/env python3
"""Pruebas del gestor de actualizaciones firmadas (USBTV Update) con claves de LABORATORIO generadas al vuelo."""
import base64, json, os, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "core", "updater"))
import usbtv_update as U
import ed25519_puro
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def keypair(d, name):
    k = Ed25519PrivateKey.generate()
    pem = os.path.join(d, name + ".pem"); pub = os.path.join(d, name + ".pub")
    open(pem, "wb").write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    open(pub, "w").write(base64.b64encode(k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode())
    return pem, pub


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.pem, self.pub = keypair(self.d, "lab")
        self.pem2, self.pub2 = keypair(self.d, "atacante")
        self.usb = os.path.join(self.d, "usb")
        os.makedirs(self.usb + "/boot"); os.makedirs(self.usb + "/slots/a")
        open(self.usb + "/slots/a/system.img", "wb").write(b"hsqs" + b"A" * 1000)
        open(self.usb + "/boot/slot.env", "w").write("ACTIVE=a\nPREVIOUS=\n")
        json.dump({"arquitectura": "x86_64", "version": "0.4.0", "version_code": 400}, open(self.usb + "/boot/device.json", "w"))

    def tearDown(self):
        shutil.rmtree(self.d)

    def paquete(self, version, code, arch="x86_64", contenido=b"hsqs" + b"B" * 2000, clave=None):
        p = os.path.join(self.d, f"upd-{version}-{arch}")
        os.makedirs(p, exist_ok=True)
        open(os.path.join(p, "system.img"), "wb").write(contenido)
        U.firmar(clave or self.pem, p, version, code, arch)
        return p

    def pubs(self):
        return U.leer_pubs([self.pub])

    def test_01_instala_en_ranura_inactiva(self):
        r = U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb)
        self.assertEqual(r["ranura"], "b")
        self.assertEqual(U.leer_slot(self.usb), {"ACTIVE": "b", "PREVIOUS": "a"})
        self.assertTrue(os.path.exists(self.usb + "/slots/a/system.img"))  # la anterior queda de respaldo

    def test_02_rechaza_archivo_manipulado(self):
        p = self.paquete("0.4.1", 401)
        with open(os.path.join(p, "system.img"), "r+b") as f:
            f.seek(100); f.write(b"X")
        with self.assertRaisesRegex(U.RechazoActualizacion, "SHA-256"):
            U.instalar(p, self.pubs(), self.usb)
        self.assertEqual(U.leer_slot(self.usb)["ACTIVE"], "a")

    def test_03_rechaza_archivo_con_otro_tamano(self):
        p = self.paquete("0.4.1", 401)
        open(os.path.join(p, "system.img"), "ab").write(b"extra")
        with self.assertRaisesRegex(U.RechazoActualizacion, "tamano"):
            U.instalar(p, self.pubs(), self.usb)

    def test_04_rechaza_manifiesto_modificado(self):
        p = self.paquete("0.4.1", 401)
        m = json.load(open(p + "/manifest.json")); m["version_code"] = 999
        open(p + "/manifest.json", "w").write(json.dumps(m, indent=1))
        with self.assertRaisesRegex(U.RechazoActualizacion, "firma"):
            U.instalar(p, self.pubs(), self.usb)

    def test_05_rechaza_firma_de_otra_clave(self):
        p = self.paquete("0.4.1", 401, clave=self.pem2)
        with self.assertRaisesRegex(U.RechazoActualizacion, "firma"):
            U.instalar(p, self.pubs(), self.usb)

    def test_06_rechaza_reversion_a_version_anterior(self):
        U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb)
        with self.assertRaisesRegex(U.RechazoActualizacion, "reversion bloqueada"):
            U.instalar(self.paquete("0.4.0b", 400, contenido=b"hsqs" + b"C" * 10), self.pubs(), self.usb)
        with self.assertRaisesRegex(U.RechazoActualizacion, "reversion bloqueada"):
            U.instalar(self.paquete("0.4.1-repetida", 401, contenido=b"hsqs" + b"D" * 10), self.pubs(), self.usb)

    def test_07_rechaza_otra_arquitectura(self):
        with self.assertRaisesRegex(U.RechazoActualizacion, "arquitectura"):
            U.instalar(self.paquete("0.4.1", 401, arch="arm64"), self.pubs(), self.usb)

    def test_08_min_version(self):
        p = os.path.join(self.d, "upd-min"); os.makedirs(p)
        open(p + "/system.img", "wb").write(b"hsqs1")
        U.firmar(self.pem, p, "0.6.0", 600, "x86_64", minimo=500)
        with self.assertRaisesRegex(U.RechazoActualizacion, "al menos"):
            U.instalar(p, self.pubs(), self.usb)

    def test_09_vuelta_manual(self):
        U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb)
        U.volver(self.usb)
        self.assertEqual(U.leer_slot(self.usb), {"ACTIVE": "a", "PREVIOUS": "b"})

    def test_10_registro(self):
        p = self.paquete("0.4.1", 401)
        open(os.path.join(p, "system.img"), "ab").write(b"x")
        try:
            U.instalar(p, self.pubs(), self.usb)
        except U.RechazoActualizacion:
            pass
        log = open(self.usb + "/boot/update.log").read()
        self.assertIn("RECHAZADA", log)

    def test_11_ed25519_puro_igual_a_cryptography(self):
        k = Ed25519PrivateKey.generate()
        pub = k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        for msg in (b"", b"usbtv", os.urandom(300)):
            s = k.sign(msg)
            self.assertTrue(ed25519_puro.verify(pub, msg, s))
            self.assertFalse(ed25519_puro.verify(pub, msg + b"!", s))
            self.assertFalse(ed25519_puro.verify(pub, msg, s[:-1] + bytes([s[-1] ^ 1])))

    def test_12_cli_codigo_de_salida(self):
        p = self.paquete("0.4.1", 401)
        open(os.path.join(p, "system.img"), "ab").write(b"x")
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "..", "core", "updater", "usbtv_update.py"), "instalar",
                            "--pub", self.pub, "--dir", p, "--usb", self.usb], capture_output=True, text=True)
        self.assertEqual(r.returncode, 3); self.assertIn("RECHAZADA", r.stderr)


    # --- catalogo firmado (core/update/catalogo.py): revocacion, perfiles y vuelta atras bloqueada ---
    def catalogo(self, revocadas=(), plataformas=("pc-x86_64-bios",), bloqueadas=None, clave=None):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "core", "update"))
        import catalogo as C
        cat = {"formato": 1, "serial": 1, "generado": "2026-11-30T00:00:00+00:00", "producto": "USBTV", "componentes": [
            {"id": "usbtv-os", "nombre": "os", "version": "0.4.2", "version_code": 402, "min_version_code": 400,
             "plataformas": list(plataformas), "arquitecturas": ["x86_64"], "versiones_revocadas": list(revocadas),
             "plataformas_bloqueadas": bloqueadas or {}, "paquete": {"sha256": "0" * 64, "bytes": 1, "url": None}}]}
        p = os.path.join(self.d, "catalogo.json")
        json.dump(cat, open(p, "w"))
        C.firmar(clave or self.pem, p)
        return p

    def con_perfil(self, perfil):
        dj = json.load(open(self.usb + "/boot/device.json")); dj["perfil"] = perfil
        json.dump(dj, open(self.usb + "/boot/device.json", "w"))

    def test_13_catalogo_bloquea_version_revocada(self):
        cat = U.leer_catalogo(self.catalogo(revocadas=[401]), self.pubs())
        with self.assertRaisesRegex(U.RechazoActualizacion, "revocada"):
            U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb, cat)
        self.assertEqual(U.leer_slot(self.usb)["ACTIVE"], "a")
        self.assertIn("RECHAZADA", open(self.usb + "/boot/update.log").read())

    def test_14_catalogo_bloquea_perfil(self):
        self.con_perfil("pc-x86_64-uefi")
        cat = U.leer_catalogo(self.catalogo(), self.pubs())
        with self.assertRaisesRegex(U.RechazoActualizacion, "no soportado"):
            U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb, cat)
        self.con_perfil("pc-x86_64-bios")
        cat = U.leer_catalogo(self.catalogo(bloqueadas={"pc-x86_64-bios": "falla de arranque reportada"}), self.pubs())
        with self.assertRaisesRegex(U.RechazoActualizacion, "bloqueado: falla"):
            U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb, cat)
        cat = U.leer_catalogo(self.catalogo(), self.pubs())
        self.assertEqual(U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb, cat)["ranura"], "b")

    def test_15_manifiesto_con_perfiles(self):
        self.con_perfil("pc-x86_64-bios")
        p = os.path.join(self.d, "upd-perf"); os.makedirs(p)
        open(os.path.join(p, "system.img"), "wb").write(b"hsqs" + b"C" * 500)
        U.firmar(self.pem, p, "0.4.1", 401, "x86_64", 0, ["otro-perfil"])
        with self.assertRaisesRegex(U.RechazoActualizacion, "perfil incompatible"):
            U.verificar(p, self.pubs(), self.usb)

    def test_16_vuelta_atras_a_version_revocada(self):
        U.instalar(self.paquete("0.4.1", 401), self.pubs(), self.usb)
        U.instalar(self.paquete("0.4.2", 402, contenido=b"hsqs" + b"D" * 2000), self.pubs(), self.usb)
        cat = U.leer_catalogo(self.catalogo(revocadas=[401]), self.pubs())
        with self.assertRaisesRegex(U.RechazoActualizacion, "revocada"):
            U.volver(self.usb, cat)
        self.assertEqual(U.leer_slot(self.usb)["ACTIVE"], "a")  # 0.4.2 sigue activa (a)
        self.assertEqual(U.volver(self.usb, U.leer_catalogo(self.catalogo(), self.pubs()))["ranura"], "b")

    def test_17_catalogo_con_firma_ajena(self):
        with self.assertRaisesRegex(U.RechazoActualizacion, "catalogo: firma"):
            U.leer_catalogo(self.catalogo(clave=self.pem2), self.pubs())


if __name__ == "__main__":
    unittest.main(verbosity=2)
