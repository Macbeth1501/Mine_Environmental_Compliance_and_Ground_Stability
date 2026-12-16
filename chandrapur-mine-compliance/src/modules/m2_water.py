"""Module 2: water mask and water-colour indicators for acid mine drainage triage (SPDD 3.2). Owner: Rochan.

Outputs (contract rasters, `_baseline` suffix for the baseline epoch):
  m2_water    uint8    1 = water, 0 = not water, 255 = no data
  m2_ndti     float32  relative turbidity, (B04 - B03) / (B04 + B03); water pixels only
  m2_fi_rb    float32  iron ratio, B04 / B02; water pixels only
  m2_hue_deg  float32  water hue angle in degrees, about 230 = blue, about 40 = brown; water pixels only

These are relative colour indicators. They do not measure pH, iron concentration or sediment load.
Upstream/downstream differences are computed in fusion, not here.
"""
import config.env_guards  # noqa: F401

import numpy as np
import rasterio
from rasterio.windows import Window

from src.common import contracts as C
from src.modules import spectral as sp
from src.modules.m1_dust_greenbelt import STRIP, load_thresholds

MIN_REFLECTANCE = 0.005  # below this a denominator is mostly noise, so the pixel gets no value


def ndti(r: np.ndarray) -> np.ndarray:
    red, green = sp.band(r, "B04"), sp.band(r, "B03")
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (red - green) / (red + green)
        return np.where(red + green > MIN_REFLECTANCE, v, np.nan).astype("float32")


def fi_rb(r: np.ndarray) -> np.ndarray:
    red, blue = sp.band(r, "B04"), sp.band(r, "B02")
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(blue > MIN_REFLECTANCE, red / blue, np.nan).astype("float32")


def hue_deg(r: np.ndarray) -> np.ndarray:
    """CIE hue angle after glint subtraction (van der Woerd & Wernand 2018 coefficients).

    R400 is taken as B02 and R710 as B05 (705 nm). No sensor polynomial correction is applied, so angles
    are for comparing water bodies with each other and are not Forel-Ule values.
    """
    with np.errstate(invalid="ignore"):
        glint = np.minimum(sp.band(r, "B08"), sp.band(r, "B11"))
        b2, b3, b4, b5 = (np.clip(sp.band(r, b) - glint, 0.0, None) for b in ("B02", "B03", "B04", "B05"))
    x_ = 8.356 * b2 + 12.040 * b2 + 53.696 * b3 + 32.087 * b4 + 0.487 * b5
    y_ = 0.993 * b2 + 23.122 * b2 + 65.702 * b3 + 16.830 * b4 + 0.177 * b5
    z_ = 43.487 * b2 + 61.055 * b2 + 1.778 * b3 + 0.015 * b4
    total = x_ + y_ + z_
    with np.errstate(divide="ignore", invalid="ignore"):
        angle = np.degrees(np.arctan2(y_ / total - 1 / 3, x_ / total - 1 / 3)) % 360.0
        usable = (b2 + b3 + b4) > MIN_REFLECTANCE
    return np.where(usable, angle, np.nan).astype("float32")


def compute_m2(refl: np.ndarray, thr: dict):
    """Module 2 rasters for one (10, h, w) block. Returns (water, ndti, fi_rb, hue_deg)."""
    r = sp.to_nan(refl)
    valid = ~np.isnan(r[0])
    water = valid & sp.water_mask(r, thr["water_mndwi_min"])
    mask = np.where(valid, water, C.CLASS_NODATA).astype("uint8")
    values = []
    for f in (ndti, fi_rb, hue_deg):
        v = f(r)
        values.append(np.where(water & np.isfinite(v), v, C.FLOAT_NODATA).astype("float32"))
    return (mask, *values)


def run_m2(epochs=("live", "baseline"), log=print) -> None:
    """Run Module 2 over the full grid for each epoch and write the contract rasters."""
    thr = load_thresholds()
    for epoch in epochs:
        suffix = "" if epoch == "live" else "_baseline"
        names = [f"{n}{suffix}" for n in ("m2_water", "m2_ndti", "m2_fi_rb", "m2_hue_deg")]
        C.RASTER_DIR.mkdir(parents=True, exist_ok=True)
        outs = [rasterio.open(C.raster_path(n), "w", **C.raster_profile(n)) for n in names]
        try:
            with rasterio.open(C.raster_path(f"s2_{epoch}_10b")) as src:
                for row in range(0, C.GRID_HEIGHT, STRIP):
                    h = min(STRIP, C.GRID_HEIGHT - row)
                    win = Window(0, row, C.GRID_WIDTH, h)
                    for dst, arr in zip(outs, compute_m2(src.read(window=win), thr)):
                        dst.write(arr, 1, window=win)
                    log(f"[{epoch}] rows {row}-{row + h}")
        finally:
            for f in outs:
                f.close()
        for n in names:
            problems = C.check_raster(n)
            log(f"[{n}] contract check: {'OK' if not problems else problems}")
