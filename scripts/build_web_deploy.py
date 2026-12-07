import gzip
import os
import shutil

PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(PROJECT_DIR, "web_deploy")
ASSETS_DIR = os.path.join(OUT_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# 1. Copy binary GLB and Three.js vendor scripts (fast parallel HTTP/2 loading, zero base64 +33% bloat!)
src_glb = os.path.join(PROJECT_DIR, "web", "assets", "gdnst_campus.glb")
shutil.copy2(src_glb, os.path.join(ASSETS_DIR, "gdnst_campus.glb"))

vendor_dir = os.path.join(PROJECT_DIR, "web", "vendor")
for fn in ("three.min.js", "OrbitControls.js", "GLTFLoader.js"):
    shutil.copy2(os.path.join(vendor_dir, fn), os.path.join(ASSETS_DIR, fn))

# 2. Build clean web index.html from build_gdnst_html.py template, loading external vendor JS + binary GLB!
import sys
sys.path.insert(0, os.path.join(PROJECT_DIR, "scripts"))
import build_gdnst_html as bh

html = bh.HTML_TEMPLATE
html = html.replace("<script>__THREE_JS__</script>", '<script src="/assets/three.min.js"></script>')
html = html.replace("<script>__ORBIT_CONTROLS_JS__</script>", '<script src="/assets/OrbitControls.js"></script>')
html = html.replace("<script>__GLTF_LOADER_JS__</script>", '<script src="/assets/GLTFLoader.js"></script>')
html = html.replace('const GLB_BASE64 = "__GLB_BASE64__";', "")
html = html.replace('const SAT_WIDE_B64 = "__SAT_WIDE_B64__";', "")
html = html.replace('const SAT_Z18_B64 = "__SAT_Z18_B64__";', "")

old_loader = """  // Decode & Load Blender 5.0 GLB
  const binStr = atob(GLB_BASE64);
  const bytes = new Uint8Array(binStr.length);
  for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);

  new THREE.GLTFLoader().parse(bytes.buffer, "", (gltf) => {"""

new_loader = """  // Load binary Blender 5.0 GLB directly over HTTP/2 (fast & cached!)
  new THREE.GLTFLoader().load("/assets/gdnst_campus.glb?v=20261207", (gltf) => {"""

assert old_loader in html, "old_loader block not found!"
html = html.replace(old_loader, new_loader)

index_path = os.path.join(OUT_DIR, "index.html")
with open(index_path, "w", encoding="utf-8") as f:
    f.write(html)

# 3. Pre-compress all static files with gzip level 9 for nginx gzip_static on!
for root_d, _, files in os.walk(OUT_DIR):
    for fn in files:
        if fn.endswith(".gz"):
            continue
        fp = os.path.join(root_d, fn)
        with open(fp, "rb") as fin, gzip.open(fp + ".gz", "wb", compresslevel=9) as fout:
            shutil.copyfileobj(fin, fout)
        orig_kb = os.path.getsize(fp) / 1024
        gz_kb = os.path.getsize(fp + ".gz") / 1024
        print(f"[Bundle] {os.path.relpath(fp, OUT_DIR)}: {orig_kb:.1f} KB -> {gz_kb:.1f} KB (.gz)")
