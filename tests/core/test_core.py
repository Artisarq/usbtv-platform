"""[SIMULADA] Firma generica y Artifact Manager."""
import base64, json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "core", "sign")); sys.path.insert(0, os.path.join(ROOT, "core", "artifacts"))
import usbtv_sign
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def nueva_clave(d):
    k = Ed25519PrivateKey.generate()
    pem = os.path.join(d, "k.pem")
    open(pem, "wb").write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    pub = base64.b64encode(k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()
    return pem, pub


class Firma(unittest.TestCase):
    def test_firma_y_alteracion(self):
        with tempfile.TemporaryDirectory() as d:
            pem, pub = nueva_clave(d)
            f = os.path.join(d, "updates.json"); open(f, "w").write('{"v":1}')
            self.assertEqual(usbtv_sign.main(["firmar", "--clave", pem, f]), 0)
            self.assertEqual(usbtv_sign.main(["verificar", "--pub", pub, f]), 0)
            open(f, "w").write('{"v":2}')
            self.assertEqual(usbtv_sign.main(["verificar", "--pub", pub, f]), 3)

    def test_otra_clave_rechazada(self):
        with tempfile.TemporaryDirectory() as d:
            pem, _ = nueva_clave(d); os.rename(pem, os.path.join(d, "a.pem"))
            _, pub2 = nueva_clave(d)
            f = os.path.join(d, "m"); open(f, "wb").write(b"x")
            usbtv_sign.main(["firmar", "--clave", os.path.join(d, "a.pem"), f])
            self.assertEqual(usbtv_sign.main(["verificar", "--pub", pub2, f]), 3)

    def test_clave_publica_productiva_bien_formada(self):
        self.assertEqual(len(usbtv_sign.leer_pub(os.path.join(ROOT, "core", "keys", "usbtv-prod-ed25519.pub.b64"))), 32)
        self.assertEqual(usbtv_sign.leer_pub(os.path.join(ROOT, "core", "keys", "usbtv-prod-ed25519.pub.pem")),
                         usbtv_sign.leer_pub(os.path.join(ROOT, "core", "keys", "usbtv-prod-ed25519.pub.b64")))

    def test_repo_sin_claves_privadas(self):
        import re
        pat = re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----\r?\n[A-Za-z0-9+/=]{40,}")
        hallados = []
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
            for fn in files:
                p = os.path.join(base, fn)
                try:
                    if os.path.getsize(p) < 5_000_000 and pat.search(open(p, "rb").read()):
                        hallados.append(p)
                except OSError:
                    pass
        self.assertEqual(hallados, [], "hay claves privadas en el repositorio")


class Artefactos(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); os.environ["USBTV_ARTIFACTS"] = os.path.join(self.d, "artifacts.json")
        import importlib, artifact_manager; self.am = importlib.reload(artifact_manager)
        self.src = os.path.join(self.d, "img.zst"); open(self.src, "wb").write(os.urandom(300_000))

    def reg(self, *extra):
        return self.am.main(["registrar", self.src, "--version", "1.0", "--tipo", "img.zst", *extra])

    def test_partes_y_verificacion(self):
        dest = os.path.join(self.d, "persist")
        self.assertEqual(self.reg("--destino", dest, "--partes", "100K"), 0)
        self.assertEqual(len([f for f in os.listdir(dest) if ".part" in f and not f.endswith(".sha256")]), 3)
        self.assertEqual(self.am.verificar()[0]["estado"], "almacenado")

    def test_detecta_parte_perdida_y_alterada(self):
        dest = os.path.join(self.d, "persist"); self.reg("--destino", dest, "--partes", "100K")
        p = os.path.join(dest, "img.zst.part01")
        with open(p, "r+b") as f: f.write(b"\0")
        self.assertEqual(self.am.verificar()[0]["estado"], "perdido_o_alterado")
        os.remove(p)
        self.assertIn("faltan partes", self.am.verificar()[0]["ubicaciones"][0]["motivo"])

    def test_sha256_solo_no_es_artefacto(self):
        self.reg()  # sin destino: solo metadatos
        self.assertEqual(self.am.verificar()[0]["estado"], "sin_copia_persistente")

    def test_no_reemplaza_en_silencio(self):
        self.reg(); open(self.src, "wb").write(b"otro contenido")
        with self.assertRaises(SystemExit):
            self.reg()

    def test_firma_del_artefacto(self):
        pem, pub = nueva_clave(self.d)
        self.reg("--firmar", "--clave", pem, "--clave-publica", pub)
        art = self.am.load()["artefactos"][0]
        self.assertTrue(usbtv_sign.verificar_bytes(base64.b64decode(pub), bytes.fromhex(art["sha256"]), art["firma"]["sig"]))


if __name__ == "__main__":
    unittest.main()
