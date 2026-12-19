"""Build planning-only Terrarium PMTiles for a buffered country polygon."""
import argparse
import concurrent.futures
import json
import math
import pathlib
import time
import urllib.request

from shapely.geometry import shape, box
from shapely.prepared import prep

def tile_xy(lon, lat, z):
    n = 2 ** z
    r = math.radians(lat)
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))

def tile_bounds(z, x, y):
    n = 2 ** z
    def lat(t):
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * t / n))))
    return (x / n * 360 - 180, lat(y + 1), (x + 1) / n * 360 - 180, lat(y))

def jobs_for_region(geom, max_zoom):
    w, s, e, n = geom.bounds
    region = prep(geom)
    jobs = []
    for z in range(max_zoom + 1):
        x1, y1 = tile_xy(w, n, z)
        x2, y2 = tile_xy(e, s, z)
        jobs.extend((z, x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)
                    if region.intersects(box(*tile_bounds(z, x, y))))
    return jobs

def fetch_tile(job):
    z, x, y = job
    url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=40) as response:
                data = response.read()
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Not a PNG: {job}")
            return job, data
        except Exception:
            if attempt == 3:
                raise
            time.sleep(attempt + 1)

def build(output, geom, code):
    from pmtiles.writer import Writer
    from pmtiles.tile import zxy_to_tileid, TileType, Compression
    max_zoom = 10
    w, s, e, n = geom.bounds
    jobs = sorted(jobs_for_region(geom, max_zoom), key=lambda j: zxy_to_tileid(*j))
    print(f"Terrain: {len(jobs)} tiles z0-{max_zoom}", flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".pmtiles.partial")
    if output.exists() or temporary.exists():
        raise FileExistsError("Choose an empty output; existing tiles are not overwritten")
    try:
        with temporary.open("wb") as f, concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            writer = Writer(f)
            for j, data in pool.map(fetch_tile, jobs):
                writer.write_tile(zxy_to_tileid(*j), data)
            writer.finalize({
                "tile_type": TileType.PNG,
                "tile_compression": Compression.NONE,
                "min_zoom": 0, "max_zoom": max_zoom,
                "min_lon_e7": int(w * 1e7), "min_lat_e7": int(s * 1e7),
                "max_lon_e7": int(e * 1e7), "max_lat_e7": int(n * 1e7),
                "center_zoom": 5,
                "center_lon_e7": int((w + e) / 2 * 1e7), "center_lat_e7": int((s + n) / 2 * 1e7),
            }, {"name": f"{code} terrain (Terrarium)", "attribution":
                "Terrain Tiles: Mapzen / AWS Open Data; https://registry.opendata.aws/terrain-tiles/"})
        temporary.rename(output)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    print(f"{output.name}: {output.stat().st_size:,} bytes; not a certified terrain-obstacle dataset")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("output", type=pathlib.Path)
    p.add_argument("--region", required=True, type=pathlib.Path)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    feature = json.loads(args.region.read_text())
    geom = shape(feature["geometry"])
    if not geom.is_valid or geom.geom_type not in ("Polygon", "MultiPolygon"):
        p.error("Invalid country region")
    if args.dry_run:
        print(f"{len(jobs_for_region(geom, 10))} tiles")
    else:
        build(args.output, geom, feature["properties"]["country"])
