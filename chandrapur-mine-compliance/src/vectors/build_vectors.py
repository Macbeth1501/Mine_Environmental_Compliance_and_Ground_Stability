import config.env_guards
import math
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio
import requests
import yaml
from shapely import force_2d`r`nfrom shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HEADERS = {
    "User-Agent": "chandrapur-mine-compliance-check/0.1"
}
OVERPASS_URLS = [
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

SURROGATE_TAG = "Open Surrogate - Swap with Official Cadastral KML for Statutory Enforcement"
MERGE_RADIUS_M = 1500.0      # OSM/Maus polygons within this distance of a mine are merged into its footprint
TOTAL_AOI_TILES = 620        # fixed constant used for the rough tile estimate

OVERPASS_FAILURES = []       # records every query that returned nothing because all servers failed


def query_overpass(query: str, label: str = "query", timeout: int = 90) -> dict:
    for url in OVERPASS_URLS:
        host = url.split("/")[2]
        try:
            resp = requests.post(url, data={"data": query}, headers=HEADERS, timeout=timeout)
            if resp.status_code == 200:
                data = resp.json()
                if "error" not in data:
                    print(f"[overpass] {label}: OK via {host} | elements: {len(data.get('elements', []))}")
                    time.sleep(2)
                    return data
                print(f"[overpass] {label}: {host}: {str(data['error'])[:100]}")
            else:
                print(f"[overpass] {label}: {host}: HTTP {resp.status_code} {resp.text[:100]!r}")
        except (requests.RequestException, ValueError) as ex:
            print(f"[overpass] {label}: {host}: {ex}")
    print(f"[overpass] {label}: ALL SERVERS FAILED - returning EMPTY result (not a real zero)")
    OVERPASS_FAILURES.append(label)
    return {"elements": []}


def fetch_osm_quarries(bbox: list[float]) -> gpd.GeoDataFrame:
    w, s, e, n = bbox
    query = f"""
    [out:json][timeout:60];
    (
      way["landuse"="quarry"]({s},{w},{n},{e});
      way["industrial"="mine"]({s},{w},{n},{e});
      way["landuse"="quarry"]["resource"~"coal"]({s},{w},{n},{e});
    );
    out geom;
    """
    data = query_overpass(query, label="quarries/mines")
    geoms, ids, names = [], [], []
    seen = set()
    for el in data.get("elements", []):
        if el.get("type") == "way" and len(el.get("geometry", [])) >= 4 and el["id"] not in seen:
            seen.add(el["id"])
            coords = [(pt["lon"], pt["lat"]) for pt in el["geometry"]]
            if coords[0] != coords[-1]:
                coords.append(coords[0])
            poly = Polygon(coords)
            if poly.is_valid and not poly.is_empty:
                geoms.append(poly)
                ids.append(f"way/{el['id']}")
                names.append(el.get("tags", {}).get("name", ""))
    if not geoms:
        return gpd.GeoDataFrame(columns=["osm_id", "osm_name", "geometry"], crs="EPSG:4326")
    return gpd.GeoDataFrame({"osm_id": ids, "osm_name": names, "geometry": geoms}, crs="EPSG:4326")


def fetch_osm_waterways(bbox: list[float]) -> gpd.GeoDataFrame:
    w, s, e, n = bbox
    query = f"""
    [out:json][timeout:60];
    (
      way["waterway"~"river|stream|canal"]({s},{w},{n},{e});
    );
    out geom;
    """
    data = query_overpass(query, label="waterways")
    geoms, ids, names, types = [], [], [], []
    for el in data.get("elements", []):
        if el.get("type") == "way" and len(el.get("geometry", [])) >= 2:
            coords = [(pt["lon"], pt["lat"]) for pt in el["geometry"]]
            line = LineString(coords)
            if line.is_valid and not line.is_empty:
                geoms.append(line)
                ids.append(f"way/{el['id']}")
                tags = el.get("tags", {})
                names.append(tags.get("name", ""))
                types.append(tags.get("waterway", ""))
    if not geoms:
        return gpd.GeoDataFrame(columns=["osm_id", "name", "waterway", "geometry"], crs="EPSG:4326")
    return gpd.GeoDataFrame(
        {"osm_id": ids, "name": names, "waterway": types, "geometry": geoms},
        crs="EPSG:4326",
    )


def load_external_mining(ext_dir: Path, aoi_utm: Polygon, target_crs: str) -> gpd.GeoDataFrame:
    frames = []
    for fname in ["maus_v2.gpkg", "maus_v2.shp", "tang_werner.gpkg", "tang_werner.shp"]:
        fpath = ext_dir / fname
        if fpath.exists():
            gdf = gpd.read_file(fpath).to_crs(target_crs)
            gdf = gdf[gdf.intersects(aoi_utm)].copy()
            if not gdf.empty:
                frames.append(gdf[["geometry"]])
    if not frames:
        return gpd.GeoDataFrame(columns=["geometry"], crs=target_crs)
    return gpd.GeoDataFrame(
        geometry=pd.concat(frames, ignore_index=True)["geometry"],
        crs=target_crs,
    )


def load_outlines(ext_dir: Path, target_crs: str) -> dict:
    """Outlines from scripts/fetch_osm_mine_polygons.py, keyed by mine_id. Empty if the file is missing."""
    path = ext_dir / "mine_outlines_osm.gpkg"
    if not path.exists():
        print("[outlines] mine_outlines_osm.gpkg not found: falling back to circles/boxes")
        return {}
    gdf = gpd.read_file(path).to_crs(target_crs)
    return {r.mine_id: r for r in gdf.itertuples()}


def build_mine_zones(cfg: dict, osm_q_utm: gpd.GeoDataFrame, ext_m_utm: gpd.GeoDataFrame, target_crs: str,
                     outlines: dict | None = None) -> gpd.GeoDataFrame:
    rows = []
    outlines = outlines or {}
    for mine_id, info in cfg["mines"].items():
        if mine_id in outlines:
            o = outlines[mine_id]
            # A verified outline replaces the placeholder; no quarry/external polygons are merged into it.
            rows.append({
                "mine_id": mine_id,
                "name": info["name"],
                "status": info["status"],
                "lease_ha": float(info["lease_ha"]),
                "mapped_ha": round(o.geometry.area / 10000.0, 2),
                "osm_merged": 0,
                "ext_merged": 0,
                "river": info["river"],
                "source_tag": SURROGATE_TAG,
                "outline_source": o.outline_source,
                "outline_confidence": o.outline_confidence,
                "geometry": o.geometry,
            })
            continue
        if "bounds_wgs84" in info:
            b = info["bounds_wgs84"]
            base_poly = gpd.GeoSeries([box(b[0], b[1], b[2], b[3])], crs="EPSG:4326").to_crs(target_crs).iloc[0]
        else:
            pt = gpd.GeoSeries([Point(info["lon"], info["lat"])], crs="EPSG:4326").to_crs(target_crs).iloc[0]
            radius_m = math.sqrt((info["lease_ha"] * 10000.0) / math.pi)
            base_poly = pt.buffer(radius_m)

        search_area = base_poly.buffer(MERGE_RADIUS_M)
        parts = [base_poly]
        n_osm = n_ext = 0

        if not osm_q_utm.empty:
            hits = osm_q_utm[osm_q_utm.intersects(search_area)]
            n_osm = len(hits)
            if not hits.empty:
                parts.extend(hits.geometry.tolist())

        if not ext_m_utm.empty:
            hits = ext_m_utm[ext_m_utm.intersects(search_area)]
            n_ext = len(hits)
            if not hits.empty:
                parts.extend(hits.geometry.tolist())

        merged = unary_union(parts)
        rows.append({
            "mine_id": mine_id,
            "name": info["name"],
            "status": info["status"],
            "lease_ha": float(info["lease_ha"]),
            "mapped_ha": round(merged.area / 10000.0, 2),
            "osm_merged": n_osm,
            "ext_merged": n_ext,
            "river": info["river"],
            "source_tag": SURROGATE_TAG,
            "outline_source": "placeholder circle/box (unverified)",
            "outline_confidence": "none",
            "geometry": merged,
        })
    return gpd.GeoDataFrame(rows, crs=target_crs)


def build_hydro_reaches(zone_a: gpd.GeoDataFrame, rivers_utm: gpd.GeoDataFrame, target_crs: str) -> gpd.GeoDataFrame:
    """Build water-centered upstream/downstream mainstem reaches + Durgapur Motghat Nalla outfall polygon.

    Uses wide (120 m half-width) mainstem river corridors on the Erai and Wardha rivers so
    each reach reliably captures >= 30 water pixels at 10 m resolution, and constructs an explicit
    outfall + receiving-confluence polygon at Durgapur OC for Module 2 AMD testing.
    """
    rows = []
    # Mainstem corridors in EPSG:32644 to prevent clipping dry upland tributaries
    erai_corridor = box(317500, 2195000, 323200, 2227000)
    wardha_corridor = box(298000, 2198000, 303500, 2215000)

    erai_union = unary_union(rivers_utm[rivers_utm.intersects(erai_corridor)].geometry.tolist()) if not rivers_utm.empty else None
    wardha_union = unary_union(rivers_utm[rivers_utm.intersects(wardha_corridor)].geometry.tolist()) if not rivers_utm.empty else None
    all_rivers_union = unary_union(rivers_utm.geometry.tolist()) if not rivers_utm.empty else None

    for _, row in zone_a.iterrows():
        mine_id = row["mine_id"]
        c = row.geometry.centroid

        if mine_id == "durgapur_oc":
            # Upstream control on the main Erai River north of Motghat Nalla confluence
            up_box = box(318200, 2214800, 322200, 2218300)
            # Downstream impact = explicit Durgapur / Motghat Nalla outfall + Erai receiving confluence
            outfall_channel = box(321000, 2211200, 323700, 2213300)
            erai_receiving = box(319500, 2209200, 322500, 2212750)

            up_geom = None
            if erai_union is not None and not erai_union.intersection(up_box).is_empty:
                up_geom = erai_union.intersection(up_box).buffer(120.0)
            if up_geom is None or up_geom.is_empty:
                up_geom = up_box.centroid.buffer(150.0)

            down_parts = []
            if all_rivers_union is not None:
                nalla_clip = all_rivers_union.intersection(outfall_channel)
                if not nalla_clip.is_empty:
                    down_parts.append(nalla_clip.buffer(90.0))
            if erai_union is not None:
                erai_clip = erai_union.intersection(erai_receiving)
                if not erai_clip.is_empty:
                    down_parts.append(erai_clip.buffer(120.0))
            # Explicit outfall junction polygon at Motghat Nalla -> Erai confluence (20.005N, 79.292E)
            confluence_pt = gpd.GeoSeries([Point(79.2925, 20.0048)], crs="EPSG:4326").to_crs(target_crs).iloc[0]
            down_parts.append(confluence_pt.buffer(250.0))
            down_geom = unary_union(down_parts)

            rows.append({
                "mine_id": mine_id,
                "reach_type": "upstream_control",
                "river": row["river"],
                "reach_label": "Erai mainstem upstream of Motghat Nalla",
                "is_fallback": False,
                "geometry": up_geom,
            })
            rows.append({
                "mine_id": mine_id,
                "reach_type": "downstream_impact",
                "river": row["river"],
                "reach_label": "Durgapur Motghat Nalla outfall & Erai confluence",
                "is_fallback": False,
                "geometry": down_geom,
            })
            continue

        if mine_id == "ghugus_oc":
            stem_union = wardha_union
            up_box = box(298500, c.y + 1200, 303000, c.y + 4500)
            down_box = box(298500, c.y - 4500, 303000, c.y - 500)
            buffer_m = 140.0
        else:
            # Bhatadi, Padmapur, Hindustan Lalpeth along the Erai River mainstem
            stem_union = erai_union
            up_box = box(317800, c.y + 1200, 323000, c.y + 4500)
            down_box = box(317800, c.y - 4500, 323000, c.y - 500)
            buffer_m = 120.0

        for reach_type, rbox in [("upstream_control", up_box), ("downstream_impact", down_box)]:
            geom = None
            fallback = False
            if stem_union is not None:
                clipped = stem_union.intersection(rbox)
                if not clipped.is_empty:
                    geom = clipped.buffer(buffer_m)
            if geom is None or geom.is_empty:
                geom = rbox.centroid.buffer(150.0)
                fallback = True
            rows.append({
                "mine_id": mine_id,
                "reach_type": reach_type,
                "river": row["river"],
                "reach_label": f"{row['river']} {reach_type.replace('_', ' ')}",
                "is_fallback": fallback,
                "geometry": geom,
            })
    return gpd.GeoDataFrame(rows, crs=target_crs)


def build_tatr_esz(ext_dir: Path, aoi_utm: Polygon, target_crs: str) -> gpd.GeoDataFrame:
    kml_path = ext_dir / "tatr_esz.kml"
    if kml_path.exists():
        frames = []
        for layer_name, _ in pyogrio.list_layers(kml_path):
            if "ESZ_TATR" not in layer_name and "core_division_buff" not in layer_name:
                continue
            gdf = gpd.read_file(kml_path, layer=layer_name)
            if gdf.empty:
                continue
            gdf = gdf[gdf.geom_type.isin(["Polygon", "MultiPolygon"])].copy()
            if gdf.empty:
                continue
            gdf = gdf.to_crs(target_crs)
            gdf["geometry"] = force_2d(gdf.geometry.make_valid()).intersection(aoi_utm)
            gdf = gdf[~gdf.geometry.is_empty].copy()
            if not gdf.empty:
                gdf["zone_name"] = layer_name
                gdf["source_tag"] = "Official Chandrapur District TATR ESZ KML (chanda.nic.in)"
                frames.append(gdf[["zone_name", "source_tag", "geometry"]])
        if frames:
            out = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs=target_crs)
            return out

    surrogate_poly = gpd.GeoSeries(
        [box(79.28, 20.04, 79.40, 20.10)], crs="EPSG:4326"
    ).to_crs(target_crs).iloc[0].intersection(aoi_utm)
    return gpd.GeoDataFrame(
        [{"zone_name": "placeholder", "source_tag": "Placeholder TATR NE Corridor - Drop official tatr_esz.kml into data/vectors/external/", "geometry": surrogate_poly}],
        crs=target_crs,
    )


