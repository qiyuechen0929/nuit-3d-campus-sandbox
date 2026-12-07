import json, math

d = json.load(open("data/osm/gdnst_campus_raw.json", encoding="utf-8"))
nodes = {e["id"]: (e["lon"], e["lat"]) for e in d["elements"] if e["type"] == "node"}
ways = [e for e in d["elements"] if e["type"] == "way"]
ox, oy = 113.0165, 23.1395
kx = 111320.0 * math.cos(math.radians(oy))
ky = 111320.0

print("=== BUILDINGS IN CAMPUS AREA (x in -700..600, y in -650..650) ===")
campus_b = []
for w in ways:
    tags = w.get("tags", {})
    if "building" not in tags and "building:part" not in tags:
        continue
    pts = [( (nodes[n][0] - ox) * kx, (nodes[n][1] - oy) * ky ) for n in w["nodes"] if n in nodes]
    if len(pts) < 3:
        continue
    xs = [p[0] for p in pts[:-1]] or [p[0] for p in pts]
    ys = [p[1] for p in pts[:-1]] or [p[1] for p in pts]
    cx, cy = sum(xs)/len(xs), sum(ys)/len(ys)
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    if -700 <= cx <= 600 and -650 <= cy <= 650:
        campus_b.append((cy, cx, w["id"], dx, dy, len(pts), tags))

for cy, cx, wid, dx, dy, n, tags in sorted(campus_b, reverse=True):
    print(f"{wid:10d} cx={cx:6.1f} cy={cy:6.1f} dx={dx:5.1f} dy={dy:5.1f} n={n:2d} tags={tags}")

print("\n=== LEISURE / SPORT / WATER / LANDUSE ===")
for w in ways:
    tags = w.get("tags", {})
    if any(k in tags for k in ("leisure", "sport", "natural", "landuse", "amenity")):
        pts = [((nodes[n][0] - ox) * kx, (nodes[n][1] - oy) * ky) for n in w["nodes"] if n in nodes]
        if not pts:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx, cy = sum(xs)/len(xs), sum(ys)/len(ys)
        if -800 <= cx <= 700 and -700 <= cy <= 700:
            print(f"{w['id']:10d} cx={cx:6.1f} cy={cy:6.1f} dx={max(xs)-min(xs):5.1f} dy={max(ys)-min(ys):5.1f} tags={tags}")
