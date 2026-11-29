"""Exe'nin Windows sürüm bilgisini (Özellikler > Ayrıntılar) kurulu backend sürümünden üretir.

    python dagitim\\surum_dosyasi.py build\\surum.txt

Sürüm elle yazılmaz: backend/config.py'deki SURUM okunur ("0.12.0 (Hafta 14 - ...)"),
böylece exe'nin üzerindeki numara içindeki kodla hep aynıdır.
"""

import re
import sys
from pathlib import Path

from backend import config

SABLON = """VSVersionInfo(
  ffi=FixedFileInfo(filevers=({a}, {b}, {c}, 0), prodvers=({a}, {b}, {c}, 0), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('041F04B0', [
      StringStruct('CompanyName', 'Bingöl Üniversitesi - Bilgisayar Uygulamaları I'),
      StringStruct('FileDescription', '{ad}'),
      StringStruct('FileVersion', '{surum}'),
      StringStruct('InternalName', 'AfetLojistik'),
      StringStruct('LegalCopyright', 'İhsan Katkat (251161036)'),
      StringStruct('OriginalFilename', 'AfetLojistik.exe'),
      StringStruct('ProductName', 'P16 Afet Lojistik - v{surum}{ek}'),
      StringStruct('ProductVersion', '{surum}')])]),
    VarFileInfo([VarStruct('Translation', [1055, 1200])])
  ]
)
"""


def uret() -> str:
    m = re.match(r"(\d+)\.(\d+)\.(\d+)\s*(.*)", config.SURUM)
    if not m:
        raise SystemExit(f"config.SURUM beklenen biçimde değil: {config.SURUM!r}")
    a, b, c, ek = m.groups()
    surum = f"{a}.{b}.{c}"
    return SABLON.format(a=a, b=b, c=c, surum=surum, ek=f" {ek}" if ek else "", ad=config.UYGULAMA_ADI)


if __name__ == "__main__":
    hedef = Path(sys.argv[1] if len(sys.argv) > 1 else "surum.txt")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(uret(), encoding="utf-8")
    print(config.SURUM.split()[0])
