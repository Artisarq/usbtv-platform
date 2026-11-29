/* ReSmart USB - renderizado minimo independiente del dispositivo de salida. */
#ifndef RS_RENDER_H
#define RS_RENDER_H
#include <stddef.h>
#include <stdint.h>

/* Descripcion de un formato de pixel empaquetado (compatible con fb_var_screeninfo). */
typedef struct {
    unsigned bpp;            /* 16, 24 o 32 */
    unsigned r_off, r_len;
    unsigned g_off, g_len;
    unsigned b_off, b_len;
    unsigned a_off, a_len;   /* a_len = 0 si no hay alfa */
} rs_pixfmt;

typedef struct {
    uint8_t *mem;            /* inicio de la memoria visible */
    unsigned width, height;
    size_t   stride;         /* bytes por linea */
    rs_pixfmt fmt;
} rs_surface;

extern const rs_pixfmt RS_FMT_RGB565;
extern const rs_pixfmt RS_FMT_ARGB8888;
extern const rs_pixfmt RS_FMT_RGB888;

void rs_fill(rs_surface *s, unsigned x, unsigned y, unsigned w, unsigned h, uint32_t rgb);
/* Dibuja texto UTF-8 (ASCII + guion largo). scale >= 1. Devuelve el ancho en pixeles. */
unsigned rs_text(rs_surface *s, unsigned x, unsigned y, const char *utf8, unsigned scale, uint32_t rgb);
unsigned rs_text_width(const char *utf8, unsigned scale);
/* Pantalla completa de la prueba de concepto. */
void rs_draw_hello(rs_surface *s, const char *line2, const char *line3);
/* Lee un pixel como 0xRRGGBB (para pruebas). */
uint32_t rs_get(const rs_surface *s, unsigned x, unsigned y);

#endif
