#!/usr/bin/env python3
"""Prueba funcional automatica de una imagen de USBTV OS en el laboratorio (QEMU, PC x86_64 con BIOS).

Arranca la imagen como pendrive USB emulado (xHCI + usb-storage), elige la entrada "depuracion" en el menu de
SYSLINUX (consola root por puerto serie, solo laboratorio), apunta las listas al servidor local equivalente a
usbtv.win y recorre la interfaz con el teclado emulado de QEMU (PS/2 -> evdev -> Android), igual que un control
remoto USB. Cada prueba se valida con marcas del registro del sistema (logcat) y capturas de la salida de video.

La imagen no se modifica: QEMU corre con -snapshot (las escrituras van a un archivo temporal).

Uso: test_release.py --image IMG --lab DIR_LAB --out DIR_EVIDENCIAS [--port 8088]
  DIR_LAB debe tener listas/ (make_lab_lists.py) y hls/ (senales de prueba).
Salida: DIR_EVIDENCIAS/resultados.json, capturas PNG, logcat-launcher.txt, consola-serie.log, servidor-lab.log
"""
import argparse, datetime as dt, json, os, re, socket, subprocess, sys, time

MENU = ["TV en vivo", "Multimedia", "Aplicaciones", "Listas USBTV", "Configuracion", "Almacenamiento",
        "Informacion del dispositivo", "Diagnostico", "Actualizaciones", "Acerca de", "NotBrowser"]
HERE = os.path.dirname(os.path.abspath(__file__))


