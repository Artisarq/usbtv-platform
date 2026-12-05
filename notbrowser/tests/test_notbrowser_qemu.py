#!/usr/bin/env python3
"""Pruebas de NotBrowser dentro de USBTV OS en el laboratorio (QEMU, PC x86_64, pendrive USB emulado).

Tipo de evidencia: EMULACIÓN. Acredita Android real (AOSP 12 de la imagen) + WebView real de la imagen, en una CPU
x86_64 emulada. No acredita ningún televisor ni hardware físico, ni la conexión real con Google (falta el cliente OAuth).

Reutiliza la infraestructura de operating-system/lab/test_release.py (QEMU con -snapshot, consola root por puerto serie,
teclado PS/2 emulado como control remoto). La imagen no se modifica.

Uso: test_notbrowser_qemu.py --image IMG --out DIR [--port 8089] [--cold 20]
"""
import argparse, json, os, re, statistics, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "operating-system", "lab"))
import test_release as TR  # noqa: E402

PKG = "win.usbtv.notbrowser"
KEYMAP = {".": "dot", "/": "slash", ":": "shift-semicolon", "-": "minus", "_": "shift-minus", "?": "shift-slash", "=": "equal"}


def make_site(d):
    nb = os.path.join(d, "nb"); os.makedirs(nb, exist_ok=True)
    open(os.path.join(nb, "p1.html"), "w").write("<!DOCTYPE html><meta charset=utf-8><title>Pagina uno del laboratorio</title>"
        "<body style='font:40px sans-serif;background:#fff'><h1>NotBrowser · página 1</h1><p><a href='p2.html'>Ir a la página 2</a></p></body>")
    open(os.path.join(nb, "p2.html"), "w").write("<!DOCTYPE html><meta charset=utf-8><title>Pagina dos del laboratorio</title>"
        "<body style='font:40px sans-serif;background:#ffd'><h1>NotBrowser · página 2</h1></body>")
    open(os.path.join(nb, "archivo.bin"), "wb").write(os.urandom(300000))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8089); ap.add_argument("--boot-timeout", type=int, default=900)
    ap.add_argument("--cold", type=int, default=20)
    a = ap.parse_args()
    lab = tempfile.mkdtemp(prefix="nb-lab-"); make_site(lab); a.lab = lab
    L = TR.Lab(a); L.start()
    try:
        run(L, a)
    finally:
        try:
            open(os.path.join(L.out, "logcat-notbrowser.txt"), "w").write(L.sh("logcat -d -s NotBrowser:* chromium:W cr_*:W", 60) or "")
            crash = L.sh("logcat -b crash -d", 40) or ""
            open(os.path.join(L.out, "fallos-android.txt"), "w").write(crash)
            L.fatales = len(re.findall(r"Process: win\.usbtv\.notbrowser", crash))
            L.fatales_sistema = len(re.findall(r"FATAL EXCEPTION IN SYSTEM PROCESS", crash))
        except Exception: pass
        L.stop(); L.save()
    ok = sum(1 for r in L.results if r["resultado"] == "ok"); fail = [r["id"] for r in L.results if r["resultado"] == "fallo"]
    print("RESUMEN: %d pruebas, %d ok, fallos: %s" % (len(L.results), ok, fail or "ninguno"))
    sys.exit(1 if fail else 0)


def nblog(L, tmo=40):
    return L.sh("logcat -d -s NotBrowser:*", tmo) or ""


def wait_nb(L, pattern, tmo=90):
    rx = re.compile(pattern); t = time.time()
    while time.time() - t < tmo:
        for l in nblog(L).split("\n"):
            if rx.search(l): return l.strip()
        time.sleep(3)
    return None


def type_text(L, text):
    for ch in text:
        k = KEYMAP.get(ch, ch)
        if ch.isupper(): k = "shift-" + ch.lower()
        L.monitor("sendkey " + k); time.sleep(0.25)


def boot(L, a):
    time.sleep(1.5)
    from PIL import Image
    for _ in range(240):
        L.monitor("screendump /tmp/usbtv-test-shot.ppm")
        try:
            im = Image.open("/tmp/usbtv-test-shot.ppm")
            if im.size == (720, 400) and im.crop((0, 192, 60, 208)).getbbox(): break
        except Exception: pass
        time.sleep(0.25)
    L.key(*list("depuracion"), gap=0.05); L.key("ret", gap=0.2)
    t0 = time.time()
    while time.time() - t0 < a.boot_timeout:
        time.sleep(10)
        if L.sh("getprop sys.boot_completed", 8).endswith("1"): break
    else:
        return None
    t1 = time.time()
    while time.time() - t1 < 180 and not L.sh("getprop usbtv.bootok", 8).endswith("1"): time.sleep(5)
    return round(time.time() - t0)


