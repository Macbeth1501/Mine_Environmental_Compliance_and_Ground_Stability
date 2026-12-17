"""PDF inspection report: a cover page and one page per mine, with three places to visit. Owner: Rochan.

    from src.reporting.pdf_report import build_report
    build_report(path)

Everything is read from the files the pipeline already wrote (scorecard CSV, saved rasters, vector zones, pool file). Nothing is
computed from scratch except the three places to visit and a few hectare figures, and nothing is written except the PDF.

The three places per mine are screening hints, not findings:
  1. the largest patch that looks like coal or coal dust (the validated rule: FCD > 0.5, patches of 25 px or more)
  2. the water body with the most unusual colour (highest iron index)
  3. the largest patch of trees that were green in 2024 and are not in 2026
"""
import config.env_guards  # noqa: F401

import datetime
import io
import json

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.windows import Window
from scipy.ndimage import label, mean as nd_mean

from src import analyse as A
from src.common import contracts as C
from src.reporting import score_explain as E

MIN_WATER_PX = C.MIN_WATER_PIXELS  # smaller water clusters (under 0.3 ha) are ignored when looking for the most unusual colour: mostly river-edge pixels
EIGHT = np.ones((3, 3), bool)
WATER_BLUE, DUST_PINK, LOSS_ORANGE = (13, 89, 242), (230, 0, 190), (255, 140, 0)
BAND_COLOUR = {"Low": (46, 125, 50), "Watch": (217, 119, 6), "Critical": (190, 30, 30)}
GREY = (90, 90, 90)

CONTEXT = {  # facts that are not in the data files, each with its source in docs/research/
    "durgapur_oc": "The pollution board (MPCB) sent this mine a show-cause notice on 14 Jan 2025 about acidic mine water (pH 2-3) "
                   "going into Motghat Nalla. That is a notice, not a finding. Source: docs/research/mpcb_notice_2025-01-14.pdf.",
    "ghugus_oc": "Mining here has stopped: the WCL report of June 2026 says coal is exhausted and no mining is going on. "
                 "The railway siding and coal handling plant are still used. Source: docs/research/ghugus_wcl_compliance_2026.pdf.",
}


STATUS_TEXT = {"ghugus_oc": "mining stopped (WCL report, June 2026)"}  # the scorecard still says "active"


def _t(text: str) -> str:
    """The built-in PDF fonts only hold Latin-1 characters."""
    for a, b in (("–", "-"), ("—", "-"), ("’", "'"), ("≥", ">="), ("×", "x"), ("→", "to")):
        text = text.replace(a, b)
    return text.encode("latin-1", "replace").decode("latin-1")


# ------------------------------------------------------------------ reading the data
class Data:
    def __init__(self):
        self.scores = pd.read_csv(C.RESULT_CSV).set_index("mine_id")
        self.mines = gpd.read_file(C.VECTOR_GPKG, layer="zone_a_mines").to_crs(C.CRS).set_index("mine_id")
        self.rings = gpd.read_file(C.VECTOR_GPKG, layer="zone_b_air_500m").to_crs(C.CRS).set_index("mine_id")
        self.reaches = gpd.read_file(C.VECTOR_GPKG, layer="zone_c_hydro_reaches").to_crs(C.CRS)
        pools = gpd.read_file(C.RESULT_DIR / "m2_water_pools.geojson")
        live = pools[pools["epoch"] == "live"]
        reference = live.loc[live["group"] == "reference", "iron_ratio"]
        self.typical_iron = float(reference.median())
        self.unusual_iron = float(reference.quantile(0.9))  # above this, a water body is browner than 9 in 10 of the others
        self.flagged_pool = {m: bool(((live["mine_id"] == m) & live["flagged"]).any()) for m in self.mines.index}
        self.far_tree_loss = A._far_tree_loss_pct()
        manifest = C.MANIFEST_PATH
        self.manifest = json.loads(manifest.read_text()) if manifest.exists() else {}


def _read(name: str, win: Window, bands=1):
    with rasterio.open(C.raster_path(name)) as src:
        return src.read(bands, window=win)


