#!/usr/bin/env python3
"""Arma y verifica la carpeta de distribucion de una version de USBTV OS.

  preparar  genera manifest.json (+ firma de laboratorio), updates.json, SHA-256, CHANGELOG.md, RELEASE-NOTES.md,
            COMPATIBILITY.json, FEATURES.json, INSTALLATION.md, RECOVERY.md, BUILD-REPORT.md y TEST-REPORT.md
            a partir de la compilacion (rebuild_from_base.sh), de las pruebas (test_release.py) y del catalogo.
            Si una prueba critica fallo, la version queda "rechazada" y el programa sale con error.
  verificar comprueba existencia, tamano, SHA-256, formato (MBR + FAT32 + ext4), arquitectura del kernel, que el
            .zst descomprimido sea la .img, y que todo coincida con manifest.json y su firma.

Uso:
  release_os.py preparar --build DIR_BUILD --release 1.0.0-alpha.1 --canal alpha --pruebas DIR_EVIDENCIAS
                         --instalador INFORME.json --dest releases/usbtv-os/1.0.0-alpha.1 [--clave-lab CLAVE.pem]
  release_os.py verificar --dest releases/usbtv-os/1.0.0-alpha.1 --build DIR_BUILD
"""
import argparse, base64, datetime as dt, hashlib, json, os, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = "https://github.com/Artisarq/usbtv-platform"
CRITICAS = ["T01", "T02", "T03", "T04", "T07", "T08", "T15", "T16", "T17", "T18", "T20"]  # sin estas no hay version aprobada


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def leer(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def escribir(p, txt):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt if txt.endswith("\n") else txt + "\n")


def firmar(clave_pem, datos):
    from cryptography.hazmat.primitives import serialization
    k = serialization.load_pem_private_key(open(clave_pem, "rb").read(), password=None)
    pub = k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(k.sign(datos)).decode(), base64.b64encode(pub).decode()


