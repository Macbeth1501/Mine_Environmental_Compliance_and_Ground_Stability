"""Offline loader and input preparation for Prithvi-EO-2.0-300M-TL-Sen1Floods11 (water mask)."""
import config.env_guards  # noqa: F401  # before torch

import numpy as np
import torch
import yaml
from terratorch.models import EncoderDecoderFactory

from src.common import contracts

MODEL_DIR = contracts.PROJECT_ROOT / "data" / "models" / "prithvi_flood"
CHECKPOINT = MODEL_DIR / "Prithvi-EO-V2-300M-TL-Sen1Floods11.pt"
CONFIG = MODEL_DIR / "config.yaml"

# Model input order: blue, green, red, narrow NIR, SWIR1, SWIR2
BANDS = ("B02", "B03", "B04", "B8A", "B11", "B12")
# Statistics the checkpoint was fine-tuned with (terratorch Sen1Floods11), reflectance 0-1
MEAN = (0.1413, 0.1380, 0.1235, 0.3090, 0.2045, 0.1191)
STD = (0.0741, 0.0737, 0.0869, 0.1180, 0.0977, 0.0766)


def load_prithvi(device: str = "cuda") -> torch.nn.Module:
    """Build the model from the local config and checkpoint; nothing is downloaded."""
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    args = dict(cfg["model"]["init_args"]["model_args"])
    args["backbone_pretrained"] = False  # weights come from the checkpoint below
    model = EncoderDecoderFactory().build_model("segmentation", **args)

    state = torch.load(CHECKPOINT, map_location="cpu", weights_only=False)
    state = state.get("state_dict", state)
    state = {k.removeprefix("model."): v for k, v in state.items() if k.startswith("model.")}
    model.load_state_dict(state, strict=True)  # raises on any missing or unexpected weight
    return model.to(device).eval()


def prepare_input(composite: np.ndarray) -> torch.Tensor:
    """Turn a (10, H, W) composite in contracts.S2_BANDS order into a (6, H, W) model input.

    Input is reflectance 0-1. Nodata pixels are set to 0 reflectance, as in training;
    callers must mask those pixels out of the prediction.
    """
    bands = composite[[contracts.S2_BANDS.index(b) for b in BANDS]].astype(np.float32)
    bands[bands == contracts.FLOAT_NODATA] = 0.0
    mean = np.array(MEAN, dtype=np.float32)[:, None, None]
    std = np.array(STD, dtype=np.float32)[:, None, None]
    return torch.from_numpy((bands - mean) / std)


def water_probability(model: torch.nn.Module, batch: torch.Tensor) -> torch.Tensor:
    """Water probability (N, H, W) for a prepared (N, 6, H, W) batch."""
    device = next(model.parameters()).device
    with torch.inference_mode(), torch.amp.autocast(device.type, dtype=torch.float16):
        logits = model(batch.to(device)).output
    return logits.float().softmax(dim=1)[:, 1].cpu()
