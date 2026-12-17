"""Spectral index formulas on 10-band reflectance arrays (SPDD 3.1 and 3.2). Owner: Rochan.

`refl` is (10, h, w) float32 in the band order of contracts.S2_BANDS. Pixels without data are NaN
(use `to_nan` first). All functions return float32 arrays with NaN where inputs are NaN.
"""
import numpy as np

from src.common import contracts as C

_IDX = {b: i for i, b in enumerate(C.S2_BANDS)}


def band(refl: np.ndarray, name: str) -> np.ndarray:
    return refl[_IDX[name]]


def to_nan(refl: np.ndarray) -> np.ndarray:
    """Copy of a composite with the -9999 nodata replaced by NaN."""
    r = np.array(refl, dtype="float32", copy=True)
    r[:, r[0] == C.FLOAT_NODATA] = np.nan
    return r


def _nd(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        return ((a - b) / (a + b)).astype("float32")


def ndvi(r):
    return _nd(band(r, "B08"), band(r, "B04"))


def ndre(r):
    return _nd(band(r, "B8A"), band(r, "B05"))


def mndwi(r):
    return _nd(band(r, "B03"), band(r, "B11"))


def awei_sh(r):
    return (band(r, "B02") + 2.5 * band(r, "B03") - 1.5 * (band(r, "B08") + band(r, "B11")) - 0.25 * band(r, "B12")).astype("float32")


def vnir_albedo(r):
    return ((band(r, "B02") + band(r, "B03") + band(r, "B04") + band(r, "B08")) / 4.0).astype("float32")


def water_mask(r, mndwi_min: float) -> np.ndarray:
    """True where the pixel is water by the spectral rule (MNDWI above the limit and AWEI_sh above 0)."""
    with np.errstate(invalid="ignore"):
        return (mndwi(r) > mndwi_min) & (awei_sh(r) > 0.0)
