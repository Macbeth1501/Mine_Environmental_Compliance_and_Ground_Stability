"""Process-wide guards. Import before torch, rasterio, pyproj or geopandas."""
from PIL import _imaging  # noqa: F401  # must load before torch on this Windows env
import gc
import os
import sys
from pathlib import Path

os.environ["GDAL_CACHEMAX"] = "512"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:128,garbage_collection_threshold:0.7"

# Use the conda environment's own PROJ database. Other installs (e.g. PostgreSQL/PostGIS)
# can leave PROJ_LIB pointing to an incompatible one.
_PROJ_DIR = Path(sys.prefix) / "Library" / "share" / "proj"
if (_PROJ_DIR / "proj.db").exists():
    os.environ["PROJ_DATA"] = os.environ["PROJ_LIB"] = str(_PROJ_DIR)

NUM_WORKERS = 0


def flush_gpu():
    """Release cached GPU memory.

    Delete your own references first (``del model``): memory held by a live
    object cannot be freed.
    """
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass
