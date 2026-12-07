import math
import os
import subprocess

# Fetch Esri World Imagery tiles covering Guangdong Neusoft Institute (113.0185, 23.1395) at zoom 17
OUT_DIR = os.path.join("data", "ref_tiles")
os.makedirs(OUT_DIR, exist_ok=True)


def lonlat_to_tile(lon, lat, z):
    n = 2 ** z
    xtile = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat)
    ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return xtile, ytile


z = 17
cx, cy = lonlat_to_tile(113.0185, 23.1395, z)
print(f"Center tile at z={z}: x={cx}, y={cy}")

tiles = []
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        tx, ty = cx + dx, cy + dy
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
        out = os.path.join(OUT_DIR, f"tile_{z}_{tx}_{ty}.jpg")
        res = subprocess.run(["curl.exe", "-sS", "-L", "--max-time", "20", "-o", out, url], capture_output=True)
        if res.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 2000:
            tiles.append((dx, dy, out))
            print(f"Downloaded {out} ({os.path.getsize(out)} bytes)")
        else:
            print(f"Failed {url}")

print(f"Total downloaded: {len(tiles)}/9")
