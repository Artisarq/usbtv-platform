#!/usr/bin/env python3
"""USBTV Research: identifica el hardware de un TV leyendo el código GPL que publica el fabricante.

Muchos fabricantes publican, por obligación de la GPL, el kernel y el bootloader de cada
modelo, pero no dicen qué SoC usa. El propio código lo revela: arch/<arq>/mach-*,
defconfig, Kconfig y la configuración de U-Boot. Este script lo extrae SIN descomprimir
todo (lee el tar como flujo) y produce un informe JSON con citas de rutas exactas.

  gpl_probe.py pagina URL_PAGINA [--salida informe.json] [--max-mb 900]
  gpl_probe.py tarball RUTA_O_URL [--salida informe.json]

Solo lee archivos públicos. No ejecuta código del fabricante.
"""
from __future__ import annotations

import argparse
import html.parser
import io
import json
import os
import re
import sys
import tarfile
import urllib.parse
import urllib.request

UA = "usbtv-research/1 (+https://usbtv.win)"
KEY_UBOOT = ("CONFIG_CMD_USB", "CONFIG_CMD_FAT", "CONFIG_CMD_EXT2", "CONFIG_USB_STORAGE", "CONFIG_USB_EHCI",
             "CONFIG_BOOTDELAY", "CONFIG_ZERO_BOOTDELAY_CHECK", "CONFIG_SILENT_CONSOLE", "CONFIG_ANDROID",
             "CONFIG_BOOTCOMMAND", "CONFIG_SECURE_BOOT")
KEY_KERNEL = ("CONFIG_ARCH_", "CONFIG_MACH_", "CONFIG_CPU_V", "CONFIG_SMP", "CONFIG_NR_CPUS", "CONFIG_ANDROID",
              "CONFIG_ASHMEM", "CONFIG_USB_", "CONFIG_FB_", "CONFIG_SQUASHFS", "CONFIG_VFAT_FS", "CONFIG_EXT4_FS")
MAX_SMALL = 512 * 1024


