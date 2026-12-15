"""Fetch the OpenStreetMap polygons listed under `outline` in config/aoi_mines.yaml.

Writes data/vectors/external/mine_outlines_osm.gpkg (EPSG:4326), read by src/vectors/build_vectors.py.
Data (c) OpenStreetMap contributors, ODbL.
Run from chandrapur-mine-compliance:  python -m scripts.fetch_osm_mine_polygons
"""
import config.env_guards  # noqa: F401

import sys
from pathlib import Path

import geopandas as gpd
import requests
import yaml
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HEADERS = {"User-Agent": "chandrapur-mine-compliance-check/0.1"}
OVERPASS_URLS = [
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
OUT = Path("data/vectors/external/mine_outlines_osm.gpkg")


def fetch_ways(way_ids: list[int]) -> dict[int, Polygon]:
    query = f"[out:json][timeout:60];way(id:{','.join(map(str, way_ids))});out geom tags;"
    for url in OVERPASS_URLS:
        try:
            resp = requests.post(url, data={"data": query}, headers=HEADERS, timeout=90)
            data = resp.json()
        except (requests.RequestException, ValueError) as ex:
            print(f"{url.split('/')[2]}: {ex}")
            continue
        ways = {}
        for el in data.get("elements", []):
            pts = [(p["lon"], p["lat"]) for p in el.get("geometry", [])]
            if el.get("type") == "way" and len(pts) >= 4:
                ways[el["id"]] = (Polygon(pts), el.get("tags", {}).get("name", ""))
        if set(way_ids) <= set(ways):
            print(f"fetched {len(ways)} ways via {url.split('/')[2]}")
            return ways
        print(f"{url.split('/')[2]}: missing ways {sorted(set(way_ids) - set(ways))}")
    sys.exit("Could not fetch all ways; nothing written.")


def main():
    cfg = yaml.safe_load(open("config/aoi_mines.yaml", encoding="utf-8"))
    wanted = {mid: m["outline"] for mid, m in cfg["mines"].items() if "outline" in m}
    ways = fetch_ways([o["osm_way"] for o in wanted.values()])
    rows = []
    for mid, o in wanted.items():
        geom, name = ways[o["osm_way"]]
        if not geom.is_valid:
            geom = geom.buffer(0)
        if o.get("include_bounds"):
            geom = unary_union([geom, box(*cfg["mines"][mid]["bounds_wgs84"])])
        rows.append({
            "mine_id": mid,
            "outline_source": f"OpenStreetMap way/{o['osm_way']}" + (" + clearance-document box" if o.get("include_bounds") else ""),
            "outline_confidence": o["confidence"],
            "osm_name": name,
            "note": o.get("note", ""),
            "geometry": geom,
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    gpd.GeoDataFrame(rows, crs="EPSG:4326").to_file(OUT, driver="GPKG")
    print(f"saved {OUT} ({len(rows)} outlines)")


if __name__ == "__main__":
    main()
