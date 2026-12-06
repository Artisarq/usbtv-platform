"""Variables del bloque "Preparar un pendrive" del sitio para la app USBTV Instalador (.dmg / .exe).

website/build.py llama a aplicar() despues de armar los ZIP. Si deploy.yml descargo la version publicada de la app
(GitHub Releases, etiqueta usbtv-instalador-<version>) en releases/instalador/, se comprueba cada archivo contra
SHA256SUMS.txt, se copia a downloads/ y la pagina ofrece el .dmg en macOS y el .exe en Windows. Si no esta publicada,
la pagina sigue ofreciendo los ZIP de siempre: nunca un enlace a algo que no existe.

Los textos son texto plano: build.py los escapa como HTML.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil

LIMITE_PAGES = 25 * 1024 * 1024  # Cloudflare Pages no sirve archivos de mas de 25 MiB
REPO = "https://github.com/Artisarq/usbtv-platform"
# Clave publica minisign de los instaladores (la privada solo en la carpeta local USBTV/secrets y en el secreto de Actions)
MINISIGN_PUB = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minisign-instalador.pub"),
                    encoding="utf-8").read().split()[-1]

ZIP = {
    "windows": ("Descarga Rufus {rufus} desde su sitio oficial, comprueba su SHA-256 y lo abre con la imagen de USBTV ya "
                "cargada. Tú eliges el pendrive en Rufus y pulsas EMPEZAR; Rufus te pide confirmar antes de borrar.",
                "Descargar asistente para Windows ({tam})",
                "Descomprime el ZIP y haz doble clic en USBTV-Installer.cmd (interfaz gráfica, necesita Python 3.8 o "
                "superior). Sin Python, usa windows\\Preparar-USBTV.cmd.", "La grabación en Windows no se ha probado en un PC real."),
    "macos": ("Lista solo pendrives USB externos; el disco interno y el que contiene el sistema quedan fuera. Eliges el "
              "pendrive y escribes BORRAR disk4 (con tu disco) para confirmar. Pide la contraseña del Mac.",
              "Descargar asistente para macOS ({tam})",
              "Descomprime el ZIP, haz clic derecho en USBTV-Installer.command y elige Abrir (macOS avisa porque el "
              "archivo no está firmado). Necesita Python 3 y zstd (brew install zstd).",
              "La grabación en macOS no se ha probado en un Mac real."),
}

NATIVO = {
    "windows": ("Un solo programa. Lo abres, conectas el pendrive y aparece solo. Muestra únicamente pendrives USB (el "
                "disco de Windows nunca aparece), te pide confirmar cuál borrar, graba USBTV OS y lo comprueba "
                "releyéndolo entero. No necesita Rufus ni Python.",
                "Descargar USBTV Instalador para Windows (.exe, {tam})",
                "Windows pide permiso de administrador: hace falta para escribir en el pendrive. El programa no tiene "
                "firma de código (un certificado cuesta dinero), así que SmartScreen muestra «Windows protegió su PC»: "
                "pulsa «Más información» y después «Ejecutar de todas formas». Si tu Windows 11 tiene activado el "
                "Control inteligente de aplicaciones, lo bloquea sin ofrecer esa opción; en ese caso usa el asistente "
                "ZIP de más abajo.",
                "Grabación probada solo en un disco virtual de GitHub Actions (Windows Server), no en un PC con un "
                "pendrive real."),
    "macos": ("Una app dentro de un .dmg. La abres, conectas el pendrive y aparece sola. Muestra únicamente pendrives "
              "USB externos (el disco del Mac nunca aparece), te pide confirmar cuál borrar y tu contraseña del Mac, "
              "graba USBTV OS, lo comprueba releyéndolo y lo expulsa.",
              "Descargar USBTV Instalador para macOS (.dmg, {tam})",
              "Abre el .dmg y arrastra USBTV Instalador a Aplicaciones. La app no está firmada por Apple (la cuenta "
              "de desarrollador cuesta USD 99 al año), así que la primera vez macOS no la deja abrir. En macOS 15 o "
              "posterior: intenta abrirla, cierra el aviso, ve a Ajustes del Sistema › Privacidad y seguridad, baja "
              "hasta el aviso de USBTV Instalador y pulsa «Abrir igualmente». En macOS 14 o anterior: clic derecho "
              "sobre la app › Abrir. Si al grabar macOS no da permiso, la app te lleva a Privacidad y seguridad › "
              "Acceso total al disco para activarla.",
              "Grabación probada solo en un disco virtual de GitHub Actions (macOS), no en un Mac con un pendrive "
              "real."),
}


def tam_legible(n):
    return f"{n / 1024:.0f} KB" if n < 1024 * 1024 else f"{n / 1024 / 1024:.1f} MB"


def leer_publicada(carpeta):
    """{so: {archivo, ruta, sha256, bytes}} de la app publicada, solo con archivos cuyo SHA-256 coincide."""
    sumas = os.path.join(carpeta or "", "SHA256SUMS.txt")
    if not carpeta or not os.path.exists(sumas):
        return {}, {}
    meta = {}
    if os.path.exists(os.path.join(carpeta, "instalador.json")):
        meta = json.load(open(os.path.join(carpeta, "instalador.json"), encoding="utf-8"))
    res = {}
    for linea in open(sumas, encoding="utf-8"):
        partes = linea.split()
        if len(partes) != 2:
            continue
        sha, nombre = partes[0], partes[1].lstrip("*")
        ruta = os.path.join(carpeta, nombre)
        so = ("macos" if nombre.endswith(".dmg") else "windows_arm64" if nombre.endswith("-arm64.exe")
              else "windows" if nombre.endswith(".exe") else None)
        if not so or not os.path.exists(ruta):
            continue
        real = hashlib.sha256(open(ruta, "rb").read()).hexdigest()
        if real != sha:
            raise SystemExit(f"ERROR: {nombre} no coincide con SHA256SUMS.txt de la version publicada")
        res[so] = {"archivo": nombre, "ruta": ruta, "sha256": sha, "bytes": os.path.getsize(ruta),
                   "minisig": os.path.exists(ruta + ".minisig")}
    return res, meta


def publicar_archivo(p, tag, downloads):
    """Copia el instalador (y su .sha256 y .minisig) a downloads/ si cabe en Pages; si no, enlaza a GitHub Releases.
    Devuelve (href del instalador, href de la firma minisign o "")."""
    if p["bytes"] <= LIMITE_PAGES:
        shutil.copy2(p["ruta"], os.path.join(downloads, p["archivo"]))
        with open(os.path.join(downloads, p["archivo"] + ".sha256"), "w") as f:
            f.write(f"{p['sha256']}  {p['archivo']}\n")
        if p.get("minisig"):
            shutil.copy2(p["ruta"] + ".minisig", os.path.join(downloads, p["archivo"] + ".minisig"))
        href = "downloads/" + p["archivo"]
    else:
        href = f"{REPO}/releases/download/{tag}/{p['archivo']}"
    return href, (href + ".minisig" if p.get("minisig") else "")


def aplicar(vars_sitio, carpeta_publicada, downloads):
    """Agrega a vars_sitio: preparar_href_<so>, preparar_desc_<so>, preparar_boton_<so>, preparar_nota_<so>,
    preparar_aviso_<so> y preparar_nativo_<so> ("si"/"no"). Copia el .dmg/.exe a downloads/ si caben en Pages."""
    publicada, meta = leer_publicada(carpeta_publicada)
    tag = meta.get("tag", "")
    for so in ("windows", "macos", "linux"):
        zip_href = "downloads/" + vars_sitio[f"preparar_zip_{so}"]
        vars_sitio[f"preparar_zip_href_{so}"] = zip_href
        vars_sitio[f"preparar_zip_tam_{so}"] = vars_sitio[f"preparar_tam_{so}"]
        if so in publicada:
            p = publicada[so]
            href, firma = publicar_archivo(p, tag, downloads)
            vars_sitio[f"preparar_minisig_{so}"] = firma
            vars_sitio[f"preparar_minisig_hidden_{so}"] = "" if firma else "hidden"
            desc, boton, nota, aviso = NATIVO[so]
            tam = tam_legible(p["bytes"])
            vars_sitio.update({f"preparar_href_{so}": href, f"preparar_tam_{so}": tam,
                               f"preparar_archivo_{so}": p["archivo"], f"preparar_sha256_{so}": p["sha256"],
                               f"preparar_nativo_{so}": "si"})
            if so == "macos" and meta.get("macos_arquitecturas"):
                arqs = meta["macos_arquitecturas"]
                desc += (" Funciona en Mac con Apple Silicon y con Intel." if set(arqs) >= {"arm64", "x86_64"}
                         else " Solo para Mac con Apple Silicon (M1 o posterior)." if arqs == ["arm64"]
                         else f" Arquitectura: {', '.join(arqs)}.")
        elif so in ZIP:
            desc, boton, nota, aviso = ZIP[so]
            tam = vars_sitio[f"preparar_tam_{so}"]
            vars_sitio.update({f"preparar_href_{so}": zip_href, f"preparar_archivo_{so}": vars_sitio[f"preparar_zip_{so}"],
                               f"preparar_nativo_{so}": "no"})
        else:  # linux: sigue con el ZIP
            vars_sitio.update({f"preparar_href_{so}": zip_href, f"preparar_archivo_{so}": vars_sitio[f"preparar_zip_{so}"],
                               f"preparar_nativo_{so}": "no"})
            continue
        vars_sitio[f"preparar_alt_hidden_{so}"] = "" if so in publicada else "hidden"
        vars_sitio.update({f"preparar_desc_{so}": desc.format(rufus=vars_sitio.get("rufus_version", "")),
                           f"preparar_boton_{so}": boton.format(tam=tam), f"preparar_nota_{so}": nota,
                           f"preparar_aviso_{so}": aviso})
    for so in ("windows", "macos"):
        vars_sitio.setdefault(f"preparar_sha256_{so}", "")
        vars_sitio.setdefault(f"preparar_minisig_{so}", "")
        vars_sitio[f"preparar_verif_hidden_{so}"] = "" if vars_sitio[f"preparar_sha256_{so}"] else "hidden"
        vars_sitio.setdefault(f"preparar_minisig_hidden_{so}", "hidden")
    arm = publicada.get("windows_arm64")
    if arm and "windows" in publicada:
        vars_sitio["preparar_href_windows_arm64"] = publicar_archivo(arm, tag, downloads)[0]
        vars_sitio["preparar_tam_windows_arm64"] = tam_legible(arm["bytes"])
        vars_sitio["preparar_arm64_hidden"] = ""
    else:
        vars_sitio.update({"preparar_href_windows_arm64": "", "preparar_tam_windows_arm64": "", "preparar_arm64_hidden": "hidden"})
    vars_sitio["preparar_minisign_pub"] = MINISIGN_PUB
    vars_sitio["preparar_app_version"] = meta.get("version", "")
    return vars_sitio


if __name__ == "__main__":
    import argparse
    import tempfile
    ap = argparse.ArgumentParser(description="Variables del bloque Preparar USB (para pruebas del sitio)")
    ap.add_argument("--zip-vars", required=True, help="preparar-usb.vars.json de empaquetar_preparar.py")
    ap.add_argument("--publicada", help="carpeta con la app publicada (SHA256SUMS.txt, .dmg, .exe)")
    ap.add_argument("--salida", required=True)
    a = ap.parse_args()
    v = aplicar(json.load(open(a.zip_vars, encoding="utf-8")), a.publicada, tempfile.mkdtemp())
    json.dump(v, open(a.salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
