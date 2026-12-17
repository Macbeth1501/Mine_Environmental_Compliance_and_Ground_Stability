"""Run Prithvi (IBM + NASA water model) on our 2026 composite at the five mines and compare it with m2_water. Owner: Rochan.

    python -m scripts.run_prithvi

Writes one comparison picture to docs/progress/ and prints the numbers. No raster or score is changed.
The percentages are agreement between two methods. Neither is ground truth, so they are not accuracy.
"""
from PIL import _imaging  # noqa: F401  # must load before torch on this Windows env

import config.env_guards as env_guards

import time

import numpy as np
import rasterio
import torch
from PIL import Image, ImageDraw, ImageFont
from rasterio.windows import Window

from src import analyse as A
from src.common import contracts as C
from src.engine import prithvi as P

TILE, STRIDE = 256, 192
OUT = C.PROJECT_ROOT.parent / "docs" / "progress" / "22_prithvi_vs_our_water.png"
BOTH, OURS, THEIRS = (0, 150, 255), (255, 140, 0), (230, 0, 190)


def _starts(length: int) -> list[int]:
    if length <= TILE:
        return [0]
    return sorted({*range(0, length - TILE, STRIDE), length - TILE})


def predict(model, composite: np.ndarray) -> np.ndarray:
    """Water probability for a (10, h, w) composite: overlapping tiles, averaged with more weight at tile centres."""
    h, w = composite.shape[1:]
    x = torch.nn.functional.pad(P.prepare_input(composite), (0, max(TILE - w, 0), 0, max(TILE - h, 0)))
    ramp = np.minimum(np.arange(1, TILE + 1), np.arange(TILE, 0, -1)).astype("float32")
    weight = np.outer(ramp, ramp)
    total, norm = np.zeros(x.shape[1:], "float32"), np.zeros(x.shape[1:], "float32")
    for r in _starts(x.shape[1]):
        for c in _starts(x.shape[2]):
            p = P.water_probability(model, x[None, :, r:r + TILE, c:c + TILE])[0].numpy()
            total[r:r + TILE, c:c + TILE] += p * weight
            norm[r:r + TILE, c:c + TILE] += weight
    return (total / norm)[:h, :w]


def _panel(photo: np.ndarray, layers, size: int) -> Image.Image:
    img = photo.copy()
    if layers:
        img = np.repeat(img.mean(-1, keepdims=True), 3, -1) * 0.55 + 0.4
        for colour, mask in layers:
            img[mask] = np.array(colour) / 255
    pic = Image.fromarray((img * 255).astype("uint8"))
    pic.thumbnail((size, size), Image.NEAREST)
    tile = Image.new("RGB", (size, size), "white")
    tile.paste(pic, ((size - pic.width) // 2, (size - pic.height) // 2))
    return tile


def main() -> None:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"loading Prithvi on {device}")
    model = P.load_prithvi(device)
    size, gap, head, label_h = 400, 16, 84, 28
    sheet = Image.new("RGB", (size * 2 + gap * 3, head + (size + label_h + gap) * len(A.MINES)), "white")
    d = ImageDraw.Draw(sheet)
    big, small = ImageFont.load_default(size=19), ImageFont.load_default(size=15)
    d.text((gap, 10), "Water found by our formula vs. by Prithvi (IBM + NASA), Nov-Dec 2026", fill=(20, 20, 20), font=big)
    x = gap
    for colour, text in ((BOTH, "both say water"), (OURS, "only our formula"), (THEIRS, "only Prithvi")):
        d.rectangle((x, 48, x + 18, 64), fill=colour)
        d.text((x + 26, 47), text, fill=(40, 40, 40), font=small)
        x += 46 + int(d.textlength(text, font=small))

    totals = np.zeros(3)
    y = head
    for mine_id, name in A.MINES.items():
        win: Window = A._window(A._mines()[mine_id])
        with rasterio.open(C.raster_path("s2_live_10b")) as src:
            comp = src.read(window=win)
        with rasterio.open(C.raster_path("m2_water")) as src:
            saved = src.read(1, window=win)
        valid = saved != C.CLASS_NODATA
        t0 = time.perf_counter()
        theirs = (predict(model, comp) > 0.5) & valid
        secs = time.perf_counter() - t0
        ours = saved == 1
        both, only_ours, only_theirs = ours & theirs, ours & ~theirs, theirs & ~ours
        n = np.array([both.sum(), only_ours.sum(), only_theirs.sum()])
        totals += n
        iou = 100 * n[0] / n.sum() if n.sum() else float("nan")
        found = 100 * n[0] / (n[0] + n[1]) if n[0] + n[1] else float("nan")
        print(f"{mine_id:21s} ours {ours.sum() * A.HA:6.0f} ha | Prithvi {theirs.sum() * A.HA:6.0f} ha | "
              f"Prithvi finds {found:5.1f}% of our water | overlap (IoU) {iou:5.1f}% | {secs:5.1f} s")
        photo = np.clip(np.moveaxis(comp[[2, 1, 0]], 0, -1) / 0.22, 0, 1) ** 0.8
        d.text((gap, y + 4), f"{name}: ours {ours.sum() * A.HA:.0f} ha, Prithvi {theirs.sum() * A.HA:.0f} ha, overlap {iou:.0f}%",
               fill=(20, 20, 20), font=small)
        sheet.paste(_panel(photo, None, size), (gap, y + label_h))
        sheet.paste(_panel(photo, [(BOTH, both), (OURS, only_ours), (THEIRS, only_theirs)], size), (size + gap * 2, y + label_h))
        y += size + label_h + gap

    b, o, t = totals
    print(f"{'all five':21s} ours {(b + o) * A.HA:6.0f} ha | Prithvi {(b + t) * A.HA:6.0f} ha | "
          f"Prithvi finds {100 * b / (b + o):5.1f}% of our water | {100 * b / (b + t):5.1f}% of Prithvi's water is also ours | overlap (IoU) {100 * b / totals.sum():5.1f}%")
    if device == "cuda":
        print(f"peak GPU memory {torch.cuda.max_memory_allocated() / 1024**3:.2f} GB")
    sheet.save(OUT)
    print(f"saved {OUT}")
    del model
    env_guards.flush_gpu()


if __name__ == "__main__":
    main()
