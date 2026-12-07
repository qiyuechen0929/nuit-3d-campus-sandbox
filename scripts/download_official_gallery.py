import os
import re
import subprocess
import urllib.parse

OUT_DIR = os.path.join("data", "ref_official_arch")
os.makedirs(OUT_DIR, exist_ok=True)


def curl_get(url, referer=None):
    cmd = ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"]
    if referer:
        cmd += ["-e", referer]
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True)
    return res.stdout if res.returncode == 0 else b""


def dl_img(url, out_p, referer=None):
    cmd = ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25", "-A", "Mozilla/5.0", "-o", out_p]
    if referer:
        cmd += ["-e", referer]
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode == 0 and os.path.exists(out_p) and os.path.getsize(out_p) > 25000:
        with open(out_p, "rb") as f:
            hdr = f.read(8)
        if hdr.startswith(b"\xff\xd8") or hdr.startswith(b"\x89PNG"):
            return True
    if os.path.exists(out_p):
        os.remove(out_p)
    return False


# 1. Official "东软建筑" gallery page on nuit.edu.cn
arch_url = "https://www.nuit.edu.cn/zjdr/xyfg/content_339.html"
html = curl_get(arch_url).decode("utf-8", errors="ignore")
raw_imgs = re.findall(r'/upload/main/contentmanage/photo/[0-9/]+\.jpg', html, re.I)
# Filter out thumbnails (_100_100, _160_160)
full_imgs = [u for u in list(dict.fromkeys(raw_imgs)) if "_100_" not in u and "_160_" not in u]
print(f"Found {len(full_imgs)} full-size official architecture photos on nuit.edu.cn!")

for idx, rel in enumerate(full_imgs[:14], 1):
    u = "https://www.nuit.edu.cn" + rel
    out_p = os.path.join(OUT_DIR, f"nuit_arch_{idx:02d}.jpg")
    if dl_img(u, out_p, referer=arch_url):
        print(f"  Saved {out_p} ({os.path.getsize(out_p)//1024} KB)")

# 2. Fetch Foshan Metro Line 3 Nanhai University Town Station entrance photos from Bing
print("\n=== Fetching Nanhai University Town Metro Station entrance photos ===")
q = "佛山地铁3号线 南海大学城站 出入口 实拍"
bhtml = curl_get("https://www.bing.com/images/search?q=" + urllib.parse.quote(q) + "&form=HDRSC2").decode("utf-8", errors="ignore")
murls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?)&quot;', bhtml)
got = 0
for u in murls[:10]:
    u = urllib.parse.unquote(u)
    out_p = os.path.join(OUT_DIR, f"metro_station_{got+1}.jpg")
    if dl_img(u, out_p):
        print(f"  Saved {out_p} ({os.path.getsize(out_p)//1024} KB) <- {u[:75]}")
        got += 1
    if got >= 3:
        break
