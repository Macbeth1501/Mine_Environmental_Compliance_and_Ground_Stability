"""Run one analysis live on one mine: a map image and the numbers behind it (SPDD 0.12a). Owner: Rochan.

    from src.analyse import analyse
    res = analyse("ghugus_oc", "tree_change")
    st.image(res["image"]); res["numbers"]; res["note"]

The pixels are computed on the spot from the composites on disk, with the same Module 1 and Module 2 functions
that made the saved rasters. Nothing is written and no score changes. Works offline.

From a terminal:  python -m src.analyse ghugus_oc tree_change out.png
"""
import config.env_guards  # noqa: F401

import io
import sys
import time
from functools import lru_cache

import geopandas as gpd
import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from rasterio.features import rasterize
from rasterio.windows import Window
from scipy.ndimage import binary_dilation, label

from src.common import contracts as C
from src.modules import spectral as sp
from src.modules.m1_dust_greenbelt import WORLDCOVER_TREES, compute_m1, load_thresholds
from src.modules.m2_water import compute_m2

ANALYSES = {
    "vegetation": "Healthy tree cover, 2026",
    "tree_change": "Tree change, 2024 to 2026",
    "coal_dust": "Coal and coal dust, 2026",
    "water": "Water, 2024 to 2026",
}
MINES = {
    "durgapur_oc": "Durgapur",
    "bhatadi_oc": "Bhatadi",
    "hindustan_lalpeth_oc": "Hindustan Lalpeth (outline unconfirmed)",
    "padmapur_oc": "Padmapur (outline unconfirmed)",
    "ghugus_oc": "Ghugus",
}

MARGIN_M = 700          # the area analysed: a square around the mine outline plus this margin
DUST_FCD_MIN = 0.5      # the level the dust detector was checked at (pictures 18 and 19)
DUST_MIN_PATCH_PX = 25  # dust patches smaller than this (0.25 ha) are dropped: single dark pixels were mostly soil, shadow or noise
FAR_M = 5000            # "far from any mine", for the comparison figure
HA = C.PIXEL_SIZE_M ** 2 / 10_000

GREEN, RED, BLUE = (0, 140, 38), (224, 20, 20), (13, 89, 242)
PINK, CYAN, ORANGE = (230, 0, 190), (0, 183, 255), (255, 140, 0)


def dust_mask(fcd: np.ndarray, min_patch_px: int = DUST_MIN_PATCH_PX) -> np.ndarray:
    """Pixels that look like coal dust: FCD above DUST_FCD_MIN, in patches (touching sides or corners) of at least min_patch_px."""
    dust = (fcd != C.FLOAT_NODATA) & (fcd > DUST_FCD_MIN)
    if min_patch_px <= 1:
        return dust
    patch_id, _ = label(dust, structure=np.ones((3, 3), bool))
    size = np.bincount(patch_id.ravel())
    size[0] = 0
    return size[patch_id] >= min_patch_px


@lru_cache(maxsize=1)
def _mines():
    return gpd.read_file(C.VECTOR_GPKG, layer="zone_a_mines").to_crs(C.CRS).set_index("mine_id").geometry


def _window(geom) -> Window:
    x0, y0, x1, y1 = geom.bounds
    half = max(x1 - x0, y1 - y0) / 2 + MARGIN_M
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    left, bottom, right, top = (round(v / 10) * 10 for v in (cx - half, cy - half, cx + half, cy + half))
    gl, gb, gr, gt = C.GRID_BOUNDS
    left, bottom, right, top = max(left, gl), max(bottom, gb), min(right, gr), min(top, gt)
    px = C.PIXEL_SIZE_M
    return Window(round((left - gl) / px), round((gt - top) / px), round((right - left) / px), round((top - bottom) / px))


def _read(name: str, win: Window, bands=None) -> np.ndarray:
    path = C.raster_path(name)
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. The Analyse function needs the composites and WorldCover in data/raw_stac/.")
    with rasterio.open(path) as src:
        return src.read(bands, window=win) if bands else src.read(window=win)


def _trees(win: Window) -> np.ndarray:
    return _read("worldcover_2021", win, 1) == WORLDCOVER_TREES


def _greenbelt(epoch: str, win: Window, thr: dict) -> np.ndarray:
    return compute_m1(_read(f"s2_{epoch}_10b", win), thr, trees=_trees(win))[1]