def _pixel_lonlat(transform: Affine, row: int, col: int) -> tuple[float, float]:
    x, y = transform * (col + 0.5, row + 0.5)
    lon, lat = Transformer.from_crs(C.CRS, 4326, always_xy=True).transform(x, y)
    return lat, lon


def _largest(mask: np.ndarray, score: np.ndarray | None = None, min_px: int = 1):
    """The largest patch of True pixels (or the one with the best mean `score`). Returns (patch mask, size in pixels) or None."""
    lab, n = label(mask, structure=EIGHT)
    if n == 0:
        return None
    size = np.bincount(lab.ravel())
    size[0] = 0
    if score is None:
        k = int(size.argmax())
    else:
        means = np.asarray(nd_mean(score, lab, index=np.arange(1, n + 1)))
        means[size[1:] < min_px] = -np.inf
        if not np.isfinite(means).any():
            return None
        k = int(means.argmax()) + 1
    return lab == k, int(size[k])


def _inside(mask: np.ndarray) -> tuple[int, int]:
    """The pixel of a patch nearest its centre, so the point is always on the patch."""
    rows, cols = np.nonzero(mask)
    i = int(np.argmin((rows - rows.mean()) ** 2 + (cols - cols.mean()) ** 2))
    return int(rows[i]), int(cols[i])


def _point(kind: str, patch, transform: Affine, ha_px: float, text: str, why: str):
    if patch is None:
        return None
    mask, size = patch
    row, col = _inside(mask)
    lat, lon = _pixel_lonlat(transform, row, col)
    return {"kind": kind, "row": row, "col": col, "lat": lat, "lon": lon, "ha": size * ha_px, "mask": mask, "text": text, "why": why}


def analyse_mine(data: Data, mine_id: str) -> dict:
    """Numbers and the three places for one mine."""
    geom = data.mines.loc[mine_id].geometry
    win = A._window(geom)
    transform = rasterio.windows.transform(win, Affine(*C.GRID_TRANSFORM))
    shape = (int(win.height), int(win.width))
    near = geom.union(data.rings.loc[mine_id].geometry)  # the mine and 500 m around it
    region = geometry_mask([near], out_shape=shape, transform=transform, invert=True)
    reach = data.reaches[(data.reaches["mine_id"] == mine_id) & (data.reaches["reach_type"] == "downstream_impact")]
    region_water = region | geometry_mask(list(reach.geometry), out_shape=shape, transform=transform, invert=True)

    fcd, water, fi = _read("m1_fcd", win), _read("m2_water", win), _read("m2_fi_rb", win)
    now, before = _read("m1_greenbelt", win), _read("m1_greenbelt_baseline", win)
    ha = C.PIXEL_SIZE_M ** 2 / 10_000

    dust = A.dust_mask(fcd) & region
    lost = (before == 1) & (now == 0) & region
    was_green = (before == 1) & (now != C.CLASS_NODATA) & region
    wet = (water == 1) & region_water
    valid_fi = fi != C.FLOAT_NODATA

    out = {"win": win, "transform": transform, "geom": geom, "ring": data.rings.loc[mine_id].geometry,
           "dust": dust, "lost": lost, "wet": wet & valid_fi,
           "dust_ha": float(dust.sum() * ha), "lost_ha": float(lost.sum() * ha), "green2024_ha": float(was_green.sum() * ha)}

    p = _largest(dust)
    out["p_dust"] = _point(
        "Largest coal or coal dust patch", p, transform, ha,
        f"{p[1] * ha:.1f} ha of dark bare ground that looks like coal." if p else "",
        "Could also be dark soil or a shadow. Look for stockpiles, a coal yard or dust on roads and leaves.") if p else None
    p = _largest(wet & valid_fi, np.where(valid_fi, fi, 0.0), MIN_WATER_PX)
    if p:
        mean_fi = float(fi[p[0]].mean())
        unusual = mean_fi > data.unusual_iron
        verdict = (f"Browner than 9 in 10 water bodies in the area (typical: {data.typical_iron:.2f})." if unusual
                   else f"Does not stand out (typical: {data.typical_iron:.2f}).")
        out["p_water"] = _point(
            "Water with the highest iron index", p, transform, ha,
            f"{p[1] * ha:.1f} ha of water, iron index {mean_fi:.2f}. {verdict}",
            ("Higher means browner or redder water, which can come from iron in acidic mine water. Colour is not pH: "
             "take a sample (pH and iron) before drawing any conclusion.") if unusual else
            "Nothing here looks unusual. Visit only if you are nearby, and take a sample if the water looks brown or red.")
    else:
        out["p_water"] = None
    p = _largest(lost)
    out["p_loss"] = _point(
        "Largest tree loss since 2024", p, transform, ha,
        f"{p[1] * ha:.1f} ha that was green in 2024 and is not in 2026." if p else "",
        "Could be felling, dry ground or leaf fall. Look for stumps, cleared ground or new roads.") if p else None
    return out


