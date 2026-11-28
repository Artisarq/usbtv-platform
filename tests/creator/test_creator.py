"""Pruebas del USB Creator: seguridad de seleccion de unidades (lsblk simulado), copia y SHA-256."""
import json, os, sys, tempfile, unittest
from unittest import mock
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "usb-creator")); sys.path.insert(0, os.path.join(ROOT, "compatibility"))
import resmart_creator as rc
import engine

LSBLK = {"blockdevices": [
  {"name": "nvme0n1", "path": "/dev/nvme0n1", "type": "disk", "rm": False, "hotplug": False, "tran": "nvme", "size": 512e9,
   "children": [{"name": "nvme0n1p2", "path": "/dev/nvme0n1p2", "type": "part", "fstype": "ext4", "mountpoint": "/"}]},
  {"name": "sdb", "path": "/dev/sdb", "type": "disk", "rm": False, "hotplug": False, "tran": "sata", "size": 2e12,
   "children": [{"name": "sdb1", "path": "/dev/sdb1", "type": "part", "fstype": "vfat", "mountpoint": "/mnt/datos"}]},
  {"name": "sdc", "path": "/dev/sdc", "type": "disk", "rm": True, "hotplug": True, "tran": "usb", "size": 8e9, "model": "Pendrive",
   "children": [{"name": "sdc1", "path": "/dev/sdc1", "type": "part", "fstype": "vfat", "mountpoint": "/media/u/USB", "label": "USB"}]},
  {"name": "sdd", "path": "/dev/sdd", "type": "disk", "rm": True, "hotplug": True, "tran": "usb", "size": 16e9,
   "children": [{"name": "sdd1", "path": "/dev/sdd1", "type": "part", "fstype": "vfat", "mountpoint": None}]}]}

class P:
    def __init__(self, out): self.stdout, self.stderr, self.returncode = out, "", 0

def fake_run(cmd):
    if cmd[0] == "lsblk" and "-J" in cmd: return P(json.dumps(LSBLK))
    if cmd[0] == "findmnt": return P("/dev/nvme0n1p2\n")
    if cmd[0] == "lsblk": return P("nvme0n1\n")
    raise AssertionError(cmd)

class TestDevices(unittest.TestCase):
    def test_only_mounted_usb_removable(self):
        with mock.patch.object(rc, "_run", fake_run):
            d = rc.list_devices_linux()
        self.assertEqual([x["mountpoint"] for x in d], ["/media/u/USB"])

class TestPrepare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        con = engine.init_db(os.path.join(tempfile.mkdtemp(), "c.db"))
        cls.models = {m["id"]: m for m in engine.all_models(con)}
    def test_refuses_ntfs(self):
        with self.assertRaises(rc.CreatorError):
            rc.prepare(self.models["lab-linux-fb"], tempfile.mkdtemp(), [], "ntfs", False, True, out=lambda *a: None)
    def test_refuses_unknown_model_payload(self):
        with self.assertRaises(rc.CreatorError):
            rc.prepare(self.models["pend-sony"], tempfile.mkdtemp(), [], "vfat", False, True, out=lambda *a: None)
    def test_prepare_and_verify(self):
        if not os.path.exists(os.path.join(ROOT, "launcher/build/resmart-hello-aarch64")):
            self.skipTest("compile el launcher primero")
        d = tempfile.mkdtemp()
        man = rc.prepare(self.models["lab-linux-fb"], d, [os.path.join(ROOT, "tests/fixtures/ejemplo_cl.m3u")],
                         "vfat", False, True, out=lambda *a: None)
        self.assertEqual(len(man), 8)
        self.assertEqual(rc.verify(d), [])
        with open(os.path.join(d, "resmart/listas/ejemplo_cl.m3u"), "a") as f: f.write("x")
        self.assertEqual(rc.verify(d), ["hash distinto resmart/listas/ejemplo_cl.m3u"])
    def test_overwrite_requires_confirmation(self):
        if not os.path.exists(os.path.join(ROOT, "launcher/build/resmart-hello-aarch64")):
            self.skipTest("compile el launcher primero")
        d = tempfile.mkdtemp()
        rc.prepare(self.models["lab-linux-fb"], d, [], "vfat", False, True, out=lambda *a: None)
        with mock.patch("builtins.input", return_value="no"):
            with self.assertRaises(rc.CreatorError):
                rc.prepare(self.models["lab-linux-fb"], d, [], "vfat", False, False, out=lambda *a: None)