@lru_cache(maxsize=1)
def _far_tree_loss_pct():
    """Share of 2024-green trees not green in 2026, more than FAR_M from every mine. None if the saved maps are absent."""
    old_path, new_path = C.raster_path("m1_greenbelt_baseline"), C.raster_path("m1_greenbelt")
    if not (old_path.exists() and new_path.exists()):
        return None
    with rasterio.open(old_path) as a, rasterio.open(new_path) as b:
        old, new = a.read(1), b.read(1)
        near = rasterize(_mines().buffer(FAR_M), out_shape=old.shape, transform=a.transform, dtype="uint8").astype(bool)
    was_green = ~near & (old == 1) & (new != C.CLASS_NODATA)
    return 100 * float((was_green & (new == 0)).sum() / was_green.sum()) if was_green.any() else None


def _vegetation(win, thr):
    green = _greenbelt("live", win, thr) == 1
    trees = _trees(win)
    n_trees = int(trees.sum())
    numbers = {
        "Healthy tree cover": f"{green.sum() * HA:,.0f} ha",
        "All mapped tree cover": f"{n_trees * HA:,.0f} ha",
        "Share of trees that are healthy": f"{100 * green.sum() / n_trees:.0f}%" if n_trees else "no trees here",
    }
    layers = [(GREEN, "healthy tree cover", green), (ORANGE, "trees below the greenness threshold", trees & ~green)]
    note = "Trees are taken from the 2021 ESA land-use map. Healthy = NDVI >= 0.45 and NDRE >= 0.30. Accuracy not yet measured."
    return layers, numbers, note


def _tree_change(win, thr):
    old, new = _greenbelt("baseline", win, thr), _greenbelt("live", win, thr)
    valid = (old != C.CLASS_NODATA) & (new != C.CLASS_NODATA)
    kept, lost, gained = valid & (old == 1) & (new == 1), valid & (old == 1) & (new == 0), valid & (old == 0) & (new == 1)
    was_green = int(kept.sum() + lost.sum())
    numbers = {
        "Stayed green": f"{kept.sum() * HA:,.0f} ha",
        "No longer green": f"{lost.sum() * HA:,.0f} ha",
        "Newly green": f"{gained.sum() * HA:,.0f} ha",
        "Share of green trees lost": f"{100 * lost.sum() / was_green:.0f}%" if was_green else "no green trees in 2024",
    }
    far = _far_tree_loss_pct()
    if far is not None:
        numbers["Same figure far from any mine"] = f"{far:.0f}%"
    layers = [(GREEN, "green in both years", kept), (RED, "green in 2024, not in 2026", lost), (BLUE, "green in 2026, not in 2024", gained)]
    note = "'No longer green' can mean felling, dryness or leaf fall. Compare with the figure far from any mine. Cause not established."
    return layers, numbers, note


def _coal_dust(win, thr):
    # Dust is masked near water in either year, so read a margin around the square for the water buffer.
    pad = round(thr["water_buffer_m"] / C.PIXEL_SIZE_M)
    c0, r0 = max(win.col_off - pad, 0), max(win.row_off - pad, 0)
    big = Window(c0, r0, min(win.col_off + win.width + pad, C.GRID_WIDTH) - c0, min(win.row_off + win.height + pad, C.GRID_HEIGHT) - r0)
    live, base = _read("s2_live_10b", big), _read("s2_baseline_10b", big)
    water = sp.water_mask(sp.to_nan(live), thr["water_mndwi_min"]) | sp.water_mask(sp.to_nan(base), thr["water_mndwi_min"])
    edge = binary_dilation(water, structure=np.ones((3, 3), bool), iterations=pad) if pad else water
    fcd = compute_m1(live, thr, water_edge=edge)[0]
    dust = dust_mask(fcd)  # on the padded area, so a patch cut by the square's edge is not mistaken for a small one
    r, c = win.row_off - r0, win.col_off - c0
    fcd = fcd[r:r + win.height, c:c + win.width]
    dust = dust[r:r + win.height, c:c + win.width]
    bare = fcd != C.FLOAT_NODATA
    numbers = {
        "Coal or coal dust": f"{dust.sum() * HA:,.0f} ha",
        "Bare ground checked": f"{bare.sum() * HA:,.0f} ha",
        "Share of bare ground flagged": f"{100 * dust.sum() / bare.sum():.1f}%" if bare.any() else "no bare ground here",
    }
    note = ("Dark bare ground that looks like coal: stockpiles, coal yards, pit floors and dust. Patches under 0.25 ha are left out. "
            "Dark soil or shadow can be flagged too. 2026 only: the two years' images differ in brightness, so dust is not compared between years.")
    return [(PINK, "looks like coal or coal dust", dust)], numbers, note


