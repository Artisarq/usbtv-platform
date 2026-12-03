#!/usr/bin/env python3
"""Copia al initramfs los modulos pedidos y todas sus dependencias (descomprimidos), y genera modules.dep."""
import os, subprocess, sys
kver, listf, dest = sys.argv[1], sys.argv[2], sys.argv[3]
src = os.environ.get("MODROOT", "") + f"/lib/modules/{kver}"  # MODROOT: raiz de otra arquitectura
want = [w for l in open(listf) if not l.startswith("#") for w in l.split()]
idx = {}
for d, _, fs in os.walk(src + "/kernel"):
    for f in fs:
        n = f.split(".ko")[0]; idx[n] = os.path.join(d, f); idx[n.replace("-", "_")] = os.path.join(d, f)
done, order, missing = set(), [], []
def add(m):
    k = m.replace("-", "_")
    if k in done: return
    if m not in idx and k not in idx:
        missing.append(m); return  # integrado en el kernel (=y) o inexistente
    done.add(k); p = idx.get(m) or idx[k]
    deps = subprocess.run(["modinfo", "-F", "depends", p], capture_output=True, text=True).stdout.strip()
    for dd in filter(None, deps.split(",")): add(dd)
    order.append(p)
for m in want: add(m)
for p in order:
    rel = os.path.relpath(p, src); out = os.path.join(dest, "lib/modules", kver, rel)
    out = out[:-4] if out.endswith(".zst") else out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if p.endswith(".zst"): subprocess.run(["zstd", "-qdf", p, "-o", out], check=True)
    else: subprocess.run(["cp", p, out], check=True)
for f in ("modules.order", "modules.builtin", "modules.builtin.modinfo"):
    if os.path.exists(os.path.join(src, f)): subprocess.run(["cp", os.path.join(src, f), os.path.join(dest, "lib/modules", kver)])
subprocess.run(["depmod", "-b", dest, kver], check=True)
print(f"modulos copiados: {len(order)}; integrados o ausentes: {' '.join(missing) or '-'}")
