import json
import os
import re
import subprocess
import urllib.parse

OUT_DIR = os.path.join("data", "ref_photos")
os.makedirs(OUT_DIR, exist_ok=True)


def curl_get(url, timeout=20):
    res = subprocess.run(
        ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", str(timeout),
         "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
         url],
        capture_output=True,
    )
    if res.returncode == 0:
        return res.stdout
    return b""


def download_img(url, out_path):
    res = subprocess.run(
        ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "20",
         "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
         "-o", out_path, url],
        capture_output=True,
    )
    if res.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 15000:
        # Verify JPEG or PNG magic bytes
        with open(out_path, "rb") as f:
            hdr = f.read(8)
        if hdr.startswith(b"\xff\xd8") or hdr.startswith(b"\x89PNG"):
            return True
    if os.path.exists(out_path):
        os.remove(out_path)
    return False


# 1. Fetch official nuit.edu.cn homepage & subpages for real campus photos
print("=== 1. Scraping nuit.edu.cn ===")
home_html = curl_get("https://www.nuit.edu.cn/").decode("utf-8", errors="ignore")
img_urls = re.findall(r'(?:src|href)=["\']([^"\']+\.(?:jpg|jpeg|png))["\']', home_html, re.I)
sub_links = re.findall(r'href=["\']([^"\']*(?:xyfg|xxgk|tsg|fg|campus)[^"\']*)["\']', home_html, re.I)
print(f"Found {len(img_urls)} imgs on homepage, {len(sub_links)} campus links: {sub_links[:8]}")

for link in list(dict.fromkeys(sub_links))[:4]:
    full_link = urllib.parse.urljoin("https://www.nuit.edu.cn/", link)
    sub_html = curl_get(full_link).decode("utf-8", errors="ignore")
    img_urls += re.findall(r'(?:src|href)=["\']([^"\']+\.(?:jpg|jpeg|png))["\']', sub_html, re.I)

saved = []
for idx, u in enumerate(list(dict.fromkeys(img_urls))):
    if any(skip in u.lower() for skip in ("logo", "icon", "qr", "wx", "ewm", "banner_bg")):
        continue
    full_u = urllib.parse.urljoin("https://www.nuit.edu.cn/", u)
    ext = ".png" if u.lower().endswith(".png") else ".jpg"
    out_p = os.path.join(OUT_DIR, f"nuit_{len(saved)+1:02d}{ext}")
    if download_img(full_u, out_p):
        print(f"Saved official photo: {out_p} <- {full_u} ({os.path.getsize(out_p)//1024} KB)")
        saved.append(out_p)
    if len(saved) >= 10:
        break

# 2. Fetch Bing Image Search real photos for key GDNST landmarks
print("\n=== 2. Searching Bing Images for GDNST landmarks ===")
queries = [
    ("gate", "广东东软学院 校门 大门 实拍"),
    ("clock", "广东东软学院 钟楼 实拍"),
    ("library", "广东东软学院 图书馆 外观"),
    ("teaching", "广东东软学院 教学楼 外观 航拍"),
    ("dorm", "广东东软学院 宿舍楼 外观"),
    ("aerial", "广东东软学院 航拍 全景"),
]

for tag, q in queries:
    search_url = "https://www.bing.com/images/search?q=" + urllib.parse.quote(q) + "&form=HDRSC2"
    html = curl_get(search_url).decode("utf-8", errors="ignore")
    murls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?)&quot;', html)
    print(f"Query [{tag}]: found {len(murls)} candidate image URLs")
    got = 0
    for u in murls[:10]:
        u = urllib.parse.unquote(u)
        out_p = os.path.join(OUT_DIR, f"bing_{tag}_{got+1}.jpg")
        if download_img(u, out_p):
            print(f"  Saved {out_p} ({os.path.getsize(out_p)//1024} KB) <- {u[:80]}")
            got += 1
        if got >= 2:
            break

print("\n=== Summary of downloaded reference photos ===")
for fn in sorted(os.listdir(OUT_DIR)):
    fp = os.path.join(OUT_DIR, fn)
    print(f"  {fn:28s} {os.path.getsize(fp)//1024:4d} KB")
