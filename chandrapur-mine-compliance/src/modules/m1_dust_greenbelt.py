"""Module 1: fugitive coal dust and green-belt condition (SPDD 3.1). Owner: Rochan.

Outputs (contract rasters, `_baseline` suffix for the baseline epoch):
  m1_fcd           float32  coal/dust fraction 0-1 on bare, non-water pixels; nodata elsewhere
  m1_greenbelt     uint8    1 = healthy canopy on WorldCover tree pixels, 0 = other, 255 = no data
  m1_ndre_anomaly  float32  NDRE minus the median NDRE of trees far from any mine, on tree pixels; nodata elsewhere

Water is masked first: dark water would otherwise pass the coal albedo gate.
"""
import config.env_guards  # noqa: F401

import numpy as np
import rasterio
import yaml
from rasterio.features import geometry_mask
from rasterio.windows import Window
from scipy.ndimage import binary_dilation, binary_erosion

from src.common import contracts as C
from src.modules import spectral as sp

THRESHOLDS = C.PROJECT_ROOT / "config" / "thresholds.yaml"
STRIP = 512  # rows per strip when running over the full grid
WORLDCOVER_CROPLAND = 40
WORLDCOVER_TREES = 10
REFERENCE_DISTANCE_M = 5000  # reference trees for the stress anomaly are farther than this from every mine outline
MIN_REFERENCE_PIXELS = 10_000


def load_thresholds() -> dict:
    return yaml.safe_load(open(THRESHOLDS, encoding="utf-8"))["pixel_thresholds"]


def tree_mask(log=print) -> np.ndarray | None:
    """Full-grid mask of WorldCover tree pixels, or None if WorldCover has not been downloaded."""
    path = C.raster_path("worldcover_2021")
    if not path.exists():
        log(f"[trees] {path.name} missing: the green belt will include crops. Run: python -m scripts.run_ingest worldcover")
        return None
    problems = C.check_raster("worldcover_2021")
    if problems:
        raise RuntimeError(f"{path.name} does not match the contract: {problems}")
    with rasterio.open(path) as src:
        return src.read(1) == WORLDCOVER_TREES


def water_masks(thr: dict, log=print) -> tuple[np.ndarray, np.ndarray]:
    """Full-grid masks (water, water_edge): water in either epoch, and the same grown by `water_buffer_m`.

    Both epochs are used, so a pond that shrank does not leave a dark ring and both years exclude the same ground.
    """
    water = np.zeros((C.GRID_HEIGHT, C.GRID_WIDTH), bool)
    for epoch in C.EPOCHS:
        path = C.raster_path(f"s2_{epoch}_10b")
        if not path.exists():
            log(f"[water] {path.name} missing, using the other epoch only")
            continue
        with rasterio.open(path) as src:
            for row in range(0, C.GRID_HEIGHT, STRIP):
                h = min(STRIP, C.GRID_HEIGHT - row)
                r = sp.to_nan(src.read(window=Window(0, row, C.GRID_WIDTH, h)))
                water[row:row + h] |= sp.water_mask(r, thr["water_mndwi_min"])
    pixels = round(thr["water_buffer_m"] / C.PIXEL_SIZE_M)
    if pixels < 1:  # binary_dilation treats 0 iterations as "until nothing changes"
        return water, water
    return water, binary_dilation(water, structure=np.ones((3, 3), bool), iterations=pixels)


def stress_masks(trees: np.ndarray | None, water: np.ndarray, log=print):
    """Full-grid masks (core_trees, reference_trees) for the stress anomaly, or (None, None) without WorldCover.

    Core trees drop a one-pixel edge, where pixels are a mix of trees and something else. Reference trees are
    the core trees farther than REFERENCE_DISTANCE_M from every mine outline.
    """
    if trees is None:
        log("[stress] no WorldCover: m1_ndre_anomaly will be all nodata")
        return None, None
    import geopandas as gpd
    from rasterio.transform import Affine

    core = binary_erosion(trees, structure=np.ones((3, 3), bool)) & ~water
    mines = gpd.read_file(C.VECTOR_GPKG, layer="zone_a_mines").to_crs(C.CRS)
    far = core & geometry_mask([mines.geometry.union_all().buffer(REFERENCE_DISTANCE_M)], out_shape=core.shape,
                               transform=Affine(*C.GRID_TRANSFORM))
    if far.sum() < MIN_REFERENCE_PIXELS:
        raise RuntimeError(f"only {int(far.sum())} reference tree pixels far from the mines; check WorldCover and zone_a_mines")
    return core, far