# ------------------------------------------------------------------ pictures
def _photo(win: Window) -> np.ndarray:
    rgb = _read("s2_live_10b", win, [3, 2, 1])
    return np.clip(np.moveaxis(rgb, 0, -1) / 0.22, 0, 1) ** 0.8


def map_image(m: dict, points: list[dict]) -> bytes:
    win, transform = m["win"], m["transform"]
    photo = _photo(win)
    img = np.repeat(photo.mean(-1, keepdims=True), 3, -1) * 0.55 + 0.4
    for colour, mask in ((WATER_BLUE, m["wet"]), (LOSS_ORANGE, m["lost"]), (DUST_PINK, m["dust"])):
        img[mask] = 0.2 * img[mask] + 0.8 * np.array(colour) / 255
    scale = max(1, round(900 / max(win.width, win.height)))
    pic = Image.fromarray((img * 255).astype("uint8")).resize((win.width * scale, win.height * scale), Image.NEAREST)
    d = ImageDraw.Draw(pic)
    inv = ~transform

    def line(poly, fill, width):
        d.line([tuple(v * scale for v in inv * (x, y)) for x, y in poly.exterior.coords], fill=fill, width=width)

    for poly in getattr(m["geom"], "geoms", [m["geom"]]):
        line(poly, (0, 0, 0), 4)
        line(poly, (255, 255, 255), 2)
    for poly in getattr(m["ring"], "geoms", [m["ring"]]):
        line(poly, (255, 255, 0), 2)
    font = ImageFont.load_default(size=26)
    for p in points:
        x, y = (p["col"] + 0.5) * scale, (p["row"] + 0.5) * scale
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(255, 235, 0), outline=(0, 0, 0), width=3)
        d.text((x, y), str(p["n"]), fill=(0, 0, 0), font=font, anchor="mm")
    buf = io.BytesIO()
    pic.save(buf, "PNG")
    return buf.getvalue()


def chip_size_px(p: dict) -> int:
    """Width of the close-up in pixels: 610 m, or wider so that the whole patch fits with some surroundings (odd, at most 1.6 km)."""
    rows, cols = np.nonzero(p["mask"])
    extent = max(rows.max() - rows.min(), cols.max() - cols.min()) + 1
    return int(min(161, max(61, 1.5 * extent + 20))) // 2 * 2 + 1