class TestLG(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        con = engine.init_db(os.path.join(tempfile.mkdtemp(), "c.db"))
        cls.models = {m["id"]: m for m in engine.all_models(con)}
    def test_webos_blocked_usb(self):
        with self.assertRaisesRegex(rc.CreatorError, "por red"):
            rc.prepare(self.models["lg-webos-devmode"], tempfile.mkdtemp(), [], "vfat", False, True, out=lambda *a: None)
    def test_netcast_copies_lg_package_tree(self):
        pkg = os.path.join(ROOT, "releases", "lg-netcast", "lgapps")
        if os.path.isdir(pkg):
            self.skipTest("existe un paquete real; no se toca")
        os.makedirs(os.path.join(pkg, "installed", "8"))
        try:
            with open(os.path.join(pkg, "installed", "8", "app.bin"), "wb") as f: f.write(b"paquete-de-prueba")
            d = tempfile.mkdtemp()
            rc.prepare(self.models["lg-netcast-usb-test"], d, [], "vfat", False, True, out=lambda *a: None)
            self.assertTrue(os.path.isfile(os.path.join(d, "lgapps", "installed", "8", "app.bin")))
            self.assertEqual(rc.verify(d), [])
        finally:
            import shutil; shutil.rmtree(os.path.join(ROOT, "releases", "lg-netcast"))
    def test_netcast_missing_package(self):
        with self.assertRaisesRegex(rc.CreatorError, "App Test"):
            rc.prepare(self.models["lg-netcast-usb-test"], tempfile.mkdtemp(), [], "vfat", False, True, out=lambda *a: None)

class TestOrsayAndroid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        con = engine.init_db(os.path.join(tempfile.mkdtemp(), "c.db"))
        cls.models = {m["id"]: m for m in engine.all_models(con)}
    def test_orsay_folder_at_usb_root(self):
        if not os.path.isdir(os.path.join(ROOT, "releases/samsung-orsay/ReSmartTV")):
            self.skipTest("ejecute scripts/build_releases.sh primero")
        d = tempfile.mkdtemp()
        rc.prepare(self.models["samsung-orsay-2012-e"], d, [], "vfat", False, True, out=lambda *a: None)
        for f in ("index.html", "config.xml", "js/player.js", "icon/thumb_106x86.png"):
            self.assertTrue(os.path.isfile(os.path.join(d, "ReSmartTV", f)), f)
        self.assertEqual(rc.verify(d), [])
    def test_android_apk_copied(self):
        if not os.path.isfile(os.path.join(ROOT, "releases/android-tv/ReSmartTV.apk")):
            self.skipTest("ejecute scripts/build_releases.sh primero")
        d = tempfile.mkdtemp()
        rc.prepare(self.models["android-tv-sideload"], d, [], "vfat", False, True, out=lambda *a: None)
        self.assertTrue(os.path.isfile(os.path.join(d, "ReSmartTV.apk")))
    def test_other_brands_blocked(self):
        for m in ("roku-tv-devmode", "panasonic-firefoxos", "philips-nettv", "hisense-vidaa"):
            with self.assertRaises(rc.CreatorError):
                rc.prepare(self.models[m], tempfile.mkdtemp(), [], "vfat", False, True, out=lambda *a: None)

if __name__ == "__main__":
    unittest.main(verbosity=2)
