"""Interface contract between Member 1 (rasters) and Member 2 (vectors, scoring, UI).

The two sides exchange files only. Every shared name, path, grid value and nodata
value is defined here (SPDD section 0.5). This file is shared: change it only when
both members agree, and record the change in DEVIATIONS.md.
"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------- Common raster grid
CRS = "EPSG:32644"
PIXEL_SIZE_M = 10
GRID_BOUNDS = (295440, 2164680, 332740, 2223760)  # min x, min y, max x, max y
GRID_WIDTH = 3730
GRID_HEIGHT = 5908
# Affine coefficients (a, b, c, d, e, f), north-up, origin at the top-left corner
GRID_TRANSFORM = (PIXEL_SIZE_M, 0, GRID_BOUNDS[0], 0, -PIXEL_SIZE_M, GRID_BOUNDS[3])

FLOAT_NODATA = -9999.0  # float32 rasters
CLASS_NODATA = 255      # uint8 rasters

# ---------------------------------------------------------------- Folders and files
RAW_DIR = PROJECT_ROOT / "data" / "raw_stac"
RASTER_DIR = PROJECT_ROOT / "data" / "outputs" / "rasters"
VECTOR_GPKG = PROJECT_ROOT / "data" / "vectors" / "chandrapur_zones.gpkg"
MANIFEST_PATH = RASTER_DIR / "run_manifest.json"
MANIFEST_KEYS = ("epochs", "scene_ids", "modules")

EPOCHS = ("live", "baseline")

# Band order of the Sentinel-2 composites (reflectance 0-1)
S2_BANDS = ("B02", "B03", "B04", "B05", "B06", "B07", "B08", "B8A", "B11", "B12")

# name -> (folder, dtype, band count)
INPUT_RASTERS = {
    "s2_live_10b": (RAW_DIR, "float32", len(S2_BANDS)),
    "s2_baseline_10b": (RAW_DIR, "float32", len(S2_BANDS)),
    "worldcover_2021": (RAW_DIR, "uint8", 1),
    "glo30_dem": (RAW_DIR, "float32", 1),
}

# Produced by Member 1, read by Member 2. The baseline epoch adds a "_baseline" suffix.
OUTPUT_RASTERS = {
    "quality_clear": (RASTER_DIR, "uint8", 1),      # 1 = clear pixel
    "m1_fcd": (RASTER_DIR, "float32", 1),           # coal/dust fraction 0-1
    "m1_greenbelt": (RASTER_DIR, "uint8", 1),       # 1 = healthy canopy
    "m1_ndre_anomaly": (RASTER_DIR, "float32", 1),  # NDRE minus upwind control mean
    "m2_water": (RASTER_DIR, "uint8", 1),           # 1 = water
    "m2_fi_rb": (RASTER_DIR, "float32", 1),         # water pixels only
    "m2_ndti": (RASTER_DIR, "float32", 1),          # water pixels only
    "m2_hue_deg": (RASTER_DIR, "float32", 1),       # water pixels only
    "m2_bank_ochre": (RASTER_DIR, "uint8", 1),      # 1 = ferric bank crust candidate
}

# ---------------------------------------------------------------- Vector layers
# Produced by Member 2, read by Member 1. Value = columns that must be present.
_MINE_COLUMNS = ("mine_id", "name", "status", "lease_ha", "river", "source_tag")
VECTOR_LAYERS = {
    "zone_a_mines": _MINE_COLUMNS,
    "zone_b_air_500m": _MINE_COLUMNS,
    "zone_b_dust_2km": _MINE_COLUMNS,
    "zone_c_hydro_reaches": ("mine_id", "reach_type"),
    "upwind_forest_control": ("name",),
    "cstps_ash_bund": ("name",),
    "tatr_esz": ("source_tag",),
    "rivers_network": (),
    "inference_roi_mask": ("name",),
}

MINE_IDS = (
    "durgapur_oc",
    "bhatadi_oc",
    "hindustan_lalpeth_oc",
    "padmapur_oc",
    "ghugus_oc",
)
REACH_TYPES = ("upstream_control", "downstream_impact")
MIN_WATER_PIXELS = 30  # a reach with fewer water pixels reports "insufficient data"


# ---------------------------------------------------------------- Helpers
def _spec(name: str) -> tuple:
    if name in INPUT_RASTERS:
        return INPUT_RASTERS[name]
    base = name.removesuffix("_baseline")
    if base in OUTPUT_RASTERS:
        return OUTPUT_RASTERS[base]
    raise KeyError(f"unknown raster name: {name}")


def raster_path(name: str) -> Path:
    """Path of a contract raster, e.g. raster_path("m2_water")."""
    return _spec(name)[0] / f"{name}.tif"


def raster_profile(name: str) -> dict:
    """rasterio profile for writing a contract raster."""
    from rasterio.transform import Affine

    _, dtype, count = _spec(name)
    is_float = dtype == "float32"
    return {
        "driver": "GTiff",
        "dtype": dtype,
        "count": count,
        "width": GRID_WIDTH,
        "height": GRID_HEIGHT,
        "crs": CRS,
        "transform": Affine(*GRID_TRANSFORM),
        "nodata": FLOAT_NODATA if is_float else CLASS_NODATA,
        "tiled": True,
        "blockxsize": 256,
        "blockysize": 256,
        "compress": "zstd",
        "predictor": 3 if is_float else 2,
    }


def check_raster(name: str, path: Path | None = None) -> list[str]:
    """Return a list of contract violations for a raster; an empty list means it matches."""
    import rasterio

    want = raster_profile(name)
    with rasterio.open(path or raster_path(name)) as src:
        got = {
            "dtype": src.dtypes[0],
            "count": src.count,
            "width": src.width,
            "height": src.height,
            "crs": src.crs,
            "transform": src.transform,
            "nodata": src.nodata,
        }
    return [f"{key}: expected {want[key]}, got {value}" for key, value in got.items() if value != want[key]]