def chip_image(p: dict, win: Window, transform: Affine, tint) -> bytes:
    """A close-up of the place with the patch tinted and the point marked."""
    size_px = chip_size_px(p)
    half = size_px // 2
    row, col = p["row"] + win.row_off, p["col"] + win.col_off
    chip_win = Window(col - half, row - half, size_px, size_px)
    with rasterio.open(C.raster_path("s2_live_10b")) as src:
        rgb = src.read([3, 2, 1], window=chip_win, boundless=True, fill_value=0.0)
    img = np.clip(np.moveaxis(rgb, 0, -1) / 0.22, 0, 1) ** 0.8
    patch = np.zeros((size_px, size_px), bool)
    r0, c0 = p["row"] - half, p["col"] - half
    rr, cc = np.nonzero(p["mask"])
    keep = (rr - r0 >= 0) & (rr - r0 < size_px) & (cc - c0 >= 0) & (cc - c0 < size_px)
    patch[rr[keep] - r0, cc[keep] - c0] = True
    img[patch] = 0.6 * img[patch] + 0.4 * np.array(tint) / 255
    k = max(2, 305 // size_px)
    pic = Image.fromarray((img * 255).astype("uint8")).resize((size_px * k, size_px * k), Image.NEAREST)
    d = ImageDraw.Draw(pic)
    a, b = half * k, (half + 1) * k
    pad = 6 + k
    d.rectangle((a - pad, a - pad, b + pad, b + pad), outline=(0, 0, 0), width=5)
    d.rectangle((a - pad, a - pad, b + pad, b + pad), outline=(255, 235, 0), width=2)
    buf = io.BytesIO()
    pic.save(buf, "PNG")
    return buf.getvalue()


# ------------------------------------------------------------------ the PDF
class Report(FPDF):
    def footer(self):
        self.set_y(-10)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*GREY)
        self.cell(0, 4, _t("Screening result from satellite images. Not a measurement or a legal finding. Page %d" % self.page_no()), align="C")


def _text(pdf: FPDF, x, y, w, text, size=8.5, style="", colour=(30, 30, 30), h=4.2):
    pdf.set_xy(x, y)
    pdf.set_font("Helvetica", style, size)
    pdf.set_text_color(*colour)
    pdf.multi_cell(w, h, _t(text), new_x="LMARGIN", new_y="NEXT")
    return pdf.get_y()


def _rows(pdf: FPDF, x, y, w, rows, label_w):
    for label_text, value in rows:
        pdf.set_xy(x, y)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(*GREY)
        pdf.multi_cell(label_w, 4.4, _t(label_text), new_x="RIGHT", new_y="TOP")
        end_label = pdf.get_y()
        pdf.set_xy(x + label_w, y)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(30, 30, 30)
        pdf.multi_cell(w - label_w, 4.4, _t(value), new_x="LMARGIN", new_y="NEXT")
        y = max(end_label, pdf.get_y()) + 1.2
        pdf.set_draw_color(225, 225, 225)
        pdf.line(x, y - 0.6, x + w, y - 0.6)
    return y


def _notes(data: Data, mine_id: str) -> list[str]:
    notes = []
    if data.mines.loc[mine_id].get("outline_confidence") == "low":
        notes.append("The outline of this mine is unconfirmed (from OpenStreetMap, not an official boundary), so numbers may be off.")
    if data.flagged_pool.get(mine_id):
        notes.append("A water body here has an unusual colour among all water in the area: a sample is recommended.")
    if mine_id in CONTEXT:
        notes.append(CONTEXT[mine_id])
    return notes


