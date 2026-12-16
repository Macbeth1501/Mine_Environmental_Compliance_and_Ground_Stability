"""ESA WorldCover 2021 land-cover classes on the common grid. Owner: Rochan.

Output: data/raw_stac/worldcover_2021.tif (uint8, nodata 255), classes as published by ESA.
Run with:  python -m scripts.run_ingest worldcover
"""
import config.env_guards  # noqa: F401  (must come before rasterio)

import time

import numpy as np
import planetary_computer as pc
import pystac_client
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import Affine
from rasterio.vrt import WarpedVRT

from src.common import contracts as C
from src.ingest.composite import GDAL_ENV, READ_ATTEMPTS, STAC_URL, aoi_bbox_wgs84

COLLECTION = "esa-worldcover"
NAME = "worldcover_2021"
CLASSES = {10: "trees", 20: "shrubland", 30: "grassland", 40: "cropland", 50: "built-up",
           60: "bare / sparse", 70: "snow and ice", 80: "water", 90: "herbaceous wetland",
           95: "mangroves", 100: "moss and lichen"}


def _read(href: str) -> np.ndarray:
    """One tile warped onto the grid (nearest: these are class codes), 0 where the tile has no data."""
    last = None
    for attempt in range(1, READ_ATTEMPTS + 1):
        try:
            with rasterio.open(href) as src, WarpedVRT(src, crs=C.CRS, transform=Affine(*C.GRID_TRANSFORM),
                                                       width=C.GRID_WIDTH, height=C.GRID_HEIGHT,
                                                       resampling=Resampling.nearest, src_nodata=0, nodata=0) as vrt:
                return vrt.read(1)
        except rasterio.errors.RasterioIOError as ex:
            last = ex
            time.sleep(3 * attempt)
    raise last


def run(log=print) -> None:
    cat = pystac_client.Client.open(STAC_URL, modifier=pc.sign_inplace)
    items = [it for it in cat.search(collections=[COLLECTION], bbox=aoi_bbox_wgs84()).items()
             if str(it.properties.get("start_datetime", "")).startswith("2021")]
    if not items:
        raise RuntimeError("no WorldCover 2021 tile found for the study area")
    out = np.zeros((C.GRID_HEIGHT, C.GRID_WIDTH), "uint8")
    with rasterio.Env(**GDAL_ENV):
        for it in items:
            log(f"reading {it.id}")
            tile = _read(it.assets["map"].href)
            out = np.where(out == 0, tile, out)
    out[out == 0] = C.CLASS_NODATA

    path = C.raster_path(NAME)
    tmp = path.with_suffix(".tmp.tif")
    with rasterio.open(tmp, "w", **C.raster_profile(NAME)) as dst:
        dst.write(out, 1)
    problems = C.check_raster(NAME, tmp)
    if problems:
        raise RuntimeError(f"contract check failed: {problems}")
    tmp.replace(path)  # only a complete, valid file gets the final name
    log(f"[{NAME}] contract check: OK")
    codes, counts = np.unique(out, return_counts=True)
    for code, n in sorted(zip(codes.tolist(), counts.tolist()), key=lambda x: -x[1]):
        log(f"  {code:3d} {CLASSES.get(code, 'no data'):20s} {100 * n / out.size:6.2f}%")
