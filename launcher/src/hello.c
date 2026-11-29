/*
 * ReSmart USB - Hello World nativo (prueba de concepto, hito 1).
 *
 * Que hace:
 *   1. Registra evidencia del entorno de ejecucion (CPU, memoria, kernel, ruta del ejecutable)
 *      en un archivo de log junto al ejecutable (es decir, en el pendrive).
 *   2. Dibuja "ReSmart USB — Hello World" en el framebuffer Linux (/dev/fb0 por defecto),
 *      o en un archivo PPM (modo laboratorio), o solo en texto.
 *   3. En modo framebuffer guarda el contenido previo y lo restaura al terminar.
 *
 * Que NO hace (por diseno):
 *   - No escribe en la memoria flash interna, ni en /dev/mtd*, /dev/mmcblk*, ni en particiones.
 *   - No cambia variables del bootloader ni configuraciones del firmware.
 *   - No requiere privilegios mas alla de abrir el framebuffer.
 *
 * Uso:
 *   resmart-hello [--fb /dev/fb0] [--hold SEGUNDOS] [--log RUTA]
 *   resmart-hello --ppm salida.ppm ANCHO ALTO [--fmt rgb565|argb8888|rgb888]
 *   resmart-hello --text
 */
#include "render.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/utsname.h>
#include <time.h>
#include <unistd.h>
#include <linux/fb.h>

#define RS_VERSION "0.1.0"

static volatile sig_atomic_t g_stop = 0;
static void on_signal(int s) { (void)s; g_stop = 1; }

static void exe_dir(const char *argv0, char *out, size_t n)
{
    char buf[1024];
    ssize_t len = readlink("/proc/self/exe", buf, sizeof buf - 1);
    if (len > 0) buf[len] = 0; else snprintf(buf, sizeof buf, "%s", argv0);
    char *slash = strrchr(buf, '/');
    if (slash) *slash = 0; else snprintf(buf, sizeof buf, ".");
    snprintf(out, n, "%s", buf);
}

static void copy_lines(FILE *log, const char *path, int max_lines)
{
    FILE *f = fopen(path, "r");
    char line[256];
    int n = 0;
    if (!f) { fprintf(log, "  (no se pudo leer %s: %s)\n", path, strerror(errno)); return; }
    while (n < max_lines && fgets(line, sizeof line, f)) { fprintf(log, "  %s", line); n++; }
    fclose(f);
}

static void write_evidence(const char *logpath, const char *argv0, const char *mode)
{
    FILE *log = fopen(logpath, "a");
    struct utsname u;
    char dir[1024];
    time_t now = time(NULL);
    if (!log) { fprintf(stderr, "aviso: no se pudo abrir el log %s: %s\n", logpath, strerror(errno)); return; }
    exe_dir(argv0, dir, sizeof dir);
    fprintf(log, "=== ReSmart USB Hello World %s ===\n", RS_VERSION);
    fprintf(log, "epoch: %ld (el reloj del TV puede no estar sincronizado)\n", (long)now);
    fprintf(log, "modo: %s\n", mode);
    fprintf(log, "directorio_ejecutable: %s\n", dir);
    if (uname(&u) == 0)
        fprintf(log, "uname: %s %s %s %s\n", u.sysname, u.release, u.version, u.machine);
    fprintf(log, "pid: %d uid: %d\n", (int)getpid(), (int)getuid());
    fprintf(log, "cpuinfo:\n"); copy_lines(log, "/proc/cpuinfo", 20);
    fprintf(log, "meminfo:\n"); copy_lines(log, "/proc/meminfo", 4);
    fprintf(log, "mounts:\n");  copy_lines(log, "/proc/mounts", 40);
    fclose(log);
}

static int parse_fmt(const char *s, rs_pixfmt *f)
{
    if (!strcmp(s, "rgb565")) *f = RS_FMT_RGB565;
    else if (!strcmp(s, "argb8888")) *f = RS_FMT_ARGB8888;
    else if (!strcmp(s, "rgb888")) *f = RS_FMT_RGB888;
    else return -1;
    return 0;
}

static int write_ppm(const rs_surface *s, const char *path)
{
    FILE *f = fopen(path, "wb");
    if (!f) { perror(path); return -1; }
    fprintf(f, "P6\n%u %u\n255\n", s->width, s->height);
    for (unsigned y = 0; y < s->height; y++)
        for (unsigned x = 0; x < s->width; x++) {
            uint32_t c = rs_get(s, x, y);
            unsigned char px[3] = {(unsigned char)(c >> 16), (unsigned char)(c >> 8), (unsigned char)c};
            fwrite(px, 1, 3, f);
        }
    return fclose(f);
}

static int run_ppm(const char *path, unsigned w, unsigned h, const char *fmt, const char *info)
{
    rs_surface s;
    memset(&s, 0, sizeof s);
    if (w < 64 || h < 48 || w > 7680 || h > 4320) { fprintf(stderr, "resolucion fuera de rango\n"); return 2; }
    if (parse_fmt(fmt, &s.fmt)) { fprintf(stderr, "formato desconocido: %s\n", fmt); return 2; }
    s.width = w; s.height = h; s.stride = (size_t)w * (s.fmt.bpp / 8);
    s.mem = calloc(h, s.stride);
    if (!s.mem) { fprintf(stderr, "sin memoria\n"); return 3; }
    rs_draw_hello(&s, info, "Modo laboratorio (PPM)");
    int rc = write_ppm(&s, path) ? 4 : 0;
    free(s.mem);
    return rc;
}