def mine_page(pdf: Report, data: Data, mine_id: str, m: dict):
    s = data.scores.loc[mine_id]
    pdf.add_page()
    band = BAND_COLOUR.get(str(s["risk_category"]), GREY)
    pdf.set_fill_color(25, 35, 50)
    pdf.rect(0, 0, 210, 26, "F")
    _text(pdf, 10, 6, 140, str(s["name"]), 17, "B", (255, 255, 255), 8)
    status = STATUS_TEXT.get(mine_id, str(s["status"]).replace("_", " "))
    _text(pdf, 10, 16, 140, f"Status: {status}", 9, "", (200, 205, 215))
    pdf.set_fill_color(*band)
    pdf.rect(150, 5, 50, 16, "F")
    _text(pdf, 150, 6.5, 50, f"Score {s['crs_total']:.1f}", 12, "B", (255, 255, 255), 6)
    pdf.set_xy(150, 14)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(50, 5, _t(f"Risk band: {s['risk_category']}"), align="C")

    numbered = [dict(p, n=n) for n, p in enumerate((m["p_dust"], m["p_water"], m["p_loss"]), 1) if p]
    png = map_image(m, numbered)
    side = 100
    img = Image.open(io.BytesIO(png))
    h = side * img.height / img.width
    pdf.image(io.BytesIO(png), x=10, y=31, w=side, h=h)
    ly = 31 + h + 2
    for colour, name in ((DUST_PINK, "coal or coal dust"), (WATER_BLUE, "water"), (LOSS_ORANGE, "trees green in 2024, not in 2026")):
        pdf.set_fill_color(*colour)
        pdf.rect(10, ly + 0.6, 3.5, 3.5, "F")
        _text(pdf, 15, ly, 90, name, 7.5, "", GREY, 4.4)
        ly += 4.4
    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(10, ly + 0.6, 3.5, 3.5, "D")
    _text(pdf, 15, ly, 90, "mine outline (white); yellow line: 500 m around it; numbers: places to visit", 7.5, "", GREY, 4.4)

    # right column: the numbers
    x, w = 116, 84
    y = 31
    y = _text(pdf, x, y, w, "The score", 10, "B") + 1
    lo, hi = s["crs_ci_low"], s["crs_ci_high"]
    y = _rows(pdf, x, y, w, [
        ("Land (dust, trees)", f"{s['s1_score']:.1f}"),
        ("Water", "not enough water to compare" if pd.isna(s["s2_score"]) else f"{s['s2_score']:.1f}"),
        ("Combined score", f"{s['crs_total']:.1f} (90% range {lo:.1f} to {hi:.1f})"),
        ("Confidence", str(s["confidence_tier"])),
    ], 33)
    y = _text(pdf, x, y + 2, w, "What we see in 2026", 10, "B") + 1
    ha_total = m["dust_ha"]
    pct = 100 * m["lost_ha"] / m["green2024_ha"] if m["green2024_ha"] else float("nan")
    far = f", against {data.far_tree_loss:.0f}% far from any mine" if data.far_tree_loss is not None else ""
    rows = [
        ("Green belt", f"{s['green_belt_pct']:.0f}% of the 500 m ring (norm: 33%)" if pd.notna(s["green_belt_pct"]) else "-"),
        ("Coal or coal dust", f"{ha_total:.0f} ha in and within 500 m of the mine"),
        ("Tree loss since 2024", f"{m['lost_ha']:.0f} ha, {pct:.0f}% of the trees that were green{far}" if m["green2024_ha"] else "no green trees in 2024"),
        ("Water colour", "not enough water to compare" if pd.isna(s["delta_fi_rb"]) else
         f"iron index {s['delta_fi_rb']:+.2f} downstream of the mine compared with upstream (an alert needs +1.5)"),
    ]
    y = _rows(pdf, x, y, w, rows, 33)
    for note in _notes(data, mine_id):
        y = _text(pdf, x, y + 1.5, w, note, 8, "I", (120, 60, 0))

    # the three places
    cards_y = max(ly + 7, y + 4, 31 + h + 28)
    _text(pdf, 10, cards_y, 190, "Three places to visit (screening hints, to be checked on site)", 10.5, "B")
    cards_y += 6.5
    tints = {1: DUST_PINK, 2: WATER_BLUE, 3: LOSS_ORANGE}
    col_w = 61
    for slot, key in enumerate(("p_dust", "p_water", "p_loss"), 1):
        cx = 10 + (slot - 1) * (col_w + 3.5)
        p = m[key]
        pdf.set_fill_color(245, 246, 248)
        pdf.rect(cx, cards_y, col_w, col_w + 46, "F")
        if p is None:
            _text(pdf, cx + 2, cards_y + 2, col_w - 4, f"{slot}. No candidate found for this check.", 8.5, "B")
            continue
        chip = chip_image(p, m["win"], m["transform"], tints[slot])
        pdf.image(io.BytesIO(chip), x=cx + 2, y=cards_y + 2, w=col_w - 4, h=col_w - 4)
        yy = cards_y + col_w - 1
        yy = _text(pdf, cx + 2, yy, col_w - 4, f"{slot}. {p['kind']}", 8.5, "B")
        pdf.set_xy(cx + 2, yy + 0.5)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(30, 60, 160)
        link = f"https://www.google.com/maps/search/?api=1&query={p['lat']:.6f},{p['lon']:.6f}"
        pdf.cell(col_w - 4, 4.4, f"{p['lat']:.5f}, {p['lon']:.5f}", link=link)
        yy = _text(pdf, cx + 2, yy + 5.2, col_w - 4, p["text"] + f" Close-up: {chip_size_px(p) * C.PIXEL_SIZE_M} m wide.", 8, "", (30, 30, 30), 3.9)
        _text(pdf, cx + 2, yy + 0.8, col_w - 4, p["why"], 7.5, "", GREY, 3.7)