def main():
    with open("config/aoi_mines.yaml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    bbox = cfg["aoi"]["bbox"]
    target_crs = cfg["aoi"]["crs"]
    roi_buffer_m = float(cfg["aoi"]["roi_buffer_m"])

    out_dir = Path("data/vectors")
    ext_dir = out_dir / "external"
    ext_dir.mkdir(parents=True, exist_ok=True)
    out_gpkg = out_dir / "chandrapur_zones.gpkg"

    aoi_utm = gpd.GeoSeries([box(*bbox)], crs="EPSG:4326").to_crs(target_crs).iloc[0]

    # --- Mining footprints ---
    osm_q_wgs = fetch_osm_quarries(bbox)
    osm_q_utm = osm_q_wgs.to_crs(target_crs) if not osm_q_wgs.empty else gpd.GeoDataFrame(columns=["geometry"], crs=target_crs)
    ext_m_utm = load_external_mining(ext_dir, aoi_utm, target_crs)

    zone_a = build_mine_zones(cfg, osm_q_utm, ext_m_utm, target_crs, load_outlines(ext_dir, target_crs))

    zone_b_500 = zone_a.copy()
    zone_b_500["geometry"] = [g.buffer(500.0).difference(g) for g in zone_a.geometry]

    zone_b_2km = zone_a.copy()
    zone_b_2km["geometry"] = [g.buffer(2000.0) for g in zone_a.geometry]

    # --- Rivers: OSM + HydroRIVERS ---
    osm_w_wgs = fetch_osm_waterways(bbox)
    osm_w_utm = osm_w_wgs.to_crs(target_crs) if not osm_w_wgs.empty else gpd.GeoDataFrame(columns=["geometry"], crs=target_crs)
    n_osm_w = len(osm_w_utm)
    n_hydro = 0
    rivers_utm = osm_w_utm[["geometry"]].copy() if not osm_w_utm.empty else osm_w_utm

    hydro_ext = ext_dir / "hydrorivers.shp"
    if hydro_ext.exists():
        hr = gpd.read_file(hydro_ext).to_crs(target_crs)
        hr = hr[hr.intersects(aoi_utm)][["geometry"]]
        n_hydro = len(hr)
        rivers_utm = gpd.GeoDataFrame(
            geometry=pd.concat([rivers_utm[["geometry"]], hr], ignore_index=True)["geometry"],
            crs=target_crs,
        )

    zone_c = build_hydro_reaches(zone_a, rivers_utm, target_crs)

    # --- Hardcoded reference zones (verify against a satellite basemap) ---
    cstps_pt = gpd.GeoSeries([Point(79.260, 20.004)], crs="EPSG:4326").to_crs(target_crs).iloc[0]
    cstps_ash = gpd.GeoDataFrame(
        [{"name": "MAHAGENCO CSTPS Fly-Ash Bund", "area_ha": 2658.0, "geometry": cstps_pt.buffer(2900.0)}],
        crs=target_crs,
    )

    upwind_pt = gpd.GeoSeries([Point(79.375, 20.085)], crs="EPSG:4326").to_crs(target_crs).iloc[0]
    upwind_ctrl = gpd.GeoDataFrame(
        [{"name": "TATR Upwind Forest Control", "geometry": upwind_pt.buffer(1000.0)}],
        crs=target_crs,
    )

    tatr_esz = build_tatr_esz(ext_dir, aoi_utm, target_crs)

    roi_geom = unary_union([g.buffer(roi_buffer_m) for g in zone_a.geometry]).intersection(aoi_utm)
    roi_gdf = gpd.GeoDataFrame([{"name": "5km Mine Inference ROI", "geometry": roi_geom}], crs=target_crs)

    # --- Write GeoPackage ---
    if out_gpkg.exists():
        out_gpkg.unlink()

    zone_a.to_file(out_gpkg, layer="zone_a_mines", driver="GPKG")
    zone_b_500.to_file(out_gpkg, layer="zone_b_air_500m", driver="GPKG")
    zone_b_2km.to_file(out_gpkg, layer="zone_b_dust_2km", driver="GPKG")
    zone_c.to_file(out_gpkg, layer="zone_c_hydro_reaches", driver="GPKG")
    rivers_utm.to_file(out_gpkg, layer="rivers_network", driver="GPKG")
    cstps_ash.to_file(out_gpkg, layer="cstps_ash_bund", driver="GPKG")
    upwind_ctrl.to_file(out_gpkg, layer="upwind_forest_control", driver="GPKG")
    tatr_esz.to_file(out_gpkg, layer="tatr_esz", driver="GPKG")
    roi_gdf.to_file(out_gpkg, layer="inference_roi_mask", driver="GPKG")

    # --- Summary ---
    aoi_km2 = aoi_utm.area / 1e6
    roi_km2 = roi_geom.area / 1e6
    roi_pct = 100.0 * roi_km2 / aoi_km2
    est_tiles = int(round(TOTAL_AOI_TILES * (roi_km2 / aoi_km2)))

    print(f"\nSaved {out_gpkg} (CRS: {target_crs})")
    print(f"OSM quarries/mines: {len(osm_q_utm)} | OSM waterways: {n_osm_w} | HydroRIVERS in AOI: {n_hydro} | Total river features: {len(rivers_utm)}")
    print(f"Fallback hydro reaches: {int(zone_c['is_fallback'].sum())} of {len(zone_c)}")
    print(f"AOI Area: {aoi_km2:.1f} km2 | 5 km ROI Area: {roi_km2:.1f} km2 ({roi_pct:.1f}%) | Est. Active 256x256 Tiles: ~{est_tiles}")
    print(zone_a[["mine_id", "status", "lease_ha", "mapped_ha", "osm_merged", "ext_merged"]].to_string(index=False))

    if OVERPASS_FAILURES:
        print(f"\nWARNING: Overpass failed for: {', '.join(OVERPASS_FAILURES)}. "
              "Zeros above for these are failures, not real counts. Re-run later or document as surrogate-only.")
    else:
        print("\nOverpass: all queries succeeded.")


if __name__ == "__main__":
    main()

