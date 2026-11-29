#!/usr/bin/env python3
"""Pruebas de USBTV Installer: protecciones del disco (lsblk simulado) y grabacion en archivo (pendrive virtual)."""
import json, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "usb-creator"))
import usbtv_installer as I

GB = 10**9
def disco(path, tran="usb", rm=True, size=16 * GB, hijos=(), model="SanDisk Cruzer"):
    return {"name": os.path.basename(path), "path": path, "type": "disk", "rm": rm, "hotplug": rm, "tran": tran,
            "size": size, "model": model, "mountpoint": None, "children": list(hijos)}
def part(path, mp=None):
    return {"name": os.path.basename(path), "path": path, "type": "part", "mountpoint": mp}
INFO = {"blockdevices": [
    disco("/dev/nvme0n1", tran="nvme", rm=False, size=512 * GB, hijos=[part("/dev/nvme0n1p1", "/boot/efi"), part("/dev/nvme0n1p2", "/")]),
    disco("/dev/sdb", hijos=[part("/dev/sdb1", "/media/u/PEN")]),
    disco("/dev/sdc", size=2 * GB),
    disco("/dev/sdd", size=2000 * GB, model="WD Elements"),
    disco("/dev/sde", hijos=[part("/dev/sde1", "/home")]),
    disco("/dev/sdf", tran="sata", rm=False)]}
CAT = {"perfil_laboratorio": "pc-x86_64-bios",
       "perfiles": {"pc-x86_64-bios": {"arquitectura": "x86_64", "instrucciones": "Arranque desde USB en BIOS/CSM."}},
       "modelos": [{"id": "pc-lab", "nombre": "PC x86_64 (laboratorio)", "perfil": "pc-x86_64-bios", "estado_arranque": "emulado"},
                   {"id": "pc-real", "nombre": "PC x86_64 verificado", "perfil": "pc-x86_64-bios", "estado_arranque": "real"},
                   {"id": "samsung-un28f4000ag", "nombre": "Samsung UN28F4000AG", "perfil": None, "estado_arranque": "ninguno",
                    "motivo": "sin mecanismo documentado de arranque desde USB"}]}


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.img = os.path.join(self.d, "img")
        open(self.img, "wb").write(os.urandom(3 * 1024 * 1024 + 123))
        self.log = []

    def bloquea(self, ruta, txt, tam=1 * GB):
        with self.assertRaisesRegex(I.Bloqueo, txt):
            I.revisar_disco(INFO, ruta, tam)

    def test_01_disco_del_sistema(self): self.bloquea("/dev/nvme0n1", "USB")
    def test_02_particion_en_vez_de_disco(self): self.bloquea("/dev/sdb1", "particion")
    def test_03_disco_no_usb(self): self.bloquea("/dev/sdf", "USB")
    def test_04_usb_con_home(self): self.bloquea("/dev/sde", "sistema")
    def test_05_demasiado_chico(self): self.bloquea("/dev/sdc", "ocupa", tam=3 * GB)
    def test_06_disco_externo_grande(self): self.bloquea("/dev/sdd", "externo")
    def test_07_inexistente(self): self.bloquea("/dev/sdz", "no aparece")
    def test_08_pendrive_valido(self): self.assertEqual(I.revisar_disco(INFO, "/dev/sdb", GB)["path"], "/dev/sdb")

    def test_09_confirmacion_incorrecta_no_toca_nada(self):
        with self.assertRaisesRegex(I.Bloqueo, "confirmacion"):
            I.confirmar(INFO["blockdevices"][1], "si")
        I.confirmar(INFO["blockdevices"][1], "BORRAR sdb")

    def test_10_modelo_sin_arranque_verificado_se_niega(self):
        with self.assertRaisesRegex(I.Bloqueo, "NO se presenta como instalable"):
            I.grabar(CAT, "samsung-un28f4000ag", self.img, archivo=os.path.join(self.d, "o"), out=self.log.append)
        with self.assertRaisesRegex(I.Bloqueo, "NO se presenta como instalable"):
            I.grabar(CAT, "pc-lab", self.img, archivo=os.path.join(self.d, "o"), out=self.log.append)

    def test_11_grabar_en_archivo_y_verificar(self):
        dst = os.path.join(self.d, "pendrive.img"); inf = os.path.join(self.d, "inf.json")
        r = I.grabar(CAT, "pc-lab", self.img, archivo=dst, laboratorio=True, informe=inf, out=self.log.append)
        self.assertEqual(r["verificacion"], "OK")
        self.assertEqual(open(dst, "rb").read(), open(self.img, "rb").read())
        self.assertTrue(json.load(open(inf))["laboratorio"])

    def test_12_sha_de_catalogo_distinto(self):
        cat = json.loads(json.dumps(CAT)); cat["perfiles"]["pc-x86_64-bios"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(I.Bloqueo, "no coincide con el catalogo"):
            I.grabar(cat, "pc-real", self.img, archivo=os.path.join(self.d, "o"), out=self.log.append)

    def test_13_disco_sin_confirmar_no_escribe(self):
        with self.assertRaisesRegex(I.Bloqueo, "confirmacion"):
            I.grabar(CAT, "pc-real", self.img, disco="/dev/sdb", confirmacion="no", info_discos=INFO, out=self.log.append)

    def test_14_disco_del_sistema_en_grabar(self):
        with self.assertRaisesRegex(I.Bloqueo, "USB"):
            I.grabar(CAT, "pc-real", self.img, disco="/dev/nvme0n1", confirmacion="BORRAR nvme0n1", info_discos=INFO, out=self.log.append)


if __name__ == "__main__":
    unittest.main(verbosity=2)
