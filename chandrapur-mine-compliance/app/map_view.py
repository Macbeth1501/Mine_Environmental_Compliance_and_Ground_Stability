"""Interactive Folium map builder with local raster overlays and GPKG vector layers.

Owner: Adhishree (SPDD Section 0.4). Works completely offline without internet.
"""
from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path

import config.env_guards  # noqa: F401
import folium
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from PIL import Image
from rasterio.warp import Resampling, calculate_default_transform, reproject

from src.common import contracts

RISK_COLORS = {
    "Low": "#16a34a",
    "Watch": "#d97706",
    "Critical": "#dc2626",
}


def _raster_to_png_overlay(tif_path: Path, kind: str) -> tuple[str, list[list[float]]] | None:
    """Reproject a contract raster to EPSG:4326 at display resolution and encode as a base64 PNG."""
    if not tif_path.exists():
        return None
    try:
        with rasterio.open(tif_path) as src:
            dst_crs = "EPSG:4326"
            transform, width, height = calculate_default_transform(
                src.crs, dst_crs, src.width, src.height, *src.bounds, dst_width=900, dst_height=1400
            )
            dst = np.full((height, width), np.nan, dtype=np.float32)
            src_arr = src.read(1).astype(np.float32)
            nodata = src.nodata
            if nodata is not None and np.isfinite(nodata):
                src_arr[src_arr == nodata] = np.nan

            reproject(
                source=src_arr,
                destination=dst,
                src_transform=src.transform,
                src_crs=src.crs,
                src_nodata=np.nan,
                dst_transform=transform,
                dst_crs=dst_crs,
                dst_nodata=np.nan,
                resampling=Resampling.nearest,
            )

            rgba = np.zeros((height, width, 4), dtype=np.uint8)
            valid = np.isfinite(dst)

            if kind == "fcd":
                mask = valid & (dst > 0.15)
                norm = np.clip((dst - 0.15) / 0.65, 0.0, 1.0)
                rgba[mask, 0] = (180 + 75 * norm[mask]).astype(np.uint8)
                rgba[mask, 1] = (110 * (1.0 - norm[mask])).astype(np.uint8)
                rgba[mask, 2] = 20
                rgba[mask, 3] = (110 + 115 * norm[mask]).astype(np.uint8)
            elif kind == "greenbelt":
                mask = valid & (dst == 1)
                rgba[mask] = [22, 163, 74, 135]
            elif kind == "ndre":
                stress = valid & (dst < -0.05)
                norm = np.clip((-dst - 0.05) / 0.25, 0.0, 1.0)
                rgba[stress, 0] = 234
                rgba[stress, 1] = (179 * (1.0 - norm[stress])).astype(np.uint8)
                rgba[stress, 2] = 8
                rgba[stress, 3] = (110 + 110 * norm[stress]).astype(np.uint8)
            elif kind == "water":
                mask = valid & (dst == 1)
                rgba[mask] = [14, 165, 233, 185]

            left = transform.c
            top = transform.f
            right = left + width * transform.a
            bottom = top + height * transform.e
            bounds = [[bottom, left], [top, right]]

            img = Image.fromarray(rgba, mode="RGBA")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:image/png;base64,{b64}", bounds
    except Exception:
        return None


