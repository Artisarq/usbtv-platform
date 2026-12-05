#!/usr/bin/env python3
"""Construye NotBrowser.apk (componente 21 de USBTV OS) sin el SDK de Google.

Reutiliza el codificador AXML y las herramientas verificadas por SHA-1 (android-all 7.1 para compilar, dalvik-dx 16.0.1)
de platform-adapters/android-tv/build_apk.py. El escritorio web (notbrowser/desktop) va dentro del APK en assets/notbrowser/.
No incluye ningún cliente ni secreto OAuth: la configuración de MI PC se importa en el equipo (DECISIONS.md, D-NB-03).

Uso: build_notbrowser.py --tools DIR --keystore KS --out NotBrowser.apk [--repo RAIZ]
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = "win.usbtv.notbrowser"
FORBIDDEN = [re.compile(rb"[0-9]+-[a-z0-9]{20,}\.apps\.googleusercontent\.com"), re.compile(rb"GOCSPX-[A-Za-z0-9_\-]+"), re.compile(rb"ya29\.[A-Za-z0-9_\-]{10,}"), re.compile(rb"1//[A-Za-z0-9_\-]{20,}")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.abspath(os.path.join(HERE, "..", "..")))
    ap.add_argument("--tools", required=True); ap.add_argument("--keystore", required=True)
    ap.add_argument("--storepass", default=os.environ.get("RESMART_STOREPASS", "cambiar-esta-clave"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(a.repo, "platform-adapters", "android-tv"))
    import build_apk as B
    B.ATTR.update({"launchMode": 0x0101001D, "allowBackup": 0x01010280, "stateNotNeeded": 0x01010016})
    E, at = B.Elem, B.a
    ver = json.load(open(os.path.join(a.repo, "notbrowser", "VERSION.json")))
    cfg = 0x10 | 0x20 | 0x40 | 0x80 | 0x400 | 0x800  # keyboard|keyboardHidden|navigation|orientation|screenSize|smallestScreenSize
    man = E("manifest", [at("versionCode", ver["version_code"]), at("versionName", ver["version"]), at("package", PKG, False)], [
        E("uses-sdk", [at("minSdkVersion", 23), at("targetSdkVersion", 25)]),
        E("uses-permission", [at("name", "android.permission.INTERNET")]),
        E("uses-permission", [at("name", "android.permission.ACCESS_NETWORK_STATE")]),
        E("uses-feature", [at("name", "android.software.leanback"), at("required", False)]),
        E("uses-feature", [at("name", "android.hardware.touchscreen"), at("required", False)]),
        E("application", [at("label", "NotBrowser"), at("hardwareAccelerated", True), at("allowBackup", False), at("usesCleartextTraffic", True)], [
            E("activity", [at("name", PKG + ".NotBrowserActivity"), at("label", "NotBrowser"), at("exported", True),
                           at("launchMode", 2), at("configChanges", ("hex", cfg))], [
                E("intent-filter", [], [
                    E("action", [at("name", "android.intent.action.MAIN")]),
                    E("category", [at("name", "android.intent.category.LAUNCHER")]),
                    E("category", [at("name", "android.intent.category.LEANBACK_LAUNCHER")]),
                ]),
                # contrato Launcher -> NotBrowser: intent local con extra "url" opcional (solo http/https)
                E("intent-filter", [], [
                    E("action", [at("name", PKG + ".OPEN")]),
                    E("category", [at("name", "android.intent.category.DEFAULT")]),
                ]),
            ]),
        ]),
    ])
    tools = B.fetch_tools(a.tools)
    work = tempfile.mkdtemp(prefix="notbrowser-")
    classes = os.path.join(work, "classes"); os.makedirs(classes)
    src = os.path.join(HERE, "src")
    srcs = sorted(os.path.join(d, f) for d, _, fs in os.walk(src) for f in fs if f.endswith(".java"))
    subprocess.run(["javac", "--release", "8", "-nowarn", "-encoding", "UTF-8", "-cp", tools["android-all.jar"], "-d", classes] + srcs, check=True)
    dex = os.path.join(work, "classes.dex")
    subprocess.run(["java", "-cp", tools["dx.jar"], "com.android.dx.command.Main", "--dex", "--min-sdk-version=23", "--output=" + dex, classes], check=True)
    desk = os.path.join(a.repo, "notbrowser", "desktop")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    n_assets = 0
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("AndroidManifest.xml", B.encode_axml(man)); z.write(dex, "classes.dex")
        for d, _, fs in sorted(os.walk(desk)):
            for f in sorted(fs):
                p = os.path.join(d, f); rel = os.path.relpath(p, desk).replace(os.sep, "/")
                data = open(p, "rb").read()
                for pat in FORBIDDEN:
                    if pat.search(data): raise SystemExit("posible credencial OAuth en " + rel + ": no se empaqueta")
                z.writestr("assets/notbrowser/" + rel, data); n_assets += 1
    if not os.path.exists(a.keystore):
        subprocess.run(["keytool", "-genkeypair", "-keystore", a.keystore, "-storepass", a.storepass, "-keypass", a.storepass,
                        "-alias", "resmart", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000", "-dname", "CN=USBTV"], check=True, capture_output=True)
    subprocess.run(["jarsigner", "-sigalg", "SHA256withRSA", "-digestalg", "SHA-256", "-keystore", a.keystore,
                    "-storepass", a.storepass, a.out, "resmart"], check=True, capture_output=True)
    # comprobación final: ni el dex ni los assets llevan credenciales
    blob = open(a.out, "rb").read()
    with zipfile.ZipFile(a.out) as z:
        for n in z.namelist():
            data = z.read(n)
            for pat in FORBIDDEN:
                if pat.search(data): raise SystemExit("credencial detectada en " + n)
    shutil.rmtree(work)
    print("APK:", a.out, os.path.getsize(a.out), "bytes,", n_assets, "assets, sha256", hashlib.sha256(blob).hexdigest())


if __name__ == "__main__":
    main()
