#!/usr/bin/env python3
"""Descarga una imagen OCI/Docker de Docker Hub (sin docker) y extrae sus capas en un directorio."""
import json, sys, os, urllib.request, hashlib, tarfile
repo, tag, arch, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
def tok():
    u=f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo}:pull"
    return json.load(urllib.request.urlopen(u))["token"]
T=tok()
def get(url, accept=None, stream=False):
    r=urllib.request.Request(url, headers={"Authorization":"Bearer "+T, "Accept": accept or "*/*"})
    return urllib.request.urlopen(r)
base=f"https://registry-1.docker.io/v2/{repo}"
ml=json.load(get(f"{base}/manifests/{tag}", "application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.list.v2+json"))
dig=[m["digest"] for m in ml["manifests"] if m["platform"]["architecture"]==arch][0]
man=json.load(get(f"{base}/manifests/{dig}","application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json"))
os.makedirs(out+"/blobs",exist_ok=True)
json.dump({"index":ml,"manifest_digest":dig,"manifest":man},open(out+"/manifest.json","w"),indent=1)
cfg=get(f"{base}/blobs/{man['config']['digest']}").read(); open(out+"/config.json","wb").write(cfg)
for l in man["layers"]:
    d=l["digest"]; p=out+"/blobs/"+d.replace(":","_")
    if os.path.exists(p) and hashlib.sha256(open(p,'rb').read()).hexdigest()==d.split(":")[1]: continue
    print("descargando",d,l["size"],flush=True)
    r=get(f"{base}/blobs/{d}"); h=hashlib.sha256()
    with open(p,"wb") as f:
        while True:
            b=r.read(1<<20)
            if not b: break
            h.update(b); f.write(b)
    assert h.hexdigest()==d.split(":")[1], "sha256 no coincide "+d
    print("ok",d,flush=True)
print("CAPAS_OK", len(man["layers"]))
