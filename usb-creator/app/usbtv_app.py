#!/usr/bin/env python3
"""USBTV Instalador: ventana de un clic que detecta el pendrive, lo borra (tras confirmar) y graba USBTV OS.

Se empaqueta con PyInstaller como .app dentro de un .dmg (macOS) y como .exe (Windows). Ver usb-creator/app/LEEME.md.

Modos sin ventana (los usa la propia app y las pruebas de CI):
  --escribir --origen ARCHIVO.zst --disco diskN|N [--uid ID] [--estado JSON] [--log ARCHIVO]
        graba con permisos de administrador (macOS lo lanza con osascript; en Windows la app ya corre elevada)
  --autoprueba [--log ARCHIVO]       comprueba que el ejecutable trae todo (Tk, zstd, certificados, firma)
  --autoprueba-gui SEG [--log ...]   abre la ventana con discos simulados y la cierra a los SEG segundos
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import traceback
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grabador as G  # noqa: E402

try:  # aviso anonimo de "pendrive preparado" (usb-creator/aviso_uso.py); la app funciona sin el
    import aviso_uso
except ImportError:
    aviso_uso = None
POLITICA_URL = getattr(aviso_uso, "POLITICA_URL", "https://app.usbtv.win/privacidad#avisos")
TEXTO_POLITICA = getattr(aviso_uso, "TEXTO_POLITICA", None) or getattr(aviso_uso, "TEXTO_CONSENTIMIENTO", "")

AYUDA = "https://app.usbtv.win/descargas#preparar-usb"
C = {"muro": "#ECEEE9", "muro2": "#E0E3DD", "tinta": "#151714", "tinta2": "#474A44", "linea": "#B4B8B0",
     "senal": "#F4B740", "senal_hover": "#FFC95C", "plastico": "#232522", "bien": "#1E6B3A", "mal": "#A12A20"}
BARRAS = ["#BFBFBF", "#BFBF00", "#00BFBF", "#00BF00", "#BF00BF", "#BF0000", "#0000BF"]  # barras de ajuste al 75 %
# Pasos que ve la persona (vista simple de lo que se instala). La fase "permiso" solo existe en macOS.
PASOS = [("descargando", "Descargar USBTV OS"), ("verificando", "Comprobar la firma y el SHA-256 de la descarga"),
         ("desmontando", "Preparar el pendrive"), ("permiso", "Permiso de administrador de macOS"),
         ("grabando", "Grabar USBTV OS en el pendrive"), ("comprobando", "Releer el pendrive y comprobarlo"),
         ("listo", "Terminar")]
AJUSTES_DISCO = "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles"


def carpeta_descargas():
    d = os.path.join(os.path.expanduser("~"), "Downloads")
    return d if os.path.isdir(d) else os.path.expanduser("~")


def mostrar_archivo(ruta):
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", "-R", ruta])
        elif sys.platform == "win32":
            subprocess.Popen(["explorer", "/select,", ruta])
    except OSError:
        pass


def gb(n):
    return f"{n / 1e9:.1f}".replace(".", ",") + " GB"


def registrar(log, texto):
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(texto.rstrip() + "\n")
    elif sys.stdout:
        print(texto)


# ------------------------------------------------------------------ modos sin ventana
def autoprueba(log=None):
    r = {"app": G.APP_VERSION, "python": sys.version.split()[0], "plataforma": sys.platform,
         "congelado": bool(getattr(sys, "frozen", False))}
    ok = True
    for nombre, fn in [("tk", lambda: __import__("tkinter").Tcl().eval("info patchlevel")),
                       ("zstd", lambda: __import__("compression.zstd", fromlist=["x"]).__name__),
                       ("certifi", lambda: os.path.exists(__import__("certifi").where())),
                       ("manifiesto", lambda: G.cargar_manifiesto()["_firma"])]:
        try:
            r[nombre] = fn()
        except Exception as e:  # se informa y la prueba falla
            r[nombre] = f"ERROR: {e}"; ok = False
    r["ok"] = ok
    registrar(log, json.dumps(r, ensure_ascii=False))
    return 0 if ok else 1


def modo_escribir(a):
    G.iniciar_registro(os.path.dirname(os.path.abspath(a.log)) if a.log else None)
    est = G.Estado(a.estado)
    prueba = G.modo_prueba(a.prueba_ci)
    try:
        rep = G.ejecutar_grabacion(a.origen, a.disco, est, a.manifiesto, prueba, a.uid, expulsar=not a.no_expulsar)
        registrar(a.log, json.dumps(rep, ensure_ascii=False))
        return 0
    except G.Bloqueo as e:
        est("error", error=str(e), fin=True)
        registrar(a.log, "BLOQUEADO: " + str(e))
        return 4
    except Exception as e:
        G.log.exception("error inesperado")
        est("error", error=f"error inesperado: {e}", fin=True)
        registrar(a.log, traceback.format_exc())
        return 5


# ------------------------------------------------------------------ ventana
class Boton:
    """Boton ambar propio: en macOS los botones de Tk ignoran el color de fondo."""

    def __init__(self, padre, texto, accion, primario=True):
        import tkinter as tk
        self.accion, self.activo, self.primario = accion, True, primario
        self.marco = tk.Frame(padre, bg=C["tinta"], padx=2, pady=2, highlightthickness=3,
                              highlightbackground=C["muro"], highlightcolor=C["tinta"], takefocus=1)
        self.l = tk.Label(self.marco, text=texto, font=("TkDefaultFont", 15, "bold"), padx=22, pady=12, cursor="hand2",
                          bg=C["senal"] if primario else C["muro"], fg=C["tinta"])
        self.l.pack()
        for w in (self.marco, self.l):
            w.bind("<Button-1>", self._clic)
            w.bind("<Enter>", lambda e: self._pintar(True))
            w.bind("<Leave>", lambda e: self._pintar(False))
        self.marco.bind("<Return>", self._clic)
        self.marco.bind("<space>", self._clic)

    def _pintar(self, encima):
        if not self.activo:
            return
        base = C["senal"] if self.primario else C["muro"]
        self.l.config(bg=(C["senal_hover"] if self.primario else C["muro2"]) if encima else base)

    def _clic(self, _e=None):
        if self.activo:
            self.accion()

    def habilitar(self, si, texto=None):
        self.activo = si
        if texto:
            self.l.config(text=texto)
        self.l.config(bg=(C["senal"] if self.primario else C["muro"]) if si else C["muro2"],
                      fg=C["tinta"] if si else C["linea"], cursor="hand2" if si else "arrow")
        self.marco.config(bg=C["tinta"] if si else C["linea"])

    def pack(self, **kw):
        self.marco.pack(**kw)


class App:
    def __init__(self, raiz, discos_simulados=None):
        import tkinter as tk
        self.tk, self.raiz = tk, raiz
        self.q = queue.Queue()
        self.simulados = discos_simulados
        self.ocupado = False
        self.aptos = []
        self.elegido = tk.StringVar(value="")
        self.registro = None
        try:
            self.registro = G.iniciar_registro()
        except OSError:
            pass
        try:
            self.man = G.cargar_manifiesto()
            self.error_inicio = None
        except Exception as e:  # sin manifiesto valido no se ofrece grabar
            self.man, self.error_inicio = None, str(e)
        raiz.title(G.APP_NOMBRE)
        icono = G.recurso("icon-192.png")
        if os.path.exists(icono):  # sin esto Windows muestra la pluma de Tk en la ventana y la barra de tareas
            try:
                self._icono = tk.PhotoImage(file=icono)
                raiz.iconphoto(True, self._icono)
            except tk.TclError:
                pass
        raiz.configure(bg=C["muro"])
        raiz.minsize(560, 520)
        self.aceptada = aviso_uso is None  # sin modulo de avisos no hay nada que aceptar
        self._franja()
        if self.aceptada:
            self._empezar()
        else:
            self._politica()

    def _empezar(self):
        self._construir()
        self._sondear()
        self.raiz.after(100, self._atender)

    def _franja(self):
        franja = self.tk.Canvas(self.raiz, height=8, highlightthickness=0, bd=0, bg=C["muro"])
        franja.pack(fill="x", side="top")
        franja.bind("<Configure>", lambda e: self._barras(franja, e.width))

    # --- politica de privacidad: aceptarla autoriza el aviso anonimo; sin aceptarla no se instala
    def _politica(self):
        tk = self.tk
        f = ("TkDefaultFont",)
        marco = tk.Frame(self.raiz, bg=C["muro"], padx=32, pady=24)
        marco.pack(fill="both", expand=True)
        self.marco_politica = marco
        tk.Label(marco, text="Antes de empezar", font=f + (22, "bold"), bg=C["muro"], fg=C["tinta"], anchor="w").pack(fill="x")
        tk.Label(marco, text="Política de privacidad de USBTV Instalador", font=f + (12,), bg=C["muro"], fg=C["tinta2"],
                 anchor="w").pack(fill="x", pady=(2, 12))
        caja = tk.Frame(marco, bg=C["muro2"], highlightthickness=1, highlightbackground=C["linea"])
        caja.pack(fill="both", expand=True)
        barra = tk.Scrollbar(caja)
        barra.pack(side="right", fill="y")
        texto = tk.Text(caja, wrap="word", height=12, bd=0, padx=14, pady=10, bg=C["muro2"], fg=C["tinta"],
                        font=f + (12,), yscrollcommand=barra.set, highlightthickness=0)
        texto.insert("1.0", TEXTO_POLITICA)
        texto.config(state="disabled")
        texto.pack(side="left", fill="both", expand=True)
        barra.config(command=texto.yview)
        enlace = tk.Label(marco, text="Leer la política completa en app.usbtv.win", font=f + (11, "underline"),
                          bg=C["muro"], fg=C["tinta2"], cursor="hand2", anchor="w")
        enlace.pack(fill="x", pady=(8, 0))
        enlace.bind("<Button-1>", lambda e: webbrowser.open(POLITICA_URL))
        tk.Label(marco, text="Si pulsas Siguiente, aceptas esta política. Sin aceptarla no se puede preparar el pendrive.",
                 font=f + (12,), bg=C["muro"], fg=C["tinta2"], anchor="w", justify="left", wraplength=490).pack(
            fill="x", pady=(12, 0))
        fila = tk.Frame(marco, bg=C["muro"])
        fila.pack(fill="x", pady=(16, 0))
        self.boton_siguiente = Boton(fila, "Siguiente", self._aceptar)
        self.boton_siguiente.marco.pack(side="left")
        Boton(fila, "No acepto", self._rechazar, primario=False).marco.pack(side="left", padx=(12, 0))

    def _aceptar(self):
        self.aceptada = True
        self.marco_politica.destroy()
        self._empezar()

    def _rechazar(self):
        from tkinter import messagebox
        messagebox.showinfo("USBTV Instalador", "Sin aceptar la política no se puede preparar el pendrive. "
                            "No se tocó ningún disco.", parent=self.raiz)
        self.raiz.destroy()

    # --- interfaz
    def _construir(self):
        tk = self.tk
        f = ("TkDefaultFont",)
        cuerpo = tk.Frame(self.raiz, bg=C["muro"], padx=32, pady=24)
        cuerpo.pack(fill="both", expand=True)
        self.cuerpo = cuerpo
        tk.Label(cuerpo, text="Preparar un pendrive con USBTV", font=f + (22, "bold"), bg=C["muro"], fg=C["tinta"],
                 anchor="w").pack(fill="x")
        nombre = (self.man or {}).get("nombre_publico") or "USBTV OS"
        tk.Label(cuerpo, text=f"{nombre} · instalador {G.APP_VERSION}", font=f + (12,), bg=C["muro"],
                 fg=C["tinta2"], anchor="w").pack(fill="x", pady=(2, 14))
        tk.Label(cuerpo, text="Pendrive", font=f + (14, "bold"), bg=C["muro"], fg=C["tinta"], anchor="w").pack(
            fill="x", pady=(6, 4))
        self.zona_discos = tk.Frame(cuerpo, bg=C["muro"])
        self.zona_discos.pack(fill="x")
        self.estado = tk.Label(cuerpo, text="", font=f + (12,), bg=C["muro"], fg=C["tinta2"], anchor="w",
                               justify="left", wraplength=490)
        self.estado.pack(fill="x", pady=(18, 6))
        self.barra = tk.Canvas(cuerpo, height=10, highlightthickness=1, highlightbackground=C["linea"], bd=0, bg=C["muro2"])
        self.barra.pack(fill="x")
        # vista simple de lo que se instala: un renglon por paso
        self.zona_pasos = tk.Frame(cuerpo, bg=C["muro"])
        self.zona_pasos.pack(fill="x", pady=(10, 0))
        im = (self.man or {}).get("imagen") or {}
        self.pasos = [(k, t) for k, t in PASOS if k != "permiso" or sys.platform == "darwin"]
        self.etq_pasos = {}
        for k, t in self.pasos:
            if k == "descargando" and im:
                t += f" ({gb(im['bytes_comprimida'])})"
            if k == "grabando" and im:
                t += f" ({gb(im['bytes_img'])})"
            self.etq_pasos[k] = tk.Label(self.zona_pasos, text="○  " + t, anchor="w", bg=C["muro"], fg=C["tinta2"],
                                         font=f + (12,))
            self.etq_pasos[k].texto = t
            self.etq_pasos[k].pack(fill="x")
        self.zona_error = tk.Frame(cuerpo, bg=C["muro"])
        self.zona_error.pack(fill="x")
        self.boton = Boton(cuerpo, "Borrar y preparar", self._preparar)
        self.boton.pack(anchor="w", pady=(20, 0))
        pie = tk.Frame(self.raiz, bg=C["muro"], padx=32, pady=12)
        pie.pack(fill="x", side="bottom")
        ayuda = tk.Label(pie, text="Ayuda y preguntas: app.usbtv.win", font=f + (11, "underline"), bg=C["muro"],
                         fg=C["tinta2"], cursor="hand2")
        ayuda.pack(side="left")
        ayuda.bind("<Button-1>", lambda e: webbrowser.open(AYUDA))
        self._pintar_discos()
        if self.error_inicio:
            self._mensaje("No se puede continuar: " + self.error_inicio, C["mal"])

    @staticmethod
    def _barras(cv, ancho):
        cv.delete("all")
        w = ancho / len(BARRAS)
        for i, col in enumerate(BARRAS):
            cv.create_rectangle(i * w, 0, (i + 1) * w + 1, 8, fill=col, width=0)

    def _mensaje(self, texto, color=None):
        self.estado.config(text=texto, fg=color or C["tinta2"])

    def _progreso(self, fraccion):
        self.barra.delete("all")
        if fraccion is None:
            return
        w = self.barra.winfo_width()
        self.barra.create_rectangle(0, 0, max(0, min(1, fraccion)) * w, 12, fill=C["tinta"], width=0)

    def _pintar_discos(self):
        tk = self.tk
        for w in self.zona_discos.winfo_children():
            w.destroy()
        if not self.aptos:
            tk.Label(self.zona_discos, anchor="w", justify="left", wraplength=490, bg=C["muro"], fg=C["tinta"],
                     font=("TkDefaultFont", 13),
                     text="Conecta un pendrive USB de 4 GB o más. Aparecerá aquí solo.\n"
                          "Los discos internos de este computador nunca se muestran.").pack(fill="x")
        for d in self.aptos:
            tk.Radiobutton(self.zona_discos, text=G.nombre_disco(d), value=d["path"], variable=self.elegido,
                           anchor="w", bg=C["muro"], fg=C["tinta"], activebackground=C["muro"],
                           selectcolor=C["muro"], font=("TkDefaultFont", 13), highlightthickness=0).pack(fill="x")
        rutas = [d["path"] for d in self.aptos]
        if self.elegido.get() not in rutas:
            self.elegido.set(rutas[0] if len(rutas) == 1 else "")
        listo = bool(self.aptos) and not self.ocupado and self.man is not None
        self.boton.habilitar(listo)
        if not self.ocupado and not self.error_inicio:
            if len(self.aptos) > 1:
                self._mensaje("Hay más de un pendrive conectado: elige cuál borrar.")
            elif self.aptos:
                self._mensaje("Todo lo que tenga este pendrive se borrará.")
            else:
                self._mensaje("")

    # --- deteccion de pendrives en segundo plano
    def _sondear(self):
        def ciclo():
            while True:
                if not self.ocupado:
                    try:
                        info = self.simulados if self.simulados is not None else G.leer_discos()
                        tam = self.man["imagen"]["bytes_img"] if self.man else 4 * 10**9
                        self.q.put(("discos", G.pendrives(tam, info)))
                    except Exception as e:
                        self.q.put(("discos_error", str(e)))
                time.sleep(2.5)
        threading.Thread(target=ciclo, daemon=True).start()

    def _atender(self):
        try:
            while True:
                tipo, dato = self.q.get_nowait()
                if tipo == "discos" and not self.ocupado:
                    if [d["path"] for d in dato] != [d["path"] for d in self.aptos]:
                        self.aptos = dato
                        self._pintar_discos()
                elif tipo == "discos_error" and not self.ocupado:
                    self._mensaje("No se pudo leer la lista de discos: " + dato, C["mal"])
                elif tipo == "avance":
                    fase, hecho, total = dato
                    self._marcar(fase)
                    nombre = dict(PASOS).get(fase, fase)
                    detalle = f": {gb(hecho)} de {gb(total)}" if total and fase in ("descargando", "grabando",
                                                                                     "comprobando", "verificando") else ""
                    if fase == "permiso":
                        detalle = ": escribe tu contraseña en la ventana de macOS"
                    self._mensaje(nombre + detalle)
                    self._progreso(hecho / total if total else None)
                elif tipo == "fin":
                    self._terminar(*dato)
        except queue.Empty:
            pass
        self.raiz.after(150, self._atender)

    def _marcar(self, fase, error=False):
        claves = [k for k, _ in self.pasos]
        if fase not in claves:
            return
        i = claves.index(fase)
        for j, k in enumerate(claves):
            e = self.etq_pasos[k]
            if j < i:
                e.config(text="✓  " + e.texto, fg=C["bien"], font=("TkDefaultFont", 12))
            elif j == i:
                e.config(text=("✕  " if error else "▸  ") + e.texto, fg=C["mal"] if error else C["tinta"],
                         font=("TkDefaultFont", 12, "bold"))
            else:
                e.config(text="○  " + e.texto, fg=C["tinta2"], font=("TkDefaultFont", 12))
        self.fase = fase

    # --- preparar
    def _preparar(self):
        from tkinter import messagebox
        d = next((x for x in self.aptos if x["path"] == self.elegido.get()), None)
        if d is None:
            self._mensaje("Elige primero el pendrive.", C["mal"])
            return
        if not messagebox.askyesno(
                "Borrar el pendrive", f"Se borrará TODO lo que hay en:\n\n{G.nombre_disco(d)}\n\n"
                "Esto no se puede deshacer. ¿Borrar y preparar este pendrive?",
                icon="warning", default="no", parent=self.raiz):
            self._mensaje("Cancelado. No se tocó ningún disco.")
            return
        self.ocupado = True
        self.boton.habilitar(False, "Preparando…")
        threading.Thread(target=self._trabajo, args=(d, self.aceptada), daemon=True).start()

    def _avance(self, fase, hecho=0, total=0, **_):
        self.q.put(("avance", (fase, hecho, total)))

    def _trabajo(self, d, avisar=False):
        log = G.log
        log.info("pendrive elegido: %s", json.dumps(d, ensure_ascii=False, default=str))
        try:
            im = self.man["imagen"]
            origen = G.descargar(im, progreso=self._avance)
            log.info("descarga verificada: %s", origen)
            if sys.platform == "darwin":
                disco = os.path.basename(d["path"])
            elif sys.platform == "win32":  # la app corre como administrador (manifiesto uac-admin)
                disco = str(d.get("numero"))
            else:
                raise G.Bloqueo("en Linux usa el asistente usbtv-installer.sh.")
            rep = G.ejecutar_grabacion(origen, disco, self._avance, uid=d.get("uid"), expulsar=False)
            log.info("grabacion OK: %s", json.dumps(rep, ensure_ascii=False))
            self._aviso(d, avisar)
            self.q.put(("fin", (True, "", False)))
        except G.PermisoMac as e:
            log.error("permiso de macOS: %s", e)
            self.q.put(("fin", (False, str(e), True)))
        except G.Bloqueo as e:
            log.error("bloqueado: %s", e)
            self.q.put(("fin", (False, str(e), False)))
        except Exception as e:
            log.exception("error inesperado")
            self.q.put(("fin", (False, f"error inesperado: {e}", False)))

    def _aviso(self, d, avisar):
        """Aviso anonimo autorizado al aceptar la politica (nunca falla) y, en macOS, expulsar el pendrive despues."""
        self._avance("listo")
        if aviso_uso is not None and avisar:
            mac = sys.platform == "darwin"
            r = aviso_uso.enviar(self.man.get("modelo", ""), self.man.get("release") or self.man.get("version", ""),
                                 origen="app-macos" if mac else "app-windows", disco=d["path"] if mac else None,
                                 consentimiento=True)
            G.log.info("aviso de uso: %s", {k: v for k, v in (r or {}).items() if k != "registro"})
        if sys.platform == "darwin":
            G.expulsar_mac(os.path.basename(d["path"]))

    def _terminar(self, ok, error, permiso=False):
        tk = self.tk
        self.ocupado = False
        for w in self.zona_error.winfo_children():
            w.destroy()
        if ok:
            self._marcar("listo")
            self.etq_pasos["listo"].config(text="✓  " + self.etq_pasos["listo"].texto, fg=C["bien"])
            self._progreso(1)
            extra = "Ya lo expulsamos: puedes retirarlo." if sys.platform == "darwin" else "Ya puedes retirarlo."
            self._mensaje("Listo. El pendrive quedó grabado y comprobado. " + extra, C["bien"])
            self.boton.habilitar(False, "Pendrive listo")
            self.raiz.after(6000, lambda: self.boton.habilitar(bool(self.aptos), "Preparar otro pendrive"))
            return
        self._marcar(getattr(self, "fase", "descargando"), error=True)
        self._progreso(None)
        copia = None
        if self.registro and os.path.exists(self.registro):  # el registro queda solo en Descargas para investigar
            copia = os.path.join(carpeta_descargas(), "USBTV-registro-" + os.path.basename(self.registro)[11:-4] + ".txt")
            try:
                shutil.copyfile(self.registro, copia)
            except OSError:
                copia = self.registro
        texto = "No se completó: " + error
        if permiso:
            texto += ("\n\nmacOS necesita que autorices a USBTV Instalador: en Ajustes del Sistema › Privacidad y "
                      "seguridad › Acceso total al disco, activa USBTV Instalador (si no está en la lista, pulsa + y "
                      "elígela en Aplicaciones). Después pulsa Reintentar.")
        if copia:
            texto += f"\n\nGuardamos el registro en {copia}"
        self._mensaje(texto, C["mal"])
        fila = tk.Frame(self.zona_error, bg=C["muro"])
        fila.pack(fill="x", pady=(8, 0))
        if permiso:
            b = tk.Label(fila, text="Abrir Ajustes de privacidad", font=("TkDefaultFont", 12, "underline"),
                         bg=C["muro"], fg=C["tinta"], cursor="hand2")
            b.pack(side="left", padx=(0, 16))
            b.bind("<Button-1>", lambda e: subprocess.Popen(["open", AJUSTES_DISCO]))
        if copia:
            b = tk.Label(fila, text="Mostrar el registro", font=("TkDefaultFont", 12, "underline"), bg=C["muro"],
                         fg=C["tinta"], cursor="hand2")
            b.pack(side="left")
            b.bind("<Button-1>", lambda e: mostrar_archivo(copia))
        self.boton.habilitar(bool(self.aptos), "Reintentar")


def ventana(discos_simulados=None, cerrar_en=None, log=None):
    import tkinter as tk
    raiz = tk.Tk()
    app = App(raiz, discos_simulados)
    if cerrar_en:
        politica = not app.aceptada
        if politica:  # la prueba acepta la politica a mitad de camino para ver las pantallas
            raiz.after(int(cerrar_en * 400), app._aceptar)
        # y al final muestra como se ve un fallo (paso marcado, registro guardado y, en macOS, ayuda de permisos)
        raiz.after(int(cerrar_en * 700), lambda: (app._avance("grabando", 1_200_000_000, 2_270_167_040),
                                                  app.raiz.after(300, lambda: app._terminar(
                                                      False, "prueba de la pantalla de error (simulada)",
                                                      sys.platform == "darwin"))))

        def fin():
            registrar(log, json.dumps({"gui": "ok", "politica": politica, "aptos": [d["path"] for d in app.aptos],
                                       "tk": raiz.tk.eval("info patchlevel")}))
            raiz.destroy()
        raiz.after(int(cerrar_en * 1000), fin)
    raiz.mainloop()
    return 0


SIMULADOS = {"blockdevices": [
    {"name": "disk4", "path": "/dev/disk4", "type": "disk", "tran": "usb", "rm": True, "hotplug": True,
     "size": 32_000_000_000, "model": "SanDisk Ultra", "mountpoint": None, "children": []},
    {"name": "disk0", "path": "/dev/disk0", "type": "disk", "tran": "interno", "rm": False, "hotplug": False,
     "size": 500_000_000_000, "model": "APPLE SSD", "mountpoint": None,
     "children": [{"path": "/dev/disk0s1", "type": "part", "mountpoint": "/"}]}]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--escribir", action="store_true")
    ap.add_argument("--origen"); ap.add_argument("--disco"); ap.add_argument("--uid")
    ap.add_argument("--estado"); ap.add_argument("--manifiesto"); ap.add_argument("--log")
    ap.add_argument("--prueba-ci", action="store_true")
    ap.add_argument("--no-expulsar", action="store_true", help="la ventana expulsa despues de dejar el aviso")
    ap.add_argument("--autoprueba", action="store_true")
    ap.add_argument("--autoprueba-gui", type=float)
    a, _resto = ap.parse_known_args(argv)  # macOS puede agregar -psn_... al abrir la app
    if getattr(sys, "frozen", False) and not os.environ.get("SSL_CERT_FILE"):
        try:  # el Python empaquetado no ve los certificados de macOS: todo HTTPS usa los de certifi
            import certifi
            os.environ["SSL_CERT_FILE"] = certifi.where()
        except ImportError:
            pass
    if a.escribir:
        return modo_escribir(a)
    if a.autoprueba:
        return autoprueba(a.log)
    if a.autoprueba_gui:
        return ventana(SIMULADOS, a.autoprueba_gui, a.log)
    return ventana()


if __name__ == "__main__":
    sys.exit(main())
