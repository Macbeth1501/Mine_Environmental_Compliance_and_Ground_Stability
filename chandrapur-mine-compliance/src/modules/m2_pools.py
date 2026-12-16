"""Module 2 pool screening: which water bodies at the mines look unusually rusty and muddy? Owner: Rochan.

Every water body with enough open water is measured the same way. Bodies within MINE_DISTANCE_M of a mine
outline are tested against bodies farther than REFERENCE_DISTANCE_M from all five outlines. A body is flagged
if its median iron ratio AND its median NDTI are both above the given percentile of the reference bodies.

Reads the m2_* rasters; writes data/outputs/m2_water_pools.geojson (points, both epochs). It does not change
any contract raster or score. A flag means "take a water sample here", nothing more.
"""
import config.env_guards  # noqa: F401

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import rasterize
from scipy import ndimage as nd

from src.common import contracts as C

MIN_OPEN_WATER_PX = 100       # 1 ha of water after removing the one-pixel bank edge
MINE_DISTANCE_M = 300
REFERENCE_DISTANCE_M = 5000
FLAG_PERCENTILE = 95.0
OUTPUT = C.RESULT_DIR / "m2_water_pools.geojson"


def _read(name: str) -> np.ndarray:
    with rasterio.open(C.raster_path(name)) as src:
        return src.read(1)


def measure(epoch: str, min_px: int = MIN_OPEN_WATER_PX) -> pd.DataFrame:
    """One row per water body: size, position, median indicators, and whether it is at a mine or a reference."""
    suffix = "" if epoch == "live" else "_baseline"
    water = _read(f"m2_water{suffix}") == 1
    core = nd.binary_erosion(water, structure=np.ones((3, 3), bool))
    labels, n = nd.label(core)
    sizes = np.bincount(labels.ravel(), minlength=n + 1)
    keep = np.flatnonzero(sizes >= min_px)
    keep = keep[keep > 0]

    out = pd.DataFrame({"open_water_ha": sizes[keep] * 0.01})
    for column, name in (("iron_ratio", "m2_fi_rb"), ("ndti", "m2_ndti"), ("hue_deg", "m2_hue_deg")):
        out[column] = nd.median(_read(f"{name}{suffix}"), labels, keep)
    transform = rasterio.Affine(*C.GRID_TRANSFORM)
    # the point farthest from the shore: a centroid can fall on land for a curved river or pond
    rows, cols = np.array(nd.maximum_position(nd.distance_transform_edt(core), labels, keep)).T
    out["x"], out["y"] = transform * (cols + 0.5, rows + 0.5)

    mines = gpd.read_file(C.VECTOR_GPKG, layer="zone_a_mines").to_crs(C.CRS).set_index("mine_id")
    owner = np.zeros(water.shape, "uint8")
    for i, mine_id in enumerate(C.MINE_IDS, 1):
        near = rasterize([mines.geometry[mine_id].buffer(MINE_DISTANCE_M)], out_shape=water.shape, transform=transform).astype(bool)
        owner[near & (owner == 0)] = i
    close = rasterize(list(mines.geometry.buffer(REFERENCE_DISTANCE_M)), out_shape=water.shape, transform=transform).astype(bool)
    own = nd.maximum(owner, labels, keep).astype(int)
    touches_close = nd.maximum(close, labels, keep).astype(bool)
    out["mine_id"] = [C.MINE_IDS[o - 1] if o else None for o in own]
    out["group"] = np.where(own > 0, "mine", np.where(touches_close, "between", "reference"))
    out["epoch"] = epoch
    return out


def flag(bodies: pd.DataFrame, percentile: float = FLAG_PERCENTILE) -> pd.DataFrame:
    """Add percentiles against the reference bodies and the flag."""
    out = bodies.copy()
    ref = out[out.group == "reference"]
    for column in ("iron_ratio", "ndti"):
        values = np.sort(ref[column].to_numpy())
        out[f"{column}_pctl"] = 100.0 * np.searchsorted(values, out[column], side="left") / len(values)
    out["flagged"] = (out.iron_ratio > np.percentile(ref.iron_ratio, percentile)) & (out.ndti > np.percentile(ref.ndti, percentile))
    return out


def run_pools(log=print) -> gpd.GeoDataFrame:
    frames = [flag(measure(epoch)) for epoch in C.EPOCHS]
    table = pd.concat(frames, ignore_index=True)
    points = gpd.GeoDataFrame(table.drop(columns=["x", "y"]), geometry=gpd.points_from_xy(table.x, table.y), crs=C.CRS)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    points.to_crs(4326).to_file(OUTPUT, driver="GeoJSON")
    for f in frames:
        for group in ("mine", "reference"):
            g = f[f.group == group]
            log(f"[{f.epoch.iloc[0]}] {group:9s}: {len(g):3d} water bodies, {int(g.flagged.sum())} flagged")
    log(f"wrote {OUTPUT}")
    return points


if __name__ == "__main__":
    run_pools()