def zones_page(pdf: Report, data: Data, mine_id: str):
    """Second page of a mine: the zones the score measures and every step of the arithmetic."""
    s = data.scores.loc[mine_id]
    b = E.breakdown(mine_id, s)
    z = b["zones"]
    pdf.add_page()
    pdf.set_fill_color(25, 35, 50)
    pdf.rect(0, 0, 210, 20, "F")
    _text(pdf, 10, 5, 190, f"{s['name']}: how the score was measured", 14, "B", (255, 255, 255), 8)

    png = A.analyse(mine_id, "zones")["image"]
    img = Image.open(io.BytesIO(png))
    w = 100
    h = w * img.height / img.width
    pdf.image(io.BytesIO(png), x=10, y=24, w=w, h=h)

    x, cw = 115, 85
    y = _text(pdf, x, 24, cw, "What the score looks at", 10, "B") + 1
    ring_ha = z["ring_px"] * C.PIXEL_SIZE_M ** 2 / 10_000
    y = _text(pdf, x, y, cw,
              f"Land is measured in the yellow ring: the {E.RING_M} m band around the mine, {ring_ha:,.0f} ha here, not counting the mine itself. "
              f"Water is measured by comparing the river downstream of the mine (purple) with the river upstream (teal). "
              f"This mine has {z['up_px']} water pixels upstream and {z['down_px']} downstream "
              f"({z['up_px'] * C.PIXEL_SIZE_M ** 2 / 10_000:.1f} ha and {z['down_px'] * C.PIXEL_SIZE_M ** 2 / 10_000:.1f} ha): a narrow river is only a few "
              f"pixels wide, so these comparisons are rough.", 8.5, "", (30, 30, 30), 4.2) + 2
    y = _text(pdf, x, y, cw,
              "Water inside the mine (pit lakes, ponds) is not part of the water score, because a pit lake has no upstream to compare with. "
              "Unusual pit water is flagged separately on the mine page.", 8.5, "", (30, 30, 30), 4.2) + 2
    if mine_id in CONTEXT:
        y = _text(pdf, x, y, cw, CONTEXT[mine_id], 8, "I", (120, 60, 0)) + 2

    # the arithmetic
    ty = max(24 + h + 4, y + 2)
    _text(pdf, 10, ty, 190, "How the score adds up", 11, "B")
    ty += 7
    cols = (("Part", 30), ("What was measured", 88), ("Points (0-100)", 26), ("Weight", 20), ("Adds", 26))

    def head(title):
        nonlocal ty
        pdf.set_xy(10, ty)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_fill_color(235, 238, 242)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(190, 5.5, _t(title), fill=True)
        ty += 6

    def row(part, measured, points, weight, adds, bold=False):
        nonlocal ty
        pdf.set_xy(10, ty)
        pdf.set_font("Helvetica", "B" if bold else "", 8.5)
        pdf.set_text_color(30, 30, 30)
        for (name, width), value in zip(cols, (part, measured, points, weight, adds)):
            pdf.cell(width, 5.4, _t(value))
        ty += 5.6
        pdf.set_draw_color(225, 225, 225)
        pdf.line(10, ty - 0.2, 200, ty - 0.2)

    def pts(v):
        return "-" if v is None else f"{v:.1f}"

    head("Land score: looks at the ring")
    g, d, st = b["land"]
    row("Green belt", f"{g['measured']:.1f}% of the ring is healthy trees (target {E.GREEN_NORM_PCT:.0f}%)", pts(g["points"]), f"{g['weight']:.0%}", pts(g["adds"]))
    row("Coal dust", f"dust level in the ring (90th percentile) is {d['measured']:.3f}", pts(d["points"]), f"{d['weight']:.0%}", pts(d["adds"]))
    row("Tree stress", f"median NDRE is {st['measured']:+.3f} against far trees", pts(st["points"]), f"{st['weight']:.0%}", pts(st["adds"]))
    row("Land score", "sum of the three", "", "", f"{b['s1']:.1f}", True)
    ty += 1.5
    head("Water score: downstream compared with upstream")
    if b["water_ok"]:
        fi, hue = b["water"]
        row("Iron colour", f"iron index {fi['measured']:+.2f} (downstream minus upstream)", pts(fi["points"]), f"{fi['weight']:.1%}", pts(fi["adds"]))
        row("Colour angle", f"colour angle {hue['measured']:+.0f} degrees (downstream minus upstream)", pts(hue["points"]), f"{hue['weight']:.1%}", pts(hue["adds"]))
        row("Water score", "sum of the two", "", "", f"{b['s2']:.1f}", True)
    else:
        row("Water score", "not enough water pixels to compare, so the land score is used alone", "", "", "-", True)
    ty += 1.5
    head("Combined score")
    extra = f" + {b['penalty']:.0f} for acid-looking water" if b["penalty"] else ""
    if b["water_ok"]:
        row("Score", f"{E.W_LAND:.0%} of land + {E.W_WATER:.0%} of water{extra}", "", "", f"{b['crs']:.1f}", True)
    else:
        row("Score", f"land score alone{extra}", "", "", f"{b['crs']:.1f}", True)
    row("90% range", f"{s['crs_ci_low']:.1f} to {s['crs_ci_high']:.1f}: the score re-run {E.TRIALS} times with random noise of about {E.NOISE_SD:.0f} points on each part", "", "", "")
    row("Band", f"{b['band']}: Watch starts at {E.BAND_WATCH:.0f}, Critical at {E.BAND_CRITICAL:.0f}", "", "", "")
    top = max(b["land"] + (b["water"] if b["water_ok"] else []), key=lambda p: p["adds"])
    ty = _text(pdf, 10, ty + 3, 190,
               f"The biggest part of this score is {top['name'].lower()} ({top['adds']:.1f} points). "
               "Points are our own scale, not a measurement, and the weights are design choices that are not yet calibrated against "
               "measured pollution. Read the score as a ranking aid.", 8.5, "I", (60, 60, 60), 4.2)