def _water(win, thr):
    old = compute_m2(_read("s2_baseline_10b", win), thr)[0]
    new = compute_m2(_read("s2_live_10b", win), thr)[0]
    valid = (old != C.CLASS_NODATA) & (new != C.CLASS_NODATA)
    both, gained, gone = valid & (old == 1) & (new == 1), valid & (old == 0) & (new == 1), valid & (old == 1) & (new == 0)
    a, b = (both.sum() + gone.sum()) * HA, (both.sum() + gained.sum()) * HA
    numbers = {"Water in 2024": f"{a:,.0f} ha", "Water in 2026": f"{b:,.0f} ha", "Change": f"{b - a:+,.0f} ha"}
    layers = [(CYAN, "water in both years", both), (RED, "water in 2026 only", gained), (ORANGE, "water in 2024 only", gone)]
    note = "Surface water seen in Nov-Dec of each year, including pit water, ponds and rivers. This shows where water is. It says nothing about pH."
    return layers, numbers, note


_RUNNERS = {"vegetation": _vegetation, "tree_change": _tree_change, "coal_dust": _coal_dust, "water": _water}


def _render(win: Window, geom, layers, title: str) -> bytes:
    rgb = _read("s2_live_10b", win, [3, 2, 1])
    photo = np.clip(np.moveaxis(rgb, 0, -1) / 0.22, 0, 1) ** 0.8
    img = np.repeat(photo.mean(-1, keepdims=True), 3, -1) * 0.55 + 0.4
    for colour, _, mask in layers:
        img[mask] = 0.2 * img[mask] + 0.8 * np.array(colour) / 255
    scale = 900 / max(win.width, win.height)
    size = (round(win.width * scale), round(win.height * scale))
    pic = Image.fromarray((img * 255).astype("uint8")).resize(size, Image.NEAREST)
    draw = ImageDraw.Draw(pic)
    left, top = C.GRID_BOUNDS[0] + win.col_off * C.PIXEL_SIZE_M, C.GRID_BOUNDS[3] - win.row_off * C.PIXEL_SIZE_M
    k = scale / C.PIXEL_SIZE_M
    for poly in getattr(geom, "geoms", [geom]):
        draw.line([((x - left) * k, (top - y) * k) for x, y in poly.exterior.coords], fill=CYAN, width=2)

    head, line = 40, 28
    out = Image.new("RGB", (size[0], head + size[1] + 12 + line * (len(layers) + 1)), "white")
    out.paste(pic, (0, head))
    d = ImageDraw.Draw(out)
    d.text((10, 9), title, fill=(20, 20, 20), font=ImageFont.load_default(size=19))
    font = ImageFont.load_default(size=16)
    y = head + size[1] + 12
    for colour, label, _ in layers:
        d.rectangle((12, y + 2, 30, y + 18), fill=colour)
        d.text((40, y + 1), label, fill=(40, 40, 40), font=font)
        y += line
    d.line((12, y + 10, 30, y + 10), fill=CYAN, width=3)
    d.text((40, y + 1), "mine outline", fill=(40, 40, 40), font=font)
    buf = io.BytesIO()
    out.save(buf, "PNG")
    return buf.getvalue()


def analyse(mine_id: str, kind: str) -> dict:
    """Run one analysis on one mine.

    mine_id: a key of MINES. kind: a key of ANALYSES.
    Returns {"title": str, "image": PNG bytes, "numbers": {label: value as text}, "note": str, "seconds": float}.
    """
    if mine_id not in MINES:
        raise ValueError(f"unknown mine_id {mine_id!r}; use one of {list(MINES)}")
    if kind not in _RUNNERS:
        raise ValueError(f"unknown analysis {kind!r}; use one of {list(_RUNNERS)}")
    start = time.perf_counter()
    geom = _mines()[mine_id]
    win = _window(geom)
    layers, numbers, note = _RUNNERS[kind](win, load_thresholds())
    title = f"{MINES[mine_id]}: {ANALYSES[kind]}"
    note += " Figures are for the whole square shown, so they differ from the scorecard, which uses a 500 m ring around the mine."
    image = _render(win, geom, layers, title)
    return {"title": title, "image": image, "numbers": numbers, "note": note, "seconds": round(time.perf_counter() - start, 2)}


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: python -m src.analyse <mine_id> <vegetation|tree_change|coal_dust|water> <out.png>")
    res = analyse(sys.argv[1], sys.argv[2])
    open(sys.argv[3], "wb").write(res["image"])
    print(res["title"], f"({res['seconds']} s)")
    for label, value in res["numbers"].items():
        print(f"  {label}: {value}")
    print(" ", res["note"])
