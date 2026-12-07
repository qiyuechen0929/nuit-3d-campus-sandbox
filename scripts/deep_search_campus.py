import os
import re
import ssl
import urllib.parse
import urllib.request

PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(PROJECT_DIR, "data", "ref_photos_v3")
os.makedirs(OUT_DIR, exist_ok=True)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

def fetch_url(url, referer=None, timeout=15):
    hdrs = dict(HEADERS)
    if referer:
        hdrs["Referer"] = referer
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, context=ctx, timeout=timeout) as r:
        return r.read()

# 1. Inspect NUIT official homepage & zjdr/xyfg links + VR link!
print("=== 1. Inspecting nuit.edu.cn official navigation & xyfg ===")
for page_url in ["https://www.nuit.edu.cn/", "https://www.nuit.edu.cn/zjdr/xyfg/"]:
    try:
        html = fetch_url(page_url).decode("utf-8", errors="ignore")
        vr_links = re.findall(r'href="([^"]*(?:vr|720|pano|xyfg|xyjj|dt)[^"]*)"', html, re.I)
        print(f"Page {page_url}: found {len(vr_links)} interesting links:", sorted(set(vr_links))[:15])
        content_links = sorted(set(re.findall(r'href="([^"]*content_\d+\.html)"', html)))
        if "xyfg" in page_url:
            print(f"  xyfg content links ({len(content_links)}):", content_links[:12])
    except Exception as e:
        print(f"Page {page_url} error: {e}")

# 2. Targeted high-precision Bing Image searches for Southeast Gate, Canteen, E/F/G/C/H/A/B buildings
QUERIES = [
    ("segate", "广东东软学院 东南门"),
    ("maingate", "广东东软学院 校门 大门"),
    ("canteen_a", "广东东软学院 饭堂 外观"),
    ("canteen_b", "广东东软学院 第一食堂 学一食堂"),
    ("c_front", "广东东软学院 C++ 教学楼"),
    ("h_front", "广东东软学院 HTML 教学楼"),
    ("ef_front", "广东东软学院 E座 F座 G座 教学楼"),
    ("town_ext", "广东东软学院 东软小镇 外观"),
]

print("\n=== 2. Deep Bing Image Search ===")
seen_global = set()
for tag, q in QUERIES:
    url = "https://cn.bing.com/images/search?q=" + urllib.parse.quote(q) + "&form=HDRSC2&first=1"
    try:
        html = fetch_url(url).decode("utf-8", errors="ignore")
        # Grab murl + t (title) pairs when possible
        murls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?\.(?:jpg|jpeg|png))', html, re.I)
        saved = 0
        for u in murls[:18]:
            if saved >= 4:
                break
            if u in seen_global or "bing.com" in u:
                continue
            # Filter obvious unrelated university domains
            if any(bad in u.lower() for bad in ("ecupl", "buaa", "tsinghua", "pku", "fudan", "zju", "sjtu", "whu", "sysu", "scut")):
                continue
            try:
                data = fetch_url(u, referer="https://cn.bing.com/", timeout=10)
                if len(data) > 25000 and data[:2] in (b"\xff\xd8", b"\x89P"):
                    seen_global.add(u)
                    saved += 1
                    fn = os.path.join(OUT_DIR, f"{tag}_{saved}.jpg")
                    with open(fn, "wb") as f:
                        f.write(data)
                    print(f"  [OK] {os.path.basename(fn)} ({len(data)//1024} KB) <- {u[:75]}")
            except Exception:
                pass
        if saved == 0:
            print(f"  [MISS] {tag} ({len(murls)} candidates)")
    except Exception as e:
        print(f"  [ERR] {tag}: {e}")
