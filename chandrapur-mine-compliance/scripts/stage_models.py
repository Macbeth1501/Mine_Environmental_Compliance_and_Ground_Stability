from PIL import _imaging  # must load before torch on this Windows env
import config.env_guards as env_guards
import argparse
from pathlib import Path
from huggingface_hub import hf_hub_download, snapshot_download
import satlaspretrain_models
import torch


def stage_satlas():
    weights_manager = satlaspretrain_models.Weights()
    model = weights_manager.get_pretrained_model("Sentinel2_SwinT_SI_MS", fpn=True)
    param_m = sum(p.numel() for p in model.parameters()) / 1e6
    print(f"Satlas Sentinel2_SwinT_SI_MS (FPN) cached | Params: {param_m:.2f}M")
    del model
    env_guards.flush_gpu()


def stage_prithvi():
    target_dir = Path("data/models/prithvi_flood")
    target_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id="ibm-nasa-geospatial/Prithvi-EO-2.0-300M-TL-Sen1Floods11",
        local_dir=str(target_dir),
    )
    files = sorted(target_dir.rglob("*"))
    total_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024**2)
    print(f"Prithvi-EO-2.0-300M-TL-Sen1Floods11 staged in {target_dir} | Total: {total_mb:.1f} MB")
    for f in files:
        if f.is_file():
            print(f"  - {f.name} ({f.stat().st_size / (1024**2):.1f} MB)")


def stage_clay_encoder_only():
    target_dir = Path("data/models/clay_v15")
    target_dir.mkdir(parents=True, exist_ok=True)
    pruned_path = target_dir / "clay_v15_encoder_only.pt"
    if pruned_path.exists():
        print(f"Clay v1.5 pruned encoder already exists: {pruned_path}")
        return

    ckpt_path = hf_hub_download(
        repo_id="made-with-clay/Clay",
        filename="v1.5/clay-v1.5.ckpt",
        local_dir=str(target_dir),
    )
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    state_dict = ckpt.get("state_dict", ckpt)
    encoder_dict = {
        k: v for k, v in state_dict.items()
        if "encoder" in k and "teacher" not in k and "decoder" not in k
    }
    torch.save(encoder_dict, pruned_path)
    del ckpt, state_dict, encoder_dict
    Path(ckpt_path).unlink(missing_ok=True)
    env_guards.flush_gpu()
    size_mb = pruned_path.stat().st_size / (1024**2)
    print(f"Clay v1.5 encoder pruned and saved to {pruned_path} | Size: {size_mb:.1f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-clay", action="store_true")
    args = parser.parse_args()

    stage_satlas()
    stage_prithvi()
    if args.include_clay:
        stage_clay_encoder_only()