def cover_page(pdf: Report, data: Data, results: dict):
    pdf.add_page()
    pdf.set_fill_color(25, 35, 50)
    pdf.rect(0, 0, 210, 42, "F")
    _text(pdf, 10, 9, 190, "Chandrapur open-cast coal mines", 21, "B", (255, 255, 255), 9)
    _text(pdf, 10, 21, 190, "Environmental inspection report from satellite images", 12, "", (200, 205, 215))
    _text(pdf, 10, 31, 190, f"Generated {datetime.date.today():%d %B %Y}. Sentinel-2 images, Nov-Dec 2026 compared with Nov-Dec 2024.", 8.5, "", (170, 180, 195))

    y = _text(pdf, 10, 50, 190, "Which mine to inspect first", 12, "B") + 2
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_fill_color(235, 238, 242)
    heads = (("Rank", 13), ("Mine", 66), ("Score (90% range)", 38), ("Band", 20), ("Note", 53))
    x = 10
    pdf.set_xy(x, y)
    pdf.set_text_color(30, 30, 30)
    for name, w in heads:
        pdf.cell(w, 6.5, name, fill=True, border=0)
    y += 7
    order = data.scores.sort_values("crs_total", ascending=False)
    for rank, (mine_id, s) in enumerate(order.iterrows(), 1):
        note = []
        if data.mines.loc[mine_id].get("outline_confidence") == "low":
            note.append("outline unconfirmed")
        if data.flagged_pool.get(mine_id):
            note.append("unusual water: sample")
        if mine_id == "ghugus_oc":
            note.append("mining stopped")
        pdf.set_xy(10, y)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(13, 6, str(rank))
        pdf.cell(66, 6, _t(str(s["name"])))
        pdf.cell(38, 6, f"{s['crs_total']:.1f} ({s['crs_ci_low']:.1f}-{s['crs_ci_high']:.1f})")
        pdf.set_text_color(*BAND_COLOUR.get(str(s["risk_category"]), GREY))
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(20, 6, str(s["risk_category"]))
        pdf.set_text_color(120, 60, 0)
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(53, 6, _t("; ".join(note)))
        y += 6.8
        pdf.set_draw_color(225, 225, 225)
        pdf.line(10, y - 0.5, 200, y - 0.5)

    y = _text(pdf, 10, y + 5, 190, "How the score is made", 12, "B") + 2
    y = _text(pdf, 10, y, 190,
              "Land score: how short the green belt is of the 33% norm, how much coal-like dark ground there is within 500 m, and how "
              "stressed the trees look. Water score: how much browner or redder the water is downstream of a mine than upstream. "
              "The combined score is the average of the two (with an override for strongly acidic-looking water). Low, Watch and "
              "Critical are bands of that score. The ranges come from re-running the score many times with the measurement noise. "
              "The second page of each mine shows every step of its arithmetic.", 9, "", (30, 30, 30), 4.6) + 2
    y = _text(pdf, 10, y + 2, 190, "How accurate the maps are", 12, "B") + 2
    y = _text(pdf, 10, y, 190,
              "We checked the maps against 400 random points that a person labelled by looking at the images, without seeing what our "
              "maps said. When the maps flag water they are right about 97% of the time, for healthy trees 100%, and for coal or coal dust "
              "about 8 times in 10. They find only part of what is really there: they miss some trees, so the green belt is probably "
              "an undercount. The check used the same 10 m images, and there has been no visit on the ground yet.", 9, "", (30, 30, 30), 4.6) + 2
    y = _text(pdf, 10, y + 2, 190, "What this report can and cannot say", 12, "B") + 2
    for line in (
        "It says where to look first. It does not say a mine broke a rule.",
        "Water colour is not acidity. Only a sample measures pH and metals.",
        "Tree loss can be felling, dry ground or leaf fall. The report does not say which.",
        "Coal-like dark ground can also be dark soil or a shadow.",
        "Two outlines (Lalpeth, Padmapur) are from OpenStreetMap and unconfirmed, so their numbers are less reliable.",
        "Scores are provisional and may change when the scorecard is updated.",
    ):
        y = _text(pdf, 12, y, 186, "- " + line, 9, "", (30, 30, 30), 4.6)
    stamp = str(data.scores["mode_stamp"].iloc[0]) if "mode_stamp" in data.scores else ""
    _text(pdf, 10, 275, 190, f"Scorecard version: {stamp}. Images from Microsoft Planetary Computer; land use from ESA WorldCover 2021; outlines from OpenStreetMap.", 7.5, "", GREY)


def build_report(path, mines: list[str] | None = None) -> dict:
    """Write the PDF. Returns the places found, per mine, for checking."""
    data = Data()
    ids = mines or list(data.scores.sort_values("crs_total", ascending=False).index)
    results = {mine_id: analyse_mine(data, mine_id) for mine_id in ids}
    pdf = Report(format="A4", unit="mm")
    pdf.set_auto_page_break(False)
    pdf.set_title("Chandrapur mine inspection report")
    cover_page(pdf, data, results)
    problems = E.check(ids, data.scores)
    for line in problems:
        print("WARNING, the score formulas and this report disagree:", line)
    for mine_id in ids:
        mine_page(pdf, data, mine_id, results[mine_id])
        zones_page(pdf, data, mine_id)
    pdf.output(str(path))
    return results