def build_compliance_map(
    scores_df: pd.DataFrame,
    selected_mine_id: str,
    use_online_basemap: bool = False,
) -> folium.Map:
    """Create the interactive Folium map centered on the selected mine or Chandrapur AOI."""
    gpkg = contracts.VECTOR_GPKG
    mines_gdf = gpd.read_file(gpkg, layer="zone_a_mines").to_crs("EPSG:4326")
    ring500_gdf = gpd.read_file(gpkg, layer="zone_b_air_500m").to_crs("EPSG:4326")
    reaches_gdf = gpd.read_file(gpkg, layer="zone_c_hydro_reaches").to_crs("EPSG:4326")
    tatr_gdf = gpd.read_file(gpkg, layer="tatr_esz").to_crs("EPSG:4326")
    ash_gdf = gpd.read_file(gpkg, layer="cstps_ash_bund").to_crs("EPSG:4326")
    upwind_gdf = gpd.read_file(gpkg, layer="upwind_forest_control").to_crs("EPSG:4326")
    rivers_gdf = gpd.read_file(gpkg, layer="rivers_network").to_crs("EPSG:4326")

    merged = mines_gdf.merge(scores_df, on="mine_id", how="left", suffixes=("", "_res"))
    sel_row = merged[merged["mine_id"] == selected_mine_id]
    if not sel_row.empty:
        c = sel_row.geometry.iloc[0].centroid
        center = [float(c.y), float(c.x)]
        zoom = 12
    else:
        center = [19.98, 79.26]
        zoom = 11

    tiles = "OpenStreetMap" if use_online_basemap else None
    m = folium.Map(location=center, zoom_start=zoom, tiles=tiles, control_scale=True)

    # Local offline canvas background polygon so map is always crisp with Wi-Fi off
    roi_gdf = gpd.read_file(gpkg, layer="inference_roi_mask").to_crs("EPSG:4326")
    folium.GeoJson(
        roi_gdf.__geo_interface__,
        name="5 km Study Corridor (Offline Canvas)",
        style_function=lambda _: {
            "fillColor": "#f1f5f9",
            "color": "#94a3b8",
            "weight": 1.2,
            "fillOpacity": 0.45,
        },
    ).add_to(m)

    # Local rivers network
    if not rivers_gdf.empty:
        folium.GeoJson(
            rivers_gdf.__geo_interface__,
            name="Erai & Wardha River Network",
            style_function=lambda _: {"color": "#38bdf8", "weight": 1.5, "opacity": 0.85},
        ).add_to(m)

    # Pre-rendered local raster overlays (works 100% offline)
    raster_specs = [
        ("m1_fcd.tif", "fcd", "M1 Coal / Dust Fraction (FCD > 0.15)", True),
        ("m1_greenbelt.tif", "greenbelt", "M1 Healthy Tree Canopy (Green Belt)", False),
        ("m1_ndre_anomaly.tif", "ndre", "M1 Canopy NDRE Stress Anomaly", False),
    ]
    if (scores_df["water_status"] == "ok").any():
        raster_specs.append(("m2_water.tif", "water", "M2 Surface Water Mask", True))

    for fname, kind, layer_name, show_default in raster_specs:
        overlay = _raster_to_png_overlay(contracts.RASTER_DIR / fname, kind)
        if overlay is not None:
            url, bounds = overlay
            folium.raster_layers.ImageOverlay(
                image=url,
                bounds=bounds,
                name=layer_name,
                opacity=0.72,
                show=show_default,
            ).add_to(m)

    # Official TATR ESZ KML boundary
    if not tatr_gdf.empty:
        folium.GeoJson(
            tatr_gdf.__geo_interface__,
            name="Tadoba-Andhari (TATR) Eco-Sensitive Zone",
            style_function=lambda _: {
                "fillColor": "#15803d",
                "color": "#14532d",
                "weight": 2.0,
                "dashArray": "6,4",
                "fillOpacity": 0.14,
            },
            tooltip=folium.GeoJsonTooltip(fields=["source_tag"], aliases=["Boundary Source:"]),
        ).add_to(m)

    # CSTPS Ash Bund & Upwind Forest Control
    if not ash_gdf.empty:
        folium.GeoJson(
            ash_gdf.__geo_interface__,
            name="CSTPS Fly-Ash Bund",
            style_function=lambda _: {"fillColor": "#64748b", "color": "#334155", "weight": 1.5, "fillOpacity": 0.35},
            tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["Feature:"]),
        ).add_to(m)

    if not upwind_gdf.empty:
        folium.GeoJson(
            upwind_gdf.__geo_interface__,
            name="Upwind Reference Forest Control",
            style_function=lambda _: {"fillColor": "#059669", "color": "#065f46", "weight": 1.5, "fillOpacity": 0.25},
            tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["Control Zone:"]),
        ).add_to(m)

    # 500 m Air & Green-Belt Ring
    folium.GeoJson(
        ring500_gdf.__geo_interface__,
        name="Zone B: 500 m Peripheral Buffer Ring",
        style_function=lambda _: {
            "fillColor": "transparent",
            "color": "#6366f1",
            "weight": 1.5,
            "dashArray": "4,4",
        },
        tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["500 m Buffer:"]),
    ).add_to(m)

    # Hydrological Reaches & Durgapur Outfall
    reach_fields = [c for c in ("mine_id", "reach_type", "reach_label") if c in reaches_gdf.columns]
    folium.GeoJson(
        reaches_gdf.__geo_interface__,
        name="Zone C: Upstream/Downstream Reaches & Outfall",
        style_function=lambda feat: {
            "fillColor": "#0284c7" if feat["properties"].get("reach_type") == "upstream_control" else "#e11d48",
            "color": "#0369a1" if feat["properties"].get("reach_type") == "upstream_control" else "#be123c",
            "weight": 2.0,
            "fillOpacity": 0.32,
        },
        tooltip=folium.GeoJsonTooltip(fields=reach_fields),
    ).add_to(m)

    # Identify mines with flagged pit-water pools in m2_water_pools.geojson
    flagged_pool_mines: set[str] = set()
    pools_path = contracts.RESULT_DIR / "m2_water_pools.geojson"
    if pools_path.exists():
        try:
            _pg = gpd.read_file(pools_path)
            _mf = _pg[(_pg["flagged"] == True) & (_pg["group"] == "mine")]
            flagged_pool_mines = set(_mf["mine_id"].dropna().astype(str).tolist())
        except Exception:
            pass

    # Zone A Mines colored by Risk Category
    for row in merged.itertuples():
        risk = getattr(row, "risk_category", "Watch") or "Watch"
        color = RISK_COLORS.get(risk, "#d97706")
        is_sel = row.mine_id == selected_mine_id
        outline_note = " (outline unconfirmed)" if row.mine_id in {"padmapur_oc", "hindustan_lalpeth_oc"} else ""
        mine_status = getattr(row, "status", "active")
        crs_txt = f"{row.crs_total:.1f}" if pd.notna(getattr(row, "crs_total", np.nan)) else "no data"
        gb_txt = f"{row.green_belt_pct:.1f}%" if pd.notna(getattr(row, "green_belt_pct", np.nan)) else "no data"
        dust_txt = f"{row.dust_500m_ha:.2f} ha" if pd.notna(getattr(row, "dust_500m_ha", np.nan)) else "no data"
        w_stat = getattr(row, "water_status", "insufficient data")
        pool_badge = (
            "<br><span style='color:#b91c1c;font-weight:700;'>? Unusual water, sample recommended</span>"
            if row.mine_id in flagged_pool_mines
            else ""
        )

        popup_html = (
            f"<b>{row.name}{outline_note}</b><br>"
            f"Operational Status: <b>{mine_status}</b><br>"
            f"Risk Tier: <b style='color:{color}'>{risk}</b> | CRS: <b>{crs_txt}</b><br>"
            f"Green Belt (500 m): {gb_txt} (Norm: 33%)<br>"
            f"Dust Plume (500 m): {dust_txt}<br>"
            f"Water Status: {w_stat}{pool_badge}"
        )
        geo_json = json.loads(gpd.GeoSeries([row.geometry]).to_json())
        folium.GeoJson(
            geo_json,
            name=f"Mine: {row.name}",
            style_function=lambda _, c=color, s=is_sel: {
                "fillColor": c,
                "color": "#0f172a" if s else c,
                "weight": 3.5 if s else 2.0,
                "fillOpacity": 0.42 if s else 0.26,
            },
            tooltip=f"{row.name}{outline_note} — CRS: {crs_txt} ({risk})",
            popup=folium.Popup(popup_html, max_width=320),
        ).add_to(m)

    # Optional Module 2 flagged pit-water pool pins (DEV-R-13: m2_water_pools.geojson)
    pools_path = contracts.RESULT_DIR / "m2_water_pools.geojson"
    if pools_path.exists():
        try:
            pools_gdf = gpd.read_file(pools_path)
            mine_flagged = pools_gdf[(pools_gdf["flagged"] == True) & (pools_gdf["group"] == "mine")]
            if not mine_flagged.empty:
                fg_pools = folium.FeatureGroup(name="Unusual water, sample recommended", show=True)
                for p in mine_flagged.itertuples():
                    folium.CircleMarker(
                        location=[float(p.geometry.y), float(p.geometry.x)],
                        radius=8,
                        color="#7f1d1d",
                        fill=True,
                        fill_color="#dc2626",
                        fill_opacity=0.92,
                        tooltip=f"Unusual water, sample recommended ({p.mine_id}, {p.epoch}) | {p.open_water_ha:.2f} ha | red-brown water colour (iron index)={p.iron_ratio:.2f}",
                    ).add_to(fg_pools)
                fg_pools.add_to(m)
        except Exception:
            pass

    folium.LayerControl(collapsed=False).add_to(m)
    return m



