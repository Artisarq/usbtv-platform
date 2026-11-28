/* gralloc.usbtv: modulo gralloc 0.x que envuelve a gralloc.redroid y le agrega lock_ycbcr.
 *
 * Diagnostico (USBTV OS 0.4.0, ver documentation/diagnostico-video.md): los decodificadores Codec2 por software
 * entregan cuadros YV12 a la Surface y los mapean con IMapper 2.0 -> lockYCbCr. gralloc.redroid no implementa
 * lock_ycbcr (no exporta el simbolo ni la cadena) y el mapper responde UNSUPPORTED: Codec2 registra
 * "C2SoftAvcDec: graphic view map failed 14" (C2_CORRUPTED) y el video nunca se ve.
 *
 * gralloc.redroid asigna YV12 con 2 bytes por pixel y stride = ALIGN(ancho, 2) (desensamblado de alloc), por lo
 * que el buffer siempre alcanza para el diseno YV12 estandar de Android:
 *   Y: stride s, Cr: despues de s*h con stride ALIGN(s/2,16), Cb: despues de Cr.
 * Sin libc: solo dlopen/dlsym de bionic. Compilado con zig cc (build.sh). */
typedef unsigned long size_t;
typedef unsigned int uint32_t;
typedef unsigned short uint16_t;
typedef const void *buffer_handle_t;

#define HAL_PIXEL_FORMAT_YV12 0x32315659
#define RTLD_NOW 2
#ifndef REAL_MODULE
#define REAL_MODULE "/vendor/lib64/hw/gralloc.redroid.so"
#endif
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);

struct hw_module_t {
    uint32_t tag; uint16_t module_api_version; uint16_t hal_api_version;
    const char *id; const char *name; const char *author; void *methods; void *dso;
    unsigned long reserved[32 - 7];
};
struct android_ycbcr { void *y; void *cb; void *cr; size_t ystride; size_t cstride; size_t chroma_step; uint32_t reserved[8]; };
struct gralloc_module_t {
    struct hw_module_t common;
    int (*registerBuffer)(const struct gralloc_module_t *, buffer_handle_t);
    int (*unregisterBuffer)(const struct gralloc_module_t *, buffer_handle_t);
    int (*lock)(const struct gralloc_module_t *, buffer_handle_t, int, int, int, int, int, void **);
    int (*unlock)(const struct gralloc_module_t *, buffer_handle_t);
    int (*perform)(const struct gralloc_module_t *, int, ...);
    int (*lock_ycbcr)(const struct gralloc_module_t *, buffer_handle_t, int, int, int, int, int, struct android_ycbcr *);
};

/* Mismo tamano que el HMI de gralloc.redroid (nm -S: 0x2b0): incluye los campos privados de private_module_t. */
#define REAL_HMI_SIZE 0x2b0
__attribute__((visibility("default"))) union { struct gralloc_module_t m; unsigned char raw[REAL_HMI_SIZE]; } HMI;

static const struct gralloc_module_t *real;

/* Formato del buffer: gralloc.redroid no lo guarda en el handle; usamos el tamano: YV12 se asigna con 2 bytes/px. */
static int lock_ycbcr(const struct gralloc_module_t *module, buffer_handle_t h, int usage, int l, int t, int w, int hgt,
                      struct android_ycbcr *out) {
    void *base = 0;
    if (!real || !out || w <= 0 || hgt <= 0) return -22;
    int r = real->lock(module, h, usage, l, t, w, hgt, &base);
    if (r || !base) return r ? r : -22;
    size_t ys = ((size_t)w + 1) & ~(size_t)1;           /* stride que devolvio alloc */
    size_t cs = ((ys / 2) + 15) & ~(size_t)15;           /* regla YV12 de Android */
    unsigned char *y = (unsigned char *)base;
    unsigned char *cr = y + ys * (size_t)hgt;
    unsigned char *cb = cr + cs * (size_t)(hgt / 2);
    out->y = y; out->cr = cr; out->cb = cb; out->ystride = ys; out->cstride = cs; out->chroma_step = 1;
    for (int i = 0; i < 8; i++) out->reserved[i] = 0;
    return 0;
}

__attribute__((constructor)) static void init(void) {
    void *so = dlopen(REAL_MODULE, RTLD_NOW);
    if (!so) return;
    real = (const struct gralloc_module_t *)dlsym(so, "HMI");
    if (!real) return;
    const unsigned char *s = (const unsigned char *)real;
    for (int i = 0; i < REAL_HMI_SIZE; i++) HMI.raw[i] = s[i];
    if (HMI.m.common.module_api_version < 2) HMI.m.common.module_api_version = 2; /* GRALLOC_MODULE_API_VERSION_0_2 */
    HMI.m.common.name = "USBTV gralloc (gralloc.redroid + lock_ycbcr)";
    HMI.m.lock_ycbcr = lock_ycbcr;
}
