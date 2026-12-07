import os
import re
import urllib.parse
import urllib.request
import ssl

PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(PROJECT_DIR, "data", "ref_photos_v2")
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

# 1. Crawl NUIT official 校园风光 index page for ALL gallery articles
print("=== 1. Crawling nuit.edu.cn/zjdr/xyfg/ ===")
try:
    idx_html = fetch_url("https://www.nuit.edu.cn/zjdr/xyfg/index.html").decode("utf-8", errors="ignore")
    links = sorted(set(re.findall(r'href="([^"]*content_\d+\.html)"', idx_html)))
    print(f"Found {len(links)} xyfg articles:", links[:12])
    img_idx = 0
    for lk in links[:8]:
        full_url = urllib.parse.urljoin("https://www.nuit.edu.cn/zjdr/xyfg/", lk)
        if "content_339.html" in full_url:
            continue
        try:
            ah = fetch_url(full_url, referer="https://www.nuit.edu.cn/zjdr/xyfg/index.html").decode("utf-8", errors="ignore")
            title_m = re.search(r"<title>(.*?)</title>", ah, re.S)
            title = title_m.group(1).strip() if title_m else lk
            imgs = re.findall(r'src="(/upload/[^"]+\.(?:jpg|jpeg|png))"', ah, re.I)
            print(f"  Article {lk} ({title[:30]}): {len(imgs)} images")
            for im in imgs[:6]:
                im_url = "https://www.nuit.edu.cn" + im
                img_idx += 1
                fn = os.path.join(OUT_DIR, f"nuit_extra_{img_idx:02d}.jpg")
                try:
                    data = fetch_url(im_url, referer=full_url)
                    if len(data) > 25000:
                        with open(fn, "wb") as f:
                            f.write(data)
                        print(f"    Saved {os.path.basename(fn)} ({len(data)//1024} KB)")
                except Exception as e:
                    print(f"    Skip {im}: {e}")
        except Exception as e:
            print(f"  Skip article {lk}: {e}")
except Exception as e:
    print("NUIT crawl error:", e)

# 2. Targeted Bing Image search for missing GDNST buildings
QUERIES = [
    ("admin", "广东东软学院 行政楼"),
    ("c_bldg", "广东东软学院 C座 教学楼"),
    ("ab_bldg", "广东东软学院 A座 B座 教学楼"),
    ("efg_bldg", "广东东软学院 E座 F座 教学楼"),
    ("h_bldg", "广东东软学院 H座 HTML"),
    ("canteen", "广东东软学院 食堂 学一食堂"),
    ("town_dorm", "广东东软学院 东软小镇 宿舍楼"),
    ("metro", "南海大学城地铁站 出入口"),
]

print("\n=== 2. Searching Bing Images for each missing building ===")
for tag, q in QUERIES:
    url = "https://cn.bing.com/images/search?q=" + urllib.parse.quote(q) + "&form=HDRSC2"
    try:
        html = fetch_url(url).decode("utf-8", errors="ignore")
        # Extract murl (full-res original image URLs) from Bing JSON attributes
        murls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?\.(?:jpg|jpeg|png))', html, re.I)
        seen = []
        for u in murls:
            if u not in seen and "bing.com" not in u:
                seen.append(u)
        saved = 0
        for u in seen[:12]:
            if saved >= 3:
                break
            try:
                data = fetch_url(u, referer="https://cn.bing.com/", timeout=10)
                if len(data) > 30000 and data[:2] in (b"\xff\xd8", b"\x89P"):
                    saved += 1
                    fn = os.path.join(OUT_DIR, f"bing_{tag}_{saved}.jpg")
                    with open(fn, "wb") as f:
                        f.write(data)
                    print(f"  [OK] {os.path.basename(fn)} ({len(data)//1024} KB) <- {u[:70]}")
            except Exception:
                pass
        if saved == 0:
            print(f"  [MISS] {tag}: no valid images downloaded from {len(seen)} candidates")
    except Exception as e:
        print(f"  [ERR] {tag}: {e}")