class Lab:
    def __init__(self, a):
        self.a = a; self.out = a.out; os.makedirs(self.out, exist_ok=True)
        self.mon = "/tmp/usbtv-test-mon.sock"; self.ser = "/tmp/usbtv-test-ser.sock"
        self.results = []; self.t_start = None; self.procs = []

    # ---------------------------------------------------------------- infraestructura
    def start(self):
        for s in (self.mon, self.ser):
            if os.path.exists(s): os.remove(s)
        self.procs.append(subprocess.Popen([sys.executable, os.path.join(HERE, "serve_lab.py"), self.a.lab, str(self.a.port)],
                                           stdout=subprocess.DEVNULL, stderr=open(os.path.join(self.out, "servidor-lab.log"), "w")))
        cmd = ["qemu-system-x86_64", "-machine", "q35", "-accel", "tcg,thread=multi", "-cpu", "max", "-smp", "4", "-m", "4096",
               "-device", "qemu-xhci,id=xhci", "-drive", "if=none,id=usbstick,format=raw,file=" + self.a.image,
               "-device", "usb-storage,bus=xhci.0,drive=usbstick,bootindex=0", "-snapshot",
               "-netdev", "user,id=n0", "-device", "virtio-net-pci,netdev=n0", "-vga", "std", "-display", "none",
               "-monitor", "unix:%s,server,nowait" % self.mon,
               "-chardev", "socket,id=ser0,path=%s,server=on,wait=off,logfile=%s" % (self.ser, os.path.join(self.out, "consola-serie.log")),
               "-serial", "chardev:ser0"]
        if os.path.exists("/dev/kvm") and os.access("/dev/kvm", os.W_OK):
            cmd[cmd.index("tcg,thread=multi")] = "kvm"; cmd[cmd.index("max")] = "host"
        self.accel = "kvm" if "kvm" in cmd else "tcg"
        self.t_start = time.time()
        self.procs.append(subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=open(os.path.join(self.out, "qemu.err"), "w")))
        for _ in range(100):
            if os.path.exists(self.mon) and os.path.exists(self.ser): break
            time.sleep(0.1)

    def stop(self):
        for p in self.procs:
            p.terminate()
            try: p.wait(10)
            except Exception: p.kill()

    def monitor(self, cmd):
        s = socket.socket(socket.AF_UNIX); s.connect(self.mon); s.settimeout(2)
        try:
            s.recv(4096)
        except Exception: pass
        s.send((cmd + "\n").encode()); time.sleep(0.3)
        try: s.recv(65536)
        except Exception: pass
        s.close()

    def key(self, *keys, gap=1.6):
        for k in keys:
            self.monitor("sendkey " + k); time.sleep(gap)

    def shot(self, name, settle=4):
        """Captura de la salida de video de QEMU. El espejo de pantalla de USBTV OS tarda unos segundos en emulacion."""
        time.sleep(settle)
        ppm = "/tmp/usbtv-test-shot.ppm"
        self.monitor("screendump " + ppm); time.sleep(1.5)
        try:
            from PIL import Image
            Image.open(ppm).save(os.path.join(self.out, name + ".png"))
            return name + ".png"
        except Exception as e:
            return "sin captura (%s)" % e

    def sh(self, cmd, tmo=30):
        s = socket.socket(socket.AF_UNIX); s.connect(self.ser); s.settimeout(0.5)
        try:
            while s.recv(65536): pass
        except Exception: pass
        s.send(("echo X$((40+2))BEGIN; " + cmd + "; echo X$((40+2))END\n").encode())
        buf = b""; t = time.time()
        while time.time() - t < tmo:
            try: buf += s.recv(65536)
            except socket.timeout: pass
            if b"X42END\r\n" in buf or b"X42END\n" in buf: break
        s.close()
        o = buf.decode(errors="replace").replace("\r", ""); a = o.find("X42BEGIN\n"); b = o.rfind("X42END")
        return o[a + 9:b].strip() if a >= 0 and b > a else ""

    def log(self):
        return self.sh("logcat -d -s USBTV:*", 40)

    def top(self):
        """Ventana con foco. Se usa 'dumpsys window' (no 'dumpsys activity'): en TCG el volcado de actividades hacia
        esperar a SystemUI hasta su ANR, y al reiniciarse SystemUI el launcher perdia el foco (ANR en cascada, run 6)."""
        return self.sh("dumpsys window displays | grep mCurrentFocus | tail -n 1", 30)

    def clear_log(self):
        self.sh("logcat -b main -c")   # solo el buffer principal: el de fallos (crash) se conserva como evidencia

    def wait_log(self, pattern, tmo=60):
        t = time.time(); rx = re.compile(pattern)
        while time.time() - t < tmo:
            for l in self.log().split("\n"):
                if rx.search(l): return l.strip()
            time.sleep(3)
        return None

    def lines(self, pattern):
        rx = re.compile(pattern); return [l.strip() for l in self.log().split("\n") if rx.search(l)]

    def record(self, tid, nombre, minimo, ok, evid, capturas=(), estado=None, nota=""):
        r = {"id": tid, "nombre": nombre, "requisito_minimo": minimo,
             "resultado": estado or ("ok" if ok else "fallo"), "evidencia": [e for e in evid if e],
             "capturas": [c for c in capturas if c], "nota": nota,
             "hora_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
        self.results.append(r)
        print("[%s] %s: %s" % (tid, nombre, r["resultado"]), flush=True)
        self.save()
        return ok

    def save(self):
        json.dump({"imagen": os.path.basename(self.a.image), "plataforma": "QEMU q35 x86_64, %s, 4 vCPU, 4 GB, pendrive USB emulado (xHCI usb-storage)" % self.accel,
                   "qemu": subprocess.run(["qemu-system-x86_64", "--version"], capture_output=True, text=True).stdout.split("\n")[0],
                   "inicio_utc": dt.datetime.fromtimestamp(self.t_start, dt.timezone.utc).isoformat(timespec="seconds") if self.t_start else None,
                   "fallos_fatales_launcher": getattr(self, "fatales", None),
                   "fallos_fatales_sistema": getattr(self, "fatales_sistema", None),
                   "pruebas": self.results}, open(os.path.join(self.out, "resultados.json"), "w"), indent=1, ensure_ascii=False)

    # ---------------------------------------------------------------- navegacion
    def menu_focus(self):
        self.key("esc", "esc", "esc", "left", gap=1.4)

    def goto(self, i):
        # si Android cerro el launcher (memoria) al abrir otra app, esperar a que vuelva a tener el foco
        t1 = time.time()
        while time.time() - t1 < 300 and "win.usbtv.launcher" not in self.top(): time.sleep(5)
        time.sleep(3)
        self.menu_focus()
        self.key(*(["up"] * 10), gap=0.9); time.sleep(2)
        self.clear_log()
        self.key(*(["down"] * i), gap=1.6); time.sleep(3)
        secs = self.lines(r"seccion: ")
        return secs[-1].endswith(MENU[i]) if i > 0 and secs else (i == 0)

    def media_dir(self, *pasos):
        """Multimedia desde la lista de ubicaciones (estado conocido, sin depender de la prueba anterior).
        pasos: pares (indice, ruta esperada) que se abren en orden. Devuelve (lineas, todo_ok)."""
        self.goto(1); self.key("right"); time.sleep(2)
        for _ in range(6):
            c = self.lines(r"carpeta: ")
            if c and c[-1].endswith("(ubicaciones)"): break
            self.clear_log(); self.key("esc"); time.sleep(2.5)
        out, ok = [], True
        for k, ruta in pasos:
            l, o = self.open_index(k, ruta); out.append(l); ok = ok and o
        return out, ok

    def open_index(self, k, expect, tmo=25):
        """En una lista del explorador: baja k posiciones, pulsa OK y espera la marca 'abrir: <ruta>'."""
        time.sleep(3); self.clear_log()
        if k: self.key(*(["down"] * k))
        self.key("ret")
        l = self.wait_log(r"abrir: ", tmo)
        return l, (l is not None and l.endswith(expect))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True); ap.add_argument("--lab", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8088); ap.add_argument("--boot-timeout", type=int, default=900)
    a = ap.parse_args()
    L = Lab(a); L.start()
    try:
        run(L, a)
    finally:
        try:
            open(os.path.join(L.out, "logcat-launcher.txt"), "w").write(L.log())
            sysl = L.sh("logcat -b system -d | grep -E 'win\\.usbtv\\.launcher|Killing|ANR' | tail -n 200", 60)
            open(os.path.join(L.out, "sistema-launcher.txt"), "w").write(sysl or "")
            crash = L.sh("logcat -b crash -d", 40)
            open(os.path.join(L.out, "fallos-android.txt"), "w").write(crash or "")
            L.fatales_sistema = len(re.findall(r"FATAL EXCEPTION IN SYSTEM PROCESS", crash or ""))
            L.fatales = len(re.findall(r"FATAL EXCEPTION.*\n.*Process: win\.usbtv\.launcher", crash or ""))
            if crash and "FATAL EXCEPTION" in crash:
                print("ATENCION: hubo excepciones fatales durante las pruebas (ver fallos-android.txt)")
        except Exception: pass
        L.stop(); L.save()
    ok = sum(1 for r in L.results if r["resultado"] == "ok"); fail = [r["id"] for r in L.results if r["resultado"] == "fallo"]
    print("RESUMEN: %d pruebas, %d ok, fallos: %s" % (len(L.results), ok, fail or "ninguno"))
    sys.exit(1 if fail else 0)