def preparar(a):
    rel = a.release; ver = rel.split("-")[0]; arch = "x86_64"
    img = "usbtv-os-%s-%s.img" % (rel, arch); zst = img + ".zst"
    b = a.build
    for n in (img, zst, "SHA256SUMS", "build.env"):
        if not os.path.exists(os.path.join(b, n)):
            sys.exit("falta %s en %s" % (n, b))
    build = dict(l.strip().split("=", 1) for l in open(os.path.join(b, "build.env")) if "=" in l)["BUILD"]
    sums = {l.split()[1]: l.split()[0] for l in open(os.path.join(b, "SHA256SUMS")) if l.strip()}
    for n, h in sums.items():
        if sha256(os.path.join(b, n)) != h:
            sys.exit("SHA-256 distinto para %s" % n)
    res = json.load(open(os.path.join(a.pruebas, "resultados.json"), encoding="utf-8"))
    por = {r["id"]: r for r in res["pruebas"]}
    fallidas = [r["id"] for r in res["pruebas"] if r["resultado"] == "fallo"]
    faltan = [c for c in CRITICAS if c not in por]
    criticas_mal = [c for c in CRITICAS if c in por and por[c]["resultado"] != "ok"]
    inst = json.load(open(a.instalador, encoding="utf-8"))
    inst_ok = inst.get("verificacion") == "OK" and inst.get("sha256_imagen") == sums[img]
    fatales = res.get("fallos_fatales_launcher")
    if fatales is None or fatales > 0:   # un cierre inesperado del launcher durante las pruebas es un error critico
        criticas_mal.append("cierre-inesperado-launcher(%s)" % fatales)
    aprobada = not faltan and not criticas_mal and inst_ok
    estado = "aprobada-alpha" if aprobada else "rechazada"
    d = a.dest; os.makedirs(d, exist_ok=True)
    fecha = dt.datetime.strptime(build, "%Y%m%dT%H%MZ").replace(tzinfo=dt.timezone.utc)
    url = "%s/releases/download/usbtv-os-%s/%s" % (REPO_URL, rel, zst)
    feats = json.load(open(os.path.join(RAIZ, "product", "FEATURES.json"), encoding="utf-8"))
    E = feats["estados"]

    # evidencias de la prueba dentro del repositorio
    ev_dir = os.path.join(RAIZ, "tests", "results", "usbtv-os", rel)
    if os.path.abspath(a.pruebas) != os.path.abspath(ev_dir):
        if os.path.exists(ev_dir):
            shutil.rmtree(ev_dir)
        shutil.copytree(a.pruebas, ev_dir, ignore=shutil.ignore_patterns("qemu.err"))
    shutil.copy2(a.instalador, os.path.join(ev_dir, "instalador.json"))

    manifest = {
        "producto": "USBTV OS", "nombre_publico": nombre_publico(ver, a.canal), "version": ver, "release": rel, "canal": a.canal, "estado": estado,
        "compilacion": build, "fecha": fecha.isoformat(), "base_android": "Android 12 (AOSP SP1A.210812.016.C2, binarios redroid 12.0.0_64only, Apache-2.0)",
        "kernel": "Linux 6.8.0-151-generic (Ubuntu 24.04)", "arquitecturas": [arch],
        "plataformas_validadas": [{"id": "qemu-x86_64-q35", "tipo": "emulacion", "detalle": res["plataforma"], "qemu": res.get("qemu")}],
        "televisores_verificados": 0, "hardware_real_verificado": 0,
        "base": {"release": "usbtv-os-0.4.1", "archivo": "usbtv-os-0.4.1-x86_64.img", "sha256": a.base_sha},
        "artefactos": [{"archivo": n, "bytes": os.path.getsize(os.path.join(b, n)), "sha256": h} for n, h in sorted(sums.items())],
        "imagen": {"archivo": img, "bytes": os.path.getsize(os.path.join(b, img)), "sha256": sums[img],
                   "comprimida": zst, "bytes_comprimida": os.path.getsize(os.path.join(b, zst)), "sha256_comprimida": sums[zst],
                   "formato": "MBR: p1 FAT32 USBTV_BOOT (SYSLINUX 6.04, kernel, initramfs) + p2 ext4 USBTV (ranuras A/B, datos, media)",
                   "url": url},
        "pruebas": {"total": len(res["pruebas"]), "ok": sum(r["resultado"] == "ok" for r in res["pruebas"]),
                    "fallidas": fallidas, "no_disponible": [r["id"] for r in res["pruebas"] if r["resultado"] == "no_disponible"],
                    "criticas": CRITICAS, "criticas_fallidas": criticas_mal + faltan},
        "instalador": {"verificacion": inst.get("verificacion"), "sha256_leido": inst.get("sha256_leido"), "modelo": inst.get("modelo")},
        "commit": subprocess.run(["git", "-C", RAIZ, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
    }
    raw = (json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode()
    open(os.path.join(d, "manifest.json"), "wb").write(raw)
    if a.clave_lab:
        sig, pub = firmar(a.clave_lab, raw)
        escribir(os.path.join(d, "manifest.json.sig"), sig)
        escribir(os.path.join(d, "firma-laboratorio.pub.b64"), pub)
    escribir(os.path.join(d, "usbtv-os-%s.sha256" % rel), "".join("%s  %s\n" % (h, n) for n, h in sorted(sums.items())))
    updates = {"formato": 1, "producto": "USBTV OS", "canal": a.canal,
               "ultima": {"version": ver, "release": rel, "version_code": sum(int(x) * m for x, m in zip(ver.split("."), (10000, 100, 1))),
                          "arquitectura": arch, "url": url, "sha256_comprimida": sums[zst], "sha256_img": sums[img],
                          "bytes_comprimida": manifest["imagen"]["bytes_comprimida"], "minima_desde": "0.4.0",
                          "notas": "RELEASE-NOTES.md"},
               "firma": "manifest.json.sig (laboratorio)" if a.clave_lab else None}
    escribir(os.path.join(d, "updates.json"), json.dumps(updates, ensure_ascii=False, indent=1))
    shutil.copy2(os.path.join(RAIZ, "product", "FEATURES.json"), os.path.join(d, "FEATURES.json"))
    cat = json.load(open(os.path.join(RAIZ, "usb-creator", "imagenes.json"), encoding="utf-8"))
    compat = {"release": rel, "nota": "Solo la plataforma de laboratorio esta validada (emulacion). Ningun televisor puede ejecutar esta version hoy.",
              "plataformas": [{"id": m["id"], "nombre": m["nombre"], "perfil": m["perfil"], "estado_arranque": m["estado_arranque"],
                               "motivo": m["motivo"], "grabacion_permitida": "solo --laboratorio" if m["estado_arranque"] == "emulado" else ("si" if m["estado_arranque"] == "real" else "no")}
                              for m in cat["modelos"]],
              "usb": {"2.0/3.0": "arranca en emulacion (usb-storage en xHCI)", "1.x": "sin medicion; estimacion 6-8 min solo de lectura"},
              "uefi": "no soportado", "arm": "no construido"}
    escribir(os.path.join(d, "COMPATIBILITY.json"), json.dumps(compat, ensure_ascii=False, indent=1))

    filas = []
    for r in res["pruebas"]:
        ev = "<br>".join(e.replace("|", "/").replace("\n", " ")[:220] for e in r["evidencia"][:4])
        caps = " ".join("[%s](../../../tests/results/usbtv-os/%s/%s)" % (c, rel, c) for c in r["capturas"] if c.endswith(".png"))
        filas.append("| %s | %s | %s | %s | %s |" % (r["id"], r["nombre"], {"ok": "OK", "fallo": "FALLO", "no_disponible": "No disponible"}[r["resultado"]],
                                                    ev or "-", caps or "-"))
    min_ok = {}
    for f in feats["funcionalidades"]:
        if f.get("minimo_0_4_1"):
            min_ok.setdefault(f["minimo_0_4_1"], []).append("%s (%s)" % (f["nombre"], E[f["estado"]].lower()))
    escribir(os.path.join(d, "TEST-REPORT.md"), "\n".join([
        "# Informe de pruebas: USBTV OS %s" % rel, "",
        "Estado de la version: **%s**." % estado,
        "Plataforma: %s. %s." % (res["plataforma"], res.get("qemu") or ""),
        "Inicio de la prueba: %s. Imagen probada: `%s`, grabada por USBTV Installer (`%s`, lectura de verificacion %s)." % (res.get("inicio_utc"), res["imagen"], inst.get("modelo"), inst.get("verificacion")),
        "", "**Esto es emulacion.** Ningun televisor ni PC fisico ejecuto esta version.", "",
        "Pruebas: %d, OK %d, fallidas %s, no disponibles %s. Criticas sin OK: %s." % (manifest["pruebas"]["total"], manifest["pruebas"]["ok"],
            fallidas or "ninguna", manifest["pruebas"]["no_disponible"] or "ninguna", (criticas_mal + faltan) or "ninguna"), "",
        "| Prueba | Que se comprueba | Resultado | Evidencia (registro del sistema) | Capturas |", "|---|---|---|---|---|"] + filas + [
        "", "## Defectos abiertos", "",
        ("- El sistema Android (system_server) tuvo %d excepcion(es) fatal(es) durante la prueba y se reinicio solo (reinicio blando: vuelve a la pantalla de inicio). En los casos observados la firma es `BinderProxy.transact ... RuntimeException: Unknown error` al llamar a otro proceso; aparece al abrir apps del sistema (instalador de paquetes, Archivos). Detalle en `fallos-android.txt`. No se corrigio en esta version." % res.get("fallos_fatales_sistema")
         if res.get("fallos_fatales_sistema") else "- Ninguna excepcion fatal del sistema durante la prueba."),
        "- Cierres inesperados del launcher USBTV durante la prueba: %s." % fatales,
        "", "## Requisitos minimos (mandato de producto, seccion 6)", ""] +
        ["%d. %s" % (n, "; ".join(min_ok.get(n, ["sin funcionalidad asociada"]))) for n in range(1, 19)] + [
        "", "Como repetir: `operating-system/lab/test_release.py --image IMG --lab DIR_LAB --out DIR` (ver INSTALLATION.md, seccion laboratorio).",
        "Resultados completos: `tests/results/usbtv-os/%s/resultados.json`, `logcat-launcher.txt`, `consola-serie.log`." % rel]))

    escribir(os.path.join(d, "BUILD-REPORT.md"), "\n".join([
        "# Informe de compilacion: USBTV OS %s" % rel, "",
        "- Compilacion: `%s` (%s)" % (build, fecha.isoformat()),
        "- Metodo: compilacion derivada (`operating-system/src/os/rebuild_from_base.sh`) sobre la imagen publicada `usbtv-os-0.4.1-x86_64.img` (SHA-256 `%s`), que a su vez se construyo con `operating-system/build.sh` desde los binarios AOSP 12 de redroid." % a.base_sha,
        "- Se conserva de la base: kernel Linux 6.8.0-151, initramfs (su `init` es identico a `src/os/init.stage0`, comprobado en la compilacion) y binarios Android.",
        "- Se reemplaza: launcher USBTV (`USBTVLauncher-%s.apk`, compilado desde `operating-system/src/launcher` con javac + d8/dx, firmado con la clave del proyecto), `usbtv.rc`, `usbtv-bootok.sh`, `usbtv-devperm.sh`, permisos por defecto del launcher, `build.prop` (version, canal, idioma es-CL, zona America/Santiago) y `syslinux.cfg` (menu visible 3 s)." % rel,
        "- Se agrega: contenido de laboratorio propio en `/usbtv/media` (`operating-system/lab/make_lab_media.sh`).",
        "- Por que no se compila AOSP desde el codigo fuente: ver `operating-system/README.md` (fuentes de Google bloqueadas en este laboratorio y recursos insuficientes).",
        "", "## Artefactos", "", "| Archivo | Bytes | SHA-256 |", "|---|---|---|"] +
        ["| %s | %d | `%s` |" % (x["archivo"], x["bytes"], x["sha256"]) for x in manifest["artefactos"]] + [
        "", "Firma de laboratorio del manifiesto: %s." % ("`manifest.json.sig` (Ed25519, clave publica en `firma-laboratorio.pub.b64`)" if a.clave_lab else "no firmada"),
        "Commit: `%s`." % manifest["commit"]]))

    notas = [f for f in feats["funcionalidades"] if f["version"] == rel]
    escribir(os.path.join(d, "RELEASE-NOTES.md"), "\n".join([
        "# %s (%s)" % (nombre_publico(ver, a.canal), rel), "",
        "Primera version oficial de USBTV: Android personalizado con interfaz Smart TV completa, construido sobre todo el trabajo de las versiones experimentales 0.1.0 a 0.4.1 (que se conservan como antecedentes de investigacion). **Solo para laboratorio:** arranca en un PC x86_64 con BIOS/CSM y en la maquina virtual QEMU. **No arranca en televisores** y ningun televisor esta verificado.", "",
        "- Base: Android 12 (AOSP, binarios del proyecto redroid) + Linux 6.8.",
        "- Arquitectura: x86_64. Plataforma validada: QEMU q35 (emulacion).",
        "- Imagen: `%s` (%.2f GB), comprimida `%s` (%.0f MB)." % (img, manifest["imagen"]["bytes"] / 1e9, zst, manifest["imagen"]["bytes_comprimida"] / 1e6),
        "- SHA-256 imagen: `%s`" % sums[img], "- SHA-256 comprimida: `%s`" % sums[zst], "",
        "## Novedades respecto de la imagen experimental 0.4.1 (publicada el 2-12-2026)", ""] +
        ["- %s: %s (%s)" % (f["nombre"], f["descripcion"], E[f["estado"]].lower()) for f in notas] + [
        "", "## Limitaciones demostradas", "",
        "- AVI no se reproduce: la base Android 12 no trae extractor AVI.",
    ] + (["- Defecto abierto: en emulacion el sistema Android puede reiniciarse solo al abrir apps del sistema (instalador de paquetes, Archivos); en la prueba final eso impidio completar la instalacion de un APK (T13). Ver TEST-REPORT.md."] if res.get("fallos_fatales_sistema") else []) + [
        "- En emulacion sin aceleracion el video pierde muchos cuadros (composicion por software) y la pantalla se actualiza cada pocos segundos (espejo de framebuffer).",
        "- Sin Wi-Fi, sin navegador web, sin UEFI, sin ARM. Las listas oficiales de usbtv.win publican hoy 0 canales.",
        "- La conexion TLS real a usbtv.win desde el equipo emulado no se pudo probar en este laboratorio (el laboratorio intercepta TLS); las listas se probaron con un servidor local equivalente firmado con la misma clave.",
        "", "Ver TEST-REPORT.md, INSTALLATION.md y RECOVERY.md."]))

    cl = leer(os.path.join(RAIZ, "CHANGELOG.md"))
    escribir(os.path.join(d, "CHANGELOG.md"), cl)

    escribir(os.path.join(d, "INSTALLATION.md"), "\n".join([
        "# Instalar y ejecutar USBTV OS %s" % rel, "",
        "Plataforma validada: **QEMU q35 x86_64 (emulacion)**. Tambien deberia arrancar en un PC x86_64 con BIOS/CSM y arranque USB, pero eso **no esta probado**. No sirve para televisores.", "",
        "## 1. Descargar y verificar", "", "```",
        "curl -LO %s" % url, "echo '%s  %s' | sha256sum -c -" % (sums[zst], zst), "zstd -d %s   # %s, SHA-256 %s" % (zst, img, sums[img]), "```", "",
        "## 2a. Probar en QEMU (sin pendrive)", "", "```",
        "qemu-system-x86_64 -machine q35 -accel kvm -cpu host -smp 4 -m 4096 \\",
        "  -device qemu-xhci,id=xhci -drive if=none,id=usb,format=raw,file=%s \\" % img,
        "  -device usb-storage,bus=xhci.0,drive=usb,bootindex=0 -netdev user,id=n0 -device virtio-net-pci,netdev=n0 -vga std",
        "```", "Sin KVM use `-accel tcg,thread=multi -cpu max` (Android tarda unos 2 minutos en arrancar). Teclado: flechas, Enter (OK), Esc (Atras), Re Pag/Av Pag (CH+/CH-), F/G/T/A/S/I (atajos).", "",
        "## 2b. Grabar un pendrive con USBTV Installer", "",
        "Interfaz grafica: `usb-creator/USBTV-Installer.command` (Mac), `USBTV-Installer.cmd` (Windows) o `python3 usb-creator/installer_gui/` (Linux).",
        "Linea de comandos (Linux):", "```",
        "python3 usb-creator/usbtv_installer.py grabar --modelo pc-x86_64-bios-usb --imagen %s --disco /dev/sdX --laboratorio" % img, "```",
        "El instalador verifica el SHA-256, solo acepta discos USB extraibles, pide escribir `BORRAR /dev/sdX` y relee el pendrive para comparar.", "",
        "## 3. Arrancar", "", "Elija el pendrive en el menu de arranque del PC en modo Legacy/CSM. En `boot:` espere 3 s (normal) o escriba `recuperacion` o `depuracion`.", "",
        "## Laboratorio reproducible", "", "```",
        "bash operating-system/lab/make_lab_media.sh MEDIA        # contenido de prueba propio",
        "python3 operating-system/lab/make_lab_lists.py LAB/listas http://10.0.2.2:8088/hls CLAVE.pem",
        "python3 operating-system/lab/test_release.py --image %s --lab LAB --out EVIDENCIAS" % img, "```"]))
    escribir(os.path.join(d, "RECOVERY.md"), "\n".join([
        "# Recuperacion de USBTV OS %s" % rel, "",
        "USBTV OS no escribe en el disco interno del equipo: si algo falla, apague, quite el pendrive y el equipo vuelve a su sistema.", "",
        "1. **Vuelta automatica de version:** cada arranque suma un intento en `boot/tries_<ranura>`; al completar el arranque se pone en 0. Si la ranura activa falla 3 veces, el initramfs vuelve sola a la ranura anterior (registrado en `boot/update.log`).",
        "2. **Menu de arranque:** en `boot:` escriba `recuperacion` para una consola del initramfs (el pendrive queda montado en `/usb`), o `depuracion` para una consola root por puerto serie (laboratorio).",
        "3. **Restablecer preferencias:** Configuracion > Restablecer preferencias de USBTV (OK dos veces). Borra favoritos, historial y ajustes del launcher.",
        "4. **Borrar datos de Android:** desde `recuperacion`: `rm -rf /usb/data/*` y reiniciar. Se pierde todo lo instalado; el sistema queda como recien grabado.",
        "5. **Volver a grabar:** use USBTV Installer con la misma imagen; verifica el SHA-256 antes y despues de grabar.", "",
        "Probado en emulacion en 0.4.0 (`tests/results/usbtv-os/boot-rollback.log`, `prueba-rollback-qemu.txt`). En esta version no se repitio la prueba de vuelta automatica."]))
    canales(manifest, a.canal)
    print("version", rel, "->", estado, "| criticas sin OK:", criticas_mal + faltan, "| instalador:", inst_ok)
    return 0 if aprobada else 1


REGLAS = [
    ("alpha", "Experimental (Alpha)", "Para desarrolladores y pruebas de laboratorio. Puede no tener ningun televisor certificado."),
    ("beta", "Pruebas (Beta)", "Demostro ejecucion en hardware objetivo y requiere validacion adicional."),
    ("stable", "Estable (Stable)", "Funcionamiento integral, instalacion reproducible, recuperacion y compatibilidad fisicamente verificada."),
]


def _tam(n):
    return ("%.2f GB" % (n / 1e9)).replace(".", ",") if n >= 1e9 else ("%.0f MB" % (n / 1e6))


# imagen experimental publicada el 2-dic-2026 (publicar-imagen.yml run 46935372131): antecedente historico de USBTV 1.0 Alpha
def nombre_publico(ver, canal):
    """1.0.0 + alpha -> 'USBTV 1.0 Alpha — Edición de laboratorio' (solo emulacion: ningun hardware real verificado)."""
    return "USBTV %s %s — Edición de laboratorio" % (".".join(ver.split(".")[:2]), canal.capitalize())


HIST_041 = {"version": "0.4.1", "release": "0.4.1", "fecha": "2026-12-02",
            "sha256_comprimida": "5fe5805ee2c3dbf59b63a1e2df9a1daff17c673819ecd3b8248de3b608849448",
            "url_descarga": REPO_URL + "/releases/download/usbtv-os-0.4.1/usbtv-os-0.4.1-x86_64.img.zst",
            "estado_publicacion": "publicada", "validacion": "emulacion",
            "nota": "Antecedente experimental: arranque, inicio, listas e IPTV. Sin explorador, multimedia local, ajustes ni gestion de apps."}


def canales(m, canal, estado_pub=None):
    p = os.path.join(RAIZ, "releases", "channels.json")
    doc = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    prev = {c["id"]: c for c in doc.get("canales", [])}
    hist = doc.get("historial") or [HIST_041]
    doc = {"formato": 1, "producto": "USBTV OS",
           "nota": "Clasificar una version en un canal no reemplaza generar archivos reales ni ejecutar pruebas. Un canal sin version vigente queda en null.",
           "canales": [], "historial": hist}
    for cid, nombre, regla in REGLAS:
        c = {"id": cid, "nombre": nombre, "regla": regla, "vigente": (prev.get(cid) or {}).get("vigente")}
        if cid == canal and m["estado"].startswith("aprobada"):
            i = m["imagen"]; viejo = c["vigente"] or {}
            if viejo.get("release") and viejo.get("release") != m["release"] and not any(h.get("release") == viejo["release"] for h in hist):
                hist.insert(0, {k: viejo.get(k) for k in ("version", "release", "fecha", "sha256_comprimida", "url_descarga", "estado_publicacion", "validacion")})
            c["vigente"] = {
                "nombre_publico": m.get("nombre_publico"), "version": m["version"], "release": m["release"], "fecha": m["fecha"], "compilacion": m["compilacion"],
                "base_android": m["base_android"], "arquitecturas": m["arquitecturas"],
                "plataformas_validadas": ["%s (%s)" % (x["id"], x["tipo"]) for x in m["plataformas_validadas"]],
                "validacion": "emulacion", "televisores_verificados": m["televisores_verificados"],
                "bytes": i["bytes_comprimida"], "bytes_img": i["bytes"], "tam_comprimida": _tam(i["bytes_comprimida"]), "tam_img": _tam(i["bytes"]),
                "sha256_comprimida": i["sha256_comprimida"], "sha256_img": i["sha256"],
                "url_descarga": i["url"], "url_sha256": i["url"] + ".sha256",   # publicar-imagen.yml sube <archivo>.img.zst.sha256
                "url_notas": "%s/blob/main/releases/usbtv-os/%s/RELEASE-NOTES.md" % (REPO_URL, m["release"]),
                "estado_publicacion": estado_pub or (viejo.get("estado_publicacion") if viejo.get("sha256_comprimida") == i["sha256_comprimida"] else "pendiente"),
                "limitaciones": ["Solo laboratorio: PC x86_64 BIOS/CSM o QEMU. No arranca en televisores.",
                                 "Validada en emulacion; ningun PC fisico ni televisor verificado.",
                                 "AVI no se reproduce; sin Wi-Fi, navegador web, UEFI ni ARM.",
                                 "Las listas oficiales de usbtv.win publican hoy 0 canales autorizados."],
            }
        doc["canales"].append(c)
    escribir(p, json.dumps(doc, ensure_ascii=False, indent=1))


def marcar_publicada(a):
    """Comprueba que la imagen de la release se descarga y coincide (GET con Range: los enlaces firmados dan 401 a HEAD)."""
    import urllib.request
    m = json.load(open(os.path.join(a.dest, "manifest.json"), encoding="utf-8"))
    url = m["imagen"]["url"]
    req = urllib.request.Request(url, headers={"Range": "bytes=0-1023", "User-Agent": "usbtv-release"})
    with urllib.request.urlopen(req, timeout=60) as r:
        ok = r.status in (200, 206) and len(r.read()) > 0
        total = r.headers.get("Content-Range", "").split("/")[-1]
    if not ok or str(m["imagen"]["bytes_comprimida"]) != total:
        sys.exit("la release no responde como se espera: estado %s, tamano %s" % (r.status, total))
    canales(m, m["canal"], "publicada")
    print("publicada:", url, total, "bytes")
    return 0


def verificar(a):
    d = a.dest; b = a.build
    if not b:
        sys.exit("verificar necesita --build (carpeta con la imagen y el .zst)")
    m = json.load(open(os.path.join(d, "manifest.json"), encoding="utf-8"))
    errores = []
    for x in m["artefactos"]:
        p = os.path.join(b, x["archivo"])
        if not os.path.exists(p):
            errores.append("no existe %s" % p); continue
        if os.path.getsize(p) != x["bytes"]:
            errores.append("tamano distinto %s" % x["archivo"])
        if sha256(p) != x["sha256"]:
            errores.append("SHA-256 distinto %s" % x["archivo"])
    img = os.path.join(b, m["imagen"]["archivo"]); zst = os.path.join(b, m["imagen"]["comprimida"])
    h = hashlib.sha256()
    with subprocess.Popen(["zstd", "-dc", zst], stdout=subprocess.PIPE) as p:
        for blk in iter(lambda: p.stdout.read(1 << 20), b""):
            h.update(blk)
    if h.hexdigest() != m["imagen"]["sha256"]:
        errores.append("el .zst descomprimido no es la imagen del manifiesto")
    pt = json.loads(subprocess.run(["sfdisk", "--json", img], capture_output=True, text=True).stdout)["partitiontable"]
    tipos = [p["type"] for p in pt["partitions"]]
    if pt["label"] != "dos" or tipos != ["c", "83"]:
        errores.append("tabla de particiones inesperada: %s %s" % (pt["label"], tipos))
    p1 = pt["partitions"][0]["start"] * 512
    kern = subprocess.run("mcopy -i '%s@@%d' ::/vmlinuz - | file -" % (img, p1), shell=True, capture_output=True, text=True).stdout
    if "x86 boot executable bzImage" not in kern:
        errores.append("kernel no es x86 bzImage: %s" % kern.strip())
    if os.path.exists(os.path.join(d, "manifest.json.sig")):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub = base64.b64decode(leer(os.path.join(d, "firma-laboratorio.pub.b64")).strip())
        try:
            Ed25519PublicKey.from_public_bytes(pub).verify(base64.b64decode(leer(os.path.join(d, "manifest.json.sig")).strip()),
                                                            open(os.path.join(d, "manifest.json"), "rb").read())
        except Exception:
            errores.append("firma de manifest.json invalida")
    sums = {l.split()[1]: l.split()[0] for l in open(os.path.join(d, "usbtv-os-%s.sha256" % m["release"])) if l.strip()}
    if sums.get(m["imagen"]["archivo"]) != m["imagen"]["sha256"]:
        errores.append("usbtv-os-%s.sha256 no coincide con el manifiesto" % m["release"])
    u = json.load(open(os.path.join(d, "updates.json"), encoding="utf-8"))
    if u["ultima"]["sha256_comprimida"] != m["imagen"]["sha256_comprimida"] or u["ultima"]["release"] != m["release"]:
        errores.append("updates.json no coincide con el manifiesto")
    for n in ("CHANGELOG.md", "RELEASE-NOTES.md", "COMPATIBILITY.json", "FEATURES.json", "INSTALLATION.md", "RECOVERY.md", "BUILD-REPORT.md", "TEST-REPORT.md"):
        if not os.path.exists(os.path.join(d, n)) or os.path.getsize(os.path.join(d, n)) == 0:
            errores.append("falta o esta vacio %s" % n)
    out = {"release": m["release"], "estado": m["estado"], "kernel": kern.split(":", 1)[-1].strip()[:80], "particiones": tipos,
           "errores": errores, "verificado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    escribir(os.path.join(d, "verificacion-final.json"), json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 1 if errores else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["preparar", "verificar", "publicada"])
    ap.add_argument("--build"); ap.add_argument("--dest", required=True)
    ap.add_argument("--release"); ap.add_argument("--canal", default="alpha"); ap.add_argument("--pruebas")
    ap.add_argument("--instalador"); ap.add_argument("--clave-lab")
    ap.add_argument("--base-sha", default="6b60c40b6aac2d48a11271c0c7cb362717c482a19fdac8c5c57b4b63aaf75776")
    a = ap.parse_args()
    sys.exit({"preparar": preparar, "verificar": verificar, "publicada": marcar_publicada}[a.accion](a))


if __name__ == "__main__":
    main()
