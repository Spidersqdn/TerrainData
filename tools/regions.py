"""Generate WGS84 country and shared MY-SG coverage GeoJSON files from Natural Earth v5.1.2."""
import argparse
import json
from pathlib import Path
from pyproj import CRS, Transformer
from shapely import make_valid
from shapely.geometry import shape, mapping
from shapely.ops import transform, unary_union

CODES = {"MM": "MMR", "LA": "LAO", "KH": "KHM", "VN": "VNM", "MY": "MYS", "SG": "SGP"}
BUFFER_M = 40000

def coverage(features, iso):
    parts = [make_valid(shape(f["geometry"])) for f in features
             if (f["properties"].get("ADM0_A3") or f["properties"].get("adm0_a3")) == iso]
    if not parts:
        raise ValueError(f"Missing country: {iso}")
    geom = unary_union(parts)
    point = geom.centroid
    local = CRS.from_proj4(f"+proj=aeqd +lat_0={point.y} +lon_0={point.x} +datum=WGS84 +units=m")
    forward = Transformer.from_crs("EPSG:4326", local, always_xy=True).transform
    reverse = Transformer.from_crs(local, "EPSG:4326", always_xy=True).transform
    buffered = transform(forward, geom).buffer(BUFFER_M).simplify(200, preserve_topology=True)
    result = transform(reverse, buffered)
    if not result.is_valid or result.geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError(f"Invalid coverage for {iso}")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    features = json.loads(args.source.read_text())["features"]
    args.output.mkdir(parents=True, exist_ok=True)
    regions = {code: coverage(features, iso) for code, iso in CODES.items()}
    regions['MY-SG'] = unary_union([regions['MY'], regions['SG']])
    for code, geom in regions.items():
        data = {"type": "Feature", "properties": {"country": code,
                "buffer_m": BUFFER_M, "source": "Natural Earth v5.1.2, 1:10m admin-0 countries"},
                "geometry": mapping(geom)}
        (args.output / f"{code}.geojson").write_text(json.dumps(data, separators=(",", ":")))
        print(code, geom.bounds)

if __name__ == "__main__":
    main()
