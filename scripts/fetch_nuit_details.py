import os
import re
import subprocess
import urllib.parse

OUT_DIR = os.path.join("data", "ref_photos")
os.makedirs(OUT_DIR, exist_ok=True)


def fetch(url):
    res = subprocess.run(
        ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25",
         "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", url],
        capture_output=True,
    )
    return res.stdout.decode("utf-8", errors="ignore") if res.returncode == 0 else ""


for page in [
    "https://www.nuit.edu.cn/zjdr/xyfg/",
    "https://www.nuit.edu.cn/zjdr/xydt/",
    "https://www.nuit.edu.cn/zjdr/",
    "https://www.nuit.edu.cn/",
]:
    html = fetch(page)
    print(f"\n=== {page} (len={len(html)}) ===")
    # Find links mentioning VR, 720, 全景, 地图, 东南门, 校门
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        href, txt = m.group(1), re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if any(k in (href + txt).lower() for k in ("vr", "720", "全景", "地图", "东南门", "校门", "建筑", "校园风光", "导览", "kuleiman")):
            print(f"  LINK: {txt[:40]} -> {urllib.parse.urljoin(page, href)}")
    # Find large gallery images
    imgs = re.findall(r'src=["\']([^"\']+\.(?:jpg|jpeg|png))["\']', html, re.I)
    for u in list(dict.fromkeys(imgs))[:12]:
        if any(s in u.lower() for s in ("logo", "icon", "qr", "wx", "ewm")):
            continue
        print(f"  IMG : {urllib.parse.urljoin(page, u)}")
