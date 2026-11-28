"""Valida la ESTRUCTURA de ReSmartTV.apk (no lo ejecuta: no hay emulador ni dispositivo Android en el entorno).
Comprueba: manifiesto binario legible por androguard (si esta instalado), firma v1 con jarsigner, DEX valido y
la app web dentro de assets/app/. Uso: python3 tests/android/test_apk.py [ruta.apk]"""
import os, subprocess, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
apk = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "releases/android-tv/ReSmartTV.apk")
res = []
def check(n, c): res.append(("PASS " if c else "FAIL ") + n)
if not os.path.isfile(apk):
    print("SKIP no existe", apk, "(ejecute scripts/build_releases.sh)"); sys.exit(0)
z = zipfile.ZipFile(apk); names = z.namelist()
check("zip contiene AndroidManifest.xml y classes.dex", "AndroidManifest.xml" in names and "classes.dex" in names)
check("DEX con cabecera dex\\n035", z.read("classes.dex")[:8] == b"dex\n035\x00")
check("app web en assets/app (index.html, js/player.js, config.json)",
      all("assets/app/" + f in names for f in ("index.html", "js/player.js", "js/app.js", "config.json")))
check("sin archivos propios de webOS", "assets/app/appinfo.json" not in names)
v = subprocess.run(["jarsigner", "-verify", apk], capture_output=True, text=True)
check("firma v1 verificada por jarsigner", "jar verified" in v.stdout)
try:
    import logging; logging.disable(logging.CRITICAL)
    from loguru import logger; logger.remove()
except Exception:
    pass
try:
    from androguard.core.apk import APK
except ImportError:
    res.append("SKIP androguard no instalado (pip install androguard): no se valida el manifiesto")
else:
    a = APK(apk)
    check("androguard: APK valido", a.is_valid_APK())
    check("paquete cl.resmart.tv", a.get_package() == "cl.resmart.tv")
    check("minSdk 21 / targetSdk 25", (a.get_min_sdk_version(), a.get_target_sdk_version()) == ("21", "25"))
    check("actividad principal cl.resmart.tv.MainActivity", a.get_main_activity() == "cl.resmart.tv.MainActivity")
    check("permiso INTERNET", a.get_permissions() == ["android.permission.INTERNET"])
    x = a.get_android_manifest_axml().get_xml().decode()
    check("categoria LEANBACK_LAUNCHER (Android TV)", "android.intent.category.LEANBACK_LAUNCHER" in x)
    check("leanback no obligatorio", 'android:name="android.software.leanback" android:required="false"' in x)
for r in res: print(r)
f = sum(r.startswith("FAIL") for r in res); print(f"RESUMEN pass={sum(r.startswith('PASS') for r in res)} fail={f}")
sys.exit(1 if f else 0)