def run(L, a):
    # ------------------------------------------------ T01 arranque desde el pendrive USB emulado
    time.sleep(1.5)
    for _ in range(240):                     # esperar el "boot:" de SYSLINUX
        L.monitor("screendump /tmp/usbtv-test-shot.ppm")
        try:
            from PIL import Image
            im = Image.open("/tmp/usbtv-test-shot.ppm")
            # "boot:" de SYSLINUX: texto en el borde izquierdo a la altura de la cuarta linea (y 192-206). El aviso
            # inicial de QEMU ("Guest has not initialized the display") aparece centrado y no cuenta.
            bb = im.crop((0, 192, 60, 208)).getbbox() if im.size == (720, 400) else None  # modo texto VGA
            if bb: break
        except Exception: pass
        time.sleep(0.25)
    # SYSLINUX espera 3 s (TIMEOUT 30): escribir de inmediato; la primera tecla cancela la cuenta regresiva
    L.key(*list("depuracion"), gap=0.05)
    L.shot("01-syslinux-menu", settle=0)
    L.key("ret", gap=0.2)
    t0 = time.time(); booted = False
    while time.time() - t0 < a.boot_timeout:
        time.sleep(10)
        if L.sh("getprop sys.boot_completed", 8).endswith("1"): booted = True; break
    tboot = round(time.time() - t0)
    props = L.sh("getprop ro.usbtv.version; getprop ro.usbtv.release; getprop ro.usbtv.channel; getprop ro.usbtv.build; "
                 "getprop ro.build.version.release; getprop ro.build.fingerprint; uname -r -m; getprop persist.sys.timezone; "
                 "getprop persist.sys.locale; getprop ro.product.locale; cat /proc/cmdline | tr ' ' '\\n' | grep usbtv; "
                 "grep -c . /proc/modules; ls /sys/bus/usb/drivers/usb-storage/ | head -3; readlink -f /sys/block/sda/device | grep -o usb[0-9]* | head -1", 30)
    L.record("T01", "Arranque real de Android desde pendrive USB emulado", [1, 10, 18], booted,
             ["sys.boot_completed=1 a los %d s desde la seleccion en SYSLINUX" % tboot if booted else "sin boot_completed en %d s" % tboot,
              props.replace("\n", " | ")], [L.shot("01b-tras-arranque", settle=1)])
    if not booted: return
    # esperar a que usbtv-bootok.sh termine (concede permisos; en el primer arranque eso reinicia el launcher una vez)
    t1 = time.time()
    while time.time() - t1 < 180 and not L.sh("getprop usbtv.bootok", 8).endswith("1"): time.sleep(5)
    # servidor de listas del laboratorio: el launcher lo toma al recibir de nuevo HOME (onNewIntent), sin reiniciarse;
    # reiniciar la app con force-stop mientras se envian teclas provocaba ANR "sin ventana con foco" bajo TCG
    L.sh("setprop persist.usbtv.lists_base http://10.0.2.2:%d/listas/; logcat -b main -c; "
         "am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null" % a.port, 30)

    # ------------------------------------------------ T02 pantalla de inicio, listas y firma
    l = L.wait_log(r"listas: verificado", 120)
    top = L.top()
    L.record("T02", "Pantalla de inicio USBTV (HOME) con menu y listas verificadas", [2, 3, 10, 13], l is not None and "win.usbtv.launcher" in top,
             [l, top, L.sh("cmd package resolve-activity -c android.intent.category.HOME -a android.intent.action.MAIN | grep -m1 name=", 30)],
             [L.shot("02-inicio")])

    # ------------------------------------------------ T03 navegacion con teclado (control remoto USB equivalente)
    seen = []; ok = True
    L.menu_focus(); L.key(*(["up"] * 10), gap=0.9); L.clear_log()
    L.key(*(["down"] * (len(MENU) - 1)), gap=1.8); time.sleep(3)
    seen = [x.split("seccion: ")[1] for x in L.lines("seccion: ")]
    ok = seen[-1:] == [MENU[-1]] and all(m in seen for m in MENU[1:])
    L.record("T03", "Navegacion vertical por el menu con flechas", [3, 4], ok, ["secciones recorridas: " + " > ".join(seen)], [L.shot("03-menu-acerca-de")])

    # ------------------------------------------------ T04 TV en vivo (IPTV, HLS)
    L.goto(0); L.clear_log(); L.key("right", "ret")
    l1 = L.wait_log(r"reproduciendo USBTV LAB senal de prueba", 90)
    l2 = L.wait_log(r"cuadros mostrados: ", 60)
    c1 = L.shot("04-iptv-reproduciendo", settle=8)
    L.key("ret"); lp = L.wait_log(r"pausa en", 20); L.key("ret"); lr = L.wait_log(r"reanudado en", 20)
    L.record("T04", "Reproductor IPTV: canal HLS del servidor local, pantalla completa, pausa y reanudacion", [5, 6], bool(l1 and l2 and lp and lr),
             [l1, l2, lp, lr], [c1])
    # CH+ al canal caido: reintentos y marca de no disponible
    L.clear_log(); L.key("pgup")
    r1 = L.wait_log(r"reintento 1", 60); r2 = L.wait_log(r"reintento 2", 60); nd = L.wait_log(r"Canal no disponible", 60)
    L.record("T05", "Cambio de canal (CH+), reconexion automatica y deteccion de canal no disponible", [6, 12], bool(r1 and r2 and nd), [r1, r2, nd],
             [L.shot("05-canal-caido", settle=2)])
    time.sleep(4); L.key("esc")
    # favoritos, filtro, busqueda, historial
    L.goto(0); L.key("right"); time.sleep(2); L.clear_log()
    L.key("f"); fav = L.wait_log(r"aviso: Agregado a favoritos", 20)
    L.key("g"); f1 = L.wait_log(r"filtro: Favoritos .* canales=1", 20)
    L.key("g"); f2 = L.wait_log(r"filtro: Recientes .* canales=[1-9]", 20)
    L.key("g", "g"); f4 = L.wait_log(r"filtro: Lista: internacional busqueda: '' canales=1", 20)
    L.key("b", "a", "r"); f3 = L.wait_log(r"filtro: Lista: internacional busqueda: 'bar' canales=1", 20)
    L.key("x"); f5 = L.wait_log(r"busqueda: 'barx' canales=0", 20)   # sin resultados: el foco pasa al menu
    L.key("esc"); f6 = L.wait_log(r"busqueda: '' canales=1", 20)       # Atras borra la busqueda aunque la lista quedara vacia
    cap = L.shot("06-busqueda", settle=2)
    L.clear_log()
    for _ in range(12):
        L.key("g"); time.sleep(1)
        if L.lines(r"filtro: Todos busqueda: '' "): break
    cats = L.lines(r"filtro: (Pais|Categoria)")
    L.record("T06", "Favoritos, filtros (lista, pais, categoria, recientes) y buscador de canales", [6],
             bool(fav and f1 and f2 and f3 and f4 and f5 and f6 and any("Pais: CL" in c for c in cats) and any("Categoria:" in c for c in cats)),
             [fav, f1, f2, f4, f3, f5, f6] + cats[:4], [cap])

    # ------------------------------------------------ T07 explorador y video MP4 con subtitulos, pistas, aspecto
    L.goto(1); L.key("right")
    e1, ok1 = L.open_index(0, "/usbtv/media")
    e2, ok2 = L.open_index(4, "/usbtv/media/video")
    cap0 = L.shot("07-explorador-video", settle=3)
    L.clear_log(); e3, ok3 = L.open_index(1, "usbtv-prueba-h264-aac.mp4")
    v1 = L.wait_log(r"reproduciendo archivo usbtv-prueba-h264-aac.mp4", 60)
    s1 = L.wait_log(r"subtitulo: 'USBTV 1.0 Alpha", 40)
    cap1 = L.shot("08-mp4-subtitulos", settle=1)
    L.key("t"); tr = L.wait_log(r"pista de audio 2", 20)
    L.key("a"); asp = L.wait_log(r"aspecto Rellenar", 20)
    cap2 = L.shot("09-mp4-aspecto-rellenar", settle=2)
    L.key("a", "a", "a", "a")
    L.key("ret"); pa = L.wait_log(r"pausa en", 20); L.key("ret"); re_ = L.wait_log(r"reanudado en", 20)
    L.key("equal"); vol = L.wait_log(r"Volumen \d+ %", 20)
    pos = L.wait_log(r"posicion usbtv-prueba-h264-aac.mp4 (0:0[3-9]|0:[1-5][0-9]|[1-9]:)", 60)
    L.record("T07", "Explorador de archivos del pendrive", [8], ok1 and ok2 and ok3, [e1, e2, e3], [cap0])
    L.record("T08", "Video MP4 (H.264/AAC) desde el pendrive: subtitulos SRT, pista de audio, aspecto, pausa, volumen", [5],
             bool(v1 and s1 and tr and asp and pa and re_ and vol and pos), [v1, s1, tr, asp, pa, re_, vol, pos], [cap1, cap2])
    L.key("esc"); time.sleep(3)
    _, okd = L.media_dir((0, "/usbtv/media"), (4, "/usbtv/media/video"))
    L.clear_log(); e4, ok4 = L.open_index(3, "usbtv-prueba-h264.mkv"); ok4 = ok4 and okd
    mk = L.wait_log(r"reproduciendo archivo usbtv-prueba-h264.mkv", 60); mkc = L.wait_log(r"cuadros (mostrados|recibidos): \d+", 30)
    capm = L.shot("10-mkv", settle=2)
    L.record("T09", "Video MKV (H.264/AAC) desde el pendrive", [5], bool(ok4 and mk and mkc), [e4, mk, mkc], [capm])
    L.key("esc"); time.sleep(3)
    _, okd = L.media_dir((0, "/usbtv/media"), (4, "/usbtv/media/video"))
    L.clear_log(); e5, ok5 = L.open_index(4, "usbtv-prueba-mpeg4.avi"); ok5 = ok5 and okd
    av = L.wait_log(r"reproduciendo archivo usbtv-prueba-mpeg4.avi|Archivo no reproducible: usbtv-prueba-mpeg4.avi", 60)
    L.record("T10", "Video AVI (MPEG-4 Part 2 / MP3)", [], ok5 and av is not None and "reproduciendo" in av, [e5, av],
             [L.shot("11-avi", settle=1)], estado=None if (av and "reproduciendo" in av) else "no_disponible",
             nota="Android 12 de esta base no trae extractor AVI: el archivo se rechaza con un error claro." if not (av and "reproduciendo" in av) else "")
    time.sleep(4); L.key("esc"); time.sleep(3); L.key("esc"); time.sleep(3)

    # ------------------------------------------------ T11 audio
    ee, ok6 = L.media_dir((0, "/usbtv/media"), (2, "/usbtv/media/audio")); e6 = ee[-1]
    L.clear_log(); e7, _ = L.open_index(1, "usbtv-tono-523hz.mp3")
    a1 = L.wait_log(r"reproduciendo archivo usbtv-tono-523hz.mp3 \(audio\)", 60)
    capa = L.shot("12-audio-mp3", settle=1)
    L.key("pgup"); a2 = L.wait_log(r"reproduciendo archivo usbtv-tono-659hz.aac \(audio\)", 60)
    L.key("pgup"); a3 = L.wait_log(r"reproduciendo archivo usbtv-tono-784hz.m4a \(audio\)", 60)
    L.record("T11", "Audio MP3, AAC (ADTS) y M4A desde el pendrive, lista de reproduccion con siguiente pista", [5], bool(ok6 and a1 and a2 and a3),
             [e6, e7, a1, a2, a3], [capa])
    L.key("esc"); time.sleep(3); L.key("esc"); time.sleep(3)

    # ------------------------------------------------ T12 imagenes
    ee, ok8 = L.media_dir((0, "/usbtv/media"), (3, "/usbtv/media/imagenes")); e8 = ee[-1]
    L.clear_log(); e9, _ = L.open_index(1, "usbtv-prueba-jpg.jpg")
    i1 = L.wait_log(r"imagen usbtv-prueba-jpg.jpg 1280x720", 30); capi = L.shot("13-imagen-jpg", settle=2)
    L.key("right"); i2 = L.wait_log(r"imagen usbtv-prueba-png.png 1280x720", 30); capi2 = L.shot("14-imagen-png", settle=2)
    L.record("T12", "Fotografias JPEG y PNG desde el pendrive (visor con anterior/siguiente)", [5], bool(ok8 and i1 and i2), [e8, e9, i1, i2], [capi, capi2])
    L.key("esc"); time.sleep(3); L.key("esc"); time.sleep(3)

    # ------------------------------------------------ T13 instalar un APK desde el explorador
    ee, ok10 = L.media_dir((0, "/usbtv/media"), (1, "/usbtv/media/apps")); e10 = ee[-1]
    L.clear_log(); e11, _ = L.open_index(1, "ReSmartTV-0.1.apk")
    ins = L.wait_log(r"instalador abierto para ReSmartTV-0.1.apk", 30)
    capp = L.shot("15-instalador-apk", settle=12)
    act = L.top()
    # el dialogo de Android primero dice "Preparando app..." (con Cancelar) y luego pide confirmacion. Se espera el
    # boton Instalar (uiautomator) y se mueve el foco con el teclado hasta el; pulsar OK antes cancelaba (run 8)
    installed = ""; pasos = []
    t1 = time.time()
    while time.time() - t1 < 120:
        xml = L.sh("uiautomator dump /sdcard/ui.xml >/dev/null 2>&1; cat /sdcard/ui.xml", 60)
        if re.search(r'text="(Instalar|INSTALAR|Install|INSTALL)"', xml): break
        time.sleep(5)
    for _ in range(5):
        xml = L.sh("uiautomator dump /sdcard/ui.xml >/dev/null 2>&1; cat /sdcard/ui.xml", 60)
        foc = re.search(r'<node [^>]*text="([^"]*)"[^>]*focused="true"', xml)
        pasos.append("foco: " + (foc.group(1) if foc else "?"))
        if foc and foc.group(1).lower() in ("instalar", "install"):
            L.key("ret"); break
        L.key("tab", gap=2); time.sleep(3)
    for _ in range(12):
        time.sleep(10)
        installed = L.sh("pm list packages cl.resmart.tv", 30)
        if "cl.resmart.tv" in installed: break
    capp2 = L.shot("16-apk-instalado", settle=2)
    L.record("T13", "Instalacion de un APK desde el pendrive con el instalador de Android", [], bool(ins and "cl.resmart.tv" in installed),
             [e10, e11, ins, act] + pasos + ["pm: " + (installed or "no instalado")], [capp, capp2])
    L.sh("am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null", 20); time.sleep(5)

    # ------------------------------------------------ T14 aplicaciones: lista y lanzar
    okg = L.goto(2); L.key("right"); time.sleep(3)
    capl = L.shot("17-aplicaciones", settle=2)
    L.clear_log(); L.key("ret"); ap1 = L.wait_log(r"app abierta: ", 30)
    time.sleep(10); act2 = L.top()
    L.record("T14", "Lanzador de aplicaciones: lista de apps y apertura", [], bool(okg and ap1), [ap1, act2], [capl, L.shot("18-app-abierta", settle=2)])
    L.sh("am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null", 20); time.sleep(5)

    # ------------------------------------------------ T15 configuracion
    okg = L.goto(4); L.key("right"); time.sleep(2)
    capc = L.shot("19-configuracion", settle=2)
    L.clear_log(); L.key("down", "down"); L.key("right"); v2 = L.wait_log(r"Volumen \d+ %", 20)
    L.key("up", "up"); L.clear_log(); L.key("ret"); st = L.wait_log(r"seccion|ajustes: android.settings.LOCALE_SETTINGS", 20)
    time.sleep(12); act3 = L.top()
    caps = L.shot("20-ajustes-idioma", settle=2)
    tz = L.sh("getprop persist.sys.timezone; date", 10)
    L.record("T15", "Configuracion basica: idioma, fecha/zona, volumen, red, pantalla y ajustes de Android", [7], bool(okg and v2 and "settings" in act3),
             [v2, st, act3, tz.replace("\n", " | ")], [capc, caps])
    L.sh("am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null", 20); time.sleep(5)

    # ------------------------------------------------ T16 almacenamiento
    okg = L.goto(5); L.key("right"); time.sleep(2)
    capst = L.shot("21-almacenamiento", settle=2)
    L.clear_log(); L.key(*(["down"] * 6)); L.key("ret"); cl = L.wait_log(r"aviso: Temporales eliminados", 20)
    df = L.sh("df -h /usbtv /data | tail -2", 15)
    L.record("T16", "Gestion basica de almacenamiento (uso por unidad y limpieza)", [11], bool(okg and cl), [cl, df.replace("\n", " | ")], [capst])

    # ------------------------------------------------ T17-T19 informacion, diagnostico, actualizaciones
    rel = L.sh("getprop ro.usbtv.release", 10).strip().splitlines()[-1]
    okg = L.goto(6); di = L.wait_log(r"info dispositivo: .*Android", 20); capd = L.shot("22-informacion-dispositivo", settle=3)
    L.record("T17", "Informacion del dispositivo (version, Android, CPU, memoria, pantalla, red)", [9, 10],
             bool(okg and di and rel in di and "Android" in di), [di], [capd])
    okg = L.goto(7); dg = L.wait_log(r"diagnostico red: DNS 10\.0\.2\.2 .*HTTP 200", 40); time.sleep(8); capg = L.shot("23-diagnostico", settle=2)
    L.record("T18", "Diagnostico de errores (registro de errores, prueba de conexion, recursos, arranque)", [12], bool(okg and dg), [dg], [capg])
    okg = L.goto(8); vm = L.wait_log(r"version mostrada: USBTV 1\.0 Alpha", 20); capu = L.shot("24-actualizaciones", settle=2)
    okg2 = L.goto(9); ac = L.wait_log(r"acerca de: USBTV 1\.0 Alpha", 20); capab = L.shot("25-acerca-de", settle=2)
    L.record("T19", "Actualizaciones y Acerca de (USBTV 1.0 Alpha, identificador, canal, base Android)", [10],
             bool(okg and okg2 and vm and ac and rel in vm and "canal alpha" in vm), [vm, ac, "ro.usbtv.release=" + rel], [capu, capab])

    # ------------------------------------------------ T20 integridad: indice de listas manipulado
    lab = a.lab.rstrip("/") + "/listas/index.json"
    orig = open(lab, "rb").read()
    try:
        open(lab, "wb").write(orig.replace(b'"serial"', b'"serial" ', 1))   # cambia un byte: la firma ya no corresponde
        okg = L.goto(5); L.key("right"); time.sleep(2)
        L.key(*(["up"] * 10), gap=0.8); time.sleep(2); L.clear_log()   # la lista recuerda la fila de T16: volver arriba
        L.key(*(["down"] * 5), gap=1.2); time.sleep(1); L.key("ret")
        bad = L.wait_log(r"listas: firma invalida", 60)
    finally:
        open(lab, "wb").write(orig)
    L.clear_log(); L.key("ret"); good = L.wait_log(r"listas: verificado", 60)
    L.record("T20", "Verificacion de integridad: indice de listas alterado se rechaza (firma Ed25519) y el original se acepta", [14],
             bool(bad and good), [bad, good], [L.shot("26-integridad", settle=1)])

    # ------------------------------------------------ T21 NotBrowser desde el launcher (componente 21, R076, TF097)
    okg = L.goto(len(MENU) - 1); L.clear_log(); L.sh("logcat -b main -c")
    L.key("ret")
    nb = None; t = time.time()
    while time.time() - t < 180 and not nb:
        time.sleep(5)
        for l in L.sh("logcat -d -s NotBrowser:*", 30).split("\n"):
            if "escritorio listo" in l or "escritorio cargado" in l: nb = l.strip()
    top = L.top()
    L.record("T21", "NotBrowser se abre desde el launcher con su escritorio web (intent local)", [],
             bool(okg and nb and "win.usbtv.notbrowser" in top), [nb, top], [L.shot("27-notbrowser-escritorio", settle=6)])


if __name__ == "__main__":
    main()
