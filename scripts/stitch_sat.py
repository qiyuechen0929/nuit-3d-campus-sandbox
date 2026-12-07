import math
import os
from PIL import Image

TILE_DIR = os.path.join("data", "ref_tiles")
OUT_JPG = os.path.join("web", "assets", "gdnst_sat_ground.jpg")
os.makedirs(os.path.dirname(OUT_JPG), exist_ok=True)

z = 17
cx, cy = 106684, 56872

stitched = Image.new("RGB", (256 * 3, 256 * 3))
for dy_i, dy in enumerate((-1, 0, 1)):
    for dx_i, dx in enumerate((-1, 0, 1)):
        p = os.path.join(TILE_DIR, f"tile_{z}_{cx+dx}_{cy+dy}.jpg")
        im = Image.open(p).convert("RGB")
        stitched.paste(im, (dx_i * 256, dy_i * 256))

stitched.save(OUT_JPG, quality=90)

def tile_to_lonlat(tx, ty, zoom):
    n = 2 ** zoom
    lon = tx / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * ty / n))))
    return lon, lat

w_lon, n_lat = tile_to_lonlat(cx - 1, cy - 1, z)
e_lon, s_lat = tile_to_lonlat(cx + 2, cy + 2, z)

ox, oy = 113.0185, 23.1395
kx = 111320.0 * math.cos(math.radians(oy))
ky = 111320.0
x0, x1 = (w_lon - ox) * kx, (e_lon - ox) * kx
y0, y1 = (s_lat - oy) * ky, (n_lat - oy) * ky
print(f"Saved {OUT_JPG} ({os.path.getsize(OUT_JPG)/1024:.1f} KB)")
print(f"Local X range: [{x0:.2f}, {x1:.2f}] (width={x1-x0:.2f}m, center={(x0+x1)/2:.2f})")
print(f"Local Y range: [{y0:.2f}, {y1:.2f}] (height={y1-y0:.2f}m, center={(y0+y1)/2:.2f})")
