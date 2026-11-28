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
 * Ademas Android exige que el stride de YV12 sea multiplo de 16 (getLockedImageInfo aborta si no) y
 * gralloc.redroid usa ALIGN(ancho,2): se envuelve alloc() para pedir el ancho alineado a 16 en YV12.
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

struct hw_device_t { uint32_t tag; uint32_t version; struct hw_module_t *module; unsigned long reserved[12];
                     int (*close)(struct hw_device_t *); };
struct alloc_device_t { struct hw_device_t common;
    int (*alloc)(struct alloc_device_t *, int, int, int, int, buffer_handle_t *, int *); };
struct hw_module_methods_t { int (*open)(const struct hw_module_t *, const char *, struct hw_device_t **); };

#ifdef USBTV_DEBUG
static int (*logp)(int, const char *, const char *, ...);
#define DBG(...) do { if (logp) logp(4, "usbtv-gralloc", __VA_ARGS__); } while (0)
#else
#define DBG(...) do { } while (0)
#endif
static const struct hw_module_methods_t *real_methods;
static int (*real_alloc)(struct alloc_device_t *, int, int, int, int, buffer_handle_t *, int *);

/* El handle de gralloc.redroid es el private_handle_t de libhardware (magic 0x3141592):
 *   native_handle {version, numFds, numInts} + fd, magic, flags, size, offset, base(64), pid.
 * No guarda ancho, alto ni stride, y lock_ycbcr se llama con el rectangulo que pide cada cliente (el decodificador
 * bloquea 448x240 y ImageReader bloquea el recorte 426x240): calcular el stride con ese ancho da dos disenos
 * distintos para el mismo buffer. Por eso alloc_wrap anota stride y alto reales en bits altos de "flags", que
 * gralloc.redroid solo consulta con PRIV_FLAGS_FRAMEBUFFER (bit 0). El handle viaja por valor entre procesos. */
#define PH_MAGIC 0x3141592
#define MARK_BIT (1 << 29)
static int *ph_ints(const int *h) { /* devuelve &fd o 0 si no es un private_handle_t reconocible */
    if (!h || h[1] != 1 || h[2] < 4 || h[4] != PH_MAGIC) return 0;
    return (int *)h + 3;
}
static void mark_yv12(int *h, int stride, int hgt) {
    int *p = ph_ints(h);
    if (!p || stride <= 0 || (stride & 15) || stride > 16 * 511 || hgt <= 0 || hgt > 4095) return;
    if (p[2] & 0x3fffff00) return; /* flags ya ocupados: no tocar */
    p[2] |= MARK_BIT | ((stride / 16) << 20) | (hgt << 8);
}
static int marked_yv12(const int *h, int *stride, int *hgt) {
    const int *p = ph_ints(h);
    if (!p || !(p[2] & MARK_BIT)) return 0;
    *stride = ((p[2] >> 20) & 0x1ff) * 16; *hgt = (p[2] >> 8) & 0xfff;
    return *stride > 0 && *hgt > 0;
}

static int alloc_wrap(struct alloc_device_t *d, int w, int h, int format, int usage, buffer_handle_t *out, int *stride) {
    int w0 = w;
    if (format == HAL_PIXEL_FORMAT_YV12) w = (w + 15) & ~15;
    int r = real_alloc(d, w, h, format, usage, out, stride);
    if (r == 0 && format == HAL_PIXEL_FORMAT_YV12 && out && *out && stride) mark_yv12((int *)*out, *stride, h);
    DBG("alloc fmt=0x%x w=%d->%d h=%d usage=0x%x r=%d stride=%d", format, w0, w, h, usage, r, stride ? *stride : -1);
    return r;
}

static int open_wrap(const struct hw_module_t *m, const char *name, struct hw_device_t **dev) {
    int r = real_methods->open(m, name, dev);
    /* GRALLOC_HARDWARE_GPU0 = "gpu0" */
    if (r == 0 && dev && *dev && name && name[0] == 'g' && name[1] == 'p' && name[2] == 'u' && name[3] == '0' && name[4] == 0) {
        struct alloc_device_t *a = (struct alloc_device_t *)*dev;
        if (a->alloc != alloc_wrap) { real_alloc = a->alloc; a->alloc = alloc_wrap; }
    }
    return r;
}
static struct hw_module_methods_t methods_wrap = { open_wrap };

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
    size_t ys = ((size_t)w + 15) & ~(size_t)15;          /* respaldo: buffer sin marca */
    size_t bh = (size_t)hgt;
    { int ms, mh; if (marked_yv12((const int *)h, &ms, &mh)) { ys = (size_t)ms; bh = (size_t)mh; } }
    size_t cs = ((ys / 2) + 15) & ~(size_t)15;           /* regla YV12 de Android */
    unsigned char *y = (unsigned char *)base;
    unsigned char *cr = y + ys * bh;
    unsigned char *cb = cr + cs * (bh / 2);
    DBG("lock_ycbcr l=%d t=%d w=%d h=%d ys=%d cs=%d bh=%d", l, t, w, hgt, (int)ys, (int)cs, (int)bh);
    out->y = y; out->cr = cr; out->cb = cb; out->ystride = ys; out->cstride = cs; out->chroma_step = 1;
    for (int i = 0; i < 8; i++) out->reserved[i] = 0;
    return 0;
}

__attribute__((constructor)) static void init(void) {
#ifdef USBTV_DEBUG
    { void *lg = dlopen("liblog.so", RTLD_NOW); if (lg) logp = (int (*)(int, const char *, const char *, ...))dlsym(lg, "__android_log_print"); }
#endif
    void *so = dlopen(REAL_MODULE, RTLD_NOW);
    if (!so) return;
    real = (const struct gralloc_module_t *)dlsym(so, "HMI");
    if (!real) return;
    const unsigned char *s = (const unsigned char *)real;
    for (int i = 0; i < REAL_HMI_SIZE; i++) HMI.raw[i] = s[i];
    if (HMI.m.common.module_api_version < 2) HMI.m.common.module_api_version = 2; /* GRALLOC_MODULE_API_VERSION_0_2 */
    HMI.m.common.name = "USBTV gralloc (gralloc.redroid + lock_ycbcr)";
    HMI.m.lock_ycbcr = lock_ycbcr;
    real_methods = (const struct hw_module_methods_t *)real->common.methods;
    if (real_methods && real_methods->open) HMI.m.common.methods = &methods_wrap;
}
