/* usbtv-fbmirror: copia la pantalla de Android (SurfaceFlinger, via `screencap`) al framebuffer
 * del kernel (/dev/fb0) para que la interfaz se vea en la salida de video real del equipo cuando
 * no hay un compositor de hardware (HWC) para esa GPU. Binario estatico (musl), sin dependencias.
 * Uso: usbtv-fbmirror [intervalo_ms] [fb]   */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <fcntl.h>
#include <unistd.h>
#include <time.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <linux/fb.h>

static unsigned char *grab(int *w, int *h, size_t *len) {
    FILE *p = popen("/system/bin/screencap", "r");
    if (!p) return NULL;
    size_t cap = 8 << 20, n = 0; unsigned char *b = malloc(cap);
    size_t r;
    while ((r = fread(b + n, 1, cap - n, p)) > 0) { n += r; if (n == cap) { cap *= 2; b = realloc(b, cap); } }
    pclose(p);
    if (n < 16) { free(b); return NULL; }
    uint32_t W, H; memcpy(&W, b, 4); memcpy(&H, b + 4, 4);
    if (W == 0 || H == 0 || (size_t)W * H * 4 > n) { free(b); return NULL; }
    *w = W; *h = H; *len = n; return b;
}

int main(int argc, char **argv) {
    int ms = argc > 1 ? atoi(argv[1]) : 300;
    const char *fbp = argc > 2 ? argv[2] : "/dev/fb0";
    int fd = -1;
    for (int i = 0; i < 60 && fd < 0; i++) { fd = open(fbp, O_RDWR); if (fd < 0) fd = open("/dev/graphics/fb0", O_RDWR); if (fd < 0) sleep(1); }
    if (fd < 0) { perror("fb"); return 1; }
    struct fb_var_screeninfo v; struct fb_fix_screeninfo f;
    if (ioctl(fd, FBIOGET_VSCREENINFO, &v) || ioctl(fd, FBIOGET_FSCREENINFO, &f)) { perror("ioctl"); return 1; }
    size_t fbsz = (size_t)f.line_length * v.yres;
    unsigned char *fb = mmap(NULL, fbsz, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (fb == MAP_FAILED) { perror("mmap"); return 1; }
    fprintf(stderr, "usbtv-fbmirror: %ux%u %ubpp linea=%u\n", v.xres, v.yres, v.bits_per_pixel, f.line_length);
    for (;;) {
        int w, h; size_t n;
        unsigned char *b = grab(&w, &h, &n);
        if (b) {
            unsigned char *px = b + (n - (size_t)w * h * 4); /* la cabecera varia segun la version (12 o 16 bytes) */
            for (unsigned y = 0; y < v.yres; y++) {
                unsigned sy = (unsigned)((uint64_t)y * h / v.yres);
                unsigned char *row = fb + (size_t)y * f.line_length;
                for (unsigned x = 0; x < v.xres; x++) {
                    unsigned sx = (unsigned)((uint64_t)x * w / v.xres);
                    unsigned char *s = px + ((size_t)sy * w + sx) * 4; /* RGBA_8888 */
                    if (v.bits_per_pixel == 32) {
                        uint32_t c = ((uint32_t)s[0] << v.red.offset) | ((uint32_t)s[1] << v.green.offset) | ((uint32_t)s[2] << v.blue.offset);
                        ((uint32_t *)row)[x] = c;
                    } else if (v.bits_per_pixel == 16) {
                        ((uint16_t *)row)[x] = (uint16_t)(((s[0] >> 3) << 11) | ((s[1] >> 2) << 5) | (s[2] >> 3));
                    }
                }
            }
            free(b);
        }
        struct timespec ts = { ms / 1000, (ms % 1000) * 1000000L }; nanosleep(&ts, NULL);
    }
}
