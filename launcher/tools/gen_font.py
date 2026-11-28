#!/usr/bin/env python3
"""Genera launcher/src/font16x32.h rasterizando DejaVu Sans Mono (licencia Bitstream Vera, permisiva).
Glifos: ASCII 32..126 y el guion largo (U+2014) mapeado al codigo 0x7F."""
import sys
from PIL import Image, ImageDraw, ImageFont
W, H = 16, 32
FONT = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
OUT = sys.argv[2] if len(sys.argv) > 2 else "font16x32.h"
font = ImageFont.truetype(FONT, 26)
chars = [chr(c) for c in range(32, 127)] + ["—"]
rows = []
for ch in chars:
    img = Image.new("1", (W, H), 0)
    d = ImageDraw.Draw(img)
    d.text((W // 2, H // 2 + 1), ch, font=font, fill=1, anchor="mm")
    px = img.load()
    glyph = []
    for y in range(H):
        v = 0
        for x in range(W):
            if px[x, y]:
                v |= 1 << (15 - x)
        glyph.append(v)
    rows.append((ch, glyph))
with open(OUT, "w") as f:
    f.write("/* Generado por tools/gen_font.py desde DejaVu Sans Mono (Bitstream Vera License). No editar. */\n")
    f.write("#ifndef RS_FONT16X32_H\n#define RS_FONT16X32_H\n#include <stdint.h>\n")
    f.write("#define RS_FONT_W 16\n#define RS_FONT_H 32\n#define RS_FONT_FIRST 32\n#define RS_FONT_COUNT %d\n" % len(rows))
    f.write("static const uint16_t rs_font[RS_FONT_COUNT][RS_FONT_H] = {\n")
    for ch, g in rows:
        f.write("  {" + ",".join("0x%04x" % v for v in g) + "}, /* U+%04X */\n" % ord(ch))
    f.write("};\n#endif\n")
print("ok", OUT, len(rows))
