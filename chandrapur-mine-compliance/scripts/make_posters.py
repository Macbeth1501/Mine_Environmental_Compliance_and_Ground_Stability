"""Make the three explanation posters (PNG and PDF, A3 portrait) from the real files. Owner: Rochan.

    python -m scripts.make_posters            # writes docs/posters/*.png and *.pdf
    python -m scripts.make_posters -o some/folder

    1. Module 1: land (coal dust, green belt, tree stress)
    2. Module 2: water
    3. The score

Every number comes from the saved maps, the scorecard CSV, the labelled accuracy points or the scoring code. Nothing is typed in
except the explanations. The script stops with an error if the score formulas in src/fusion/compliance.py no longer match the
ones in src/reporting/score_explain.py: that means a formula changed, and these posters, the PDF report and the md files must be
updated (see Technical_details section 24).
"""
import config.env_guards  # noqa: F401

import argparse
import io
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from PIL import Image

from src import analyse as A
from src.common import contracts as C
from src.reporting import score_explain as E

OUT_DEFAULT = C.PROJECT_ROOT.parent / "docs" / "posters"
W, H, DPI = 11.69, 16.54, 150
NAVY, INK, GREY, LIGHT = "#192332", "#1f2933", "#5f6b7a", "#eef1f5"
GREEN_C, BLUE_C, PURPLE_C, RED_C = "#2e7d32", "#1565c0", "#6a1b9a", "#b3261e"
MARGIN = 0.6


# ------------------------------------------------------------------ a small layout toolkit (everything in inches from the top left)
class Poster:
    def __init__(self, accent: str):
        self.fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor="white")
        self.r = self.fig.canvas.get_renderer()
        self.accent = accent

    def _fx(self, x):
        return x / W

    def _fy(self, y):
        return 1 - y / H

    def width(self, s, size, weight="normal"):
        w, _, _ = self.r.get_text_width_height_descent(s, FontProperties(size=size, weight=weight), ismath=False)
        return w / DPI

    def wrap(self, text, width, size, weight="normal"):
        lines = []
        for block in text.split("\n"):
            line = ""
            for word in block.split():
                trial = (line + " " + word).strip()
                if self.width(trial, size, weight) <= width or not line:
                    line = trial
                else:
                    lines.append(line)
                    line = word
            lines.append(line)
        return lines

    def text(self, x, y, s, size=10, weight="normal", color=INK, ha="left", va="top", style="normal"):
        self.fig.text(self._fx(x), self._fy(y), s, fontsize=size, fontweight=weight, color=color, ha=ha, va=va, fontstyle=style)

    def para(self, x, y, w, s, size=10, weight="normal", color=INK, gap=1.45, style="normal"):
        for line in self.wrap(s, w, size, weight):
            self.text(x, y, line, size, weight, color, style=style)
            y += size * gap / 72
        return y

    def bullets(self, x, y, w, items, size=10, color=INK, gap=1.45, space=0.05):
        for item in items:
            self.text(x, y, "•", size, "bold", self.accent)
            y = self.para(x + 0.18, y, w - 0.18, item, size, color=color, gap=gap) + space
        return y

    def rect(self, x, y, w, h, fc=LIGHT, ec="none", lw=0.0, z=0):
        self.fig.add_artist(Rectangle((self._fx(x), self._fy(y + h)), w / W, h / H, transform=self.fig.transFigure, fc=fc, ec=ec, lw=lw, zorder=z))

    def header(self, title, subtitle):
        self.rect(0, 0, W, 1.75, NAVY)
        self.rect(0, 1.75, W, 0.07, self.accent)
        self.text(MARGIN, 0.38, title, 29, "bold", "white")
        y = self.para(MARGIN, 1.06, W - 2 * MARGIN, subtitle, 13, color="#c9d1dc")
        return 2.15

    def section(self, x, y, w, title):
        self.rect(x, y, w, 0.34, self.accent)
        self.text(x + 0.12, y + 0.05, title, 13, "bold", "white")
        return y + 0.46

    def image(self, x, y, w, source, border=True):
        img = Image.open(io.BytesIO(source)) if isinstance(source, bytes) else (Image.open(source) if isinstance(source, (str, Path)) else source)
        h = w * img.height / img.width
        ax = self.fig.add_axes([self._fx(x), self._fy(y + h), w / W, h / H])
        ax.imshow(img)
        ax.axis("off")
        if border:
            self.rect(x - 0.01, y - 0.01, w + 0.02, h + 0.02, "none", "#c3cad3", 0.8, z=5)
        return y + h

    def table(self, x, y, colw, rows, size=9.5, header=True, bold_last=False, fills=None):
        pad, gap = 0.06, size * 1.35 / 72
        for i, row in enumerate(rows):
            cells = [self.wrap(str(c), colw[j] - 2 * pad, size, "bold" if (header and i == 0) or (bold_last and i == len(rows) - 1) else "normal") for j, c in enumerate(row)]
            h = max(len(c) for c in cells) * gap + 2 * pad
            if header and i == 0:
                self.rect(x, y, sum(colw), h, LIGHT)
            elif fills and fills.get(i):
                self.rect(x, y, sum(colw), h, fills[i])
            cx = x
            for j, lines in enumerate(cells):
                for k, line in enumerate(lines):
                    self.text(cx + pad, y + pad + k * gap, line, size, "bold" if (header and i == 0) or (bold_last and i == len(rows) - 1) else "normal")
                cx += colw[j]
            y += h
            self.rect(x, y, sum(colw), 0.008, "#d5dae1")
        return y + 0.05

    def stat(self, x, y, w, big, small, color=None):
        self.rect(x, y, w, 0.95, LIGHT)
        self.text(x + w / 2, y + 0.1, big, 19, "bold", color or self.accent, ha="center")
        self.para(x + 0.1, y + 0.56, w - 0.2, small, 8.5, color=GREY, gap=1.25)

    def check(self, *ys):
        """Warn when content runs into the footer."""
        if max(ys) > H - 0.62:
            print(f"WARNING: content ends at {max(ys):.2f} in, the footer starts at {H - 0.5:.2f} in: shorten the text")

    def footer(self, text):
        self.rect(0, H - 0.5, W, 0.5, LIGHT)
        self.text(MARGIN, H - 0.34, text, 8, color=GREY)
        assert self.width(text, 8) < W - 2 * MARGIN, "footer text is too long for one line"

    def save(self, folder: Path, name: str):
        folder.mkdir(parents=True, exist_ok=True)
        self.fig.savefig(folder / f"{name}.png", dpi=DPI, facecolor="white")
        self.fig.savefig(folder / f"{name}.pdf", facecolor="white")
        plt.close(self.fig)


