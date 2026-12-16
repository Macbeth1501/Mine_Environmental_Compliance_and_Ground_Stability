"""Module 1: fugitive coal dust and green-belt condition (SPDD 3.1). Owner: Rochan.

Outputs (contract rasters, `_baseline` suffix for the baseline epoch):
  m1_fcd           float32  coal/dust fraction 0-1 on bare, non-water pixels; nodata elsewhere
  m1_greenbelt     uint8    1 = healthy canopy, 0 = other, 255 = no data
  m1_ndre_anomaly  float32  NDRE minus the mean NDRE of the upwind forest control, on vegetated pixels

Water is masked first: dark water would otherwise pass the coal albedo gate.
"""
import config.env_guards  # noqa: F401

import numpy as np
import rasterio
import yaml
from rasterio.features import geometry_mask, geometry_window
from rasterio.windows import Window

from src.common import contracts as C
from src.modules import spectral as sp

THRESHOLDS = C.PROJECT_ROOT / "config" / "thresholds.yaml"
STRIP = 512  # rows per strip when running over the full grid
WORLDCOVER_CROPLAND = 40


def load_thresholds() -> dict:
    return yaml.safe_load(open(THRESHOLDS, encoding="utf-8"))["pixel_thresholds"]


def compute_m1(refl: np.ndarray, thr: dict, control_ndre_mean: float | None = None, worldcover: np.ndarray | None = None):
    """Module 1 rasters for one (10, h, w) block. Returns (fcd, greenbelt, ndre_anomaly).

    worldcover is optional (from ingestion); where given, cropland is not scored as coal dust.
    control_ndre_mean is optional; without it the anomaly is all nodata.
    """
    r = sp.to_nan(refl)
    valid = ~np.isnan(r[0])
    ndvi, ndre = sp.ndvi(r), sp.ndre(r)
    water = sp.water_mask(r, thr["water_mndwi_min"])
    albedo = sp.vnir_albedo(r)

    with np.errstate(invalid="ignore"):
        bare = valid & (ndvi < thr["bare_ndvi_max"]) & ~water
        if worldcover is not None:
            bare &= worldcover != WORLDCOVER_CROPLAND
        frac = np.clip((thr["a_soil"] - albedo) / (thr["a_soil"] - thr["a_coal"]), 0.0, 1.0)
        frac = np.where(albedo < thr["coal_albedo_max"], frac, 0.0)  # the albedo gate
        fcd = np.full(r.shape[1:], C.FLOAT_NODATA, "float32")
        fcd[bare] = frac[bare]

        green = np.zeros(r.shape[1:], "uint8")
        green[valid & ~water & (ndvi >= thr["greenbelt_ndvi_min"]) & (ndre >= thr["greenbelt_ndre_min"])] = 1
        green[~valid] = C.CLASS_NODATA

        anomaly = np.full(r.shape[1:], C.FLOAT_NODATA, "float32")
        if control_ndre_mean is not None:
            veg = valid & ~water & (ndvi >= thr["veg_ndvi_min"])
            anomaly[veg] = ndre[veg] - control_ndre_mean
    return fcd, green, anomaly


def control_mean(composite_path, thr: dict) -> float:
    """Mean NDRE of vegetated, non-water pixels inside the upwind forest control polygon (Adhishree's layer)."""
    import geopandas as gpd

    poly = gpd.read_file(C.VECTOR_GPKG, layer="upwind_forest_control").to_crs(C.CRS).geometry.tolist()
    with rasterio.open(composite_path) as src:
        win = geometry_window(src, poly)
        data = src.read(window=win)
        inside = ~geometry_mask(poly, out_shape=data.shape[1:], transform=src.window_transform(win))
    r = sp.to_nan(data)
    ndvi, ndre = sp.ndvi(r), sp.ndre(r)
    with np.errstate(invalid="ignore"):
        ok = inside & ~np.isnan(ndre) & (ndvi >= thr["veg_ndvi_min"]) & ~sp.water_mask(r, thr["water_mndwi_min"])
    if ok.sum() < 100:
        raise RuntimeError(f"upwind control has only {int(ok.sum())} vegetated pixels; check the polygon")
    return float(ndre[ok].mean())


def run_m1(epochs=("live", "baseline"), log=print) -> None:
    """Run Module 1 over the full grid for each epoch and write the contract rasters."""
    thr = load_thresholds()
    for epoch in epochs:
        suffix = "" if epoch == "live" else "_baseline"
        comp = C.raster_path(f"s2_{epoch}_10b")
        mean = control_mean(comp, thr)
        log(f"[{epoch}] upwind control mean NDRE = {mean:.3f}")
        names = [f"m1_fcd{suffix}", f"m1_greenbelt{suffix}", f"m1_ndre_anomaly{suffix}"]
        C.RASTER_DIR.mkdir(parents=True, exist_ok=True)
        outs = [rasterio.open(C.raster_path(n), "w", **C.raster_profile(n)) for n in names]
        try:
            with rasterio.open(comp) as src:
                for row in range(0, C.GRID_HEIGHT, STRIP):
                    h = min(STRIP, C.GRID_HEIGHT - row)
                    win = Window(0, row, C.GRID_WIDTH, h)
                    fcd, green, anom = compute_m1(src.read(window=win), thr, mean)
                    for dst, arr in zip(outs, (fcd, green, anom)):
                        dst.write(arr, 1, window=win)
                    log(f"[{epoch}] rows {row}-{row + h}")
        finally:
            for f in outs:
                f.close()
        for n in names:
            problems = C.check_raster(n)
            log(f"[{n}] contract check: {'OK' if not problems else problems}")
