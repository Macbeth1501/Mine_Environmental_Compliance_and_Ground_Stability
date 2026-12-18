from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

import config.env_guards  # noqa: F401
import geopandas as gpd
import pandas as pd
from shapely.geometry import MultiPolygon, Polygon

from src.common import contracts
from src.fusion.compliance import score_mines
from src.fusion.zonal_stats import compute_all_zonal_stats


def fetch_osm_way(way_id: int) -> Polygon:
    headers = {
        "User-Agent": "chandrapur-mine-compliance/1.0 (adhishree)",
        "Accept": "application/json, */*;q=0.1",
    }
    query = f"[out:json];way({way_id});out geom;".encode("utf-8")
    try:
        req = urllib.request.Request(
            "https://overpass-api.de/api/interpreter",
            data=query,
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        coords = [(pt["lon"], pt["lat"]) for pt in data["elements"][0]["geometry"]]
    except Exception:
        full_url = f"https://api.openstreetmap.org/api/0.6/way/{way_id}/full.json"
        req = urllib.request.Request(full_url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        nodes = {
            el["id"]: (el["lon"], el["lat"])
            for el in data["elements"]
            if el["type"] == "node"
        }
        way = next(el for el in data["elements"] if el["type"] == "way")
        coords = [nodes[nid] for nid in way["nodes"] if nid in nodes]

    if coords[0] != coords[-1]:
        coords.append(coords[0])
    return Polygon(coords)


def _as_multipolygon(geom):
    return MultiPolygon([geom]) if geom.geom_type == "Polygon" else geom


def score_with_outline(label: str, geom, orig_gpkg: Path, tmp_gpkg: Path) -> dict:
    if tmp_gpkg.exists():
        tmp_gpkg.unlink()
    layers = gpd.list_layers(orig_gpkg)["name"].tolist()
    for lyr in layers:
        gdf = gpd.read_file(orig_gpkg, layer=lyr)
        if lyr == "zone_a_mines":
            mask = gdf["mine_id"] == "bhatadi_oc"
            gdf.loc[mask, "geometry"] = _as_multipolygon(geom)
        elif lyr == "zone_b_air_500m":
            mask = gdf["mine_id"] == "bhatadi_oc"
            gdf.loc[mask, "geometry"] = geom.buffer(500.0)
        elif lyr == "zone_b_dust_2km":
            mask = gdf["mine_id"] == "bhatadi_oc"
            gdf.loc[mask, "geometry"] = geom.buffer(2000.0)
        gdf.to_file(tmp_gpkg, layer=lyr, driver="GPKG")

    orig_val = contracts.VECTOR_GPKG
    try:
        contracts.VECTOR_GPKG = tmp_gpkg
        zonal_rows = compute_all_zonal_stats(include_m2=True)
        df = score_mines(zonal_rows)
    finally:
        contracts.VECTOR_GPKG = orig_val

    row = df[df["mine_id"] == "bhatadi_oc"].iloc[0].to_dict()
    row["outline_label"] = label
    row["outline_area_ha"] = round(geom.area / 10_000.0, 1)
    return row


def main() -> None:
    orig_gpkg = Path(contracts.VECTOR_GPKG)
    out_dir = Path("data/outputs/f3_bhatadi_compare")
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_gpkg = out_dir / "tmp_bhatadi_compare.gpkg"

    z = gpd.read_file(orig_gpkg, layer="zone_a_mines").to_crs(contracts.CRS)
    current_geom = z.loc[z["mine_id"] == "bhatadi_oc", "geometry"].iloc[0]

    print("Fetching OpenStreetMap way/981685476...")
    pit_ll = fetch_osm_way(981685476)
    pit_geom = gpd.GeoSeries([pit_ll], crs="EPSG:4326").to_crs(contracts.CRS).iloc[0]

    outlines = [
        ("Current (OSM pit + clearance box)", current_geom),
        ("OSM pit only (way/981685476)", pit_geom),
    ]

    lease_path = Path("data/vectors/external/bhatadi_official_lease.geojson")
    if lease_path.exists():
        lg = gpd.read_file(lease_path).to_crs(contracts.CRS).unary_union
        outlines.append(("Official lease (Bhavna)", lg))
    else:
        print("Note: Official lease file not found at data/vectors/external/bhatadi_official_lease.geojson (skipped).")

    rows = []
    for label, geom in outlines:
        print(f"Scoring: {label} ({geom.area / 10_000.0:.1f} ha)...")
        rows.append(score_with_outline(label, geom, orig_gpkg, tmp_gpkg))

    if tmp_gpkg.exists():
        tmp_gpkg.unlink()

    res_df = pd.DataFrame(rows)
    cols = [c for c in ["outline_label", "outline_area_ha", "crs_total", "s1_score", "s2_score", "crs_ci_low", "crs_ci_high", "risk_category"] if c in res_df.columns]
    print("\n=== Bhatadi Outline Comparison (F3) ===")
    print(res_df[cols].to_string(index=False))

    out_csv = out_dir / "bhatadi_outline_comparison.csv"
    res_df.to_csv(out_csv, index=False)
    print(f"\nSaved comparison CSV to {out_csv}")


if __name__ == "__main__":
    main()
