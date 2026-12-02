#!/usr/bin/env python3
"""Pruebas del asistente Preparar USB y del soporte macOS (diskutil simulado). Todo es SIMULADO: no se toca ningun disco
real; la grabacion se hace sobre un archivo que hace de pendrive."""
import hashlib, io, json, lzma, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "usb-creator"))
import usbtv_installer as I
import preparar_usb as P

GB = 10**9

# --- macOS: salida de diskutil reducida a los campos que usa el instalador (formato de diskutil list/info -plist)
LISTA_MAC = {"AllDisksAndPartitions": [
    {"DeviceIdentifier": "disk0", "Size": 500 * GB, "Partitions": [{"DeviceIdentifier": "disk0s1", "MountPoint": None},
                                                                  {"DeviceIdentifier": "disk0s2", "MountPoint": None}]},
    {"DeviceIdentifier": "disk4", "Size": 16 * GB, "Partitions": [{"DeviceIdentifier": "disk4s1", "MountPoint": "/Volumes/PEN"}]},
    {"DeviceIdentifier": "disk5", "Size": 1000 * GB, "Partitions": [{"DeviceIdentifier": "disk5s1", "MountPoint": "/Volumes/Respaldo"}]},
    {"DeviceIdentifier": "disk6", "Size": 64 * GB, "Partitions": [{"DeviceIdentifier": "disk6s2"}]},
    {"DeviceIdentifier": "disk7", "Size": 32 * GB, "Partitions": []},
]}
INFOS_MAC = {
    "disk0": {"BusProtocol": "Apple Fabric", "Internal": True, "Removable": False, "MediaName": "APPLE SSD"},
    "disk4": {"BusProtocol": "USB", "Internal": False, "Removable": True, "Ejectable": True, "MediaName": "SanDisk Ultra"},
    "disk5": {"BusProtocol": "USB", "Internal": False, "Removable": False, "Ejectable": True, "MediaName": "WD Elements"},
    "disk6": {"BusProtocol": "USB", "Internal": False, "Removable": True, "Ejectable": True, "MediaName": "Kingston (arranque)"},
    "disk7": {"BusProtocol": "Thunderbolt", "Internal": False, "Removable": False, "Ejectable": True, "MediaName": "SSD TB"},
}
# Mac arrancado desde un pendrive USB (disk6): el '/' esta en el contenedor APFS disk8, cuyo disco fisico es disk6s2
RAIZ_MAC = {"DeviceIdentifier": "disk8s1", "ParentWholeDisk": "disk8", "APFSPhysicalStores": [{"APFSPhysicalStore": "disk6s2"}]}


def lsblk_disco(path, tran="usb", rm=True, size=16 * GB, hijos=(), model="SanDisk Cruzer"):
    return {"name": os.path.basename(path), "path": path, "type": "disk", "rm": rm, "hotplug": rm, "tran": tran,
            "size": size, "model": model, "mountpoint": None, "children": list(hijos)}


class MacOS(unittest.TestCase):
    def setUp(self):
        self.sis = I.discos_sistema_macos(RAIZ_MAC)
        self.info = I.normalizar_macos(LISTA_MAC, INFOS_MAC, self.sis)

    def test_01_disco_fisico_del_sistema_por_apfs(self):
        self.assertIn("disk6", self.sis)

    def test_02_interno_excluido(self):
        with self.assertRaisesRegex(I.Bloqueo, "USB"):
            I.revisar_disco(self.info, "/dev/disk0", GB)

    def test_03_usb_que_contiene_el_sistema_excluido(self):
        with self.assertRaisesRegex(I.Bloqueo, "sistema"):
            I.revisar_disco(self.info, "/dev/disk6", GB)

    def test_04_disco_externo_grande_excluido(self):
        with self.assertRaisesRegex(I.Bloqueo, "externo"):
            I.revisar_disco(self.info, "/dev/disk5", GB)

    def test_05_thunderbolt_excluido(self):
        with self.assertRaisesRegex(I.Bloqueo, "USB"):
            I.revisar_disco(self.info, "/dev/disk7", GB)

    def test_06_pendrive_usb_apto(self):
        self.assertEqual(I.revisar_disco(self.info, "/dev/disk4", GB)["model"], "SanDisk Ultra")

    def test_07_solo_un_apto_en_la_lista(self):
        aptos, rech = P.clasificar(self.info, 2 * GB, 256)
        self.assertEqual([d["path"] for d in aptos], ["/dev/disk4"])
        self.assertEqual(len(rech), 4)

    def test_08_macos_bloqueado_sin_bandera(self):
        d = tempfile.mkdtemp(); img = os.path.join(d, "i"); open(img, "wb").write(b"x" * 1000)
        cat = {"perfil_laboratorio": "p", "perfiles": {"p": {"arquitectura": "x86_64"}}, "modelos": [{"id": "m", "nombre": "m", "perfil": "p", "estado_arranque": "real"}]}
        real = sys.platform
        try:
            sys.platform = "darwin"
            with self.assertRaisesRegex(I.Bloqueo, "experimental"):
                I.grabar(cat, "m", img, disco="/dev/disk4", info_discos=self.info, out=lambda *_: None)
        finally:
            sys.platform = real


