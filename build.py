#!/usr/bin/env python3
"""Stage Sobotec and the pinned upstream PhotoCraft web distribution for Cloudflare."""
import pathlib, urllib.request, zipfile, tempfile, shutil, hashlib, re
root=pathlib.Path(__file__).resolve().parent
version="0.24.6"
base=f"https://github.com/storytold/photocraft/releases/download/v{version}/"
asset=f"photocraft-web-{version}.zip"
out=root/"dist"
with tempfile.TemporaryDirectory() as tmp:
    tmp=pathlib.Path(tmp)
    archive=tmp/asset
    urllib.request.urlretrieve(base+asset, archive)
    sums=urllib.request.urlopen(base+"SHA256SUMS.txt",timeout=60).read().decode()
    expected=next((line.split()[0] for line in sums.splitlines() if line.split() and line.split()[-1].lstrip("*")==asset),None)
    if not expected or hashlib.file_digest(archive.open("rb"),"sha256").hexdigest().lower()!=expected.lower():
        raise SystemExit("PhotoCraft checksum validation failed")
    unpack=tmp/"unpack"
    with zipfile.ZipFile(archive) as z:
        for member in z.infolist():
            dest=(unpack/member.filename).resolve()
            if not dest.is_relative_to(unpack.resolve()): raise ValueError("Unsafe ZIP path")
        z.extractall(unpack)
    source=unpack/f"photocraft-web-{version}"
    if not (source/"index.html").is_file(): raise SystemExit("Unexpected upstream archive layout")
    if out.exists(): shutil.rmtree(out)
    out.mkdir()
    for name in ("index.html","app.js","profiles.js","sw.js","manifest.json","icon.svg"):
        shutil.copy2(root/name,out/name)
    shutil.copytree(source,out/"photocraft")
    for p in out.rglob("*"):
        if p.is_file() and p.stat().st_size>25*1024*1024: raise SystemExit(f"Cloudflare asset too large: {p}")
    (out/"photocraft"/"sobotec-version.txt").write_text(version)
    (out/"_headers").write_text("/photocraft/*\n  Cross-Origin-Resource-Policy: same-origin\n/photocraft/*.wasm\n  Content-Type: application/wasm\n")
    print("DTF Studio + PhotoCraft staged in dist")
