"""Sentinel-2 L2A median composites on the common grid (SPDD Phase 2, step 2.2). Owner: Rochan.

For each pixel: take every scene that saw it clear, subtract the processing-baseline offset,
scale to 0-1 reflectance and keep the per-band median.

Outputs (via src/common/contracts.py):
  data/raw_stac/s2_live_10b.tif, s2_baseline_10b.tif  10 bands, float32, nodata -9999
  data/outputs/rasters/quality_clear.tif               1 = enough clear observations in the live composite
  data/outputs/rasters/n_clear_live.tif                number of clear observations (extra, not in the contract)

Run the full job with:  python -m scripts.run_ingest
"""
import config.env_guards  # noqa: F401  (must come before rasterio/torch)

import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import planetary_computer as pc
import pystac_client
import rasterio
import yaml
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
from rasterio.vrt import WarpedVRT
from rasterio.windows import Window

from src.common import contracts as C

BLOCK_DIR = C.RAW_DIR / "_blocks"
STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
COLLECTION = "sentinel-2-l2a"
SCENES_AT_ONCE = 4
BLOCK = 1024  # pixels; one block of ~20 scenes x 10 bands x float32 is about 0.8 GB
THRESHOLDS = C.PROJECT_ROOT / "config" / "thresholds.yaml"
GDAL_ENV = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
            "GDAL_HTTP_MAX_RETRY": "4", "GDAL_HTTP_RETRY_DELAY": "2",
            "GDAL_HTTP_TIMEOUT": "60", "GDAL_HTTP_CONNECTTIMEOUT": "20"}  # a stalled read must fail, not hang
READ_TIMEOUT_S = 300
READ_ATTEMPTS = 4
MAX_SKIPPED_FRACTION = 0.25  # more skipped scenes than this in one block fails the block


def load_settings() -> dict:
    return yaml.safe_load(open(THRESHOLDS, encoding="utf-8"))["epochs"]


def aoi_bbox_wgs84() -> list[float]:
    t = Transformer.from_crs(C.CRS, "EPSG:4326", always_xy=True)
    x0, y0, x1, y1 = C.GRID_BOUNDS
    lons, lats = zip(*[t.transform(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))])
    return [min(lons), min(lats), max(lons), max(lats)]


def search_items(epoch: str, settings: dict | None = None) -> list:
    """Scenes under the cloud limit for 'live' or 'baseline' covering the whole grid."""
    st = settings or load_settings()
    cat = pystac_client.Client.open(STAC_URL, modifier=pc.sign_inplace)
    res = cat.search(collections=[COLLECTION], bbox=aoi_bbox_wgs84(), datetime=st[epoch],
                     query={"eo:cloud_cover": {"lt": st["max_cloud_cover"]}})
    return list(res.items())


def dn_offset(item) -> float:
    """Baseline 04.00 and later add 1000 to every DN; remove it before scaling."""
    return 1000.0 if float(item.properties.get("s2:processing_baseline", "04.00")) >= 4.0 else 0.0


def _overlaps(item, bounds) -> bool:
    """True if the scene's tile footprint (UTM 44N, from the B04 asset) touches the block.

    Reading a window that lies outside a scene stalls on the remote server, so scenes that do not
    touch the block must be skipped.
    """
    asset = item.assets.get("B04")
    bb = asset.extra_fields.get("proj:bbox") if asset else None
    if bb and item.properties.get("proj:code") == C.CRS:
        return not (bb[2] <= bounds[0] or bb[0] >= bounds[2] or bb[3] <= bounds[1] or bb[1] >= bounds[3])
    raise ValueError(f"cannot read footprint of {item.id}: missing proj:bbox or not {C.CRS}")


def _read(href: str, transform, width: int, height: int, resampling) -> np.ndarray:
    """One band window, with retries: the server sometimes cuts a download short."""
    last = None
    for attempt in range(1, READ_ATTEMPTS + 1):
        try:
            with rasterio.open(href) as src, WarpedVRT(src, crs=C.CRS, transform=transform, width=width, height=height,
                                                       resampling=resampling, src_nodata=0, nodata=0) as vrt:
                return vrt.read(1)
        except rasterio.errors.RasterioIOError as ex:
            last = ex
            time.sleep(3 * attempt)
    raise last


def read_scene(item, transform, width: int, height: int, bad_scl) -> np.ndarray:
    """(10, h, w) float32 reflectance of one scene, NaN where the pixel is not clear."""
    jobs = {"SCL": Resampling.nearest, **{b: Resampling.bilinear for b in C.S2_BANDS}}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {k: pool.submit(_read, item.assets[k].href, transform, width, height, r) for k, r in jobs.items()}
        data = {k: f.result(timeout=READ_TIMEOUT_S) for k, f in futures.items()}
    clear = ~np.isin(data["SCL"], bad_scl)
    dn = np.stack([data[b] for b in C.S2_BANDS]).astype("float32")
    clear &= (dn > 0).all(axis=0)  # DN 0 is no data
    refl = np.clip((dn - dn_offset(item)) / 10000.0, 0.0, 1.0)
    refl[:, ~clear] = np.nan
    return refl