static int run_fb(const char *dev, int hold, const char *info)
{
    struct fb_var_screeninfo v;
    struct fb_fix_screeninfo fx;
    int fd = open(dev, O_RDWR);
    if (fd < 0) { fprintf(stderr, "no se pudo abrir %s: %s\n", dev, strerror(errno)); return 10; }
    if (ioctl(fd, FBIOGET_VSCREENINFO, &v) || ioctl(fd, FBIOGET_FSCREENINFO, &fx)) {
        fprintf(stderr, "ioctl de framebuffer fallo: %s\n", strerror(errno)); close(fd); return 11;
    }
    if (v.bits_per_pixel != 16 && v.bits_per_pixel != 24 && v.bits_per_pixel != 32) {
        fprintf(stderr, "bpp no soportado: %u\n", v.bits_per_pixel); close(fd); return 12;
    }
    size_t visible = (size_t)fx.line_length * v.yres;
    size_t offset = (size_t)fx.line_length * v.yoffset + (size_t)v.xoffset * (v.bits_per_pixel / 8);
    size_t maplen = fx.smem_len;
    if (offset + visible > maplen) { fprintf(stderr, "geometria de framebuffer inconsistente\n"); close(fd); return 13; }
    uint8_t *mem = mmap(NULL, maplen, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (mem == MAP_FAILED) { fprintf(stderr, "mmap fallo: %s\n", strerror(errno)); close(fd); return 14; }

    uint8_t *backup = malloc(visible);  /* para restaurar la imagen original */
    if (backup) memcpy(backup, mem + offset, visible);

    rs_surface s;
    s.mem = mem + offset; s.width = v.xres; s.height = v.yres; s.stride = fx.line_length;
    s.fmt.bpp = v.bits_per_pixel;
    s.fmt.r_off = v.red.offset;   s.fmt.r_len = v.red.length;
    s.fmt.g_off = v.green.offset; s.fmt.g_len = v.green.length;
    s.fmt.b_off = v.blue.offset;  s.fmt.b_len = v.blue.length;
    s.fmt.a_off = v.transp.offset; s.fmt.a_len = v.transp.length;
    printf("framebuffer %s: %ux%u %ubpp stride=%u\n", dev, v.xres, v.yres, v.bits_per_pixel, fx.line_length);

    char line3[96];
    snprintf(line3, sizeof line3, "%ux%u %ubpp  - se restaura en %d s", v.xres, v.yres, v.bits_per_pixel, hold);
    for (int t = 0; t < hold * 2 && !g_stop; t++) {   /* redibuja por si el firmware pinta encima */
        rs_draw_hello(&s, info, line3);
        usleep(500000);
    }
    if (backup) { memcpy(mem + offset, backup, visible); free(backup); }
    munmap(mem, maplen);
    close(fd);
    return 0;
}

static void usage(void)
{
    fprintf(stderr,
        "ReSmart USB Hello World " RS_VERSION "\n"
        "  --fb DISPOSITIVO   framebuffer (por defecto /dev/fb0)\n"
        "  --hold SEGUNDOS    tiempo en pantalla antes de restaurar (por defecto 20, max 600)\n"
        "  --log RUTA         archivo de evidencia (por defecto junto al ejecutable)\n"
        "  --ppm RUTA W H     dibuja en un archivo PPM en lugar del framebuffer\n"
        "  --fmt FORMATO      rgb565 | argb8888 | rgb888 (solo con --ppm)\n"
        "  --text             solo texto y evidencia\n"
        "  --info TEXTO       reemplaza la linea de CPU (pruebas reproducibles)\n");
}

int main(int argc, char **argv)
{
    const char *fb = "/dev/fb0", *log = NULL, *ppm = NULL, *fmt = "argb8888";
    unsigned pw = 0, ph = 0;
    int hold = 20, text = 0;
    const char *info_override = NULL;
    char logbuf[1100], dir[1024], info[128];
    struct utsname u;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--fb") && i + 1 < argc) fb = argv[++i];
        else if (!strcmp(argv[i], "--hold") && i + 1 < argc) hold = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--log") && i + 1 < argc) log = argv[++i];
        else if (!strcmp(argv[i], "--ppm") && i + 3 < argc) { ppm = argv[++i]; pw = (unsigned)atoi(argv[++i]); ph = (unsigned)atoi(argv[++i]); }
        else if (!strcmp(argv[i], "--fmt") && i + 1 < argc) fmt = argv[++i];
        else if (!strcmp(argv[i], "--text")) text = 1;
        else if (!strcmp(argv[i], "--info") && i + 1 < argc) info_override = argv[++i];
        else { usage(); return 1; }
    }
    if (hold < 1) hold = 1;
    if (hold > 600) hold = 600;
    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);

    if (!log) { exe_dir(argv[0], dir, sizeof dir); snprintf(logbuf, sizeof logbuf, "%s/resmart_hello.log", dir); log = logbuf; }
    if (uname(&u) == 0) snprintf(info, sizeof info, "CPU: %s  kernel %s", u.machine, u.release);
    else snprintf(info, sizeof info, "CPU: desconocida");
    if (info_override) snprintf(info, sizeof info, "%s", info_override);

    printf("ReSmart USB \xE2\x80\x94 Hello World (%s)\n%s\n", RS_VERSION, info);
    write_evidence(log, argv[0], ppm ? "ppm" : (text ? "texto" : "framebuffer"));
    if (text) return 0;
    if (ppm) return run_ppm(ppm, pw, ph, fmt, info);
    return run_fb(fb, hold, info);
}
