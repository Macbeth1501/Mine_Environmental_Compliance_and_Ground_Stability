from PIL import _imaging  # noqa: F401  # must load before torch on this Windows env
import gc
import os

os.environ["GDAL_CACHEMAX"] = "512"
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:128,garbage_collection_threshold:0.7"

NUM_WORKERS = 0


def flush_gpu(model=None):
    if model is not None:
        del model
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass