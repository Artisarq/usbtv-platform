/* USBTV OS Nano: interfaz de TV minima sobre el framebuffer de Linux (/dev/fb0) y eventos de entrada (/dev/input).
 * Sin bibliotecas graficas: dibuja pixeles directamente. Soporta 16 bpp (RGB565, comun en SoC de TV) y 24/32 bpp.
 * Se compila estatico para cada arquitectura (build.sh): armv7, aarch64, mipsel, x86_64.
 * Menu: informacion del equipo, prueba de lectura del pendrive, barras de color, prueba del control, reiniciar.
 * Tambien acepta --prueba: dibuja una pantalla, escribe un resumen en stdout y termina (pruebas automaticas). */
#include <dirent.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <linux/input.h>
#include <linux/reboot.h>
#include <poll.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/reboot.h>
#include <sys/utsname.h>
#include <time.h>
#include <unistd.h>

#include "font8x16.h"

static uint8_t *fb; static int W, H, BPP, LINE;
static struct fb_var_screeninfo vi;
static int S = 2; /* escala del texto */

static uint32_t rgb(int r, int g, int b) {
    if (BPP == 16) return ((r >> 3) << vi.red.offset) | ((g >> 2) << vi.green.offset) | ((b >> 3) << vi.blue.offset);
    return ((uint32_t)r << vi.red.offset) | ((uint32_t)g << vi.green.offset) | ((uint32_t)b << vi.blue.offset);
}
static void px(int x, int y, uint32_t c) {
    if (x < 0 || y < 0 || x >= W || y >= H) return;
    uint8_t *p = fb + (size_t)y * LINE + (size_t)x * (BPP / 8);
    if (BPP == 16) *(uint16_t *)p = (uint16_t)c;
    else if (BPP == 32) *(uint32_t *)p = c;
    else { p[0] = c; p[1] = c >> 8; p[2] = c >> 16; }
}
static void rect(int x, int y, int w, int h, uint32_t c) {
    for (int j = y; j < y + h; j++) for (int i = x; i < x + w; i++) px(i, j, c);
}
static int glyph(unsigned cp) {
    if (cp >= 32 && cp <= 126) return cp - 32;
    if (cp >= 160 && cp <= 255) return 95 + cp - 160;
    return '?' - 32;
}
/* texto UTF-8 (solo hasta U+00FF) con escala s; devuelve x final */
static int text(int x, int y, int s, uint32_t c, const char *t) {
    const unsigned char *u = (const unsigned char *)t;
    while (*u) {
        unsigned cp = *u++;
        if ((cp & 0xe0) == 0xc0 && *u) cp = ((cp & 0x1f) << 6) | (*u++ & 0x3f);
        const unsigned char *g = FONT[glyph(cp)];
        for (int j = 0; j < 16; j++) for (int i = 0; i < 8; i++)
            if (g[j] & (0x80 >> i)) rect(x + i * s, y + j * s, s, s, c);
        x += 8 * s;
    }
    return x;
}
static void textf(int x, int y, int s, uint32_t c, const char *fmt, ...) {
    char b[256]; va_list a; va_start(a, fmt); vsnprintf(b, sizeof b, fmt, a); va_end(a); text(x, y, s, c, b);
}

static int fbfd = -1;
/* tras dibujar: algunos controladores (DRM con fbdev emulado, p. ej. virtio-gpu) solo envian a la pantalla al "panear" */
static void flush(void) { if (fbfd >= 0) { vi.xoffset = vi.yoffset = 0; ioctl(fbfd, FBIOPAN_DISPLAY, &vi); } }
static int fb_open(void) {
    int fd = open("/dev/fb0", O_RDWR);
    if (fd < 0) return -1;
    struct fb_fix_screeninfo fi;
    if (ioctl(fd, FBIOGET_VSCREENINFO, &vi)) return -1;
    ioctl(fd, FBIOBLANK, FB_BLANK_UNBLANK);
    vi.activate = FB_ACTIVATE_NOW | FB_ACTIVATE_FORCE; ioctl(fd, FBIOPUT_VSCREENINFO, &vi); /* activa el modo si nadie lo hizo */
    if (ioctl(fd, FBIOGET_VSCREENINFO, &vi) || ioctl(fd, FBIOGET_FSCREENINFO, &fi)) return -1;
    fbfd = fd;
    W = vi.xres; H = vi.yres; BPP = vi.bits_per_pixel; LINE = fi.line_length;
    fb = mmap(0, (size_t)LINE * H, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    if (fb == MAP_FAILED) return -1;
    S = W >= 1600 ? 3 : (W >= 800 ? 2 : 1);
    return 0;
}

/* ---------- informacion del equipo ---------- */
static char kv[12][2][96]; static int nkv;
static void add(const char *k, const char *v) { if (nkv < 12) { snprintf(kv[nkv][0], 96, "%s", k); snprintf(kv[nkv][1], 96, "%s", v); nkv++; } }
static void readline_of(const char *path, const char *key, char *out, int n) {
    FILE *f = fopen(path, "r"); char l[256]; out[0] = 0;
    if (!f) return;
    while (fgets(l, sizeof l, f)) if (!strncmp(l, key, strlen(key))) {
        char *p = strchr(l, ':'); if (!p) continue; p++; while (*p == ' ' || *p == '\t') p++;
        p[strcspn(p, "\n")] = 0; snprintf(out, n, "%s", p); break;
    }
    fclose(f);
}
static void cmdline_param(const char *k, char *out, int n) {
    char b[1024] = ""; FILE *f = fopen("/proc/cmdline", "r"); out[0] = 0;
    if (!f) return; if (!fgets(b, sizeof b, f)) b[0] = 0; fclose(f);
    char *p = strstr(b, k); if (!p) return; p += strlen(k);
    int i = 0; while (p[i] && p[i] != ' ' && p[i] != '\n' && i < n - 1) { out[i] = p[i]; i++; } out[i] = 0;
}
/* velocidad USB del primer dispositivo de almacenamiento masivo (clase 08) */
static void usb_speed(char *out, int n) {
    DIR *d = opendir("/sys/bus/usb/devices"); struct dirent *e; out[0] = 0;
    if (!d) { snprintf(out, n, "sin bus USB"); return; }
    while ((e = readdir(d))) {
        char p[300], c[16] = "", s[16] = "", v[16] = ""; FILE *f;
        snprintf(p, sizeof p, "/sys/bus/usb/devices/%s/bInterfaceClass", e->d_name);
        if (!(f = fopen(p, "r"))) continue; if (!fgets(c, sizeof c, f)) c[0] = 0; fclose(f);
        if (strncmp(c, "08", 2)) continue;
        char dev[256]; snprintf(dev, sizeof dev, "%s", e->d_name); char *colon = strchr(dev, ':'); if (colon) *colon = 0;
        snprintf(p, sizeof p, "/sys/bus/usb/devices/%s/speed", dev);
        if ((f = fopen(p, "r"))) { if (!fgets(s, sizeof s, f)) s[0] = 0; fclose(f); }
        snprintf(p, sizeof p, "/sys/bus/usb/devices/%s/version", dev);
        if ((f = fopen(p, "r"))) { if (!fgets(v, sizeof v, f)) v[0] = 0; fclose(f); }
        s[strcspn(s, "\n")] = 0; char *vv = v; while (*vv == ' ') vv++; vv[strcspn(vv, "\n")] = 0;
        int mb = atoi(s);
        const char *nom = mb <= 2 ? "USB 1.x baja vel." : mb <= 12 ? "USB 1.x (12 Mbit/s)" : mb <= 480 ? "USB 2.0 (480 Mbit/s)" : "USB 3.x";
        snprintf(out, n, "%s, version %s", nom, vv); break;
    }
    closedir(d);
    if (!out[0]) snprintf(out, n, "no se encontro almacenamiento USB");
}
static void collect(void) {
    struct utsname u; uname(&u); char b[128], perfil[64];
    nkv = 0;
    add("Sistema", "USBTV OS Nano");
    snprintf(b, sizeof b, "%s · Linux %.12s", u.machine, u.release); add("Arquitectura", b);
    readline_of("/proc/cpuinfo", "model name", b, sizeof b);
    if (!b[0]) readline_of("/proc/cpuinfo", "cpu model", b, sizeof b);
    if (!b[0]) readline_of("/proc/cpuinfo", "Processor", b, sizeof b);
    if (!b[0]) readline_of("/proc/cpuinfo", "CPU part", b, sizeof b);
    add("Procesador", b[0] ? b : "no informado");
    readline_of("/proc/meminfo", "MemTotal", b, sizeof b); add("Memoria", b);
    cmdline_param("usbtv.perfil=", perfil, sizeof perfil); add("Perfil USBTV", perfil[0] ? perfil : "no indicado");
    usb_speed(b, sizeof b); add("Pendrive", b);
    snprintf(b, sizeof b, "%dx%d, %d bits por pixel", W, H, BPP); add("Pantalla", b);
    FILE *f = fopen("/proc/uptime", "r"); double up = 0; if (f) { if (fscanf(f, "%lf", &up) != 1) up = 0; fclose(f); }
    snprintf(b, sizeof b, "%.1f s desde el kernel", up); add("Tiempo encendido", b);
}

/* lectura secuencial del pendrive: lee hasta 32 MB de /usbtv/perfil.img o del dispositivo indicado */
static double read_test(const char *path, long *bytes) {
    int fd = open(path, O_RDONLY); *bytes = 0; if (fd < 0) return -1;
    static char buf[1 << 16]; struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    long n; while (*bytes < (32L << 20) && (n = read(fd, buf, sizeof buf)) > 0) *bytes += n;
    clock_gettime(CLOCK_MONOTONIC, &b); close(fd);
    double s = (b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) / 1e9; return s > 0 ? *bytes / s / 1e6 : -1;
}

/* ---------- entrada ---------- */
static int infd[8], nin;
static void input_open(void) {
    DIR *d = opendir("/dev/input"); struct dirent *e; nin = 0; if (!d) return;
    while ((e = readdir(d)) && nin < 8) if (!strncmp(e->d_name, "event", 5)) {
        char p[64]; snprintf(p, sizeof p, "/dev/input/%s", e->d_name);
        int fd = open(p, O_RDONLY | O_NONBLOCK); if (fd >= 0) infd[nin++] = fd;
    }
    closedir(d);
}
/* devuelve un codigo de tecla presionada o 0 si vence el tiempo */
static int key_wait(int ms) {
    struct pollfd p[8]; for (int i = 0; i < nin; i++) { p[i].fd = infd[i]; p[i].events = POLLIN; }
    if (poll(p, nin, ms) <= 0) return 0;
    for (int i = 0; i < nin; i++) if (p[i].revents & POLLIN) {
        struct input_event ev;
        while (read(infd[i], &ev, sizeof ev) == sizeof ev) if (ev.type == EV_KEY && ev.value == 1) return ev.code;
    }
    return 0;
}

/* ---------- pantallas ---------- */
static uint32_t C_BG, C_PANEL, C_TXT, C_DIM, C_ACC, C_SEL;
static const char *MENU[] = { "Información del equipo", "Prueba de lectura del pendrive", "Barras de color", "Prueba del control remoto", "Reiniciar" };
#define NMENU 5
static char status[160] = "Listo. Use flechas y OK (Enter).";

static void header(void) {
    rect(0, 0, W, H, C_BG);
    int x = text(40 * S / 2, 24 * S / 2, S + 1, C_ACC, "USBTV");
    text(x + 12, 24 * S / 2 + 8 * S / 2, S, C_DIM, "OS Nano  ·  sistema mínimo desde el pendrive");
}
static void draw_menu(int sel) {
    header();
    int top = 90 * S / 2, lx = 40 * S / 2, lw = W * 2 / 5;
    rect(lx, top, lw, NMENU * 22 * S + 20, C_PANEL);
    for (int i = 0; i < NMENU; i++) {
        int y = top + 10 + i * 22 * S;
        if (i == sel) rect(lx + 6, y - 3, lw - 12, 20 * S, C_SEL);
        text(lx + 16, y, S, i == sel ? C_TXT : C_DIM, MENU[i]);
    }
    int rx = lx + lw + 30, rw = W - rx - 40 * S / 2;
    rect(rx, top, rw, nkv * 20 * S + 20, C_PANEL);
    for (int i = 0; i < nkv; i++) {
        int y = top + 10 + i * 20 * S;
        text(rx + 14, y, S, C_DIM, kv[i][0]);
        text(rx + 14 + 17 * 8 * S, y, S, C_TXT, kv[i][1]);
    }
    rect(0, H - 30 * S, W, 30 * S, C_PANEL);
    text(40 * S / 2, H - 24 * S, S, C_TXT, status);
    flush();
}
static void bars(void) {
    uint32_t c[8] = { rgb(255,255,255), rgb(255,255,0), rgb(0,255,255), rgb(0,255,0), rgb(255,0,255), rgb(255,0,0), rgb(0,0,255), rgb(0,0,0) };
    for (int i = 0; i < 8; i++) rect(i * W / 8, 0, W / 8 + 1, H * 3 / 4, c[i]);
    for (int x = 0; x < W; x++) rect(x, H * 3 / 4, 1, H / 4, rgb(x * 255 / W, x * 255 / W, x * 255 / W));
    flush();
}

int main(int argc, char **argv) {
    int prueba = argc > 1 && !strcmp(argv[1], "--prueba");
    if (fb_open()) { fprintf(stderr, "usbtv-nano-ui: no hay /dev/fb0 utilizable\n"); return 2; }
    C_BG = rgb(11, 16, 26); C_PANEL = rgb(20, 29, 46); C_TXT = rgb(236, 240, 246); C_DIM = rgb(150, 164, 184);
    C_ACC = rgb(38, 214, 230); C_SEL = rgb(31, 64, 104);
    collect(); input_open();
    int sel = 0; draw_menu(sel);
    if (prueba) {
        printf("USBTV-NANO-UI pantalla=%dx%d bpp=%d entradas=%d\n", W, H, BPP, nin);
        for (int i = 0; i < nkv; i++) printf("USBTV-NANO-UI %s: %s\n", kv[i][0], kv[i][1]);
        fflush(stdout);
        /* modo prueba: atiende teclas durante 60 s para que la prueba automatica las envie y registre */
        for (int t = 0; t < 600; t++) {
            int k = key_wait(100); if (!k) continue;
            printf("USBTV-NANO-UI tecla %d\n", k); fflush(stdout);
            if (k == KEY_DOWN) sel = (sel + 1) % NMENU;
            else if (k == KEY_UP) sel = (sel + NMENU - 1) % NMENU;
            else if (k == KEY_ENTER && sel == 1) {
                long b; double r = read_test(getenv("USBTV_DISPOSITIVO") ? getenv("USBTV_DISPOSITIVO") : "/dev/sda", &b);
                snprintf(status, sizeof status, "Lectura: %ld MB a %.1f MB/s", b >> 20, r);
                printf("USBTV-NANO-UI %s\n", status); fflush(stdout);
            }
            draw_menu(sel);
            printf("USBTV-NANO-UI seleccion=%d (%s)\n", sel, MENU[sel]); fflush(stdout);
        }
        return 0;
    }
    for (;;) {
        int k = key_wait(1000);
        if (!k) { collect(); draw_menu(sel); continue; }
        if (k == KEY_DOWN) sel = (sel + 1) % NMENU;
        else if (k == KEY_UP) sel = (sel + NMENU - 1) % NMENU;
        else if (k == KEY_ENTER || k == KEY_OK || k == KEY_SELECT) {
            if (sel == 1) {
                snprintf(status, sizeof status, "Leyendo el pendrive..."); draw_menu(sel);
                long b; double r = read_test(getenv("USBTV_DISPOSITIVO") ? getenv("USBTV_DISPOSITIVO") : "/dev/sda", &b);
                if (r < 0) snprintf(status, sizeof status, "No se pudo leer el pendrive");
                else snprintf(status, sizeof status, "Lectura secuencial: %ld MB a %.1f MB/s", b >> 20, r);
            } else if (sel == 2) { bars(); key_wait(30000); }
            else if (sel == 3) {
                header(); text(40, 120 * S / 2, S, C_TXT, "Presione teclas del control. Atrás o Esc para salir.");
                for (int n = 0; n < 60; n++) {
                    int c = key_wait(30000); if (!c || c == KEY_ESC || c == KEY_BACK) break;
                    rect(40, 160 * S / 2, W - 80, 20 * S, C_BG); textf(40, 160 * S / 2, S, C_ACC, "Código de tecla: %d", c); flush();
                }
            } else if (sel == 4) { sync(); reboot(RB_AUTOBOOT); }
        }
        draw_menu(sel);
    }
}
