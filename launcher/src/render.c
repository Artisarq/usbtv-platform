/* ReSmart USB - renderizado minimo. Sin dependencias fuera de libc. */
#include "render.h"
#include "font16x32.h"
#include <string.h>

const rs_pixfmt RS_FMT_RGB565   = {16, 11, 5, 5, 6, 0, 5, 0, 0};
const rs_pixfmt RS_FMT_ARGB8888 = {32, 16, 8, 8, 8, 0, 8, 24, 8};
const rs_pixfmt RS_FMT_RGB888   = {24, 16, 8, 8, 8, 0, 8, 0, 0};

static uint32_t pack(const rs_pixfmt *f, uint32_t rgb)
{
    uint32_t r = (rgb >> 16) & 0xff, g = (rgb >> 8) & 0xff, b = rgb & 0xff;
    uint32_t v = 0;
    if (f->r_len) v |= (r >> (8 - f->r_len)) << f->r_off;
    if (f->g_len) v |= (g >> (8 - f->g_len)) << f->g_off;
    if (f->b_len) v |= (b >> (8 - f->b_len)) << f->b_off;
    if (f->a_len) v |= ((1u << f->a_len) - 1u) << f->a_off; /* opaco */
    return v;
}

static uint32_t expand(uint32_t v, unsigned off, unsigned len)
{
    if (!len) return 0;
    uint32_t c = (v >> off) & ((1u << len) - 1u);
    return (c << (8 - len)) | (len < 8 ? c >> (2 * len - 8 > 0 ? 2 * len - 8 : 0) : 0);
}

static void put(rs_surface *s, unsigned x, unsigned y, uint32_t px)
{
    uint8_t *p = s->mem + (size_t)y * s->stride + (size_t)x * (s->fmt.bpp / 8);
    switch (s->fmt.bpp) {
    case 16: { uint16_t v = (uint16_t)px; memcpy(p, &v, 2); break; }
    case 24: p[0] = px & 0xff; p[1] = (px >> 8) & 0xff; p[2] = (px >> 16) & 0xff; break;
    case 32: memcpy(p, &px, 4); break;
    default: break;
    }
}

uint32_t rs_get(const rs_surface *s, unsigned x, unsigned y)
{
    const uint8_t *p = s->mem + (size_t)y * s->stride + (size_t)x * (s->fmt.bpp / 8);
    uint32_t v = 0;
    switch (s->fmt.bpp) {
    case 16: { uint16_t t; memcpy(&t, p, 2); v = t; break; }
    case 24: v = p[0] | (p[1] << 8) | ((uint32_t)p[2] << 16); break;
    case 32: memcpy(&v, p, 4); break;
    }
    return (expand(v, s->fmt.r_off, s->fmt.r_len) << 16) |
           (expand(v, s->fmt.g_off, s->fmt.g_len) << 8) |
            expand(v, s->fmt.b_off, s->fmt.b_len);
}

void rs_fill(rs_surface *s, unsigned x, unsigned y, unsigned w, unsigned h, uint32_t rgb)
{
    uint32_t px = pack(&s->fmt, rgb);
    if (x >= s->width || y >= s->height) return;
    if (x + w > s->width) w = s->width - x;
    if (y + h > s->height) h = s->height - y;
    for (unsigned j = 0; j < h; j++)
        for (unsigned i = 0; i < w; i++)
            put(s, x + i, y + j, px);
}

/* Decodifica el siguiente caracter UTF-8 a un indice de glifo. */
static int next_glyph(const char **pp)
{
    const unsigned char *p = (const unsigned char *)*pp;
    if (!*p) return -1;
    if (p[0] == 0xE2 && p[1] == 0x80 && p[2] == 0x94) { *pp += 3; return 0x7F - RS_FONT_FIRST; }
    if (p[0] >= 32 && p[0] < 127) { *pp += 1; return p[0] - RS_FONT_FIRST; }
    /* caracter no soportado: saltar la secuencia completa y dibujar '?' */
    unsigned n = 1;
    if ((p[0] & 0xE0) == 0xC0) n = 2; else if ((p[0] & 0xF0) == 0xE0) n = 3; else if ((p[0] & 0xF8) == 0xF0) n = 4;
    for (unsigned i = 1; i < n; i++) if (!p[i]) { n = i; break; }
    *pp += n;
    return '?' - RS_FONT_FIRST;
}

unsigned rs_text_width(const char *t, unsigned scale)
{
    unsigned n = 0;
    while (next_glyph(&t) >= 0) n++;
    return n * RS_FONT_W * scale;
}

unsigned rs_text(rs_surface *s, unsigned x, unsigned y, const char *t, unsigned scale, uint32_t rgb)
{
    uint32_t px = pack(&s->fmt, rgb);
    unsigned x0 = x;
    int g;
    if (scale == 0) scale = 1;
    while ((g = next_glyph(&t)) >= 0) {
        if (g >= RS_FONT_COUNT) g = '?' - RS_FONT_FIRST;
        for (unsigned row = 0; row < RS_FONT_H; row++) {
            uint16_t bits = rs_font[g][row];
            for (unsigned col = 0; col < RS_FONT_W; col++) {
                if (!(bits & (0x8000u >> col))) continue;
                for (unsigned dy = 0; dy < scale; dy++)
                    for (unsigned dx = 0; dx < scale; dx++) {
                        unsigned X = x + col * scale + dx, Y = y + row * scale + dy;
                        if (X < s->width && Y < s->height) put(s, X, Y, px);
                    }
            }
        }
        x += RS_FONT_W * scale;
    }
    return x - x0;
}

static void centered(rs_surface *s, unsigned y, const char *t, unsigned scale, uint32_t rgb)
{
    unsigned w = rs_text_width(t, scale);
    while (scale > 1 && w > s->width) { scale--; w = rs_text_width(t, scale); }
    rs_text(s, w < s->width ? (s->width - w) / 2 : 0, y, t, scale, rgb);
}

void rs_draw_hello(rs_surface *s, const char *line2, const char *line3)
{
    unsigned scale = s->height >= 1000 ? 3 : (s->height >= 500 ? 2 : 1);
    rs_fill(s, 0, 0, s->width, s->height, 0x101828);
    rs_fill(s, 0, s->height / 2 - RS_FONT_H * scale, s->width, 4, 0x2E90FA);
    centered(s, s->height / 2 - RS_FONT_H * scale + 12, "ReSmart USB \xE2\x80\x94 Hello World", scale, 0xFFFFFF);
    if (line2) centered(s, s->height / 2 + RS_FONT_H * scale / 2 + 8, line2, scale > 1 ? scale - 1 : 1, 0xD0D5DD);
    if (line3) centered(s, s->height / 2 + RS_FONT_H * scale / 2 + 8 + RS_FONT_H * (scale > 1 ? scale - 1 : 1) + 8,
                        line3, scale > 1 ? scale - 1 : 1, 0x98A2B3);
}