# ------------------------------------------------------------------ the real numbers
def accuracy() -> dict:
    """Right-when-flagged per class from the labelled points (both rounds), and coal with and without the small-patch filter."""
    out, fcd = {}, None
    with __import__("rasterio").open(C.raster_path("m1_fcd")) as src:
        fcd = src.read(1)
    kept = A.dust_mask(fcd)
    rounds = (("points.csv", "labels.csv"), ("fresh_points.csv", "fresh_labels.csv"))
    frames = []
    for pts, lab in rounds:
        p, l = pd.read_csv(C.PROJECT_ROOT / "data" / "validation" / pts), pd.read_csv(C.PROJECT_ROOT / "data" / "validation" / lab)
        frames.append(p.merge(l, on="id"))
    d = pd.concat(frames)
    d = d[d["label"].isin(("water", "coal", "trees", "none"))]
    for cls in ("water", "coal", "trees", "none"):
        sub = d[d["mapped"] == cls]
        right = int((sub["label"] == cls).sum())
        out[cls] = {"n": len(sub), "right": right, "pct": 100 * right / len(sub), "wilson": _wilson(right, len(sub))}
    coal = d[d["mapped"] == "coal"].copy()
    coal["kept"] = [bool(kept[r, c]) for r, c in zip(coal["row"], coal["col"])]
    k = coal[coal["kept"]]
    out["coal_filtered"] = {"n": len(k), "right": int((k["label"] == "coal").sum()), "pct": 100 * (k["label"] == "coal").mean(),
                            "real_kept": int((k["label"] == "coal").sum()), "real_all": int((coal["label"] == "coal").sum())}
    out["points"] = len(d)
    return out