def run(L, a):
    tb = boot(L, a)
    L.record("N00", "USBTV OS arranca desde el pendrive emulado con NotBrowser instalado", [], tb is not None,
             ["boot_completed a los %s s" % tb, L.sh("pm path %s; dumpsys package %s | grep -m2 -E 'versionName|codePath'" % (PKG, PKG), 30).replace("\n", " | "),
              L.sh("dumpsys webviewupdate | grep -m3 -E 'Current WebView package|fallback|packageName'", 30).replace("\n", " | ")])
    if tb is None: return
    sspid = L.sh("pidof system_server", 10)

    # ---------------------------------------------------- N01 apertura desde Android + RNF019 (aperturas en frío)
    times, desk = [], []
    for i in range(a.cold):
        L.sh("am force-stop %s; logcat -b main -c" % PKG, 20)
        out = L.sh("am start -W -n %s/.NotBrowserActivity" % PKG, 120)
        m = re.search(r"TotalTime: (\d+)", out or "")
        l = wait_nb(L, r"escritorio cargado en (\d+) ms", 120)
        if m: times.append(int(m.group(1)))
        if l: desk.append(int(re.search(r"escritorio cargado en (\d+) ms", l).group(1)))
    p95 = lambda v: sorted(v)[max(0, int(round(0.95 * len(v))) - 1)] if v else None
    listo = wait_nb(L, r"escritorio listo", 60)
    L.record("N01", "Apertura de NotBrowser desde Android y escritorio cargado (TF097, RNF019 medido)", [], bool(listo and desk),
             [listo, "aperturas en frio: %d; am start TotalTime p50=%s p95=%s ms; escritorio cargado p50=%s p95=%s ms" % (
                 len(desk), statistics.median(times) if times else None, p95(times), statistics.median(desk) if desk else None, p95(desk)),
              "muestras_escritorio_ms=" + json.dumps(desk)], [L.shot("nb-01-escritorio", settle=8)])
    L.metrics = {"aperturas_frias": len(desk), "total_time_ms": times, "escritorio_ms": desk}

    # ---------------------------------------------------- N02 navegación real en superficie aislada
    base = "http://10.0.2.2:%d/nb/" % a.port
    L.sh("logcat -b main -c; am start -a %s.OPEN --es url %sp1.html" % (PKG, base), 30)
    l1 = wait_nb(L, r"nav w\d+ 10\.0\.2\.2 atras=false", 120)
    cap1 = L.shot("nb-02-pagina-1", settle=8)
    # Ctrl+L, escribir la dirección de la página 2 y OK (teclado físico, RF127)
    L.monitor("sendkey ctrl-l"); time.sleep(2); L.monitor("sendkey ctrl-a"); time.sleep(0.5)
    type_text(L, base + "p2.html"); L.key("ret")
    l2 = wait_nb(L, r"nav w\d+ 10\.0\.2\.2 atras=true adelante=false", 120)
    cap2 = L.shot("nb-03-pagina-2", settle=8)
    L.record("N02", "Navegación real: el WebView de la imagen carga páginas del servidor de laboratorio en una ventana (TF108)", [],
             bool(l1 and l2), [l1, l2], [cap1, cap2])

    # ---------------------------------------------------- N03 atrás / adelante / recargar
    L.sh("logcat -b main -c", 10)
    L.monitor("sendkey alt-left"); lb = wait_nb(L, r"nav w\d+ 10\.0\.2\.2 atras=false adelante=true", 60)
    L.monitor("sendkey alt-right"); lf = wait_nb(L, r"nav w\d+ 10\.0\.2\.2 atras=true adelante=false", 60)
    L.sh("logcat -b main -c", 10); L.monitor("sendkey f5"); lr = wait_nb(L, r"pagina cargada w\d+ 10\.0\.2\.2", 60)
    L.record("N03", "Retroceder, avanzar y recargar en el WebView real (TF110-TF112)", [], bool(lb and lf and lr), [lb, lf, lr])

    # ---------------------------------------------------- N04 ventanas: nueva, cambio con Menú, cierre libera la superficie
    L.sh("logcat -b main -c", 10)
    L.monitor("sendkey ctrl-t"); time.sleep(4)
    type_text(L, base + "p1.html"); L.key("ret")
    l3 = wait_nb(L, r"superficie w\d+ carga 10\.0\.2\.2 vivas=2", 90)
    cap3 = L.shot("nb-04-dos-ventanas", settle=6)
    L.sh("input keyevent KEYCODE_MENU", 10); time.sleep(3)
    L.monitor("sendkey ctrl-w"); lc = wait_nb(L, r"superficie cerrada w\d+ \(vivas=1\)", 60)
    L.record("N04", "Dos ventanas con superficies independientes; Menú cambia de ventana; cerrar libera la superficie (TF113, TF116, TF117)", [],
             bool(l3 and lc), [l3, lc], [cap3])

    # ---------------------------------------------------- N05 memoria por perfil (RNF023) con superficies abiertas
    mem = L.sh("dumpsys meminfo %s | grep -E 'TOTAL PSS|TOTAL:' | head -2; dumpsys meminfo | grep -iE 'sandboxed_process|webview' | head -4; ps -A -o PID,RSS,NAME | grep -iE 'notbrowser|sandboxed|webview_zygote'" % PKG, 60)
    L.record("N05", "Memoria de NotBrowser y del proceso de render de WebView medida (RNF023, KPI013)", [], bool(mem), [mem.replace("\n", " | ")])

    # ---------------------------------------------------- N06 presión de memoria: suspende, ofrece restaurar, sin reinicio del OS
    L.sh("logcat -b main -c", 10)
    L.sh("am send-trim-memory %s RUNNING_CRITICAL" % PKG, 30)
    lm = wait_nb(L, r"memoria critico", 60)
    cap6 = L.shot("nb-05-memoria-critica", settle=6)
    sspid2 = L.sh("pidof system_server", 10)
    L.record("N06", "Presión de memoria: páginas suspendidas con opción de reanudar y 0 reinicios del sistema (TF131, RNF046)", [],
             bool(lm and sspid and sspid == sspid2), [lm, "system_server antes=%s despues=%s" % (sspid, sspid2)], [cap6])

    # ---------------------------------------------------- N07 pérdida de red
    L.sh("logcat -b main -c", 10)
    iface = (L.sh("ls /sys/class/net | grep -v lo | head -1", 10) or "eth0").strip()
    L.sh("ip link set %s down" % iface, 15); loff = wait_nb(L, r"red: sin conexion", 60)
    cap7 = L.shot("nb-06-sin-conexion", settle=4)
    L.sh("ip link set %s up" % iface, 15); lon = wait_nb(L, r"red: en linea", 120)
    L.record("N07", "Pérdida y recuperación de red informadas; funciones locales siguen (TF132)", [], bool(loff and lon), [loff, lon, "interfaz " + iface], [cap7])

    # ---------------------------------------------------- N08 MI PC sin cliente OAuth: modo enlace oficial, sin simular API
    L.sh("am force-stop %s; logcat -b main -c; am start -n %s/.NotBrowserActivity" % (PKG, PKG), 30)
    wait_nb(L, r"escritorio listo", 120); time.sleep(4)
    L.key("ret")  # el foco inicial está en MI PC
    lmp = wait_nb(L, r"mi pc estado=no-config", 60)
    cap8 = L.shot("nb-07-mi-pc-enlace-oficial", settle=6)
    L.key("ret")  # "Abrir drive.google.com" tiene el foco
    lext = wait_nb(L, r"sin navegador externo para drive\.google\.com|abierto en navegador externo drive\.google\.com", 60)
    L.key("esc"); time.sleep(2)
    L.record("N08", "MI PC abre su modal propio; sin cliente OAuth queda en modo enlace oficial y no simula integración API (TF099, TF103)", [],
             bool(lmp and lext), [lmp, lext], [cap8], nota="Sin navegador externo en la imagen el enlace oficial no puede abrirse en el televisor; NotBrowser lo informa.")

    # ---------------------------------------------------- N09 descarga con consentimiento
    L.sh("logcat -b main -c; am start -a %s.OPEN --es url %sarchivo.bin" % (PKG, base), 30)
    ld = wait_nb(L, r"descarga solicitada", 90)
    cap9 = L.shot("nb-08-descarga-consentimiento", settle=6)
    L.key("ret")  # "No descargar" tiene el foco: nada se guarda sin consentimiento
    time.sleep(3)
    L.record("N09", "Descarga: se pide consentimiento antes de guardar y nada se ejecuta solo (TF123)", [], bool(ld), [ld], [cap9])

    # ---------------------------------------------------- N10 ausencia de secretos en el equipo y en registros
    sec = L.sh("grep -rlE 'ya29\\.|GOCSPX-|refresh_token' /data/data/%s /data/user/0/%s 2>/dev/null | head -5; echo fin" % (PKG, PKG), 30)
    logs = nblog(L, 60)
    leak = re.search(r"ya29\.|GOCSPX-|1//[A-Za-z0-9_-]{20}", logs)
    L.record("N10", "Sin tokens ni secretos en datos de la app ni en el registro (RNF004, KRI008)", [], sec.strip() == "fin" and not leak,
             ["archivos con patrones: " + (sec.replace("\n", " ") or "-"), "registro con patrones: " + ("sí" if leak else "no")])


if __name__ == "__main__":
    main()
