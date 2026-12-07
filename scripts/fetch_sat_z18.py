import math
import os
import subprocess

TILE_DIR = os.path.join("data", "ref_tiles_z18")
os.makedirs(TILE_DIR, exist_ok=True)


def lonlat_to_tile(lon, lat, z):
    n = 2 ** z
    xtile = int((lon + 180.0) / 360.0 * n)
    lat_rad = math.radians(lat)
    ytile = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return xtile, ytile


z = 18
# Cover 113.0145..113.0215, 23.1365..23.1430 -> 5x5 grid centered around (113.0185, 23.1395)
cx, cy = lonlat_to_tile(113.0185, 23.1395, z)
print(f"z=18 center tile: x={cx}, y={cy}")

ok = 0
for dy in range(-2, 3):
    for dx in range(-2, 3):
        tx, ty = cx + dx, cy + dy
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
        out = os.path.join(TILE_DIR, f"tile_{z}_{tx}_{ty}.jpg")
        if os.path.exists(out) and os.path.getsize(out) > 2000:
            ok += 1
            continue
        res = subprocess.run(["curl.exe", "-sS", "-L", "--max-time", "20", "-o", out, url], capture_output=True)
        if res.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 2000:
            ok += 1
print(f"Downloaded z=18 tiles: {ok}/25")
