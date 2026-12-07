import os
import re
import subprocess
import urllib.parse

OUT_DIR = os.path.join("data", "ref_official")
os.makedirs(OUT_DIR, exist_ok=True)


def fetch(url):
    res = subprocess.run(
        ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25",
         "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", url],
        capture_output=True,
    )
    return res.stdout.decode("utf-8", errors="ignore") if res.returncode == 0 else ""


def dl(url, out_p):
    res = subprocess.run(
        ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25",
         "-A", "Mozilla/5.0", "-o", out_p, url],
        capture_output=True,
    )
    return res.returncode == 0 and os.path.exists(out_p) and os.path.getsize(out_p) > 20000


for tag, page in [
    ("shdt", "https://www.nuit.edu.cn/zjdr/ggfw/shdt/"),
    ("arch", "https://www.nuit.edu.cn/zjdr/xyfg/content_339.html"),
]:
    html = fetch(page)
    print(f"\n=== {tag}: {page} (len={len(html)}) ===")
    imgs = re.findall(r'(?:src|href)=["\']([^"\']+\.(?:jpg|jpeg|png))["\']', html, re.I)
    got = 0
    for u in list(dict.fromkeys(imgs)):
        if any(s in u.lower() for s in ("logo", "icon", "qr", "wx", "ewm", "featuredimage", "rectangle4")):
            continue
        full = urllib.parse.urljoin(page, u)
        ext = ".png" if u.lower().endswith(".png") else ".jpg"
        out_p = os.path.join(OUT_DIR, f"{tag}_{got+1:02d}{ext}")
        if dl(full, out_p):
            print(f"  Saved {out_p} ({os.path.getsize(out_p)//1024} KB) <- {full}")
            got += 1
        if got >= 10:
            break
