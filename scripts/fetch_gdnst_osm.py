import json
import os
import time
import urllib.request

# Full Greater GDNST Campus bbox: Main Campus (West) + Neusoft Town 1-26, 18MALL, IT Park, Metro Station (East)
# WGS84: west, south, east, north
BBOX = (113.0115, 23.1340, 113.0305, 23.1485)
OUT_DIR = os.path.join("data", "osm")
OUT_FILE = os.path.join(OUT_DIR, "gdnst_campus_raw.json")


import subprocess

def fetch_bbox(w, s, e, n):
    endpoints = [
        ("osm", f"https://api.openstreetmap.org/api/0.6/map.json?bbox={w:.6f},{s:.6f},{e:.6f},{n:.6f}", None),
        ("overpass-de", "https://overpass-api.de/api/interpreter", f"[out:json][timeout:30];(node({s},{w},{n},{e});way({s},{w},{n},{e});relation({s},{w},{n},{e}););out body;>;out skel qt;"),
        ("overpass-kumi", "https://overpass.kumi.systems/api/interpreter", f"[out:json][timeout:30];(node({s},{w},{n},{e});way({s},{w},{n},{e});relation({s},{w},{n},{e}););out body;>;out skel qt;"),
        ("overpass-lz4", "https://lz4.overpass-api.de/api/interpreter", f"[out:json][timeout:30];(node({s},{w},{n},{e});way({s},{w},{n},{e});relation({s},{w},{n},{e}););out body;>;out skel qt;"),
    ]
    for label, url, post_data in endpoints:
        try:
            cmd = ["curl.exe", "-sS", "-L", "--http1.1", "--max-time", "45", "-A", "GDNSTCampusSandbox/1.0"]
            if post_data:
                cmd += ["--data-urlencode", f"data={post_data}", url]
            else:
                cmd += [url]
            print(f"Trying {label} ...")
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=50)
            if res.returncode == 0 and res.stdout.strip().startswith("{"):
                data = json.loads(res.stdout)
                if data.get("elements"):
                    print(f"Success from {label}: {len(data['elements'])} elements")
                    return data
            print(f"  {label} failed: rc={res.returncode} err={res.stderr[:160]}")
        except Exception as ex:
            print(f"  {label} exception: {ex}")
        time.sleep(1.0)
    raise RuntimeError("Failed to fetch OSM bbox from all endpoints")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    w, s, e, n = BBOX
    print(f"Fetching OSM bbox {BBOX} ...")
    data = fetch_bbox(w, s, e, n)
    elements = data.get("elements", [])
    result = {
        "meta": {"bbox_wgs84_west_south_east_north": list(BBOX), "source": "https://api.openstreetmap.org/api/0.6/map.json"},
        "snapshot_date": time.strftime("%Y-%m-%d"),
        "elements": elements,
    }
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)
    print(f"Saved {len(elements)} elements to {OUT_FILE}")

    nodes = {el["id"]: el for el in elements if el["type"] == "node"}
    ways = [el for el in elements if el["type"] == "way"]
    rels = [el for el in elements if el["type"] == "relation"]

    buildings = [w for w in ways if "building" in w.get("tags", {}) or "building:part" in w.get("tags", {})]
    waters = [w for w in ways if w.get("tags", {}).get("natural") == "water" or "waterway" in w.get("tags", {})]
    pitches = [w for w in ways if w.get("tags", {}).get("leisure") in ("pitch", "track", "stadium", "sports_centre", "park", "garden")]
    highways = [w for w in ways if "highway" in w.get("tags", {})]

    print(f"\n=== OSM Campus Audit ===")
    print(f"Nodes={len(nodes)}, Ways={len(ways)}, Relations={len(rels)}")
    print(f"Buildings={len(buildings)}, Waters={len(waters)}, Sports/Parks={len(pitches)}, Roads/Paths={len(highways)}")

    print("\n=== Campus Boundary / Named Features ===")
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        if el["type"] == "way":
            nds = [nodes[nid] for nid in el.get("nodes", []) if nid in nodes]
            if not nds:
                continue
            lat = sum(x["lat"] for x in nds) / len(nds)
            lon = sum(x["lon"] for x in nds) / len(nds)
            lats = [x["lat"] for x in nds]
            lons = [x["lon"] for x in nds]
            if "东软" in name or tags.get("amenity") == "university" or "building" in tags or tags.get("leisure") or tags.get("natural") == "water":
                print(
                    f"way  {el['id']:11d} ({lat:.6f},{lon:.6f}) "
                    f"[{min(lons):.5f},{min(lats):.5f}..{max(lons):.5f},{max(lats):.5f}] "
                    f"name={name} bldg={tags.get('building')} lvl={tags.get('building:levels')} "
                    f"h={tags.get('height')} leisure={tags.get('leisure')} amenity={tags.get('amenity')} natural={tags.get('natural')}"
                )
        elif el["type"] == "node" and ("东软" in name or tags.get("amenity") in ("university", "library", "restaurant") or "楼" in name or "馆" in name or "门" in name or "场" in name or "湖" in name):
            print(f"node {el['id']:11d} ({el['lat']:.6f},{el['lon']:.6f}) name={name} tags={tags}")


if __name__ == "__main__":
    main()
