"""Zonal statistics extractor across mine polygons, 500 m rings, and hydro reaches.

Owner: Adhishree (SPDD Section 0.4).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import config.env_guards  # noqa: F401
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask

from src.common import contracts


def _read_raster(name: str, raster_dir: Path | None = None) -> tuple[np.ndarray, Any, tuple[int, int], float | int]:
    path = (raster_dir / f"{name}.tif") if raster_dir else contracts.raster_path(name)
    with rasterio.open(path) as src:
        arr = src.read(1)
        return arr, src.transform, src.shape, src.nodata


def _valid_values(arr: np.ndarray, zone_mask: np.ndarray, nodata: float | int) -> np.ndarray:
    sub = arr[zone_mask]
    if np.issubdtype(arr.dtype, np.floating):
        valid = np.isfinite(sub)
        if nodata is not None and np.isfinite(nodata):
            valid &= sub != nodata
        return sub[valid]
    if nodata is not None:
        return sub[sub != nodata]
    return sub


def compute_all_zonal_stats(
    gpkg_path: Path | None = None,
    raster_dir: Path | None = None,
    include_m2: bool = True,
) -> list[dict[str, Any]]:
    """Compute per-mine zonal statistics from contract vectors and rasters."""
    gpkg = gpkg_path or contracts.VECTOR_GPKG
    rdir = raster_dir or contracts.RASTER_DIR

    mines = gpd.read_file(gpkg, layer="zone_a_mines").set_index("mine_id")
    ring_500 = gpd.read_file(gpkg, layer="zone_b_air_500m").set_index("mine_id")
    reaches = gpd.read_file(gpkg, layer="zone_c_hydro_reaches")

    q_clear, tf, shape, q_nd = _read_raster("quality_clear", rdir)
    fcd, _, _, fcd_nd = _read_raster("m1_fcd", rdir)
    gb, _, _, gb_nd = _read_raster("m1_greenbelt", rdir)
    ndre, _, _, ndre_nd = _read_raster("m1_ndre_anomaly", rdir)

    m2_available = include_m2 and all((rdir / f"{r}.tif").exists() for r in ("m2_water", "m2_fi_rb", "m2_ndti", "m2_hue_deg"))
    if m2_available:
        w_arr, _, _, w_nd = _read_raster("m2_water", rdir)
        fi_arr, _, _, fi_nd = _read_raster("m2_fi_rb", rdir)
        ndti_arr, _, _, ndti_nd = _read_raster("m2_ndti", rdir)
        hue_arr, _, _, hue_nd = _read_raster("m2_hue_deg", rdir)

    rows: list[dict[str, Any]] = []
    for mine_id in contracts.MINE_IDS:
        m_row = mines.loc[mine_id]
        r500_geom = ring_500.loc[mine_id].geometry
        z500 = geometry_mask([r500_geom], out_shape=shape, transform=tf, invert=True)

        # Clear fraction over 500 m ring
        q_vals = _valid_values(q_clear, z500, q_nd)
        clear_fraction = float(np.mean(q_vals == 1)) if q_vals.size > 0 else None

        # Green belt % inside 500 m peripheral buffer (evaluated against 33% norm)
        gb_vals = _valid_values(gb, z500, gb_nd)
        green_belt_pct = float(100.0 * np.mean(gb_vals == 1)) if gb_vals.size > 0 else None

        # Coal/dust area (ha, FCD > 0.5 in connected patches >= 25 px / 0.25 ha) and 90th percentile FCD inside 500 m ring
        fcd_vals = _valid_values(fcd, z500, fcd_nd)
        if fcd_vals.size > 0:
            from scipy.ndimage import label as _cc_label

            dust_bin = (fcd != fcd_nd) & (fcd > 0.5)
            lbl, _ = _cc_label(dust_bin, structure=np.ones((3, 3), bool))
            counts = np.bincount(lbl.ravel())
            keep_ids = np.flatnonzero(counts >= 25)
            keep_ids = keep_ids[keep_ids != 0]
            dust_kept = np.isin(lbl, keep_ids) & z500
            dust_500m_ha = float(np.sum(dust_kept) * (contracts.PIXEL_SIZE_M ** 2) / 10000.0)
            fcd_500m_p90 = float(np.percentile(fcd_vals, 90))
        else:
            dust_500m_ha = None
            fcd_500m_p90 = None

        # Median NDRE anomaly over tree pixels inside 500 m ring (per Rochan's instruction)
        ndre_vals = _valid_values(ndre, z500, ndre_nd)
        ndre_500m_median = float(np.median(ndre_vals)) if ndre_vals.size > 0 else None

        # Module 2 hydro reaches (upstream_control vs downstream_impact)
        up_water_px = 0
        down_water_px = 0
        delta_fi_rb = None
        delta_alpha_deg = None
        delta_ndti = None
        down_hue_deg = None
        water_status = "insufficient data"

        if m2_available:
            sub_r = reaches[reaches["mine_id"] == mine_id]
            up_rows = sub_r[sub_r["reach_type"] == "upstream_control"]
            dn_rows = sub_r[sub_r["reach_type"] == "downstream_impact"]
            if not up_rows.empty and not dn_rows.empty:
                up_mask = geometry_mask([up_rows.geometry.union_all()], out_shape=shape, transform=tf, invert=True)
                dn_mask = geometry_mask([dn_rows.geometry.union_all()], out_shape=shape, transform=tf, invert=True)

                up_w = (w_arr == 1) & up_mask
                dn_w = (w_arr == 1) & dn_mask
                up_water_px = int(np.sum(up_w))
                down_water_px = int(np.sum(dn_w))

                if up_water_px >= contracts.MIN_WATER_PIXELS and down_water_px >= contracts.MIN_WATER_PIXELS:
                    up_fi = _valid_values(fi_arr, up_w, fi_nd)
                    dn_fi = _valid_values(fi_arr, dn_w, fi_nd)
                    up_hue = _valid_values(hue_arr, up_w, hue_nd)
                    dn_hue = _valid_values(hue_arr, dn_w, hue_nd)
                    up_ndti = _valid_values(ndti_arr, up_w, ndti_nd)
                    dn_ndti = _valid_values(ndti_arr, dn_w, ndti_nd)

                    if up_fi.size > 0 and dn_fi.size > 0 and up_hue.size > 0 and dn_hue.size > 0:
                        delta_fi_rb = float(np.median(dn_fi) - np.median(up_fi))
                        delta_alpha_deg = float(np.median(dn_hue) - np.median(up_hue))
                        down_hue_deg = float(np.median(dn_hue))
                        if up_ndti.size > 0 and dn_ndti.size > 0:
                            delta_ndti = float(np.median(dn_ndti) - np.median(up_ndti))
                        water_status = "ok"

        rows.append(
            {
                "mine_id": mine_id,
                "name": str(m_row["name"]),
                "status": str(m_row["status"]),
                "green_belt_pct": round(green_belt_pct, 2) if green_belt_pct is not None else None,
                "dust_500m_ha": round(dust_500m_ha, 2) if dust_500m_ha is not None else None,
                "fcd_500m_p90": round(fcd_500m_p90, 4) if fcd_500m_p90 is not None else None,
                "ndre_500m_median": round(ndre_500m_median, 4) if ndre_500m_median is not None else None,
                "delta_fi_rb": round(delta_fi_rb, 3) if delta_fi_rb is not None else None,
                "delta_alpha_deg": round(delta_alpha_deg, 2) if delta_alpha_deg is not None else None,
                "delta_ndti": round(delta_ndti, 3) if delta_ndti is not None else None,
                "down_hue_deg": round(down_hue_deg, 2) if down_hue_deg is not None else None,
                "water_status": water_status,
                "up_water_px": up_water_px,
                "down_water_px": down_water_px,
                "bank_ochre_frac": None,  # Dropped from MVP per DEV-S-16
                "clear_fraction": round(clear_fraction, 3) if clear_fraction is not None else None,
            }
        )
    return rows
