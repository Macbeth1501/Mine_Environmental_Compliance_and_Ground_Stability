import config.env_guards
import requests
import geopandas as gpd
import pyogrio
from shapely.geometry import box

GPKG = "data/vectors/chandrapur_zones.gpkg"
S, W, N, E = 19.57, 79.05, 20.10, 79.40
URLS = ["https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter"]

print("== Layers in gpkg ==")
for name, geom in pyogrio.list_layers(GPKG):
    n = len(gpd.read_file(GPKG, layer=name))
    print(f"{name:28s} {geom:16s} features={n}")

print("\n== Overpass raw counts ==")
tests = {
    "landuse=quarry": 'way["landuse"="quarry"]',
    "industrial=mine": 'way["industrial"="mine"]',
    "waterway river/stream/canal": 'way["waterway"~"river|stream|canal"]',
}
for label, sel in tests.items():
    q = f"[out:json][timeout:45];({sel}({S},{W},{N},{E}););out count;"
    for url in URLS:
        try:
            r = requests.post(url, data={"data": q}, timeout=60)
            print(f"{label:30s} {url.split('/')[2]:24s} HTTP {r.status_code} {r.text[:160].strip()!r}")
        except Exception as ex:
            print(f"{label:30s} {url.split('/')[2]:24s} ERROR {ex}")

print("\n== HydroRIVERS inside AOI ==")
hr = gpd.read_file("data/vectors/external/hydrorivers.shp")
print(hr.intersects(box(W, S, E, N)).sum(), "segments")

print("\n== Hydro reaches (fallback circles are ~0.07 km2) ==")
zc = gpd.read_file(GPKG, layer="zone_c_hydro_reaches")
zc["area_km2"] = zc.geometry.area / 1e6
zc["fallback"] = zc["area_km2"].between(0.069, 0.073)
print(zc[["mine_id", "reach_type", "area_km2", "fallback"]].to_string(index=False))