def render_offline_map_html(fmap: folium.Map, use_online_basemap: bool = False) -> str:
    """Render Folium map HTML with local JS/CSS inlined so Wi-Fi off works in a fresh browser."""
    html = fmap.get_root().render()
    if use_online_basemap:
        return html

    static_dir = Path(__file__).resolve().parent / "static"
    local_js = []
    for js_name in ("jquery.min.js", "leaflet.js", "bootstrap.bundle.min.js"):
        p = static_dir / js_name
        if p.exists() and p.stat().st_size > 0:
            local_js.append("<script>\n" + p.read_text(encoding="utf-8") + "\n</script>")

    local_css = []
    for css_name in ("leaflet.css", "bootstrap.min.css"):
        p = static_dir / css_name
        if p.exists() and p.stat().st_size > 0:
            css_txt = p.read_text(encoding="utf-8")
            css_txt = re.sub(r"url\([^)]*\)", "url(data:,)", css_txt, flags=re.S)
            local_css.append("<style>\n" + css_txt + "\n</style>")

    html = re.sub(r"<script[^>]+src=[^>]*>\s*</script>", "", html, flags=re.I)
    html = re.sub(r"<link[^>]+href=[^>]*>", "", html, flags=re.I)
    html = re.sub(r"https?://cdn\.[^\s\"\x27<>)]+", "data:,", html, flags=re.I)

    injected_head = "\n".join(local_css + local_js)
    if "<head>" in html:
        html = html.replace("<head>", "<head>\n" + injected_head, 1)
    else:
        html = injected_head + "\n" + html
    return re.sub(r"https?://cdn\.[^\s\"\x27<>)]+", "data:,", html, flags=re.I)
