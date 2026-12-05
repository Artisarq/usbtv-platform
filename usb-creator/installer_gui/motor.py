"""USBTV Installer, motor de la interfaz grafica.

Une las piezas que ya existian y no las reemplaza:
  - USBTV Core (compatibility/compat.json): fabricantes, modelos, perfil de hardware y estado de compatibilidad.
  - usbtv_installer.py: grabacion de imagenes de USBTV OS con proteccion de discos.
  - resmart_creator.py + payloads.json: copia de archivos (apps de prueba) a un pendrive ya formateado, sin formatear.
  - preparar.json (+ preparar.json.sig): manifiesto de descargas, verificado por SHA-256 y firma Ed25519.

Ninguna funcion de este modulo escribe en un disco sin recibir el disco elegido y la confirmacion exacta
"BORRAR <disco>"; la revision del disco se repite aqui aunque la interfaz ya la haya hecho.
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
CREADOR = os.path.dirname(AQUI)                      # carpeta usb-creator
sys.path.insert(0, CREADOR)
import usbtv_installer as I          # noqa: E402
import aviso_uso                     # noqa: E402
import resmart_creator as RC         # noqa: E402
import ed25519_puro                  # noqa: E402

TIPOS = {"imagen": "Grabar imagen de USBTV OS", "archivos": "Copiar archivos al pendrive (sin formatear)",
         "ninguno": "Nada que preparar todavia"}
ESTADOS = {"compatible_verificado": "Verificado", "compatible_parcial": "Parcial",
           "compatibilidad_experimental": "Experimental", "pendiente_investigacion": "En investigación",
           "incompatible_restricciones": "Con restricciones"}


def _buscar(*candidatos):
    for c in candidatos:
        if c and os.path.exists(c):
            return c
    return candidatos[-1]


class Motor:
    def __init__(self, raiz=None, compat=None, simulacion=None):
        self.raiz = raiz or os.environ.get("USBTV_RAIZ") or os.path.dirname(CREADOR)
        self.compat_path = compat or _buscar(os.environ.get("USBTV_COMPAT"),
                                             os.path.join(self.raiz, "compatibility", "compat.json"),
                                             os.path.join(AQUI, "compat.json"),
                                             os.path.join(self.raiz, "usbtv-core", "compat.json"))
        self.compat = json.load(open(self.compat_path, encoding="utf-8"))
        # resmart_creator busca releases/ y VERSION junto a su carpeta; se le indica la raiz real del proyecto
        RC.ROOT = self.raiz
        RC.VERSION_FILE = _buscar(os.path.join(self.raiz, "VERSION"), os.path.join(CREADOR, "VERSION"))
        self.modelos = {m["id"]: m for m in self.compat["models"]}
        self.plataformas = {p["id"]: p for p in self.compat.get("platforms", [])}
        self.imagenes = I.cargar(os.path.join(CREADOR, "imagenes.json"))
        self.payloads = json.load(open(os.path.join(CREADOR, "payloads.json"), encoding="utf-8"))
        self.manifiesto_path = os.path.join(CREADOR, "preparar.json")
        self.manifiesto = json.load(open(self.manifiesto_path, encoding="utf-8"))
        self.claves = json.load(open(os.path.join(AQUI, "claves-publicas.json"), encoding="utf-8"))["claves"]
        # simulacion: {"discos": <formato lsblk>, "archivos": {"/dev/sdX": "ruta de archivo"}}. Nunca toca un disco real.
        self.simulacion = simulacion
        self.cache = os.environ.get("USBTV_CACHE") or os.path.join(os.path.expanduser("~"), "USBTV-descargas")
        self.trabajo = {"estado": "inactivo", "pasos": [], "resultado": None}
        self._lock = threading.Lock()

    # ------------------------------------------------------------ catalogo
    def fabricantes(self):
        c = {}
        for m in self.modelos.values():
            c[m["manufacturer"]] = c.get(m["manufacturer"], 0) + 1
        return [{"nombre": k, "modelos": v} for k, v in sorted(c.items(), key=lambda kv: kv[0].lower())]

    def modelos_de(self, fabricante):
        out = [m for m in self.modelos.values() if m["manufacturer"] == fabricante]
        return [{"id": m["id"], "modelo": m["model"], "anios": self._anios(m), "estado": m["state"],
                 "estado_texto": ESTADOS.get(m["state"], m["state"]), "tipo": self.plan(m["id"])["tipo"]}
                for m in sorted(out, key=lambda m: m["model"].lower())]

    @staticmethod
    def _anios(m):
        a, b = m.get("year_from"), m.get("year_to")
        return f"{a}-{b}" if a and b and a != b else str(a or b or "")

    def ficha(self, model_id):
        m = self.modelos.get(model_id)
        if not m:
            raise I.Bloqueo(f"modelo desconocido: {model_id}")
        p = self.plataformas.get(m.get("platform_id") or "", {})
        hw = {"Plataforma": p.get("family"), "Fabricante del SoC": p.get("vendor"),
              "Procesador": m.get("processor") or p.get("cpu"), "Arquitectura": m.get("architecture") or p.get("architecture"),
              "Memoria RAM (MB)": m.get("memory_mb") or p.get("ram_mb"), "Flash (MB)": p.get("flash_mb"),
              "Sistema del TV": p.get("os"), "Firmware": m.get("firmware"), "Bootloader": m.get("bootloader") or p.get("bootloader"),
              "Controlador USB": p.get("usb_controller"), "Conectividad": m.get("connectivity") or p.get("network"),
              "Mecanismo de ejecucion": m.get("exec_mechanism"), "Riesgo": m.get("risk_level")}
        ev = m.get("evidence") or []
        return {"id": m["id"], "fabricante": m["manufacturer"], "modelo": m["model"], "anios": self._anios(m),
                "estado": m["state"], "estado_texto": ESTADOS.get(m["state"], m["state"]), "motivo": m.get("state_reason"),
                "hardware": {k: v for k, v in hw.items() if v not in (None, "")},
                "desconocido": [k for k, v in hw.items() if v in (None, "")],
                "notas": m.get("notes"), "limitaciones": p.get("limitations"),
                "evidencia": {"total": len(ev), "por_tipo": _contar(ev, "kind"), "por_resultado": _contar(ev, "result")},
                "revision": m.get("last_review"), "plan": self.plan(model_id)}

    def plan(self, model_id):
        """Que puede hacer el instalador para este modelo, sin inventar: imagen, archivos o nada (con el motivo)."""
        m = self.modelos.get(model_id) or {}
        img = next((x for x in self.imagenes["modelos"] if x.get("compat_id") == model_id and x.get("perfil")), None)
        if img:
            perfil = self.imagenes["perfiles"][img["perfil"]]
            real = img.get("estado_arranque") == "real"
            return {"tipo": "imagen", "titulo": TIPOS["imagen"], "instalable": True, "experimental": not real,
                    "modelo_instalador": img["id"], "version": perfil.get("version"), "perfil": img["perfil"],
                    "arranque": perfil.get("arranque"), "arquitectura": perfil.get("arquitectura"),
                    "motivo": img.get("motivo") if not real else "arranque comprobado en hardware real",
                    "bytes": self.manifiesto["imagen"]["bytes_img"], "faltantes": []}
        pl = self.payloads["por_modelo"].get(model_id)
        if pl:
            falt = []
            for it in pl.get("archivos", []):
                rel = it.get("origen") or it.get("origen_dir")
                if not os.path.exists(os.path.join(self.raiz, rel)):
                    falt.append({"archivo": rel, "motivo": it.get("si_falta", "aun no se genera")})
            if pl.get("bloqueado"):
                falt.append({"archivo": "-", "motivo": pl["bloqueado"]})
            return {"tipo": "archivos", "titulo": TIPOS["archivos"], "instalable": not falt,
                    "experimental": m.get("state") != "compatible_verificado",
                    "motivo": "copia archivos de prueba a un pendrive FAT32/exFAT ya formateado",
                    "faltantes": falt, "instrucciones": pl.get("instrucciones", "")}
        img_sin = next((x for x in self.imagenes["modelos"] if x.get("compat_id") == model_id), None)
        motivo = (img_sin or {}).get("motivo") or m.get("state_reason") or "sin paquete de instalacion para este registro"
        return {"tipo": "ninguno", "titulo": TIPOS["ninguno"], "instalable": False, "experimental": True,
                "motivo": motivo, "faltantes": []}

    # ------------------------------------------------------------ firmas y hashes
    def verificar_manifiesto(self):
        raw = open(self.manifiesto_path, "rb").read()
        sig_path = self.manifiesto_path + ".sig"
        r = {"archivo": "preparar.json", "sha256": hashlib.sha256(raw).hexdigest()}
        if not os.path.exists(sig_path):
            r.update(firma="ausente", texto="Sin firma: las descargas se comprueban solo con SHA-256.")
            return r
        try:
            sig = base64.b64decode(open(sig_path, "rb").read().strip(), validate=True)
        except Exception:
            r.update(firma="invalida", texto="La firma no se puede leer.")
            return r
        for k in self.claves:
            if ed25519_puro.verify(base64.b64decode(k["publica_b64"]), raw, sig):
                r.update(firma="valida", clave=k["id"], uso=k["uso"],
                         texto=f"Firma Ed25519 valida con la clave {k['id']} ({k['uso']}).")
                return r
        r.update(firma="invalida", texto="La firma no corresponde a ninguna clave de USBTV. No se usa este manifiesto.")
        return r

    # ------------------------------------------------------------ discos
    def discos(self, model_id):
        plan = self.plan(model_id)
        if plan["tipo"] == "imagen":
            info = self.simulacion["discos"] if self.simulacion else I.leer_discos()
            aptos, rech = _clasificar(info, plan["bytes"])
            fmt = lambda d: {"ruta": d["path"], "nombre": os.path.basename(d["path"]), "modelo": (d.get("model") or "").strip(),
                             "bytes": int(d.get("size") or 0)}
            return {"modo": "disco", "aptos": [fmt(d) for d in aptos],
                    "excluidos": [dict(fmt(d), motivo=mo) for d, mo in rech], "simulacion": bool(self.simulacion)}
        if plan["tipo"] == "archivos":
            vols = self.simulacion.get("volumenes", []) if self.simulacion else RC.list_devices()
            ok = [v for v in vols if (v.get("fstype") or "").lower() in RC.OK_FS]
            no = [dict(v, motivo=f"sistema de archivos {v.get('fstype') or 'desconocido'}: se necesita FAT32 o exFAT "
                                 "(este modo no formatea)") for v in vols if v not in ok]
            return {"modo": "volumen", "aptos": ok, "excluidos": no, "simulacion": bool(self.simulacion)}
        return {"modo": "ninguno", "aptos": [], "excluidos": [], "simulacion": bool(self.simulacion)}

    # ------------------------------------------------------------ preparar (en un hilo; la interfaz consulta progreso)
    def iniciar(self, model_id, destino, confirmacion, acepto_experimental=False, imagen=None, avisar=True):
        with self._lock:
            if self.trabajo["estado"] == "trabajando":
                raise I.Bloqueo("ya hay una preparacion en curso")
            plan = self.plan(model_id)
            if not plan["instalable"]:
                if plan.get("faltantes"):
                    raise I.Bloqueo("faltan archivos del paquete: " + ", ".join(f["archivo"] for f in plan["faltantes"]))
                raise I.Bloqueo("este modelo no tiene nada instalable: " + plan["motivo"])
            if plan["experimental"] and not acepto_experimental:
                raise I.Bloqueo("hay que aceptar expresamente que es una prueba experimental")
            if self.verificar_manifiesto()["firma"] == "invalida":
                raise I.Bloqueo("el manifiesto de descargas tiene una firma invalida")
            if plan["tipo"] == "imagen":
                d = next((x for x in self.discos(model_id)["aptos"] if x["ruta"] == destino), None)
                if not d:
                    raise I.Bloqueo(f"{destino} no esta entre los pendrives aptos")
                if (confirmacion or "").strip() != f"BORRAR {d['nombre']}":
                    raise I.Bloqueo(f"confirmacion incorrecta: escriba exactamente BORRAR {d['nombre']}")
            else:
                v = next((x for x in self.discos(model_id)["aptos"] if x["mountpoint"] == destino), None)
                if not v:
                    raise I.Bloqueo(f"{destino} no esta entre las unidades aptas")
                if (confirmacion or "").strip().upper() != "COPIAR":
                    raise I.Bloqueo("confirmacion incorrecta: escriba COPIAR")
            self.trabajo = {"estado": "trabajando", "pasos": [], "resultado": None, "modelo": model_id,
                            "avisar": bool(avisar)}
        t = threading.Thread(target=self._ejecutar, args=(model_id, plan, destino, confirmacion, imagen), daemon=True)
        t.start()
        return self.trabajo

    def _paso(self, texto):
        self.trabajo["pasos"].append({"hora": dt.datetime.now().strftime("%H:%M:%S"), "texto": texto})

    def _ejecutar(self, model_id, plan, destino, confirmacion, imagen):
        try:
            if plan["tipo"] == "imagen" and sys.platform == "win32" and not self.simulacion:
                self.trabajo["resultado"] = self._rufus(model_id, imagen)
                self._avisar_rufus(model_id)
                self.trabajo["estado"] = "listo"
                return
            if plan["tipo"] == "imagen":
                import preparar_usb as P
                img = P.preparar_imagen(self.manifiesto, imagen, self.cache, self._paso)
                archivo = (self.simulacion or {}).get("archivos", {}).get(destino)
                if self.simulacion and not archivo:
                    raise I.Bloqueo("simulacion sin archivo destino para " + destino)
                info = self.simulacion["discos"] if self.simulacion else None
                rep = I.grabar(self.imagenes, plan["modelo_instalador"], img,
                               disco=None if archivo else destino, archivo=archivo,
                               confirmacion=confirmacion, laboratorio=plan["experimental"],
                               informe=os.path.join(self.cache, "informe-preparacion.json"),
                               out=self._paso, info_discos=info, macos_experimental=sys.platform == "darwin")
                self.trabajo["resultado"] = {"ok": True, "verificacion": rep["verificacion"], "sha256": rep["sha256_leido"],
                                             "simulacion": bool(archivo), "instrucciones": self.instrucciones(model_id)}
                if not archivo:
                    self._avisar(model_id, destino)
            else:
                m = self.modelos[model_id]
                man = RC.prepare(m, destino, [], "vfat" if self.simulacion else _fs_de(destino),
                                 test_dir=bool(self.simulacion), assume_yes=True, out=self._paso)
                self.trabajo["resultado"] = {"ok": True, "verificacion": "OK", "archivos": len(man),
                                             "simulacion": bool(self.simulacion), "instrucciones": self.instrucciones(model_id)}
            os.makedirs(self.cache, exist_ok=True)
            ruta = os.path.join(self.cache, f"INSTRUCCIONES-{model_id}.txt")
            open(ruta, "w", encoding="utf-8").write(self.trabajo["resultado"]["instrucciones"])
            self.trabajo["resultado"]["archivo_instrucciones"] = ruta
            self._paso("instrucciones guardadas en " + ruta)
            self.trabajo["estado"] = "listo"
        except (I.Bloqueo, RC.CreatorError, OSError, subprocess.CalledProcessError) as e:
            self._paso("DETENIDO: " + str(e))
            self.trabajo.update(estado="error", resultado={"ok": False, "error": str(e)})

    # ------------------------------------------------------------ aviso anonimo (contador de USB preparados)
    def _avisar(self, model_id, disco):
        """Solo pendrives con USBTV OS grabado y verificado, nunca en simulacion; la politica aceptada al inicio lo autoriza."""
        if not self.trabajo.get("avisar") or self.simulacion:
            self.trabajo["resultado"]["aviso"] = {"enviado": False, "detalle": "aviso desactivado"}
            return
        r = aviso_uso.enviar(model_id, self.manifiesto.get("release", ""), origen="installer_gui", disco=disco)
        r.pop("registro", None)
        self.trabajo["resultado"]["aviso"] = r
        self._paso("aviso anonimo a usbtv.win: " + ("enviado" if r["enviado"] else r["detalle"])
                   + ("; registro dejado en el pendrive" if r.get("pendrive") else "; no se encontro USBTV_BOOT"))

    def _avisar_rufus(self, model_id):
        if not self.trabajo.get("avisar"):
            return
        reg = aviso_uso.nuevo_registro(model_id, self.manifiesto.get("release", ""), "installer_gui")
        self.trabajo["resultado"]["aviso"] = {"enviado": False, "detalle": "se enviara cuando Rufus termine"}

        def esperar():
            r = aviso_uso.marcar_y_avisar(reg, espera=1800)
            self.trabajo["resultado"]["aviso"] = r
            self._paso("aviso anonimo a usbtv.win: " + ("enviado" if r["enviado"] else r["detalle"]))
        threading.Thread(target=esperar, daemon=True).start()

    def _rufus(self, model_id, imagen=None):
        """Windows: Rufus no se puede automatizar por linea de comandos (solo -i preselecciona la imagen).
        Se descarga la version fijada, se verifica su SHA-256 y se abre con la imagen cargada; la persona elige el
        pendrive en Rufus y Rufus pide confirmar el borrado. Sin probar en un Windows real."""
        import preparar_usb as P
        ru, im = self.manifiesto["rufus"], self.manifiesto["imagen"]
        os.makedirs(self.cache, exist_ok=True)
        exe = P.descargar(ru["url"], os.path.join(self.cache, f"rufus-{ru['version']}.exe"), ru["sha256"], self._paso)
        img = imagen or P.descargar(im["url"], os.path.join(self.cache, im["archivo"]), im["sha256_comprimida"], self._paso)
        self._paso(f"Rufus {ru['version']} y la imagen verificados por SHA-256; abriendo Rufus")
        subprocess.Popen([exe, "-g", "-l", "es-ES", "-i", img])
        return {"ok": True, "verificacion": "a cargo de Rufus", "rufus": True, "simulacion": False,
                "instrucciones": "En Rufus: elija el pendrive en Dispositivo, pulse EMPEZAR y revise el nombre del disco "
                                 "antes de aceptar el aviso de borrado.\n\n" + self.instrucciones(model_id)}

    def progreso(self):
        return self.trabajo

    # ------------------------------------------------------------ instrucciones, diagnostico, recuperacion
    def instrucciones(self, model_id):
        m = self.modelos[model_id]
        plan = self.plan(model_id)
        lin = [f"USBTV Installer - instrucciones para {m['manufacturer']} {m['model']}",
               f"Estado de compatibilidad: {ESTADOS.get(m['state'], m['state'])}. {m.get('state_reason') or ''}".strip()]
        if plan["tipo"] == "imagen":
            perfil = self.imagenes["perfiles"][plan["perfil"]]
            lin += [f"USBTV OS {plan['version']} ({plan['arquitectura']}, {plan['arranque']}).",
                    "PRUEBA EXPERIMENTAL: " + plan["motivo"] if plan["experimental"] else "", "", perfil.get("instrucciones", "")]
        elif plan["tipo"] == "archivos":
            lin += ["", plan.get("instrucciones", "")]
        else:
            lin += ["", "No hay nada que preparar para este modelo todavia: " + plan["motivo"]]
        lin += ["", "Recuperacion:"] + [f"- {r}" for r in self.recuperacion(model_id)["pasos"]]
        return "\n".join(x for x in lin if x is not None).strip() + "\n"

    def recuperacion(self, model_id):
        plan = self.plan(model_id)
        pasos = []
        if plan["tipo"] == "imagen":
            pasos += ["Apague el equipo y retire el pendrive: el sistema original arranca igual que antes (USBTV OS no escribe en el disco interno).",
                      "Si una actualizacion de USBTV OS no arranca 3 veces seguidas, vuelve sola a la version anterior.",
                      "En el menu de SYSLINUX, 'recuperacion' abre una consola del initramfs."]
        elif plan["tipo"] == "archivos":
            pasos += ["Si se instalo una app de prueba, desinstalela desde el menu de aplicaciones del TV y reinicie.",
                      "Retire el pendrive. Estos paquetes no escriben el firmware del TV.",
                      "Para comprobar el pendrive: python3 resmart_creator.py verificar --destino <unidad>."]
        pasos += ["USBTV nunca pide actualizar o reemplazar el firmware del TV ni copiar archivos *upgrade*.bin.",
                  "Para volver a usar el pendrive como almacenamiento normal: " + _restaurar_texto()]
        return {"pasos": pasos}

    def diagnostico(self):
        herramientas = {h: bool(shutil.which(h)) for h in ("lsblk", "diskutil", "zstd", "powershell")}
        try:
            import zstandard  # noqa: F401
            herramientas["modulo zstandard"] = True
        except ImportError:
            herramientas["modulo zstandard"] = False
        es_admin = (os.geteuid() == 0) if hasattr(os, "geteuid") else None
        cache = []
        if os.path.isdir(self.cache):
            for n in sorted(os.listdir(self.cache)):
                f = os.path.join(self.cache, n)
                if os.path.isfile(f) and not n.endswith(".part"):
                    cache.append({"archivo": n, "bytes": os.path.getsize(f)})
        modo = {"linux": "grabacion directa habilitada", "darwin": "grabacion directa EXPERIMENTAL (sin prueba en Mac real)",
                "win32": "grabacion con Rufus (la persona elige el pendrive en Rufus)"}.get(sys.platform, "no soportado")
        return {"sistema": f"{platform.system()} {platform.release()} ({platform.machine()})", "python": sys.version.split()[0],
                "modo_grabacion": modo, "administrador": es_admin, "herramientas": herramientas,
                "manifiesto": self.verificar_manifiesto(), "cache": {"carpeta": self.cache, "archivos": cache},
                "simulacion": bool(self.simulacion),
                "compat": {"archivo": os.path.basename(self.compat_path), "generado": self.compat.get("generated"),
                           "modelos": len(self.modelos)}}

    def comprobar_descarga(self):
        """Pide solo el primer byte de la imagen (GET con Range). No usa HEAD: los enlaces firmados a los que
        redirige GitHub Releases responden 401 a HEAD aunque la descarga funcione."""
        url = self.manifiesto["imagen"]["url"]
        try:
            req = urllib.request.Request(url, headers={"Range": "bytes=0-0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                rango = r.headers.get("Content-Range") or ""
                total = rango.rsplit("/", 1)[-1] if "/" in rango else r.headers.get("Content-Length")
                r.read(1)
                return {"url": url, "estado": r.status, "bytes": total}
        except Exception as e:
            return {"url": url, "estado": "sin respuesta", "detalle": str(e)}


def _contar(ev, k):
    c = {}
    for e in ev:
        c[e.get(k) or "?"] = c.get(e.get(k) or "?", 0) + 1
    return c


def _clasificar(info, tam):
    aptos, rech = [], []
    for d in info.get("blockdevices", []):
        try:
            I.revisar_disco({"blockdevices": [d]}, d["path"], tam)
            aptos.append(d)
        except I.Bloqueo as e:
            rech.append((d, str(e)))
    return aptos, rech


def _fs_de(punto):
    for v in RC.list_devices():
        if v.get("mountpoint") == punto:
            return v.get("fstype")
    return None


def _restaurar_texto():
    if sys.platform == "darwin":
        return "Utilidad de Discos > elija el pendrive > Borrar > formato MS-DOS (FAT)."
    if sys.platform == "win32":
        return "Administracion de discos > clic derecho en el pendrive > Eliminar volumen > Nuevo volumen simple (FAT32 o exFAT)."
    return "GNOME Discos (o 'sudo mkfs.vfat -I /dev/sdX' revisando dos veces que sea el pendrive)."
