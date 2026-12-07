import os
import re
import subprocess

PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(PROJECT_DIR, "data", "ref_nuit_all")
os.makedirs(OUT_DIR, exist_ok=True)

def curl_get(url, referer=None):
    cmd = ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"]
    if referer:
        cmd += ["-e", referer]
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True)
    return res.stdout if res.returncode == 0 else b""

def dl_img(url, out_p, referer):
    cmd = ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "25", "-A", "Mozilla/5.0", "-e", referer, "-o", out_p, url]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode == 0 and os.path.exists(out_p) and os.path.getsize(out_p) > 25000:
        return True
    if os.path.exists(out_p):
        os.remove(out_p)
    return False

GALLERIES = [
    (338, "canteen"),
    (340, "dorm"),
    (341, "light"),
    (342, "aerial"),
]

for cid, tag in GALLERIES:
    page_url = f"https://www.nuit.edu.cn/zjdr/xyfg/content_{cid}.html"
    html = curl_get(page_url, referer="https://www.nuit.edu.cn/zjdr/xyfg/").decode("utf-8", errors="ignore")
    raw_imgs = re.findall(r'/upload/main/contentmanage/photo/[0-9a-zA-Z/_-]+\.(?:jpg|jpeg|png)', html, re.I)
    full_imgs = [u for u in list(dict.fromkeys(raw_imgs)) if "_100_" not in u and "_160_" not in u and "_320_" not in u]
    print(f"=== content_{cid} ({tag}): {len(full_imgs)} full-size official photos ===")
    for idx, rel in enumerate(full_imgs[:10], 1):
        out_p = os.path.join(OUT_DIR, f"nuit_{tag}_{idx:02d}.jpg")
        if dl_img("https://www.nuit.edu.cn" + rel, out_p, page_url):
            print(f"  [OK] nuit_{tag}_{idx:02d}.jpg ({os.path.getsize(out_p)//1024} KB)")
