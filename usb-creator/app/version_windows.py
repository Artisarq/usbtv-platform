"""Escribe el archivo de version de Windows para PyInstaller (--version-file): nombre de producto y version dentro
del .exe. SignPath Foundation exige que esos metadatos esten fijados y coincidan con la version publicada.
Uso: python version_windows.py SALIDA [arm64]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grabador import APP_VERSION  # noqa: E402

PLANTILLA = """VSVersionInfo(
  ffi=FixedFileInfo(filevers=({t}), prodvers=({t}), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040a04b0', [
      StringStruct('CompanyName', 'Artisarq'),
      StringStruct('FileDescription', 'USBTV Instalador'),
      StringStruct('FileVersion', '{v}'),
      StringStruct('InternalName', 'USBTV-Instalador'),
      StringStruct('LegalCopyright', 'Copyright (c) 2026 Artisarq. Licencia MIT'),
      StringStruct('OriginalFilename', 'USBTV-Instalador-{v}{s}.exe'),
      StringStruct('ProductName', 'USBTV Instalador'),
      StringStruct('ProductVersion', '{v}')])]),
    VarFileInfo([VarStruct('Translation', [0x040a, 1200])])
  ]
)
"""


def texto(sufijo=""):
    partes = [int(p) for p in APP_VERSION.split(".")] + [0]
    return PLANTILLA.format(t=", ".join(map(str, partes[:4])), v=APP_VERSION, s=sufijo)


if __name__ == "__main__":
    sal = sys.argv[1]
    suf = "-arm64" if len(sys.argv) > 2 and sys.argv[2] == "arm64" else ""
    open(sal, "w", encoding="utf-8").write(texto(suf))
    print(open(sal, encoding="utf-8").read())
