#!/usr/bin/env python3
"""Construye USBTVLauncher.apk (pantalla de inicio de USBTV OS) sin el SDK de Google.
Reutiliza el codificador de manifiesto binario y las herramientas verificadas de platforms/android-tv/build_apk.py.
Uso: build_launcher.py --tools DIR --keystore KS --pubkey BASE64 --out USBTVLauncher.apk [--repo RAIZ_ReSmartUSB]"""
import argparse, os, shutil, subprocess, sys, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.abspath(os.path.join(HERE, "..", "..")))
    ap.add_argument("--tools", required=True); ap.add_argument("--keystore", required=True)
    ap.add_argument("--storepass", default=os.environ.get("RESMART_STOREPASS", "cambiar-esta-clave"))
    ap.add_argument("--pubkey", required=True, help="clave publica Ed25519 (base64, 32 bytes) que valida index.json")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(a.repo, "platform-adapters", "android-tv"))
    import build_apk as B
    pkg = "win.usbtv.launcher"
    B.ATTR.update({"launchMode": 0x0101001D, "stateNotNeeded": 0x01010016, "clearTaskOnLaunch": 0x01010015,
                   "authorities": 0x01010018, "grantUriPermissions": 0x0101001B})
    E, at = B.Elem, B.a
    cfg = 0x10 | 0x20 | 0x40 | 0x80 | 0x400
    ver = open(os.path.join(a.repo, "VERSION")).read().strip()
    code = sum(int(x) * m for x, m in zip(ver.split("."), (10000, 100, 1)))
    man = E("manifest", [at("versionCode", code), at("versionName", ver), at("package", pkg, False)], [
        E("uses-sdk", [at("minSdkVersion", 21), at("targetSdkVersion", 25)]),
        E("uses-permission", [at("name", "android.permission.INTERNET")]),
        E("uses-permission", [at("name", "android.permission.ACCESS_NETWORK_STATE")]),
        E("uses-permission", [at("name", "android.permission.READ_EXTERNAL_STORAGE")]),
        E("uses-permission", [at("name", "android.permission.REQUEST_INSTALL_PACKAGES")]),
        E("uses-feature", [at("name", "android.software.leanback"), at("required", False)]),
        E("uses-feature", [at("name", "android.hardware.touchscreen"), at("required", False)]),
        E("application", [at("label", "USBTV"), at("hardwareAccelerated", True), at("usesCleartextTraffic", True)], [
            E("activity", [at("name", pkg + ".MainActivity"), at("label", "USBTV"), at("exported", True),
                           at("launchMode", 2), at("stateNotNeeded", True), at("clearTaskOnLaunch", True),
                           at("screenOrientation", 0), at("configChanges", ("hex", cfg))], [
                E("intent-filter", [], [
                    E("action", [at("name", "android.intent.action.MAIN")]),
                    E("category", [at("name", "android.intent.category.HOME")]),
                    E("category", [at("name", "android.intent.category.DEFAULT")]),
                    E("category", [at("name", "android.intent.category.LAUNCHER")]),
                    E("category", [at("name", "android.intent.category.LEANBACK_LAUNCHER")]),
                ])]),
            # entrega archivos del explorador (solo lectura) al instalador de paquetes y a otras apps
            E("provider", [at("name", pkg + ".FilesProvider"), at("authorities", pkg + ".files"),
                           at("exported", False), at("grantUriPermissions", True)]),
        ])])
    tools = B.fetch_tools(a.tools)
    work = tempfile.mkdtemp(prefix="usbtv-launcher-")
    src = os.path.join(work, "src"); shutil.copytree(os.path.join(HERE, "src"), src)
    mf = os.path.join(src, "win", "usbtv", "launcher", "MainActivity.java")
    t = open(mf, encoding="utf-8").read().replace("@@USBTV_PUBKEY@@", a.pubkey); open(mf, "w", encoding="utf-8").write(t)
    classes = os.path.join(work, "classes"); os.makedirs(classes)
    srcs = [os.path.join(d, f) for d, _, fs in os.walk(src) for f in fs if f.endswith(".java")]
    subprocess.run(["javac", "--release", "8", "-nowarn", "-encoding", "UTF-8", "-cp", tools["android-all.jar"], "-d", classes] + srcs, check=True)
    dex = os.path.join(work, "classes.dex")
    subprocess.run(["java", "-cp", tools["dx.jar"], "com.android.dx.command.Main", "--dex", "--min-sdk-version=21", "--output=" + dex, classes], check=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("AndroidManifest.xml", B.encode_axml(man)); z.write(dex, "classes.dex")
    if not os.path.exists(a.keystore):
        subprocess.run(["keytool", "-genkeypair", "-keystore", a.keystore, "-storepass", a.storepass, "-keypass", a.storepass,
                        "-alias", "resmart", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000", "-dname", "CN=USBTV"], check=True, capture_output=True)
    subprocess.run(["jarsigner", "-sigalg", "SHA256withRSA", "-digestalg", "SHA-256", "-keystore", a.keystore,
                    "-storepass", a.storepass, a.out, "resmart"], check=True, capture_output=True)
    shutil.rmtree(work); print("APK:", a.out, os.path.getsize(a.out), "bytes")

if __name__ == "__main__":
    main()