class _Links(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for k, v in attrs:
                if k == "href" and v:
                    self.links.append(v)


def page_tarballs(url: str, text: str | None = None) -> list[str]:
    if text is None:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    p = _Links()
    p.feed(text)
    out = []
    for h in p.links:
        full = urllib.parse.urljoin(url, h)
        sp = urllib.parse.urlsplit(full)
        full = urllib.parse.urlunsplit(sp._replace(path=urllib.parse.quote(urllib.parse.unquote(sp.path))))
        name = full.rsplit("/", 1)[-1].lower()
        if re.search(r"\.(tar\.gz|tgz|tar\.bz2|tar\.xz|tar)$", name) and re.match(r"(linux|kernel|u-boot|uboot)", name):
            out.append(full)
    return sorted(set(out))


def _open(src: str, max_mb: int):
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": UA})
        r = urllib.request.urlopen(req, timeout=120)
        n = int(r.headers.get("Content-Length") or 0)
        if n and n > max_mb * 1e6:
            raise RuntimeError(f"{src}: {n / 1e6:.0f} MB supera --max-mb")
        return r
    return open(src, "rb")


def _strip_top(name: str) -> str:
    parts = name.split("/")
    return "/".join(parts[1:]) if len(parts) > 1 else name


NESTED = re.compile(r"\.(tar\.gz|tgz|tar\.bz2|tbz2|tar\.xz|txz|tar)$", re.I)


def analyze_tar(fileobj, rep: dict | None = None, depth: int = 0, prefix: str = "") -> dict:
    """Recorre el tar en flujo y devuelve hallazgos. Pura respecto a la red: recibe un archivo.
    Los fabricantes suelen empaquetar el tar del kernel dentro de otro tar ('-archive'): se
    recorre de forma anidada hasta 3 niveles."""
    top = rep is None
    if top:
        rep = {"arch_dirs": set(), "mach_dirs": set(), "defconfigs": [], "kconfig_machs": [], "uboot_configs": [],
               "uboot_hallazgos": {}, "kernel_version": None, "defconfig_hallazgos": {}, "miembros": 0,
               "anidados": []}
    with tarfile.open(fileobj=fileobj, mode="r|*") as tf:
        for m in tf:
            rep["miembros"] += 1
            if m.isfile() and NESTED.search(m.name) and depth < 3:
                rep["anidados"].append(prefix + m.name)
                analyze_tar(tf.extractfile(m), rep, depth + 1, prefix + m.name + "!/")
                continue
            n = _strip_top(m.name)
            mm = re.match(r"(?:.*/)?arch/([a-z0-9_]+)/", n)
            if mm:
                rep["arch_dirs"].add(mm.group(1))
            mm = re.match(r"(?:.*/)?arch/([a-z0-9_]+)/(mach-[^/]+|plat-[^/]+)/", n)
            if mm:
                rep["mach_dirs"].add(f"{mm.group(1)}/{mm.group(2)}")
            if not m.isfile() or m.size > MAX_SMALL:
                continue
            base = n.rsplit("/", 1)[-1]
            want = (re.search(r"arch/[^/]+/configs/[^/]+_defconfig$", n) or re.search(r"arch/[^/]+/mach-[^/]+/Kconfig$", n)
                    or re.search(r"include/configs/[^/]+\.h$", n) or (base == "Makefile" and n.count("/") <= 1))
            if not want:
                continue
            data = tf.extractfile(m).read().decode("utf-8", "replace")
            if re.search(r"_defconfig$", n):
                rep["defconfigs"].append(n)
                hits = [l for l in data.splitlines() if l.startswith(KEY_KERNEL) and l.endswith(("=y", "=m")) or re.match(r"CONFIG_NR_CPUS=", l)]
                rep["defconfig_hallazgos"][n] = hits[:80]
            elif n.endswith("Kconfig"):
                for cfg, title in re.findall(r'config\s+(MACH_\w+|ARCH_\w+)\s*\n\s*bool\s+"([^"]+)"', data):
                    rep["kconfig_machs"].append({"archivo": n, "config": cfg, "titulo": title})
            elif n.endswith(".h"):
                found = {k: bool(re.search(rf"#\s*define\s+{k}\b", data)) for k in KEY_UBOOT}
                if any(found.values()):
                    rep["uboot_configs"].append(n)
                    rep["uboot_hallazgos"][n] = {k: v for k, v in found.items() if v}
            elif base == "Makefile" and rep["kernel_version"] is None:
                v = dict(re.findall(r"^(VERSION|PATCHLEVEL|SUBLEVEL)\s*=\s*(\d+)", data, re.M))
                if len(v) == 3:
                    rep["kernel_version"] = f"{v['VERSION']}.{v['PATCHLEVEL']}.{v['SUBLEVEL']}"
    if top:
        rep["arch_dirs"] = sorted(rep["arch_dirs"])
        rep["mach_dirs"] = sorted(rep["mach_dirs"])
    return rep


def resumen(rep: dict) -> list[str]:
    """Pistas legibles. Son pistas: la arquitectura real del TV es la del defconfig que use."""
    out = []
    if rep.get("kernel_version"):
        out.append(f"kernel {rep['kernel_version']}")
    vendor_mach = [d for d in rep["mach_dirs"] if re.search(r"mt\d|mtk|mstar|novatek|nvt|rtd|rtk|realtek|bcm|brcm|sdp|tcc|hisi|amlogic|meson|sigma|trident|zoran|sx|nx", d, re.I)]
    if vendor_mach:
        out.append("mach de SoC de TV: " + ", ".join(vendor_mach))
    if rep["defconfigs"]:
        out.append(f"{len(rep['defconfigs'])} defconfig: " + ", ".join(os.path.basename(d) for d in rep["defconfigs"][:8]))
    for n, h in rep["uboot_hallazgos"].items():
        out.append(f"u-boot {os.path.basename(n)}: " + ", ".join(sorted(h)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("pagina"); a1.add_argument("url")
    a2 = sub.add_parser("tarball"); a2.add_argument("src")
    for a in (a1, a2):
        a.add_argument("--salida"); a.add_argument("--max-mb", type=int, default=900)
    a = ap.parse_args(argv)
    srcs = page_tarballs(a.url) if a.cmd == "pagina" else [a.src]
    informe = {"origen": getattr(a, "url", None) or a.src, "tarballs": []}
    for s in srcs:
        try:
            with _open(s, a.max_mb) as f:
                rep = analyze_tar(f)
            informe["tarballs"].append({"url": s, "resumen": resumen(rep), **rep})
        except Exception as e:  # se informa y se sigue con el siguiente
            informe["tarballs"].append({"url": s, "error": str(e)})
    js = json.dumps(informe, ensure_ascii=False, indent=1)
    if a.salida:
        open(a.salida, "w", encoding="utf-8").write(js)
    print(js)
    for t in informe["tarballs"]:
        for line in t.get("resumen", []) or [t.get("error", "")]:
            if os.environ.get("GITHUB_ACTIONS"):
                print(f"::notice title={os.path.basename(t['url'])[:60]}::{line[:900]}")
    return 0 if srcs else 3


if __name__ == "__main__":
    sys.exit(main())
