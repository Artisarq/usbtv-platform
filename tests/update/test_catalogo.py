"""Pruebas SIMULADAS de USBTV Update (catalogo firmado de componentes).

- generar: el catalogo real del repositorio se construye desde archivos reales (artifacts.json, ZIP, app)
- firma: claves Ed25519 efimeras creadas en la prueba (nunca la de produccion)
- anti-reproduccion: un catalogo con serial menor que el aceptado se rechaza
- reglas: vectores comunes core/update/vectores.json, evaluados en Python Y en JavaScript (node)
- el cliente JS de las apps verifica una firma hecha en Python y llega a la misma decision
"""
import base64, json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "core", "update"))
import catalogo  # noqa: E402

from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

VECT = json.load(open(os.path.join(ROOT, "core", "update", "vectores.json"), encoding="utf-8"))


def clave(d):
    k = Ed25519PrivateKey.generate()
    p = os.path.join(d, "k.pem")
    open(p, "wb").write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    pub = base64.b64encode(k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()
    return p, pub


class TestCatalogo(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.priv, self.pub = clave(self.d)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def _firmado(self, cat):
        p = os.path.join(self.d, "catalogo.json")
        with open(p, "w") as f:
            json.dump(cat, f)
        catalogo.firmar(self.priv, p)
        return p, open(p, "rb").read(), open(p + ".sig").read()

    def test_generar_desde_el_repositorio(self):
        cat = catalogo.generar(ROOT, os.path.join(ROOT, "core", "update", "componentes.json"))
        ids = {c["id"]: c for c in cat["componentes"]}
        self.assertEqual(set(ids), {"usbtv-os", "usbtv-app-web", "resmart-usb-paquete"})
        arts = json.load(open(os.path.join(ROOT, "releases", "artifacts.json")))["artefactos"]
        os_art = [a for a in arts if a["nombre"] == ids["usbtv-os"]["paquete"]["nombre"]][0]
        self.assertEqual(ids["usbtv-os"]["paquete"]["sha256"], os_art["sha256"])
        app_cfg = json.load(open(os.path.join(ROOT, "platform-adapters", "web-tv", "app", "config.json")))
        self.assertEqual(ids["usbtv-app-web"]["version"], app_cfg["app_version"])
        self.assertEqual(ids["usbtv-app-web"]["validacion"], "simulada")

    def test_firma_y_alteracion(self):
        _, raw, sig = self._firmado(VECT["catalogo"])
        k = base64.b64decode(self.pub)
        self.assertEqual(catalogo.verificar_bytes(raw, sig, [k])["serial"], 100)
        with self.assertRaises(catalogo.CatalogoInvalido):
            catalogo.verificar_bytes(raw.replace(b'"version_code": 500', b'"version_code": 900'), sig, [k])
        with self.assertRaises(catalogo.CatalogoInvalido):
            catalogo.verificar_bytes(raw, "", [k])
        otra = Ed25519PrivateKey.generate().public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        with self.assertRaises(catalogo.CatalogoInvalido):
            catalogo.verificar_bytes(raw, sig, [otra])

    def test_anti_reproduccion(self):
        k = base64.b64decode(self.pub)
        estado = {"serial": 200}
        _, raw, sig = self._firmado(VECT["catalogo"])  # serial 100
        with self.assertRaises(catalogo.CatalogoInvalido):
            catalogo.aceptar(raw, sig, [k], estado)
        estado = {"serial": 50}
        catalogo.aceptar(raw, sig, [k], estado)
        self.assertEqual(estado["serial"], 100)

    def test_validacion_rechaza_vigente_revocada(self):
        cat = json.loads(json.dumps(VECT["catalogo"]))
        cat["componentes"][0]["versiones_revocadas"].append(500)
        with self.assertRaises(catalogo.CatalogoInvalido):
            catalogo.validar(cat)

    def test_vectores_python(self):
        for c in VECT["casos"]:
            r = catalogo.evaluar(VECT["catalogo"], c["componente"], c["plataforma"], c["instalada"], c["arquitectura"])
            self.assertEqual(r["accion"], c["esperado"], (c, r))

    @unittest.skipUnless(shutil.which("node"), "requiere node")
    def test_vectores_y_firma_en_javascript(self):
        p, _, _ = self._firmado(VECT["catalogo"])
        app = os.path.join(ROOT, "platform-adapters", "web-tv", "app", "js")
        script = r"""
const fs = require('fs'), path = require('path');
global.nacl = require(path.join(process.argv[2], 'nacl.min.js'));
global.USBTVLists = require(path.join(process.argv[2], 'usbtv-lists.js'));
const U = require(path.join(process.argv[2], 'usbtv-update.js'));
const V = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const out = { casos: V.casos.map(c => U.evaluar(V.catalogo, c.componente, c.plataforma, c.instalada, c.arquitectura).accion) };
const files = { 'b/catalogo.json': fs.readFileSync(process.argv[4], 'utf8'), 'b/catalogo.json.sig': fs.readFileSync(process.argv[4] + '.sig', 'utf8') };
const mem = {}; const store = (k, v) => v === undefined ? mem[k] : (mem[k] = JSON.parse(JSON.stringify(v)));
const xhr = (u, cb) => files[u] !== undefined ? cb(null, files[u]) : cb('404');
const res = [];
U.comprobar({ base: 'b/', pubkeys: [process.argv[5]], version: '0.4.0', plataforma: 'samsung-tizen' }, xhr, store, r => res.push(r));
files['b/catalogo.json'] = files['b/catalogo.json'].replace('"serial": 100', '"serial": 999');
U.comprobar({ base: 'b/', pubkeys: [process.argv[5]], version: '0.4.0', plataforma: 'samsung-tizen' }, xhr, store, r => res.push(r));
mem.usbtv_update.serial = 1000; files['b/catalogo.json'] = fs.readFileSync(process.argv[4], 'utf8');
U.comprobar({ base: 'b/', pubkeys: [process.argv[5]], version: '0.6.0', plataforma: 'samsung-tizen' }, xhr, store, r => res.push(r));
out.comprobar = res.map(r => [r.estado, r.resultado.accion]);
out.plataformas = [U.detectarPlataforma({ tizen: {} }), U.detectarPlataforma({ webOS: {} }), U.detectarPlataforma({ ReSmartAndroid: {} }),
  U.detectarPlataforma({ Common: { API: {} } }), U.detectarPlataforma({ navigator: { userAgent: 'Mozilla' } })];
console.log(JSON.stringify(out));
"""
        sp = os.path.join(self.d, "t.js")
        with open(sp, "w") as f:
            f.write(script)
        r = subprocess.run(["node", sp, app, os.path.join(ROOT, "core", "update", "vectores.json"), p, self.pub],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["casos"], [c["esperado"] for c in VECT["casos"]])
        (e1, a1), (e2, a2), (e3, a3) = out["comprobar"]
        self.assertTrue(e1.startswith("verificado"), e1); self.assertEqual(a1, "actualizar")
        self.assertTrue(e2.startswith("firma invalida"), e2); self.assertEqual(a2, "actualizar")  # usa el ultimo valido
        self.assertTrue(e3.startswith("catalogo mas antiguo"), e3); self.assertEqual(a3, "mas_nueva_que_catalogo")
        self.assertEqual(out["plataformas"], ["samsung-tizen", "lg-webos", "android-tv", "samsung-orsay", "navegador"])


if __name__ == "__main__":
    unittest.main()