class Asistente(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.datos = os.urandom(2 * 1024 * 1024 + 77)
        self.img = os.path.join(self.d, "usbtv-test.img"); open(self.img, "wb").write(self.datos)
        self.xz = self.img + ".xz"
        with lzma.open(self.xz, "wb") as f:
            f.write(self.datos)
        sha = lambda b: hashlib.sha256(b).hexdigest()
        self.man = {"version": "test", "modelo": "pc-x86_64-bios-usb",
                    "imagen": {"url": "http://127.0.0.1:9/no-existe", "archivo": "usbtv-test.img.xz",
                               "sha256_comprimida": sha(open(self.xz, "rb").read()), "sha256_img": sha(self.datos),
                               "bytes_img": len(self.datos)}}
        self.log = []

    def test_09_descomprime_xz_y_verifica(self):
        img = P.preparar_imagen(self.man, self.xz, os.path.join(self.d, "cache"), self.log.append)
        self.assertEqual(open(img, "rb").read(), self.datos)

    def test_10_comprimida_alterada_se_rechaza(self):
        malo = os.path.join(self.d, "malo.img.xz")
        with lzma.open(malo, "wb") as f:
            f.write(self.datos[:-1] + b"\0")
        with self.assertRaisesRegex(I.Bloqueo, "no coincide"):
            P.preparar_imagen(self.man, malo, os.path.join(self.d, "cache"), self.log.append)

    def test_11_descarga_fallida_no_sigue(self):
        with self.assertRaisesRegex(I.Bloqueo, "no se pudo descargar"):
            P.preparar_imagen(self.man, None, os.path.join(self.d, "cache2"), self.log.append)

    def test_12_eleccion_vacia_o_invalida_cancela(self):
        aptos = [lsblk_disco("/dev/sdb")]
        for t in ("", "0", "2", "sdb", "1; rm"):
            with self.assertRaises(I.Bloqueo):
                P.elegir(aptos, entrada=lambda _p, t=t: t, out=self.log.append)
        self.assertEqual(P.elegir(aptos, entrada=lambda _p: "1", out=self.log.append)["path"], "/dev/sdb")

    def test_13_sin_pendrives_aptos(self):
        with self.assertRaisesRegex(I.Bloqueo, "ningun pendrive"):
            P.elegir([], entrada=lambda _p: "1", out=self.log.append)

    def test_14_listar_muestra_excluidos_con_motivo(self):
        info = {"blockdevices": [lsblk_disco("/dev/nvme0n1", tran="nvme", rm=False, size=512 * GB),
                                 lsblk_disco("/dev/sdb")]}
        man = os.path.join(self.d, "m.json"); json.dump(self.man, open(man, "w"))
        rc = P.main(["--manifiesto", man, "--listar"], out=self.log.append, info_discos=info)
        self.assertEqual(rc, 0)
        txt = "\n".join(self.log)
        self.assertIn("APTO       /dev/sdb", txt)
        self.assertIn("EXCLUIDO   /dev/nvme0n1", txt)

    def test_15_flujo_completo_hasta_la_confirmacion_incorrecta(self):
        """Elige el pendrive, pero escribe mal la confirmacion: debe bloquear antes de escribir nada."""
        info = {"blockdevices": [lsblk_disco("/dev/sdb")]}
        man = os.path.join(self.d, "m.json"); json.dump(self.man, open(man, "w"))
        cat = os.path.join(self.d, "cat.json")
        json.dump({"perfil_laboratorio": "p", "perfiles": {"p": {"sha256": self.man["imagen"]["sha256_img"], "instrucciones": ""}},
                   "modelos": [{"id": "pc-x86_64-bios-usb", "nombre": "PC lab", "perfil": "p", "estado_arranque": "emulado"}]},
                  open(cat, "w"))
        respuestas = iter(["1", "BORRAR sdc"])
        rc = P.main(["--manifiesto", man, "--catalogo", cat, "--imagen", self.xz, "--cache", os.path.join(self.d, "c3"),
                     "--informe", os.path.join(self.d, "inf.json")],
                    entrada=lambda _p: next(respuestas), out=self.log.append, info_discos=info)
        self.assertEqual(rc, 4)
        self.assertIn("confirmacion incorrecta", "\n".join(self.log))
        self.assertFalse(os.path.exists(os.path.join(self.d, "inf.json")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