def composite_block(items: list, bounds: tuple, bad_scl, width: int | None = None, height: int | None = None):
    """Median composite of one block. Returns (median (10,h,w) float32 with -9999 nodata, n_clear (h,w) uint8)."""
    width = width or int(round((bounds[2] - bounds[0]) / C.PIXEL_SIZE_M))
    height = height or int(round((bounds[3] - bounds[1]) / C.PIXEL_SIZE_M))
    transform = from_bounds(*bounds, width, height)
    use = [pc.sign(it) for it in items if _overlaps(it, bounds)]
    out = np.full((len(C.S2_BANDS), height, width), C.FLOAT_NODATA, "float32")
    n_clear = np.zeros((height, width), "uint8")
    if not use:
        return out, n_clear
    with rasterio.Env(**GDAL_ENV):
        def safe(it):
            try:
                return read_scene(it, transform, width, height, bad_scl)
            except Exception as ex:  # noqa: BLE001  one unreadable scene must not lose the whole block
                print(f"   skipped scene {it.id[:45]} in this block: {ex!r}"[:200], flush=True)
                return None

        with ThreadPoolExecutor(max_workers=SCENES_AT_ONCE) as pool:  # reads are network-bound
            scenes = list(pool.map(safe, use))
        ok = [x for x in scenes if x is not None]
        if len(scenes) - len(ok) > MAX_SKIPPED_FRACTION * len(scenes):
            raise RuntimeError(f"{len(scenes) - len(ok)} of {len(scenes)} scenes unreadable in this block")
        stack = np.stack(ok)  # (n,10,h,w)
    n = (~np.isnan(stack[:, 0])).sum(axis=0)
    n_clear = np.minimum(n, 255).astype("uint8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN slices are expected and become nodata
        for b in range(stack.shape[1]):
            med = np.nanmedian(stack[:, b], axis=0)
            out[b] = np.where(n > 0, med, C.FLOAT_NODATA)
    return out, n_clear


def _blocks():
    """(row, col, w, h, bounds) for every block of the grid."""
    for row in range(0, C.GRID_HEIGHT, BLOCK):
        for col in range(0, C.GRID_WIDTH, BLOCK):
            w, h = min(BLOCK, C.GRID_WIDTH - col), min(BLOCK, C.GRID_HEIGHT - row)
            x0 = C.GRID_BOUNDS[0] + col * C.PIXEL_SIZE_M
            y1 = C.GRID_BOUNDS[3] - row * C.PIXEL_SIZE_M
            yield row, col, w, h, (x0, y1 - h * C.PIXEL_SIZE_M, x0 + w * C.PIXEL_SIZE_M, y1)


def run_full(epochs=("live", "baseline"), log=print) -> None:
    """Build the full-grid composites and write the contract rasters.

    Each finished block is saved to data/raw_stac/_blocks/<epoch>/ first, so a crash loses nothing and a
    restart skips finished blocks. The final GeoTIFF is only written once every block exists.
    """
    st = load_settings()
    bad = tuple(st["bad_scl_classes"])
    min_obs = int(st["min_clear_obs"])
    for epoch in epochs:
        items = search_items(epoch, st)
        log(f"[{epoch}] {len(items)} scenes")
        cache = BLOCK_DIR / epoch
        cache.mkdir(parents=True, exist_ok=True)
        blocks = list(_blocks())
        for i, (row, col, w, h, bounds) in enumerate(blocks, 1):
            f = cache / f"r{row:05d}_c{col:05d}.npz"
            if f.exists():
                log(f"[{epoch}] block {i}/{len(blocks)} already done")
                continue
            t0 = time.time()
            for attempt in (1, 2):
                try:
                    data, n_clear = composite_block(items, bounds, bad, w, h)
                    break
                except Exception as ex:  # noqa: BLE001
                    log(f"[{epoch}] block at col {col}, row {row} failed (attempt {attempt}): {ex!r}"[:240])
                    if attempt == 2:
                        raise
            np.savez(f.with_suffix(".tmp.npz"), data=data, n_clear=n_clear)
            f.with_suffix(".tmp.npz").replace(f)  # only a complete file gets the final name
            log(f"[{epoch}] block {i}/{len(blocks)} done in {time.time() - t0:.0f}s")

        log(f"[{epoch}] assembling the GeoTIFF")
        path = C.raster_path(f"s2_{epoch}_10b")
        path.parent.mkdir(parents=True, exist_ok=True)
        extra = {}
        if epoch == "live":
            C.RASTER_DIR.mkdir(parents=True, exist_ok=True)
            extra["quality"] = rasterio.open(C.raster_path("quality_clear"), "w", **C.raster_profile("quality_clear"))
            extra["nclear"] = rasterio.open(C.RASTER_DIR / "n_clear_live.tif", "w", **C.raster_profile("quality_clear"))
        try:
            with rasterio.open(path, "w", **C.raster_profile(f"s2_{epoch}_10b")) as dst:
                for row, col, w, h, _ in blocks:
                    with np.load(cache / f"r{row:05d}_c{col:05d}.npz") as z:  # close it: Windows cannot delete an open file
                        data, n_clear = z["data"], z["n_clear"]
                    win = Window(col, row, w, h)
                    dst.write(data, window=win)
                    if extra:
                        extra["nclear"].write(n_clear, 1, window=win)
                        extra["quality"].write((n_clear >= min_obs).astype("uint8"), 1, window=win)
        finally:
            for f in extra.values():
                f.close()
        names = [f"s2_{epoch}_10b"] + (["quality_clear"] if epoch == "live" else [])
        ok = True
        for n in names:
            problems = C.check_raster(n)
            log(f"[{n}] contract check: {'OK' if not problems else problems}")
            ok &= not problems
        if ok:
            for f in cache.glob("*.npz"):
                f.unlink()
            cache.rmdir()