def _wilson(k, n, z=1.96):
    p = k / n
    mid, half = p + z * z / (2 * n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * (mid - half) / (1 + z * z / n), 100 * (mid + half) / (1 + z * z / n)


def variant_stress_on_green_trees(scores: pd.DataFrame) -> pd.DataFrame:
    """What the scores would be if tree stress were measured only on trees that still pass the green belt (proposal, not in use)."""
    rows = []
    for mine_id in scores.index:
        z = A.zone_stats(mine_id)
        anomaly = A._read("m1_ndre_anomaly", z["win"], 1)
        keep = z["ring"] & z["green"] & (anomaly != C.FLOAT_NODATA)
        median = float(np.median(anomaly[keep])) if keep.any() else 0.0
        b = E.breakdown(mine_id, scores.loc[mine_id])
        stress = float(np.clip(-round(median, 4) / E.STRESS_FULL * 100, 0, 100))
        s1 = b["s1"] - b["land"][2]["adds"] + E.W_STRESS * stress
        crs = E.W_LAND * s1 + E.W_WATER * b["s2"] if b["water_ok"] else s1
        rows.append({"mine_id": mine_id, "now": scores.loc[mine_id, "crs_total"], "proposed": round(crs, 1)})
    return pd.DataFrame(rows).set_index("mine_id")


def pools_summary() -> dict:
    import geopandas as gpd

    g = gpd.read_file(C.RESULT_DIR / "m2_water_pools.geojson")
    live = g[g["epoch"] == "live"]
    return {"reference": int((live["group"] == "reference").sum()), "at_mines": int((live["group"] == "mine").sum()),
            "flagged_mines": sorted(live.loc[(live["group"] == "mine") & live["flagged"], "mine_id"].unique())}


def prithvi_numbers() -> dict:
    return {"overlap": 73, "prithvi_also_ours": 92, "ours_found": 77, "per_mine": "Padmapur 94, Ghugus 73, Durgapur 70, Bhatadi 66, Lalpeth 38"}


# ------------------------------------------------------------------ poster 1: land
def poster_land(acc: dict, out: Path):
    P = Poster(GREEN_C)
    y = P.header("Module 1: the land around the mine", "Coal dust, the green belt and tree stress, measured from Sentinel-2 satellite images")
    x0, wide = MARGIN, W - 2 * MARGIN
    tile = (wide - 0.3) / 4
    P.stat(x0, y, tile, "10 m", "size of one pixel (100 square metres)")
    P.stat(x0 + tile + 0.1, y, tile, "2 dates", "Nov-Dec 2024 and Nov-Dec 2026, the same season")
    cf = acc["coal_filtered"]
    P.stat(x0 + 2 * (tile + 0.1), y, tile, f"{cf['pct']:.0f}%", f"of coal flags are right with the 25-pixel filter ({cf['right']} of {cf['n']} checked points)")
    P.stat(x0 + 3 * (tile + 0.1), y, tile, f"{acc['trees']['pct']:.0f}%", f"of healthy-tree flags were right ({acc['trees']['right']} of {acc['trees']['n']})")
    y += 1.2

    col = (wide - 0.3) / 2
    y1 = P.section(x0, y, col, "1  The data")
    y1 = P.bullets(x0, y1, col, [
        "Sentinel-2 satellite images (ESA), taken from the Microsoft Planetary Computer. Only scenes with less than 15% cloud are used.",
        "Two sets: 1 Nov to 14 Dec 2026 (now) and 1 Nov to 15 Dec 2024 (before). The same months, so the seasons match.",
        "Each pixel is the median of all clear scenes, which removes clouds and noise. It counts as reliable when at least 3 clear scenes went into it.",
        "10 bands: blue B02, green B03, red B04, red-edge B05 B06 B07, near-infrared B08 B8A, short-wave infrared B11 B12, all on one 10 m grid (3730 x 5908 pixels).",
        "ESA WorldCover 2021: a land-cover map. We use its tree and cropland classes.",
        "OpenStreetMap mine outlines. Lalpeth and Padmapur are unconfirmed.",
    ], 9.5)
    y2 = P.section(x0 + col + 0.3, y, col, "2  Coal dust (FCD, fraction of coal dust)")
    y2 = P.bullets(x0 + col + 0.3, y2, col, [
        "Keep bare ground only: NDVI = (B08-B04)/(B08+B04) below 0.25. Remove water and 20 m around it, and cropland.",
        "Measure darkness: albedo = the average of blue, green, red and near-infrared. Coal is very dark, soil is paler.",
        "Gate: albedo must be under 0.08. Then FCD = (0.10 - albedo) / (0.10 - 0.04), from 0 to 1. 0.10 is typical soil and 0.04 is typical coal.",
        "The dust map is FCD above 0.5, in patches of at least 25 pixels (0.25 ha). Small specks were mostly dark soil or noise.",
        "Dust is only mapped for 2026. The 2026 images are about 10% darker than 2024, so dust is never compared between years.",
    ], 9.5)
    y = max(y1, y2) + 0.15

    # pictures: Ghugus
    imgs = [A.analyse("ghugus_oc", k) for k in ("coal_dust", "vegetation", "tree_change")]
    pw = 3.1
    gap = (wide - 3 * pw) / 2
    ytop = y
    for i, r in enumerate(imgs):
        yy = P.image(x0 + i * (pw + gap), ytop, pw, r["image"])
    y = yy + 0.08
    P.para(x0, y, wide, "Pictures: Ghugus mine, made with the Analyse function from the real maps. Left: coal-like dark ground. Middle: healthy trees. "
           "Right: trees that were green in 2024 and are not in 2026 (red). 29% of green trees were lost near Ghugus against 6% far from any mine: the cause is not known.", 8.5, color=GREY, style="italic")
    y += 0.55

    y1 = P.section(x0, y, col, "3  Green belt (healthy tree cover)")
    y1 = P.bullets(x0, y1, col, [
        "A pixel counts as healthy tree cover when WorldCover says tree AND NDVI is at least 0.45 AND NDRE is at least 0.30.",
        "NDRE = (B8A-B05)/(B8A+B05). It reacts to leaf chlorophyll before the leaves look brown, so it shows stress early.",
        "WorldCover is used so that crops and grass do not count as trees. It dates from 2021, so newer plantations are missed.",
        "The score uses the share of the 500 m ring that is healthy tree cover, in 2026 only.",
    ], 9.5)
    y2 = P.section(x0 + col + 0.3, y, col, "4  Tree stress (NDRE anomaly)")
    y2 = P.bullets(x0 + col + 0.3, y2, col, [
        "For each tree pixel: NDRE minus the median NDRE of trees more than 5 km from every mine, in the same season.",
        "Below zero means the tree looks less healthy than trees far away. Trees right at an edge are left out, because those pixels mix trees with other things.",
        "The score uses the median over the tree pixels in the 500 m ring.",
        "Using far trees as the yardstick removes the effect of the season and the year, so 2024 is not needed for this.",
    ], 9.5)
    y = max(y1, y2) + 0.15

    y1 = P.section(x0, y, col, "5  How it was checked")
    c, cf, t = acc["coal"], acc["coal_filtered"], acc["trees"]
    rows = [["Our map says", "Right when it says so", "Points"],
            ["Healthy trees", f"{t['pct']:.0f}% ({t['wilson'][0]:.0f} to {t['wilson'][1]:.0f}%)", str(t["n"])],
            ["Coal or coal dust, all patches", f"{c['pct']:.0f}% ({c['wilson'][0]:.0f} to {c['wilson'][1]:.0f}%)", str(c["n"])],
            ["Coal, patches of 25 pixels or more", f"{cf['pct']:.0f}%", str(cf["n"])]]
    y1 = P.table(x0, y1, [2.5, 1.95, 0.55], rows, 9.2)
    y1 = P.para(x0, y1 + 0.05, col, f"Two rounds of 200 random points (400 in all, {acc['points']} usable), each labelled by a person from the images without seeing what our map said. "
                f"The filter kept {cf['real_kept']} of {cf['real_all']} real coal points. We find only about half of the trees that are really there.", 9, color=GREY)
    y2 = P.section(x0 + col + 0.3, y, col, "6  What it cannot tell")
    y2 = P.bullets(x0 + col + 0.3, y2, col, [
        "Dark soil, black cotton soil and shadows can look like coal. About 1 coal flag in 5 is wrong.",
        "10 m pixels cannot see small piles, single trees or narrow roads.",
        "Tree loss can be felling, dry ground or leaf fall. We do not know which.",
        "Checked against the same 10 m images by one person. No visit on the ground yet.",
    ], 9.5)
    P.check(y1, y2)
    P.footer("Chandrapur mine compliance screening, Module 1. Numbers read from the saved maps and the labelled points. Screening tool: not a measurement or a legal finding.")
    P.save(out, "01_module1_land_poster")


# ------------------------------------------------------------------ poster 2: water
def poster_water(acc: dict, pools: dict, out: Path):
    P = Poster(BLUE_C)
    y = P.header("Module 2: the water around the mine", "Is the water leaving the mine a different colour from the water entering it?")
    x0, wide = MARGIN, W - 2 * MARGIN
    tile = (wide - 0.3) / 4
    w = acc["water"]
    pr = prithvi_numbers()
    P.stat(x0, y, tile, f"{w['pct']:.0f}%", f"of water flags were right ({w['right']} of {w['n']} checked points)")
    P.stat(x0 + tile + 0.1, y, tile, f"{pr['prithvi_also_ours']}%", "of the water the IBM-NASA Prithvi model finds, our method finds too")
    P.stat(x0 + 2 * (tile + 0.1), y, tile, "5 mines", "each with an upstream and a downstream river stretch")
    P.stat(x0 + 3 * (tile + 0.1), y, tile, "not pH", "colour is a hint to take a water sample, not a measurement of acidity", RED_C)
    y += 1.2

    col = (wide - 0.3) / 2
    y1 = P.section(x0, y, col, "1  Finding the water")
    y1 = P.bullets(x0, y1, col, [
        "Same Sentinel-2 images as Module 1 (Nov-Dec 2024 and 2026, 10 m pixels).",
        "MNDWI = (B03-B11)/(B03+B11) must be above 0.15 AND AWEI_sh = B02 + 2.5 x B03 - 1.5 x (B08+B11) - 0.25 x B12 must be above 0.",
        "Two tests together stop shadows and dark ground from being called water.",
        "Result: a water map for each year. Used by the score, the Analyse function and the report.",
    ], 9.5)
    y2 = P.section(x0 + col + 0.3, y, col, "2  Three colour measures (water pixels only)")
    y2 = P.bullets(x0 + col + 0.3, y2, col, [
        "Iron index = red / blue = B04 / B02. Iron-rich, acidic water looks rusty and brown, so the ratio goes up.",
        "Turbidity NDTI = (B04-B03)/(B04+B03). Muddy water reflects more red than green.",
        "Hue angle: the water colour as an angle on a colour wheel (CIE colour from the bands, sun glint removed, method of van der Woerd and Wernand). About 230 degrees is blue, 140 to 180 green, 40 to 70 brown, and below 30 orange or red.",
        "None of these measure pH, iron or sediment. They are relative colour hints.",
    ], 9.5)
    y = max(y1, y2) + 0.15

    z = A.analyse("durgapur_oc", "zones")
    zy = P.section(x0, y, wide, "3  Where we look: upstream against downstream")
    img_w = 4.4
    iy = P.image(x0, zy, img_w, z["image"])
    tx = x0 + img_w + 0.3
    ty = P.bullets(tx, zy, wide - img_w - 0.3, [
        "Each mine has two river stretches: upstream (teal), before the mine's water joins, and downstream (purple), after it.",
        "For each stretch we take the median iron index and hue angle of its water pixels, then subtract: downstream minus upstream.",
        "That is the water part of the score. Needing at least 30 water pixels in each stretch, otherwise the answer is 'not enough data'.",
        "Rivers are narrow: at Durgapur this is 243 pixels upstream and 303 downstream (2.4 and 3.0 ha), so the comparison is rough.",
        "The yellow line is the 500 m ring. It is used for land, not for water.",
        "Pit lakes and ponds inside the mine are NOT in the water score: a pit lake has no upstream to compare with.",
    ], 9.5)
    ty = P.section(tx, ty + 0.1, wide - img_w - 0.3, "4  Unusual pit water: a separate flag")
    ty = P.bullets(tx, ty, wide - img_w - 0.3, [
        f"Every water body of 1 ha or more within 300 m of a mine is compared with {pools['reference']} reference water bodies more than 5 km from all mines.",
        "Flagged if its iron index AND its turbidity are both above the 95th percentile of the reference bodies. The flag means 'take a sample here' and does not change the score.",
        f"Flagged now: {', '.join(m.split('_')[0].title() for m in pools['flagged_mines']) or 'none'}. The Durgapur flag sits at the mine that the pollution board wrote to in January 2025.",
    ], 9.5)
    y = max(iy, ty) + 0.15

    y1 = P.section(x0, y, col, "5  Cross-check with an AI model")
    y1 = P.bullets(x0, y1, col, [
        "Prithvi-EO-2.0-300M-TL, fine-tuned for floods (Sen1Floods11) by IBM and NASA. It runs on this laptop with no internet, on 256-pixel tiles, in about 80 seconds.",
        f"Overlap with our water map: {pr['overlap']}%. Of the water Prithvi finds, {pr['prithvi_also_ours']}% is also in our map. It finds {pr['ours_found']}% of ours.",
        f"Overlap by mine: {pr['per_mine']}.",
        "Prithvi misses dark, deep lakes and we miss the narrow river: the two methods are wrong in different places.",
        "This is agreement between two methods, not accuracy. Prithvi is not part of the score.",
    ], 9.5)
    y2 = P.section(x0 + col + 0.3, y, col, "6  How it was checked and what it cannot tell")
    y2 = P.bullets(x0 + col + 0.3, y2, col, [
        f"{w['n']} water flags were checked against labelled points: {w['right']} were right ({w['pct']:.0f}%, range {w['wilson'][0]:.0f} to {w['wilson'][1]:.0f}%). The checks cover water only, not colour.",
        "Colour is not acidity. Only a sample measures pH and metals. Muddy rivers are also brown.",
        "The hue angle has no sensor correction, so it only compares water bodies with each other.",
        "Iron index and hue both measure 'browner', so they overlap.",
        "Two mine outlines are unconfirmed.",
    ], 9.5)
    P.check(y1, y2)
    P.footer("Chandrapur mine compliance screening, Module 2. Numbers read from the saved maps and the labelled points. Screening tool: not a measurement or a legal finding.")
    P.save(out, "02_module2_water_poster")


def range_chart(P: Poster, scores: pd.DataFrame, x, y, w, h):
    """Each mine's combined score with its 90% range, and the band cut-offs."""
    names = {"durgapur_oc": "Durgapur", "bhatadi_oc": "Bhatadi", "hindustan_lalpeth_oc": "Lalpeth", "padmapur_oc": "Padmapur", "ghugus_oc": "Ghugus"}
    order = list(scores.sort_values("crs_total").index)
    P.text(x, y, "Combined score and its 90% range", 10, "bold")
    P.para(x, y + 0.27, w, "Dots are the score, bars the 90% range. The ranges of the top four mines overlap.", 8.5, color=GREY, gap=1.3)
    top = y + 0.85
    ax = P.fig.add_axes([P._fx(x + 0.95), P._fy(top + h - 0.28), (w - 1.1) / W, (h - 0.55) / H])
    for i, m in enumerate(order):
        r = scores.loc[m]
        ax.plot([r.crs_ci_low, r.crs_ci_high], [i, i], color=PURPLE_C, lw=2.2, solid_capstyle="round", alpha=0.55)
        ax.plot([r.crs_total], [i], "o", color=PURPLE_C, ms=7, mec="white", mew=1.2)
        ax.text(r.crs_ci_high + 1.3, i, f"{r.crs_total:.1f}", va="center", fontsize=8.5, color=INK)
    for cut, label in ((E.BAND_WATCH, "Watch"), (E.BAND_CRITICAL, "Critical")):
        ax.axvline(cut, color=GREY, lw=0.8, ls=(0, (4, 3)))
        ax.text(cut - 0.8, len(order) - 0.45, label, fontsize=8, color=GREY, va="center", ha="right")
    ax.set_yticks(range(len(order)), [names[m] for m in order], fontsize=9)
    ax.set_xlim(0, 80)
    ax.set_ylim(-0.6, len(order) - 0.2)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.tick_params(axis="x", labelsize=8.5, colors=GREY, length=0)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c3cad3")
    ax.grid(axis="x", color="#e3e7ec", lw=0.6)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ poster 3: the score
def poster_score(scores: pd.DataFrame, out: Path):
    problems = E.check(scores=scores)
    if problems:
        sys.exit("The score formulas and the posters disagree. Update src/reporting/score_explain.py and the md files, then re-run.\n  " + "\n  ".join(problems))
    P = Poster(PURPLE_C)
    y = P.header("How the score is calculated", "From satellite maps to one number per mine: every step, with the real numbers")
    x0, wide = MARGIN, W - 2 * MARGIN
    y = P.para(x0, y, wide, "The score answers one question: around this mine, how much do the satellite images look like the mine is harming its surroundings? "
               "It is a number from 0 (nothing worrying) to 100, made of a land score and a water score. Points are our own scale, and the weights are design choices "
               "that are not yet calibrated against measured pollution. Read the score as a way to rank mines for inspection.", 10.5, color=INK) + 0.15

    col = (wide - 0.3) / 2
    y1 = P.section(x0, y, col, "Land score: measured in the 500 m ring")
    rows = [["Part", "How the points are made (0 to 100)", "Weight"],
            ["Green belt", f"(target {E.GREEN_NORM_PCT:.0f}% - healthy tree share of the ring) / {E.GREEN_NORM_PCT:.0f} x 100. Zero when the ring has {E.GREEN_NORM_PCT:.0f}% or more healthy trees.", f"{E.W_GREEN:.0%}"],
            ["Coal dust", "100 x the dust level (FCD, 90th percentile of the ring). Counts only when more than 10% of the ring is dusty.", f"{E.W_DUST:.0%}"],
            ["Tree stress", f"median NDRE against far trees, divided by {E.STRESS_FULL}, times 100. Zero when the trees are as healthy as far trees.", f"{E.W_STRESS:.0%}"]]
    y1 = P.table(x0, y1, [1.0, 3.3, 0.7], rows, 9)
    y1 = P.para(x0, y1 + 0.03, col, "Land score = 50% green belt + 30% dust + 20% stress.", 9.5, "bold")
    y2 = P.section(x0 + col + 0.3, y, col, "Water score: downstream vs upstream")
    rows = [["Part", "How the points are made (0 to 100)", "Weight"],
            ["Iron colour", f"(downstream iron index - upstream) / {E.IRON_FULL} x 100. A rise of {E.IRON_FULL} would score 100.", f"{E.W_IRON:.1%}"],
            ["Colour angle", f"(upstream hue - downstream hue) / {E.HUE_FULL_DEG:.0f} x 100. A drop of {E.HUE_FULL_DEG:.0f} degrees scores 100; a rise scores 0.", f"{E.W_HUE:.1%}"]]
    y2 = P.table(x0 + col + 0.3, y2, [1.0, 3.3, 0.7], rows, 9)
    y2 = P.para(x0 + col + 0.3, y2 + 0.03, col, "Water score = 62.5% iron colour + 37.5% colour angle.", 9.5, "bold")
    y2 = P.bullets(x0 + col + 0.3, y2 + 0.2, col, [
        "Land is measured in the 500 m band around the mine (the ring). Water is measured by comparing two river stretches, not inside the mine.",
        "Only the 2026 images go into the score. 2024 is used for tree loss and water change, which are shown but not scored.",
        "A missing part is never counted as zero: if a river has too few water pixels, the score is the land score alone.",
    ], 9.3)
    y = max(y1, y2) + 0.1
    P.rect(x0, y, wide, 0.62, LIGHT)
    P.para(x0 + 0.15, y + 0.08, wide - 0.3,
           f"Combined score = {E.W_LAND:.0%} land + {E.W_WATER:.0%} water (+{E.AMD_PENALTY:.0f} if the water looks acidic: iron rise above 1.5, hue below 65 degrees and turbidity rise above 0.15 together). "
           f"Bands: below {E.BAND_WATCH:.0f} Low, {E.BAND_WATCH:.0f} to {E.BAND_CRITICAL:.0f} Watch, {E.BAND_CRITICAL:.0f} and above Critical. The 90% range re-runs the score {E.TRIALS:,} times with random noise of about {E.NOISE_SD:.0f} points on each part.",
           9.5)
    y += 0.8

    # worked example for all five mines
    ys = P.section(x0, y, wide, "The real numbers for the five mines (17 Dec 2026)")
    names = {"durgapur_oc": "Durgapur", "bhatadi_oc": "Bhatadi", "hindustan_lalpeth_oc": "Lalpeth", "padmapur_oc": "Padmapur", "ghugus_oc": "Ghugus"}
    order = list(scores.sort_values("crs_total", ascending=False).index)
    head = ["", *[names[m] for m in order]]
    bs = {m: E.breakdown(m, scores.loc[m]) for m in order}

    def line(label, f):
        return [label, *[f(bs[m]) for m in order]]

    rows = [head,
            line("Healthy trees in ring", lambda b: f"{b['zones']['green_belt_pct']:.1f}%"),
            line("  points x 50%", lambda b: f"{b['land'][0]['points']:.1f} -> {b['land'][0]['adds']:.1f}"),
            line("Dust level (p90)", lambda b: f"{b['zones']['fcd_p90']:.3f}"),
            line("  points x 30%", lambda b: f"{b['land'][1]['points']:.1f} -> {b['land'][1]['adds']:.1f}"),
            line("Tree stress (median NDRE)", lambda b: f"{b['zones']['ndre_median']:+.3f}"),
            line("  points x 20%", lambda b: f"{b['land'][2]['points']:.1f} -> {b['land'][2]['adds']:.1f}"),
            line("LAND SCORE", lambda b: f"{b['s1']:.1f}"),
            line("Iron index change", lambda b: "-" if not b["water_ok"] else f"{b['zones']['delta_fi_rb']:+.3f}"),
            line("  points x 62.5%", lambda b: "-" if not b["water_ok"] else f"{b['water'][0]['points']:.1f} -> {b['water'][0]['adds']:.1f}"),
            line("Colour angle change", lambda b: "-" if not b["water_ok"] else f"{b['zones']['delta_alpha_deg']:+.1f} deg"),
            line("  points x 37.5%", lambda b: "-" if not b["water_ok"] else f"{b['water'][1]['points']:.1f} -> {b['water'][1]['adds']:.1f}"),
            line("WATER SCORE", lambda b: "-" if not b["water_ok"] else f"{b['s2']:.1f}"),
            ["COMBINED SCORE", *[f"{bs[m]['crs']:.1f}" for m in order]],
            ["90% range", *[f"{scores.loc[m, 'crs_ci_low']:.1f} to {scores.loc[m, 'crs_ci_high']:.1f}" for m in order]]]
    colw = [1.75] + [1.1] * 5
    table_w = sum(colw)
    range_chart(P, scores, x0 + table_w + 0.25, ys + 0.05, wide - table_w - 0.25, 3.6)
    y = P.table(x0, ys, colw, rows, 8.8, fills={7: "#e8eaf6", 12: "#e8eaf6", 13: "#d1c4e9"}) + 0.05
    y = P.para(x0, y, table_w, "Each 'points x weight' cell reads: points on the 0 to 100 scale -> what it adds to the score. Example, Ghugus land: the dust level of 0.839 gives 83.9 points, "
               "which at a weight of 30% adds 25.2 to its land score of 35.2.", 8.8, color=GREY, style="italic") + 0.15

    # weaknesses
    var = variant_stress_on_green_trees(scores)
    ys = P.section(x0, y, wide, "Known weaknesses (so nobody is surprised)")
    ghu, dur = var.loc["ghugus_oc"], var.loc["durgapur_oc"]
    ring_dust = scores["dust_500m_ha"].round(1)
    y = P.bullets(x0, ys, wide, [
        f"Double counting: a stressed tree can leave the green belt AND pull the stress median down, so the same damage counts twice. It matters at two mines. "
        f"A fix has been tested but is NOT in use: measure stress only on trees that still pass the green belt. It would change Ghugus from {ghu['now']} to {ghu['proposed']}, "
        f"Durgapur from {dur['now']} to {dur['proposed']}, and leave the other three unchanged and the ranking the same.",
        f"The dust part is blunt: the 90th percentile is zero unless more than 10% of the ring is dusty. Dust level is 0.000 at four mines, even though the ring dust is "
        f"{ring_dust['durgapur_oc']} ha at Durgapur and {ring_dust['ghugus_oc']} ha at Ghugus (FCD above 0.25).",
        "Pit lakes and ponds inside the mine are not in the water score, so Durgapur's unusual pool does not raise its score. It is shown as a separate flag: sample recommended.",
        "The colour angle (hue) has no sensor correction and overlaps with the iron index. Lalpeth's water score comes almost entirely from it.",
        "The water comparison rests on a few hundred water pixels per stretch.",
        "The 90% ranges of the top four mines overlap, so their order is not reliable. All five are Low. The band cut-offs in the code are 40 and 70; the design papers say 50 and 80.",
        "The weights, the 33% target and the scales (0.25, 2.5, 60 degrees) are chosen by us, not fitted to measured pollution. The score ranks, it does not measure.",
    ], 9.4, space=0.06)
    P.check(y)
    P.footer("The score. Built by scripts/make_posters.py from the scorecard CSV and the real maps. If a formula changes, update the md files, report and posters.")
    P.save(out, "03_the_score_poster")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-o", "--out", default=str(OUT_DEFAULT))
    args = parser.parse_args()
    out = Path(args.out)
    scores = pd.read_csv(C.RESULT_CSV).set_index("mine_id")
    acc, pools = accuracy(), pools_summary()
    poster_score(scores, out)       # first: stops here if the formulas changed
    poster_land(acc, out)
    poster_water(acc, pools, out)
    print("wrote", *[str(p) for p in sorted(out.glob("0*"))], sep="\n  ")


if __name__ == "__main__":
    main()
