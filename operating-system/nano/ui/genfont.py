#!/usr/bin/env python3
"""Genera font8x16.h (ASCII 32-126 y Latin-1 160-255) desde DejaVu Sans Mono (licencia libre tipo Bitstream Vera)."""
import sys
from PIL import Image, ImageDraw, ImageFont
ttf = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
f = ImageFont.truetype(ttf, 14)
rows = []
for cp in list(range(32, 127)) + list(range(160, 256)):
    im = Image.new("L", (8, 16), 0); d = ImageDraw.Draw(im)
    d.text((0, 0), chr(cp), font=f, fill=255)
    b = []
    for y in range(16):
        v = 0
        for x in range(8):
            if im.getpixel((x, y)) > 110: v |= 0x80 >> x
        b.append(v)
    rows.append("{" + ",".join("0x%02x" % x for x in b) + "}, /* U+%04X */" % cp)
print("/* generado por genfont.py desde DejaVu Sans Mono 14 px; indices: 0-94 = U+0020-007E, 95-190 = U+00A0-00FF */")
print("static const unsigned char FONT[191][16] = {\n" + "\n".join(rows) + "\n};")
