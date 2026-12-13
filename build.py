#!/usr/bin/env python3
"""Build the core PWA first; optional PhotoCraft must never block deployment."""
import pathlib, urllib.request, zipfile, tempfile, shutil, hashlib, os
root=pathlib.Path(__file__).resolve().parent
out=root/"dist"
if out.exists(): shutil.rmtree(out)
out.mkdir()
for name in ("index.html","app.js","profiles.js","sw.js","manifest.json","icon.svg","cutout-worker.js","photocraft-alpha.js","photocraft-license.txt"):
    shutil.copy2(root/name,out/name)
# Serve browser runtime on the app origin, avoiding cross-origin module/WASM imports.
try:
    ki=out/"ki"
    ki.mkdir()
    for name in ("transformers.min.js","ort-wasm-simd-threaded.jsep.mjs","ort-wasm-simd-threaded.jsep.wasm"):
        url="https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/dist/"+name
        with urllib.request.urlopen(url,timeout=45) as src, (ki/name).open("wb") as dst:
            shutil.copyfileobj(src,dst)
        if (ki/name).stat().st_size>25*1024*1024:
            raise ValueError("Runtime asset exceeds Cloudflare limit")
    print("Local KI runtime ready",flush=True)
except Exception as e:
    shutil.rmtree(out/"ki",ignore_errors=True)
    print("WARNING: local KI runtime unavailable; CDN fallback enabled:",e,flush=True)
print("Core DTF Studio ready",flush=True)
version="0.24.6"
if os.environ.get("ENABLE_PHOTOCRAFT","0")=="1":
    try:
        base=f"https://github.com/storytold/photocraft/releases/download/v{version}/"
        asset=f"photocraft-web-{version}.zip"
        with tempfile.TemporaryDirectory() as tmp:
            tmp=pathlib.Path(tmp)
            archive=tmp/asset
            with urllib.request.urlopen(base+asset,timeout=30) as src, archive.open("wb") as dst:
                shutil.copyfileobj(src,dst)
            with urllib.request.urlopen(base+"SHA256SUMS.txt",timeout=30) as src:
                sums=src.read().decode()
            expected=next((line.split()[0] for line in sums.splitlines() if line.split() and line.split()[-1].lstrip("*")==asset),None)
            with archive.open("rb") as f:
                digest=hashlib.sha256()
                for block in iter(lambda:f.read(1024*1024),b""): digest.update(block)
            if not expected or digest.hexdigest().lower()!=expected.lower():
                raise ValueError("PhotoCraft checksum validation failed")
            unpack=tmp/"unpack"
            with zipfile.ZipFile(archive) as z:
                for member in z.infolist():
                    dest=(unpack/member.filename).resolve()
                    if not dest.is_relative_to(unpack.resolve()): raise ValueError("Unsafe ZIP path")
                z.extractall(unpack)
            source=unpack/f"photocraft-web-{version}"
            if not (source/"index.html").is_file(): raise ValueError("Unexpected upstream archive layout")
            for p in source.rglob("*"):
                if p.is_file() and p.stat().st_size>25*1024*1024: raise ValueError(f"Cloudflare asset too large: {p}")
            shutil.copytree(source,out/"photocraft")
            (out/"photocraft"/"sobotec-version.txt").write_text(version)
        print("PhotoCraft installed",flush=True)
    except Exception as e:
        shutil.rmtree(out/"photocraft",ignore_errors=True)
        print("WARNING: optional PhotoCraft unavailable:",e,flush=True)
else:
    print("PhotoCraft temporarily disabled; core app remains available.",flush=True)
