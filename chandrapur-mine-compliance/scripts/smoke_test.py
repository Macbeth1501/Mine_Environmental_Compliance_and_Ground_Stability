import planetary_computer
import pystac_client
import rasterio
from rasterio.windows import Window
import torch


def run_smoke_test():
    assert torch.cuda.is_available(), "CUDA is not available"
    device = torch.device("cuda")
    gpu_name = torch.cuda.get_device_name(0)
    vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"GPU: {gpu_name} | Total VRAM: {vram_gb:.2f} GB")

    x = torch.randn((2, 6, 256, 256), device=device, dtype=torch.float32)
    conv = torch.nn.Conv2d(6, 16, kernel_size=3, padding=1).to(device)
    with torch.inference_mode(), torch.amp.autocast("cuda", dtype=torch.float16):
        y = conv(x)
    print(f"FP16 Autocast OK | Output shape: {tuple(y.shape)} | Dtype: {y.dtype}")
    del x, conv, y
    torch.cuda.empty_cache()

    catalog = pystac_client.Client.open(
        "https://planetarycomputer.microsoft.com/api/stac/v1",
        modifier=planetary_computer.sign_inplace,
    )
    search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=[79.05, 19.57, 79.40, 20.10],
        max_items=1,
    )
    item = next(search.items())
    href = item.assets["B02"].href

    with rasterio.open(href) as src:
        chip = src.read(1, window=Window(0, 0, 64, 64))
        print(f"Remote COG OK | Item: {item.id} | CRS: {src.crs} | Chip: {chip.shape}")


if __name__ == "__main__":
    run_smoke_test()