def compute_m1(refl: np.ndarray, thr: dict, ndre_reference: float | None = None, worldcover: np.ndarray | None = None,
               water_edge: np.ndarray | None = None, trees: np.ndarray | None = None, core_trees: np.ndarray | None = None):
    """Module 1 rasters for one (10, h, w) block. Returns (fcd, greenbelt, ndre_anomaly).

    worldcover is optional (from ingestion); where given, cropland is not scored as coal dust.
    water_edge is optional (from water_masks); where True, no coal dust score is given.
    trees is optional (from tree_mask); where given, only tree pixels can be green belt, so crops do not count.
    ndre_reference and core_trees (from stress_masks) are optional; without both the anomaly is all nodata.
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
        if water_edge is not None:
            bare &= ~water_edge
        frac = np.clip((thr["a_soil"] - albedo) / (thr["a_soil"] - thr["a_coal"]), 0.0, 1.0)
        frac = np.where(albedo < thr["coal_albedo_max"], frac, 0.0)  # the albedo gate
        fcd = np.full(r.shape[1:], C.FLOAT_NODATA, "float32")
        fcd[bare] = frac[bare]

        green = np.zeros(r.shape[1:], "uint8")
        canopy = valid & ~water & (ndvi >= thr["greenbelt_ndvi_min"]) & (ndre >= thr["greenbelt_ndre_min"])
        if trees is not None:
            canopy &= trees
        green[canopy] = 1
        green[~valid] = C.CLASS_NODATA

        anomaly = np.full(r.shape[1:], C.FLOAT_NODATA, "float32")
        if ndre_reference is not None and core_trees is not None:
            tested = valid & ~water & core_trees & np.isfinite(ndre)
            anomaly[tested] = ndre[tested] - ndre_reference
    return fcd, green, anomaly


def reference_ndre(composite_path, reference_trees: np.ndarray) -> float:
    """Median NDRE of the reference trees in one composite: what a normal tree looks like that season."""
    values = []
    with rasterio.open(composite_path) as src:
        for row in range(0, C.GRID_HEIGHT, STRIP):
            h = min(STRIP, C.GRID_HEIGHT - row)
            v = sp.ndre(sp.to_nan(src.read(window=Window(0, row, C.GRID_WIDTH, h))))[reference_trees[row:row + h]]
            values.append(v[np.isfinite(v)])
    return float(np.median(np.concatenate(values)))


def run_m1(epochs=("live", "baseline"), log=print) -> None:
    """Run Module 1 over the full grid for each epoch and write the contract rasters."""
    thr = load_thresholds()
    water, edge = water_masks(thr, log)
    trees = tree_mask(log)
    core, reference = stress_masks(trees, water, log)
    for epoch in epochs:
        suffix = "" if epoch == "live" else "_baseline"
        comp = C.raster_path(f"s2_{epoch}_10b")
        ref = None if reference is None else reference_ndre(comp, reference)
        if ref is not None:
            log(f"[{epoch}] median NDRE of trees far from any mine = {ref:.3f}")
        names = [f"m1_fcd{suffix}", f"m1_greenbelt{suffix}", f"m1_ndre_anomaly{suffix}"]
        C.RASTER_DIR.mkdir(parents=True, exist_ok=True)
        outs = [rasterio.open(C.raster_path(n), "w", **C.raster_profile(n)) for n in names]
        try:
            with rasterio.open(comp) as src:
                for row in range(0, C.GRID_HEIGHT, STRIP):
                    h = min(STRIP, C.GRID_HEIGHT - row)
                    win = Window(0, row, C.GRID_WIDTH, h)
                    fcd, green, anom = compute_m1(src.read(window=win), thr, ref, water_edge=edge[row:row + h],
                                                  trees=None if trees is None else trees[row:row + h],
                                                  core_trees=None if core is None else core[row:row + h])
                    for dst, arr in zip(outs, (fcd, green, anom)):
                        dst.write(arr, 1, window=win)
                    log(f"[{epoch}] rows {row}-{row + h}")
        finally:
            for f in outs:
                f.close()
        for n in names:
            problems = C.check_raster(n)
            log(f"[{n}] contract check: {'OK' if not problems else problems}")
