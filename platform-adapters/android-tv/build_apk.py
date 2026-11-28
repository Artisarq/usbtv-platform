#!/usr/bin/env python3
"""Construye ReSmartTV.apk (Android TV / Google TV / Fire TV) SIN el SDK de Android de Google.

Por que: el entorno de desarrollo del ciclo 2 no tiene acceso a dl.google.com. Se usan solo artefactos
publicos de Maven Central, verificados con su SHA-1 publicado:
  - org.robolectric:android-all:7.1.0_r7-robolectric-r1  (clases del framework Android 7.1, para compilar)
  - com.jakewharton.android.repackaged:dalvik-dx:16.0.1  (compilador a DEX, Apache-2.0)
El AndroidManifest binario (formato AXML) lo escribe este script. La firma es v1 (JAR) con jarsigner del JDK.

Limitaciones conocidas (ver documentation/limitaciones-y-errores.md):
  - Sin resources.arsc: no hay icono ni banner; el lanzador de Android TV podria no mostrar la app.
    Se puede abrir desde Ajustes > Aplicaciones. Fire TV no se ha investigado con fuentes [pendiente].
  - Firma v1 solamente (valida para targetSdk 25). Para actualizar la app hay que firmar con la MISMA clave.

Uso:
  python3 platforms/android-tv/build_apk.py --app build/apps/webos/ReSmartTV --tools DIR_HERRAMIENTAS \
      --keystore mi-clave.jks --out build/apps/android/ReSmartTV.apk
  (si el keystore no existe, se crea uno nuevo; guardelo: sin el no se pueden publicar actualizaciones)
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MAVEN = "https://repo1.maven.org/maven2/"
ARTIFACTS = {
    "android-all.jar": "org/robolectric/android-all/7.1.0_r7-robolectric-r1/android-all-7.1.0_r7-robolectric-r1.jar",
    "dx.jar": "com/jakewharton/android/repackaged/dalvik-dx/16.0.1/dalvik-dx-16.0.1.jar",
}
VERSION_CODE = 3
VERSION_NAME = "0.3.0"
PACKAGE = "cl.resmart.tv"

# IDs de android.R.attr leidos de android-all 7.1 con: javap -constants 'android.R$attr'
ATTR = {"label": 0x01010001, "name": 0x01010003, "exported": 0x01010010, "screenOrientation": 0x0101001E,
        "configChanges": 0x0101001F, "minSdkVersion": 0x0101020C, "versionCode": 0x0101021B,
        "versionName": 0x0101021C, "targetSdkVersion": 0x01010270, "required": 0x0101028E,
        "hardwareAccelerated": 0x010102D3, "usesCleartextTraffic": 0x010104EC}
ANDROID_NS = "http://schemas.android.com/apk/res/android"
T_STRING, T_INT_DEC, T_INT_HEX, T_BOOL = 0x03, 0x10, 0x11, 0x12


# ------------------------------------------------------------------ herramientas
def fetch_tools(tools_dir: str) -> dict:
    os.makedirs(tools_dir, exist_ok=True)
    out = {}
    for name, path in ARTIFACTS.items():
        dst = os.path.join(tools_dir, os.path.basename(path))
        if not os.path.exists(dst):
            print("descargando", MAVEN + path)
            urllib.request.urlretrieve(MAVEN + path, dst + ".part")
            os.replace(dst + ".part", dst)
        expected = urllib.request.urlopen(MAVEN + path + ".sha1", timeout=30).read().decode().split()[0]
        got = hashlib.sha1(open(dst, "rb").read()).hexdigest()
        if got != expected:
            raise SystemExit(f"SHA-1 distinto para {dst}: {got} != {expected}")
        out[name] = dst
    return out


# ------------------------------------------------------------------ AXML (manifest binario)
class Elem:
    def __init__(self, tag, attrs=None, children=None):
        self.tag, self.attrs, self.children = tag, attrs or [], children or []


def a(name, value, android=True):
    return (name, value, android)


def manifest_tree() -> Elem:
    cfg = 0x10 | 0x20 | 0x40 | 0x80 | 0x400  # keyboard|keyboardHidden|navigation|orientation|screenSize
    return Elem("manifest", [a("versionCode", VERSION_CODE), a("versionName", VERSION_NAME), a("package", PACKAGE, False)], [
        Elem("uses-sdk", [a("minSdkVersion", 21), a("targetSdkVersion", 25)]),
        Elem("uses-permission", [a("name", "android.permission.INTERNET")]),
        Elem("uses-feature", [a("name", "android.software.leanback"), a("required", False)]),
        Elem("uses-feature", [a("name", "android.hardware.touchscreen"), a("required", False)]),
        Elem("application", [a("label", "ReSmart TV"), a("hardwareAccelerated", True), a("usesCleartextTraffic", True)], [
            Elem("activity", [a("name", PACKAGE + ".MainActivity"), a("label", "ReSmart TV"), a("exported", True),
                              a("screenOrientation", 0), a("configChanges", ("hex", cfg))], [
                Elem("intent-filter", [], [
                    Elem("action", [a("name", "android.intent.action.MAIN")]),
                    Elem("category", [a("name", "android.intent.category.LAUNCHER")]),
                    Elem("category", [a("name", "android.intent.category.LEANBACK_LAUNCHER")]),
                ])])])])


def encode_axml(root: Elem) -> bytes:
    # 1) cadenas: primero los nombres de atributo con ID de recurso (en el orden del mapa de recursos)
    res_names, others = [], []

    def walk(e):
        for n, v, android in e.attrs:
            if android and n not in res_names:
                res_names.append(n)
        for c in e.children:
            walk(c)
    walk(root)
    res_names.sort(key=lambda n: ATTR[n])
    strings = list(res_names)

    def sidx(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    for s in (ANDROID_NS, "android"):
        sidx(s)

    def collect(e):
        sidx(e.tag)
        for n, v, android in e.attrs:
            sidx(n)
            if isinstance(v, str):
                sidx(v)
        for c in e.children:
            collect(c)
    collect(root)

    # string pool UTF-16
    data, offsets = b"", []
    for s in strings:
        offsets.append(len(data))
        enc = s.encode("utf-16-le")
        data += struct.pack("<H", len(s)) + enc + b"\x00\x00"
    while len(data) % 4:
        data += b"\x00"
    hdr = 28
    strings_start = hdr + 4 * len(strings)
    pool = struct.pack("<HHIIIIII", 0x0001, hdr, strings_start + len(data), len(strings), 0, 0, strings_start, 0)
    pool += b"".join(struct.pack("<I", o) for o in offsets) + data
    resmap = struct.pack("<HHI", 0x0180, 8, 8 + 4 * len(res_names)) + b"".join(struct.pack("<I", ATTR[n]) for n in res_names)

    NONE = 0xFFFFFFFF
    body = struct.pack("<HHIIIII", 0x0100, 16, 24, 1, NONE, sidx("android"), sidx(ANDROID_NS))

    def emit(e, line=[1]):
        nonlocal body
        attrs = []
        for n, v, android in e.attrs:
            ns = sidx(ANDROID_NS) if android else NONE
            if isinstance(v, bool):
                raw, typ, val = NONE, T_BOOL, (0xFFFFFFFF if v else 0)
            elif isinstance(v, int):
                raw, typ, val = NONE, T_INT_DEC, v
            elif isinstance(v, tuple) and v[0] == "hex":
                raw, typ, val = NONE, T_INT_HEX, v[1]
            else:
                raw, typ, val = sidx(v), T_STRING, sidx(v)
            attrs.append((ATTR.get(n, 0) if android else 0, ns, sidx(n), raw, typ, val))
        attrs.sort(key=lambda x: x[0])  # el parser de Android exige orden por ID de recurso
        line[0] += 1
        chunk = struct.pack("<HHIIIIIHHHHHH", 0x0102, 16, 36 + 20 * len(attrs), line[0], NONE, NONE, sidx(e.tag),
                            20, 20, len(attrs), 0, 0, 0)
        for _, ns, name, raw, typ, val in attrs:
            chunk += struct.pack("<IIIHBBI", ns, name, raw, 8, 0, typ, val)
        body += chunk
        for c in e.children:
            emit(c)
        line[0] += 1
        body += struct.pack("<HHIIIII", 0x0103, 16, 24, line[0], NONE, NONE, sidx(e.tag))

    emit(root)
    body += struct.pack("<HHIIIII", 0x0101, 16, 24, 999, NONE, sidx("android"), sidx(ANDROID_NS))
    # el pool se construyo antes de emitir: verificar que no se agregaron cadenas nuevas
    payload = pool + resmap + body
    assert len(strings) == len(offsets), "cadena nueva agregada despues de construir el pool"
    return struct.pack("<HHI", 0x0003, 8, 8 + len(payload)) + payload


# ------------------------------------------------------------------ construccion
def build(app_dir, tools, keystore, out, storepass):
    work = tempfile.mkdtemp(prefix="resmart-apk-")
    classes = os.path.join(work, "classes")
    os.makedirs(classes)
    srcs = []
    for d, _, fs in os.walk(os.path.join(HERE, "src")):
        srcs += [os.path.join(d, f) for f in fs if f.endswith(".java")]
    # android-all no trae java.lang: se compila con --release 8 (API Java 8 del JDK) y el framework en el classpath
    subprocess.run(["javac", "--release", "8", "-nowarn", "-encoding", "UTF-8",
                    "-cp", tools["android-all.jar"], "-d", classes] + srcs, check=True)
    dex = os.path.join(work, "classes.dex")
    subprocess.run(["java", "-cp", tools["dx.jar"], "com.android.dx.command.Main", "--dex",
                    "--min-sdk-version=21", "--output=" + dex, classes], check=True)
    unsigned = os.path.join(work, "unsigned.apk")
    with zipfile.ZipFile(unsigned, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("AndroidManifest.xml", encode_axml(manifest_tree()))
        z.write(dex, "classes.dex")
        for d, _, fs in os.walk(app_dir):
            for f in fs:
                if f in ("appinfo.json", "icon.png", "largeIcon.png"):
                    continue  # archivos propios de webOS
                p = os.path.join(d, f)
                z.write(p, "assets/app/" + os.path.relpath(p, app_dir).replace(os.sep, "/"))
    if not os.path.exists(keystore):
        subprocess.run(["keytool", "-genkeypair", "-keystore", keystore, "-storepass", storepass, "-keypass", storepass,
                        "-alias", "resmart", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
                        "-dname", "CN=ReSmart USB"], check=True, capture_output=True)
        print("AVISO: se creo un keystore nuevo en", keystore, "- guardelo para firmar actualizaciones")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    shutil.copy(unsigned, out)
    subprocess.run(["jarsigner", "-sigalg", "SHA256withRSA", "-digestalg", "SHA-256", "-keystore", keystore,
                    "-storepass", storepass, out, "resmart"], check=True, capture_output=True)
    shutil.rmtree(work)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True, help="carpeta de la app web ya construida (scripts/build_tv_apps.py)")
    ap.add_argument("--tools", required=True, help="carpeta donde guardar/leer las herramientas de Maven Central")
    ap.add_argument("--keystore", required=True)
    ap.add_argument("--storepass", default=os.environ.get("RESMART_STOREPASS", "cambiar-esta-clave"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--solo-manifest", help="escribe solo el AndroidManifest.xml binario en esta ruta (pruebas)")
    a_ = ap.parse_args(argv)
    if a_.solo_manifest:
        open(a_.solo_manifest, "wb").write(encode_axml(manifest_tree()))
        return 0
    tools = fetch_tools(a_.tools)
    out = build(a_.app, tools, a_.keystore, a_.out, a_.storepass)
    print("APK:", out, os.path.getsize(out), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
