"""Validate staged site or live range endpoints. Limits are decimal bytes."""
import argparse
import pathlib
import re
import time
import urllib.request

def header_ok(data):
    return len(data) == 127 and data[:8] == b"PMTiles\x03"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=pathlib.Path)
    p.add_argument("--limit", required=True, type=int)
    p.add_argument("--pattern", required=True)
    p.add_argument("--url")
    args = p.parse_args()
    files = [f for f in args.directory.rglob("*") if f.is_file()]
    total = sum(f.stat().st_size for f in files)
    tiles = sorted(f for f in files if f.suffix == ".pmtiles")
    if not tiles or total >= args.limit:
        raise ValueError(f"Invalid site: {len(tiles)} maps, {total:,} bytes (limit {args.limit:,})")
    for f in tiles:
        if not re.fullmatch(args.pattern, f.name):
            raise ValueError(f"Unexpected map: {f}")
        with f.open("rb") as stream:
            if not header_ok(stream.read(127)):
                raise ValueError(f"Invalid PMTiles v3: {f}")
        print(f"{f.name}: {f.stat().st_size:,} bytes")
        if args.url:
            for attempt in range(12):
                try:
                    req = urllib.request.Request(args.url.rstrip("/") + "/" + f.name,
                                                headers={"Range": "bytes=0-126", "Cache-Control": "no-cache"})
                    with urllib.request.urlopen(req, timeout=30) as res:
                        assert res.status == 206, res.status
                        assert res.headers.get("Content-Range") == f"bytes 0-126/{f.stat().st_size}"
                        assert header_ok(res.read(128)), "Invalid PMTiles header"
                    print(f"{f.name}: HTTP 206, PMTiles v3 OK")
                    break
                except Exception:
                    if attempt == 11:
                        raise
                    time.sleep(20)
    print(f"Site total: {total:,} bytes / {args.limit:,} bytes")

if __name__ == "__main__":
    main()
